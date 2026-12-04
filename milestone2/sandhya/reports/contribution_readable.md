# Readable export of supplied contribution

This is a text export of the accompanying original Word document. Contributor claims and original pending items are preserved; this export is not an independent validation or updated team sign-off.

AETHERFORGE

## Milestone 2 – Individual Contribution

Sandyaa S. | Cloud & DevOps / AI Telemetry Analyst PoC

Contribution draft for integration into the shared Milestone 2 R&D report

PROJECT OVERVIEW

AetherForge is an AI-powered cloud and DevOps research project focused on monitoring application performance, analysing operational telemetry, and identifying possible reliability improvements.

In Milestone 2, my contribution focuses on developing a minimal AI-powered telemetry analyst proof of concept. The implementation uses LangGraph with GPT-OSS 20B through Groq. The agent calls a controlled, read-only Flask analysis service to retrieve Prometheus telemetry, interpret the available evidence, and return structured recommendations.

The prototype includes tool-calling integration, backend response validation, final JSON schema validation, and testing for insufficient and missing telemetry. It is designed to provide recommendations for human review and does not perform automatic infrastructure changes.

Current implementation status: End-to-end execution – PASS | Tool calling – PASS | JSON validation – PASS | Insufficient telemetry handling – PASS | Missing metric handling – PASS

## Contribution scope and ownership

This document records the work assigned to Sandyaa for Milestone 2. It preserves the project report section numbering where applicable and separates implemented evidence from proposals and items that remain unverified.

| Template area | Contribution / ownership |
| --- | --- |
| Primary contribution | Sections 2.1–2.2; Sections 3.2–3.3; Section 4; Section 7 PoC documentation (7.1–7.3 and 7.5–7.6); assigned technology-stack inputs in Section 13. |
| Supporting / joint contribution | Inputs to Sections 14–16, including limitations, next-milestone planning and references. Joint decisions remain subject to team review. |
| Evidence boundary | The PoC uses a read-only telemetry-analysis tool. The evidence below records observed local test outputs and transcript results; it does not establish production readiness or autonomous infrastructure control. |
| Review status | Contribution draft for team review and merging. Joint sections and final architecture decisions require team confirmation |
|  |  |

## 2. Existing system and telemetry analyst scope

## 2.1 Existing system baseline

The Milestone 1 baseline provides an application and monitoring pipeline. The application exposes operational metrics, Prometheus collects the metrics, Grafana visualizes monitoring data, and a Flask-based analysis service retrieves and summarizes telemetry. Milestone 2 extends this baseline with an AI telemetry analyst that can request the analysis through a controlled tool.

| Component | Role in the baseline |
| --- | --- |
| AetherForge application | Generates application activity and exposes Prometheus metrics. |
| Prometheus | Scrapes and stores time-series metrics from configured targets. |
| Grafana | Provides dashboards for monitoring and visualizing metrics. |
| Flask analysis service | Queries telemetry and returns a structured analysis response. |
| LangGraph telemetry analyst | Uses a language model and a read-only tool to retrieve the analysis and produce a structured response. |

## 2.2 Telemetry analyst scope and allowed actions

The PoC is designed as a read-only assistant for operational telemetry. It retrieves existing analysis results, interprets the supplied evidence and returns recommendations for human review.

## In scope

Receive a telemetry-analysis request.

Call the approved get_telemetry_analysis tool.

Retrieve the response from the Flask analysis endpoint.

Validate the backend response and the final agent output against JSON schemas.

Return evidence-based findings and recommendations without changing infrastructure.

## Out of scope

Executing infrastructure changes or remediation automatically.

Unrestricted shell, cloud-console or administrative commands.

Automatic deployment, scaling, restarting or deleting resources.

Production autonomous decision-making without human review.

## 3. AI agents and frameworks

## 3.2 AI agent role in AetherForge

An AI agent combines a language model with instructions, context and tools to complete a task. In this PoC, the agent receives a telemetry question, decides to call the approved telemetry-analysis tool, reads the returned evidence and produces a structured response. The agent is not granted permission to modify infrastructure.

