# Sandhya — Milestone 2 contribution

## Template ownership

| Section | Work supplied |
|---|---|
| 2.1, 2.2, 2.3 telemetry requirements | Baseline, analyst scope, telemetry requirements and verification |
| 3.2 and 3.3 | AI-agent and framework concepts |
| 4 | Framework comparison and recommendation |
| 7.1, 7.2, 7.5 jointly, 7.6 | Architecture, read-only tools, integration and edge cases |
| 11.4 jointly | Framework evaluation inputs |
| 12.3 jointly | Tool authorization and human-review implementation confirmation |
| 13, 14.1, 15, 16 | Stack inputs, orchestration limitations, roadmap and evidence |

## Available files

- [Original contribution](reports/Sandhya_Contribution.docx) and [readable export](reports/contribution_readable.md): earlier research and reported LangGraph PoC.
- [Section 2.3 test report](reports/AetherForge_Section_2_3_Test_Report.pdf).
- [Later direct-Python test report](direct_python_tests/milestone_2_test_report.docx) and [readable export](direct_python_tests/test_report_readable.md).
- [Actual supplied TC2 JSON](direct_python_tests/test_case_2_high_latency.json).

## Verification boundary for the later sprint

The report says three cases were recorded: normal/insufficient data, controlled high latency and unauthorized-action refusal. Only TC2's raw JSON was supplied in this set; TC1 raw JSON and TC3 raw refusal text are referenced by the report but absent. The direct-Python controller source and full correlated provider/tool transcript were not supplied here.

TC2 records model `openai/gpt-oss-20b`, controller `direct_python`, `model_tool_calling=false`, one controller collection round and `ritik_pydantic_validation="pending"`. It contains five Prometheus measurements plus a healthy HTTP-200 response. The five final structured evidence values match the normalized telemetry and underlying Prometheus values in this file. This is a file consistency check, not independent access to the deployed service.

Observed latency is 2000.7571930000267 ms; CPU is 0.052631578947368224 percent of one CPU core; memory is 34742272 bytes. The memory query is an instantaneous process resident-memory gauge, not a 5-minute average; the normalized `time_window=5m` should not be interpreted as an average for that metric.

TC2 establishes controlled latency evidence, not a high-CPU stress test. The JSON does not record temperature or demonstrate the required model-request → executed tool → tool-result feedback loop. Reported refusal alone does not prove backend authorization against executable actions. Narrative claims and change-oriented recommendations still need Ritik's validator/human review.

Next integration evidence needed: actual controller and dependencies; raw TC1/TC3 files; timestamped model requests/responses with runtime settings and matching tool-call IDs; final validator outcomes. These gaps remain visible rather than marking the sprint fully complete.
