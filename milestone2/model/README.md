# Rohith — minimal prototype model handoff

Updated 4 December 2026. This folder contains Rohith's Model Serving & Runtime sprint contribution. Existing Milestone 1 deployment files are unchanged.

## Model configuration

- Provider: Groq; exact model ID: `openai/gpt-oss-20b`.
- Endpoint: `POST https://api.groq.com/openai/v1/chat/completions`.
- API: OpenAI-compatible Chat Completions JSON.
- Direct Python standard-library client; Python 3.14.0 was used for the captured run.
- Temperature `0.1`, `max_completion_tokens=4096`, `stream=false`.
- Client timeout: 60 seconds; no automatic retries.
- Credentials: private `GROQ_API_KEY` environment variable or hidden prompt. Never commit credentials.

The earlier LangGraph run at temperature `0` is separate historical evidence. This folder does not overwrite its results.

## Files

- `aetherforge_sprint_model_client.py`: full client, tool schemas, two request probes, argument validator and offline self-test.
- `aetherforge_sprint_model_contract.json`: configuration and exact tool input contract, with verification status updated from the retained raw record.
- `aetherforge_10line_client.py`: short example; keep beside the full client module.
- `evidence/aetherforge_sprint_model_evidence_20261204T062351433176Z.json`: unchanged original request/response capture.
- `AetherForge_Minimal_Prototype_Rohith_Work_Update.docx`: Rohith's contribution and remaining responsibilities.

## Verify offline

From the repository root:

```bash
python milestone2/model/aetherforge_sprint_model_client.py --self-test
```

No packages, API key or network calls are needed for this check.

## Run fresh model probes

Set `GROQ_API_KEY` privately in your terminal, then run:

```bash
python milestone2/model/aetherforge_sprint_model_client.py --output-dir ./local_model_results
```

The full client also supports hidden key entry if the environment variable is absent. This command sends up to two model API requests and saves their records. It never runs Prometheus or health tools. To run the short example, set the environment variable and run `python milestone2/model/aetherforge_10line_client.py`.

## Recorded results

| Probe | Exact requested function and arguments | Client duration | Result |
|---|---|---|---|
| MODEL_CPU_5M | `query_prometheus({"metric":"cpu_usage","time_range":"5m"})` | 0.7702 s | Matched |
| MODEL_HEALTH | `get_application_health({})` | 0.5927 s | Matched |

Both responses ended with `finish_reason=tool_calls`. The capture contains two matches out of two prompts, zero infrastructure tool executions and `automatic_approval=false`. The durations are model API request times, not live application latency. Capture time: 4 December 2026, 11:53:51–11:53:52 IST.

Tool contract: metrics `cpu_usage`, `memory_usage`, `request_rate`, `avg_latency`, `error_rate`; ranges `5m`, `15m`, `1h`; health arguments exactly `{}`. These logical names require real PromQL/health mappings in the controller.

## Integration responsibilities and current boundary

Rohith's configuration, model-request probes and teammate file handoff are complete. Remaining model-side work is integration support and review of the final execution evidence.

Sandhya implements the direct-Python controller, validates and executes approved read-only tools, returns actual tool outputs with matching `tool_call_id`, and limits the loop to three iterations. Ritik implements the final schema/evidence validator and coordinates the normal-load, high-load and unauthorized-action tests. This probe client is not their production controller or final validator.

Sandhya subsequently supplied a telemetry test report and one high-latency JSON record. That record explicitly states `model_tool_calling=false` and Pydantic validation pending; it must not be counted as proof of the required model-driven loop. Her full controller and all raw records still need integration review. Those teammate artifacts are not included in this Rohith-only handoff.

Request-name/argument checks do not establish narrative accuracy, backend authorization, final human-approval enforcement or production readiness. The timeout is configured, not failure-tested. No final end-to-end recommendation is certified here.

## Evidence integrity

Raw evidence SHA-256: `6751984b0c8d4bdc2060adbf5232b927489a04867183414a708d63b41c1cfc34`.

Captured client source SHA-256: `39c4aec0f60daaefbe77386af6cd16a82bb881fc33e981854cf73e4e4bd8ebda`.

The Python client is preserved byte-for-byte to retain the recorded source identity. The contract status and this README document the later verified capture; they are not retroactively part of its source hash.