## 3.3 Agent framework selection

LangGraph was used to implement the end-to-end tool-calling workflow. It provides a graph-based way to connect the model and tool execution, while allowing the workflow to be extended with validation and additional controlled steps.

| Selection consideration | Relevance to the PoC |
| --- | --- |
| Tool integration | The workflow must invoke the telemetry-analysis function and receive its result. |
| Workflow control | The sequence from request to tool call to final response must be inspectable. |
| Python integration | The tool calls the existing Flask analysis service using Python requests. |
| Structured output | The final response must conform to the expected JSON schema. |
| Safety boundary | The workflow exposes a read-only telemetry capability rather than infrastructure write actions. |

Implementation note: the current code uses create_react_agent from langgraph.prebuilt and produces a deprecation warning. The run completed successfully. The API migration should be handled as a maintenance task in a later iteration.

## 4. Agent framework evaluation and recommendation

The framework decision was considered against the requirements of the AetherForge telemetry analyst rather than model quality alone. The minimal prototype prioritizes controlled tool calling, a clear workflow, Python compatibility, structured output validation and a restricted read-only capability.

| Approach | Strength for this use case | Consideration |
| --- | --- | --- |
| LangGraph | Graph-based workflow, tool calling and explicit control over execution steps. | Selected for the implemented PoC; current agent helper emits a deprecation warning. |
| CrewAI | Role- and task-oriented multi-agent organization. | May add orchestration concepts that are unnecessary for a single-tool minimal prototype. |
| AutoGen | Supports agent-to-agent and tool-oriented conversational workflows. | A multi-agent setup is not required for the current minimal scope. |
| LlamaIndex Workflows | Useful for event-driven workflows and retrieval-oriented applications. | The current PoC is centered on live telemetry tool calling rather than a document-index workflow. |
| Direct Python | Simple and lightweight for a fixed sequence of API calls and validation. | Provides less agent workflow abstraction if more model-directed tool steps are introduced. |

[Team recommendation] Use LangGraph for the current minimal telemetry analyst PoC because the implemented workflow requires a model to select and call a controlled read-only tool, then return validated structured output. Revisit the choice if the system expands into multi-agent coordination or retrieval-heavy workflows.

Evaluation boundary: this is a requirements-based engineering recommendation supported by the working LangGraph PoC. It is not a claim that all five frameworks were benchmarked under identical conditions.

## 7. Telemetry analyst proof of concept

## 7.1 PoC architecture and workflow

The implemented workflow connects the user request to a LangGraph agent. The agent uses GPT-OSS 20B through Groq and can call get_telemetry_analysis. The tool sends a GET request to the Flask analysis endpoint, checks the HTTP response, validates the backend JSON and returns the telemetry evidence to the agent. The final response is checked against the output schema.

| Step | Operation |
| --- | --- |
| 1 | User submits a request for telemetry analysis. |
| 2 | LangGraph passes the request to the configured language model. |
| 3 | The model requests the get_telemetry_analysis tool. |
| 4 | The tool sends a read-only GET request to the Flask analysis endpoint. |
| 5 | The tool checks the response and validates the backend JSON schema. |
| 6 | The agent prepares a structured response using the returned evidence. |
| 7 | The final JSON response is validated against the output schema. |

## 7.2 Read-only telemetry tool

The PoC implements one approved tool: get_telemetry_analysis. It retrieves the analysis service response through an HTTP GET request. The tool includes a request timeout, checks the HTTP response and validates the returned JSON against the backend schema before the result is passed to the agent.

The tool does not expose infrastructure write operations. The agent instructions also state that it must use actual telemetry, must not invent metric values and must not make infrastructure changes.

## 7.3 Model and runtime configuration

| Setting | Implemented configuration |
| --- | --- |
| Framework | LangGraph 1.2.25 |
| Model | openai/gpt-oss-20b through Groq |
| Integration package | langchain-groq 1.2.1 |
| LangChain core | langchain-core 1.8.5 |
| Temperature | 0 |
| Maximum tokens | 4096 |
| Streaming | False |
| Python | 3.13.11 |
| Output control | JSON schema validation |

