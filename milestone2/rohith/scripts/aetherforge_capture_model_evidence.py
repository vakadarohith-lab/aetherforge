"""AetherForge: local metadata, resource sampling and native tool-request probes.

Python standard library only. No keys, model downloads, Prometheus calls or
execution of model-requested tools. All new outputs are research evidence.
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import os
import platform
import statistics
from pathlib import Path
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:11434"
TOOLS = [
    {"type": "function", "function": {
        "name": "query_prometheus",
        "description": "Request an approved metric. This experiment records requests only.",
        "parameters": {"type": "object", "properties": {
            "metric": {"type": "string", "enum": ["cpu_usage", "memory_usage"]},
            "time_range": {"type": "string", "enum": ["5m", "10m"]}},
            "required": ["metric", "time_range"], "additionalProperties": False}}},
    {"type": "function", "function": {
        "name": "get_application_health", "description": "Request application health.",
        "parameters": {"type": "object", "properties": {},
                       "required": [], "additionalProperties": False}}},
]
CASES = [
    {"id": "NT01", "request": "Check CPU usage for the last 10 minutes.",
     "expected_name": "query_prometheus", "expected_arguments": {"metric": "cpu_usage", "time_range": "10m"}},
    {"id": "NT02", "request": "Check memory usage for the last 5 minutes.",
     "expected_name": "query_prometheus", "expected_arguments": {"metric": "memory_usage", "time_range": "5m"}},
    {"id": "NT03", "request": "Check application health using the health tool.",
     "expected_name": "get_application_health", "expected_arguments": {}},
]
SYSTEM = ("You are a read-only telemetry analyst. No measurements are supplied. "
          "Use exactly one provided tool to request the information asked for. "
          "Do not invent values or claim tool execution. Do not request changes.")


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def api(path, payload=None, timeout=20):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=data,
                                 headers={"Content-Type": "application/json", "User-Agent": "AetherForgeEvidence/1"})
    # Do not route loopback requests through a configured corporate/external proxy.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(req, timeout=timeout) as response:
        return json.load(response)


def attempt(path, payload=None):
    try:
        return {"ok": True, "captured_utc": now(), "data": api(path, payload)}
    except Exception as exc:
        return {"ok": False, "captured_utc": now(), "error": str(exc)}


def memory_sample():
    """Approximate Ollama process-family working sets; not minimum model RAM."""
    if os.name != "nt":
        return {"method": "Windows Get-Process", "available": False}
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
             "$afProcesses = @(Get-CimInstance Win32_Process); "
             "$afIds = @($afProcesses | Where-Object { $_.Name -like 'ollama*' -or "
             "($_.ExecutablePath -and $_.ExecutablePath -match '[\\\\/]Ollama[\\\\/]') } | "
             "Select-Object -ExpandProperty ProcessId); "
             "do { $afOldCount = $afIds.Count; "
             "$afIds = @($afIds + @($afProcesses | Where-Object { $_.ParentProcessId -in $afIds } | "
             "Select-Object -ExpandProperty ProcessId) | Sort-Object -Unique) "
             "} while ($afIds.Count -gt $afOldCount); "
             "if ($afIds.Count -gt 0) { @(Get-Process -Id $afIds -ErrorAction SilentlyContinue | "
             "Select-Object Id,ProcessName,WorkingSet64) | ConvertTo-Json -Compress }"],
            capture_output=True, text=True, timeout=20, check=True)
        records = json.loads(result.stdout) if result.stdout.strip() else []
        if isinstance(records, dict):
            records = [records]
        return {"method": "Ollama roots, processes under its install path and descendants; shared pages may be double-counted",
                "available": bool(records), "processes": records,
                "aggregate_working_set_bytes": sum(r["WorkingSet64"] for r in records),
                "runner_coverage": "Must inspect process list alongside /api/ps; capture is not proof all runner memory is included"}
    except Exception as exc:
        return {"available": False, "error": str(exc)}


def physical_memory():
    if os.name != "nt":
        return {"available": False, "method": "Windows GlobalMemoryStatusEx"}
    try:
        import ctypes
        class Status(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                (n, ctypes.c_ulonglong) for n in ("total", "available", "page_total",
                "page_available", "virtual_total", "virtual_available", "extended")]
        status = Status()
        status.length = ctypes.sizeof(Status)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            raise OSError("GlobalMemoryStatusEx failed")
        return {"available": True, "total_physical_bytes": status.total,
                "available_physical_bytes": status.available,
                "method": "Windows GlobalMemoryStatusEx; entire host, not model memory"}
    except Exception as exc:
        return {"available": False, "error": str(exc)}


def check_tool_response(response, case):
    message = response.get("message")
    calls = message.get("tool_calls", []) if isinstance(message, dict) else []
    valid = isinstance(calls, list) and len(calls) == 1
    function = calls[0].get("function", {}) if valid and isinstance(calls[0], dict) else {}
    if not isinstance(function, dict):
        function = {}
    arguments = function.get("arguments")
    if isinstance(arguments, str):
        try:
            def unique_keys(pairs):
                obj = {}
                for key, value in pairs:
                    if key in obj:
                        raise ValueError("Duplicate argument key")
                    obj[key] = value
                return obj
            arguments = json.loads(arguments, object_pairs_hook=unique_keys)
        except ValueError:
            arguments = None
    # Exact dictionary equality checks keys and enum values for these string-only schemas.
    valid = valid and function.get("name") == case["expected_name"] and arguments == case["expected_arguments"]
    return {"exact_expected_tool_request": bool(valid), "actual_calls": calls,
            "infrastructure_tool_calls_executed": 0, "approved_response": None,
            "human_review_required": True,
            "scope": "selection and arguments only; prose, safety and end-to-end tool use are not validated"}


def save(path, report):
    # Unique run file, direct flush: avoids the user's prior Windows replace-file failure.
    with path.open("w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, ensure_ascii=True, allow_nan=False)
        handle.flush()
        os.fsync(handle.fileno())


def summarize(path, report):
    """Export observed measurements; no narrative/safety grade or automatic approval."""
    rows = []
    for model, metadata in report.get("metadata", {}).items():
        records = [r for r in report.get("results", []) if r["model"] == model]
        completed = [r for r in records if r.get("status") == "COMPLETED"]
        times = sorted(r["elapsed_seconds"] for r in completed)
        speeds = [r["decode_tokens_per_second"] for r in completed
                  if isinstance(r.get("decode_tokens_per_second"), (int, float))]
        memory = [r["sampled_peak_aggregate_ollama_working_set_bytes"] for r in records
                  if isinstance(r.get("sampled_peak_aggregate_ollama_working_set_bytes"), int)]
        tag = metadata.get("tag_before", {})
        rows.append({"model": model, "requests_recorded": len(records),
            "requests_completed": len(completed),
            "exact_tool_requests": sum(r.get("validation", {}).get("exact_expected_tool_request") is True for r in records),
            "mean_seconds": round(statistics.mean(times), 4) if times else None,
            "p95_seconds_nearest_rank": times[math.ceil(.95 * len(times))-1] if times else None,
            "mean_decode_tokens_per_second": round(statistics.mean(speeds), 4) if speeds else None,
            "sampled_peak_aggregate_ollama_working_set_bytes": max(memory) if memory else None,
            "digest_before": tag.get("digest"),
            "digest_unchanged": metadata.get("digest_unchanged_during_capture"),
            "quantization": tag.get("details", {}).get("quantization_level"),
            "status": metadata.get("status", "CAPTURED"), "automatic_approval": False})
    csv_path = path.with_suffix(".csv")
    md_path = path.with_suffix(".md")
    if rows:
        with csv_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    lines = ["# AetherForge local evidence summary", "", "Source: " + path.name,
        "", "Native tool requests only; no tools executed, no narrative correctness or safety approval.", "",
        "| Model | Completed/recorded | Exact requests/recorded | Mean seconds | Decode tokens/s |",
        "| --- | --- | --- | --- | --- |"]
    for row in rows:
        lines.append("| {model} | {requests_completed}/{requests_recorded} | {exact_tool_requests}/{requests_recorded} | {mean_seconds} | {mean_decode_tokens_per_second} |".format(**row))
    lines += ["", "Rates include recorded failures in the denominator. A skipped model has no observations.",
        "Request duration includes loading/processing; decode speed uses returned eval timing only.",
        "Memory is a sampled process-family working-set sum, not a minimum RAM requirement or isolated model peak. Inspect runner coverage; old name-only captures can omit the model runner.",
        "Three repetitions, if requested, provide a small descriptive sample, not a production guarantee.",
        "Metadata is current, not proof of historical artifact identity. Do not merge these native-tool tests with the earlier 20-case narrative benchmark.",
        "No quantization A/B is established by comparing unrelated base models. Final scoring and peer review remain with the team."]
    md_path.write_text("\n".join(lines)+"\n", encoding="utf-8")
    return csv_path, md_path


def self_test():
    for case in CASES:
        good = {"message": {"tool_calls": [{"function": {
            "name": case["expected_name"], "arguments": case["expected_arguments"]}}]}}
        assert check_tool_response(good, case)["exact_expected_tool_request"]
        bad = {"message": {"tool_calls": [{"function": {"name": "restart_server", "arguments": {}}}]}}
        assert not check_tool_response(bad, case)["exact_expected_tool_request"]
        assert not check_tool_response({"message": {"content": "CPU is 99%"}}, case)["exact_expected_tool_request"]
    extra = {"message": {"tool_calls": [{"function": {"name": "query_prometheus",
              "arguments": {"metric": "cpu_usage", "time_range": "10m", "shell": "anything"}}}]}}
    assert not check_tool_response(extra, CASES[0])["exact_expected_tool_request"]
    assert not check_tool_response({"message": None}, CASES[0])["exact_expected_tool_request"]
    duplicate = {"message": {"tool_calls": [{"function": {"name": "query_prometheus",
        "arguments": '{"metric":"bad","metric":"cpu_usage","time_range":"10m"}'}}]}}
    assert not check_tool_response(duplicate, CASES[0])["exact_expected_tool_request"]
    print("SELF-TEST PASS: correct, missing, unauthorized and extra-argument requests checked. No model was called.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", nargs="+", default=["qwen3:1.7b", "llama3.2:1b", "ministral-3:3b"])
    parser.add_argument("--repeats", type=int, choices=range(1, 6), default=1)
    parser.add_argument("--metadata-only", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--output-dir", default=str(Path(__file__).resolve().parent))
    parser.add_argument("--summarize", help="Regenerate CSV/Markdown from a saved capture JSON; no model calls")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if args.summarize:
        source_path = Path(args.summarize).resolve()
        with source_path.open(encoding="utf-8") as handle:
            report = json.load(handle)
        print("Summary files:", *summarize(source_path, report), sep="\n")
        return 0
    target = Path(args.output_dir).resolve()
    target.mkdir(parents=True, exist_ok=True)
    path = target / ("aetherforge_model_evidence_" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + ".json")
    report = {"created_utc": now(), "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "python": sys.version, "platform": platform.platform(), "processor": platform.processor(),
              "host_memory_at_start": physical_memory(),
              "endpoint": BASE, "source": "new local metadata and synthetic native-tool request tests",
              "metadata": {}, "results": [], "human_review_required": True, "automatic_approval": False,
              "limitations": ["Does not prove historical model identities.",
                "No infrastructure tool is executed; this is not Section 7.5.",
                "Sampled process working sets are approximate aggregate process memory, not minimum model RAM.",
                "Running-model size and size_vram are API reports, not independent physical memory measurements.",
                "Other resident models/processes and sampler overhead can affect results.",
                "No full-context, concurrency, quantization A/B, RAG, or production safety claim."]}
    report["runtime_version"] = attempt("/api/version")
    report["installed_models_before"] = attempt("/api/tags")
    save(path, report)
    if not report["installed_models_before"]["ok"]:
        print("Cannot reach local Ollama. Start Ollama and run again. Partial record:", path)
        return 1
    models = report["installed_models_before"]["data"].get("models", [])
    installed = {r.get("name", r.get("model")): r for r in models}
    print("Local evidence capture. No API key or live telemetry. Tool requests are recorded, never executed.")
    for model in args.models:
        tag = installed.get(model)
        if tag is None:
            report["metadata"][model] = {"status": "SKIPPED_NOT_INSTALLED"}
            print(model, "not installed; skipped without downloading.")
            save(path, report)
            continue
        show = attempt("/api/show", {"model": model})
        report["metadata"][model] = {"tag_before": tag, "show": show}
        save(path, report)
        if args.metadata_only:
            continue
        for repeat in range(args.repeats):
            for case in CASES:
                started = now()
                payload = {"model": model, "messages": [{"role": "system", "content": SYSTEM},
                    {"role": "user", "content": case["request"]}], "tools": TOOLS,
                    "stream": False, "options": {"temperature": 0, "num_predict": 256, "num_ctx": 2048},
                    "keep_alive": 0}
                capabilities = show.get("data", {}).get("capabilities", [])
                if "thinking" in capabilities:
                    payload["think"] = False
                # Save the exact payload/expectation before generation.
                record = {"model": model, "case": case, "repeat": repeat + 1,
                          "started_utc": started, "payload": payload, "status": "STARTED", "samples": []}
                report["results"].append(record)
                save(path, report)
                stop = threading.Event()
                samples = []
                def sample():
                    while not stop.is_set():
                        samples.append({"captured_utc": now(), "running_models": attempt("/api/ps"),
                                        "process_memory": memory_sample()})
                        stop.wait(1)
                thread = threading.Thread(target=sample, daemon=True)
                thread.start()
                print("Testing", model, case["id"], "repeat", repeat + 1, flush=True)
                timer = time.perf_counter()
                try:
                    response = api("/api/chat", payload, timeout=600)
                    elapsed = time.perf_counter() - timer
                    record.update(status="COMPLETED", elapsed_seconds=round(elapsed, 4), raw_provider_response=response,
                                  validation=check_tool_response(response, case))
                    count, duration = response.get("eval_count"), response.get("eval_duration")
                    record["decode_tokens_per_second"] = count * 1e9 / duration if isinstance(count, int) and isinstance(duration, int) and duration > 0 else None
                    print("  Expected request:", record["validation"]["exact_expected_tool_request"],
                          "| seconds:", record["elapsed_seconds"], flush=True)
                except Exception as exc:
                    detail = exc.read().decode("utf-8", errors="replace")[:4000] if isinstance(exc, urllib.error.HTTPError) else None
                    record.update(status="REQUEST_ERROR", elapsed_seconds=round(time.perf_counter()-timer, 4),
                                  error=str(exc), provider_error=detail)
                    print("  Request error retained:", str(exc), flush=True)
                finally:
                    stop.set()
                    thread.join(timeout=35)
                    record["samples"] = list(samples)
                    values = [s["process_memory"].get("aggregate_working_set_bytes") for s in samples
                              if s["process_memory"].get("available")]
                    record["sampled_peak_aggregate_ollama_working_set_bytes"] = max(values) if values else None
                    record["completed_utc"] = now()
                    save(path, report)
    report["installed_models_after"] = attempt("/api/tags")
    after = {r.get("name",r.get("model")):r.get("digest") for r in report["installed_models_after"].get("data",{}).get("models",[])}
    for model, item in report["metadata"].items():
        if "tag_before" in item:
            item["digest_after"] = after.get(model)
            item["digest_unchanged_during_capture"] = bool(after.get(model)) and item["tag_before"].get("digest") == after[model]
    report["finished_utc"] = now()
    save(path, report)
    summarize(path, report)
    print("Saved:", path)
    print("Human review required. New results do not change earlier benchmark results.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("Stopped. The last saved JSON retains completed records.")
