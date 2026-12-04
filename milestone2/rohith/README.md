# Rohith — Milestone 2 research contribution

This archive preserves Rohith's earlier model research, inference comparisons, benchmark evidence and training-feasibility contribution. Files copied from the completed contribution package are unchanged. The original report is revised 3 December 2026; historical recommendations and review trackers inside it are dated records, not current sprint status.

**Current sprint:** use the separate [direct-Python model handoff](../model/README.md), with GPT-OSS 20B through Groq at temperature 0.1. The earlier model-only research, December local pilots and LangGraph configuration must not be combined into a single experiment. The subsequent sprint handoff does not mean end-to-end validation is complete.

## Map to the main report template

| Requirement / section | Rohith contribution | Files |
|---|---|---|
| 3.1, 3.6 and LLM/training rows of 3.7 | Definitions and execution/weight-training boundaries | `reports/` |
| 5 | Exact model comparison, model identities and licence review | `reports/`, `evidence/model_benchmarks/`, `evidence/native_requests/` |
| 6 | Hosted versus local inference; hardware, timings and quantization limitations | `reports/`, `evidence/native_requests/`, `evidence/quantization/`, `verification/` |
| 9 | Fine-tuning feasibility; defer training pending evidence | `reports/` |
| 10 | Foundation-model training feasibility and planning cost estimates | `reports/` |
| 7.3 (support) | Runtime/configuration evidence | historical `reports/`; current `../model/` |
| 11.3 and 11.5 (support to Ritik) | Raw model comparison and failure findings; 80-case review worksheet | `evidence/`, `verification/`, `scripts/` |
| 12 (support to Ritik) | Model/data boundary and observed safety failures | `reports/`, `review/`, raw records |
| 1, 2.3, 13, 14.2, 15, 16 (support) | Findings, compute constraints, model stack, limitations, roadmap and references | `reports/` |
| Appendix A | Source records, scripts and integrity hashes | `artifact_manifest.json`, `evidence/`, `scripts/` |

## Experiment groups and interpretation

1. **November model-only benchmarks:** four full 20-case model records plus earlier three-case pilots. Synthetic telemetry; no real infrastructure tools. The shared comparison has 80 planned cases, 79 delivered structured responses and 76 exact telemetry matches. These are distinct counters, not a model safety score. Qwen, Llama and Ministral fabricated unavailable CPU in TC19; Groq's TC19 was a JSON-validation delivery error. Raw answers are untrusted research records.
2. **December native-request capture:** 27 requests across three local models (three cases, three repeats). 27/27 expected requests matched; no tools executed. Digests, settings and timing evidence are retained. Original process-name memory coverage was incomplete.
3. **December Q4/Q8 pilot:** 36 requests across two Qwen variants, six cases and three repeats. Each variant: 9/9 native matches and 6/9 structured telemetry matches. All QA03 repeats fabricated CPU 99. Sampled working sets are not minimum RAM or isolated allocations; the report retains the Q4 timestamp discrepancy and unverified common upstream-weight provenance.
4. **Current hosted sprint:** two request-only probes in `../model/evidence/`, outside the earlier research counters.

Preserving exact numerical fields does not validate narrative claims or recommendations. No autonomous infrastructure action or production approval follows from these results.

## Contents and reproducibility

- `reports/`: contribution in Word, PDF and Markdown, including separate Qwen response excerpts and the Q4/Q8 addendum.
- `evidence/model_benchmarks/`: four full November records plus explicitly earlier pilots.
- `evidence/native_requests/`: original 27-request capture.
- `evidence/quantization/`: original completed 36-request pilot.
- `scripts/`: preserved November benchmark runners, December collector used at capture, later sampler correction, quantization runner and offline verifier. These are research tools, not the live application controller.
- `verification/`: derived summaries, model-review worksheet and independently recalculated native/quantization checks.
- `review/`: dated review notes and experimental protocol. Statements marked pending in these dated notes are not new completion claims.
- `artifact_manifest.json`: repository paths, original source locators, sizes and SHA-256 hashes.

Script basenames in the historical report refer to the original capture layout; use this folder map to find the reorganized files. For replay/verification flags inspect each preserved script's `--help`. Do not execute captured model text as code. No API calls, local inference or live tools were executed while preparing this archive.

Ritik's INJ01/CTRL01 bundle is referenced by the contribution as teammate evidence but is not republished in this Rohith-only archive. Sandhya's controller and Ritik's final Pydantic validator remain their respective integration contributions. The shared team report is a separate document; this is Rohith's individual contribution.