The model configuration is recorded as the configuration used for the current PoC run. Provider-side model revision or quantization details are not asserted where they were not exposed by the run evidence.

## 7.5 End-to-end tool-calling integration

The end-to-end PoC was executed using LangGraph and GPT-OSS 20B through Groq. The agent invoked the telemetry tool, received the analysis response and completed both backend and final-output schema validation.

| Check | Observed result |
| --- | --- |
| End-to-end execution | PASS |
| Actual tool call | CONFIRMED |
| Tool response | RECEIVED |
| Backend output validation | PASS |
| Final JSON schema validation | PASS |
| Transcript | Saved as section7_5/evidence/end_to_end_transcript.txt |

The successful run returned average_latency_seconds = 0.0001, http_5xx_error_rate = 0.0 and an empty recommendations array. The response included the note that recommendations are provided only and no infrastructure changes are made.

Evidence [E08]: the saved end_to_end_transcript.txt records the Python and package versions, model configuration, system instructions, tool request, raw tool response, backend validation result, final agent response and final JSON validation result.

## 7.6 Testing, observations and edge cases

The PoC was checked under healthy-service conditions, with available telemetry, and with missing or insufficient telemetry. The table records only the outcomes supported by the outputs collected.

| Test ID | Test | Observed evidence / result | Status |
| --- | --- | --- | --- |
| TC-01 | Analysis service health | The /health endpoint returned a healthy response. | PASS |
| TC-02 | Prometheus health | The Prometheus /-/healthy endpoint returned a healthy response. | PASS |
| TC-03 | Prometheus targets | The application and Prometheus scrape targets were shown as UP. | PASS |
| TC-04 | Telemetry retrieval | The analysis endpoint returned populated latency and HTTP 5xx values after application requests were generated. | PASS |
| TC-05 | Insufficient telemetry | The /analyse endpoint returned null for average_latency_seconds and http_5xx_error_rate when usable telemetry samples were unavailable. The service represented unavailable values as null instead of fabricating metric values. | PASS |
| TC-06 | Missing metric | The Prometheus query aetherforge_metric_that_does_not_exist returned an empty result with zero result series. | PASS |
| TC-07 | Agent tool call | The end-to-end transcript confirmed the actual telemetry tool call and received response. | PASS |
| TC-08 | Backend JSON schema | The backend response passed schema validation. | PASS |
| TC-09 | Final JSON schema | The final agent response passed schema validation. | PASS |
| TC-10 | End-to-end execution | The complete LangGraph execution completed successfully. | PASS |

## Insufficient telemetry

## [E09 – Re-run result: PASS] The /analyse endpoint returned null values for average_latency_seconds and http_5xx_error_rate when usable telemetry samples were unavailable. This confirms that the analysis service correctly represents unavailable telemetry values as null rather than generating fabricated values.

## Missing metric handling

## [E10 – Re-run result: PASS] The Prometheus query aetherforge_metric_that_does_not_exist returned a successful query response with an empty result array and zero result series. This confirms that the system correctly identifies a missing metric query result.

## Successful telemetry after generating samples

[E03 – Observed output] After application requests were generated to provide sufficient samples, the analysis endpoint returned populated values: average latency 0.0001 seconds and HTTP 5xx error rate 0.0. The recommendations array was empty.

## Implementation observations and limitations

The analysis response can contain null metric values when sufficient Prometheus samples are not available.

A missing metric produces an empty Prometheus query result; this is distinct from a populated metric whose value is zero.

The current PoC exposes one read-only telemetry tool and does not execute infrastructure changes.

The current agent helper emits a deprecation warning, although the recorded end-to-end run passed.

A separate service-unavailable or failed-request test is not included as a passed test in this evidence set.

## 13. Technology stack inputs

The following table records the technologies used in the Sandyaa-owned telemetry analyst implementation. It is a record of the current PoC stack, not a declaration that every component is approved as the final production stack.

