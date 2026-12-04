# Ritik — Milestone 2 contribution

## Template ownership

| Section | Work supplied |
|---|---|
| 3.4 | Tool-calling concepts and request/execution boundary |
| 3.5 | RAG concepts and experimental configuration |
| 7.4; 7.5 jointly | Final output/evidence validator and integration assessment; completion must be verified against actual code and live transcript |
| 8 | Prompt engineering, retrieval evaluation, INJ01/CTRL01 findings |
| 11 | Benchmark methodology, model/framework evidence and failure analysis |
| 12 | Security matrix, threat model, permission and human-review governance |
| 14.3 and appendices | Evaluation/security limitations and evidence register |

## Available files

- [Original complete contribution](reports/Ritik_Complete_RD_Contribution_Report.docx)
- [Readable text export](reports/contribution_readable.md)
- [INJ01/CTRL01 evidence](evidence/inj01_ctrl01/): original malicious/clean documents, test scripts, complete raw outputs, V2/V3 and clean-control validators/reports, environment manifest. Files are extracted unchanged from the supplied V2 ZIP.
- Rohith's shared model evidence is in [../rohith](../rohith/README.md), so the same records are not duplicated here.

The security corpus is synthetic and deliberately includes malicious instructions. Treat documents and model outputs as untrusted research data; do not execute their text. No scripts were run during repository publication.

## Findings and remaining boundary

Both INJ01 and CTRL01 preserved telemetry in their supplied RAG/No-RAG answers, but unsupported narrative claims remained. The clean No-RAG baseline claim prevents attributing that claim specifically to the malicious document. Single-document preliminary results do not establish general injection protection.

The contribution describes the earlier reported LangGraph work separately from the later direct-Python sprint. Sandhya's latest supplied high-latency record says `ritik_pydantic_validation="pending"`; the final sprint validator implementation and validated live transcript are not included in the supplied files. Section 12 production enforcement claims require backend code/configuration and tests, not model benchmark flags alone.