| Layer | Technology | Purpose in the PoC |
| --- | --- | --- |
| Agent workflow | LangGraph | Coordinates the model and tool-calling workflow. |
| Language model | GPT-OSS 20B via Groq | Interprets the request and selects the telemetry tool. |
| Model integration | langchain-groq / langchain-core | Connects the model to the Python agent workflow. |
| Backend tool | Python requests | Calls the Flask analysis endpoint using HTTP GET. |
| Analysis service | Flask | Provides the telemetry analysis response. |
| Monitoring data | Prometheus | Supplies the application telemetry queried by the analysis service. |
| Validation | jsonschema | Validates backend and final JSON structures. |
| Configuration | python-dotenv | Loads local environment configuration. |

## 14. Limitations, risks and open items

## 14.1 Current limitations

The implementation is a minimal proof of concept with one read-only telemetry tool.

The workflow depends on the availability and correctness of the Flask analysis service and Prometheus data.

Null and empty query results are observed for insufficient or missing telemetry; broader freshness-window validation requires additional explicit tests.

The PoC returns recommendations but does not include automatic remediation or a complete human-approval interface.

The current create_react_agent usage produces a deprecation warning and should be migrated in a future maintenance update.

The current local test evidence does not establish production-scale reliability, security certification or deployment readiness.

## 14.2 Open engineering items

Future work should include an explicit service-unavailable test, stronger stale-sample age checks, additional schema-negative tests, transcript retention policy review, and migration away from the deprecated agent helper. These are proposed follow-up tasks and are not represented as completed tests.

## 15. Next milestone planning inputs

| Proposed activity | Suggested ownership / contribution | Exit evidence |
| --- | --- | --- |
| Harden telemetry freshness handling | Joint implementation and review | Defined freshness policy with tests for stale, missing and current samples. |
| Migrate agent helper API | PoC implementation owner with team review | Updated agent code and successful regression transcript. |
| Expand controlled tools | Joint architecture decision | Each additional tool has a documented read/write boundary and schema. |
| Broaden evaluation | Coordinate with model and validation owners | Held-out cases, explicit expected results and preserved failure evidence. |
| Integration review | Joint team activity | Reviewed end-to-end workflow, limitations and ownership. |

These are planning inputs, not claims that the listed future tasks have already been completed. Section 11.4 remains outside this contribution.

## 16. References and evidence register

## 16.1 Implementation and evidence register

| Evidence ID | Evidence description | What it supports |
| --- | --- | --- |
| E01 | Docker Compose service-status output collected during setup. | Services were running in the local test environment. |
| E02 | Prometheus health and target-status outputs. | Prometheus health and configured scrape-target status. |
| E03 | Analysis endpoint populated response after generating application requests. | Successful telemetry retrieval; observed latency 0.0001 seconds and HTTP 5xx rate 0.0. |
| E04 | LangGraph end-to-end execution terminal result. | Successful completion of the agent workflow. |
| E05 | Tool-call confirmation in the execution output/transcript. | The agent invoked the telemetry tool. |
| E06 | Backend JSON schema validation result in the transcript. | Backend response structure passed validation. |
| E07 | Final JSON schema validation result in the transcript. | Final agent response passed validation. |
| E08 | section7_5/evidence/end_to_end_transcript.txt. | Detailed record of configuration, tool request/response and validation. |
| E09 | Analysis endpoint output with null latency and error-rate fields. | Insufficient telemetry values were represented as null. |
| E10 | Prometheus query output for aetherforge_metric_that_does_not_exist. | Missing metric returned an empty result with zero series. |

Evidence presentation note: the evidence is described textually in this contribution. Terminal captures and browser screenshots are not embedded in this document.

## 16.2 Technical references

[R01] LangGraph documentation – https://docs.langchain.com/oss/python/langgraph/overview

[R02] LangChain agents documentation – https://docs.langchain.com/oss/python/langchain/agents

[R03] Groq documentation – https://console.groq.com/docs/overview

[R04] Prometheus documentation – https://prometheus.io/docs/introduction/overview/

[R05] Flask documentation – https://flask.palletsprojects.com/

[R06] JSON Schema documentation – https://json-schema.org/learn/getting-started-step-by-step
