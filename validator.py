
from typing import Literal
import math

from pydantic import (
    BaseModel,
    ConfigDict,
    ValidationError,
    model_validator,
)


# 1. Allowed telemetry metrics
ALLOWED_METRICS = {
    "cpu_usage",
    "memory_usage",
    "request_rate",
    "avg_latency",
    "error_rate",
}


# 2. Allowed time windows
ALLOWED_TIME_WINDOWS = {
    "5m",
    "15m",
    "1h",
}


# 3. Normalize Sandyaa's controller output
def normalize_telemetry_output(agent_output):
    if not isinstance(agent_output, dict):
        raise ValueError("Agent output must be a dictionary")

    raw_outputs = {}

    for tool in agent_output.get("tool_outputs", []):
        if not isinstance(tool, dict):
            raise ValueError("Invalid tool output")

        if tool.get("tool_name") != "query_prometheus":
            continue

        result = tool.get("result", {})

        if not isinstance(result, dict):
            raise ValueError("Invalid Prometheus result")

        metric = result.get("metric")

        if metric not in ALLOWED_METRICS:
            raise ValueError(f"Unauthorized metric: {metric}")

        if result.get("measurement_status") != "available":
            continue

        value = result.get("measurement")

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            raise ValueError(f"Invalid measurement for {metric}")

        if metric in raw_outputs:
            raise ValueError(f"Duplicate metric: {metric}")

        unit = result.get("unit")
        time_range = result.get("time_range")

        if not isinstance(unit, str) or not unit.strip():
            raise ValueError(f"Invalid unit for {metric}")

        if time_range not in ALLOWED_TIME_WINDOWS:
            raise ValueError(f"Invalid time window for {metric}")

        raw_outputs[metric] = {
            "observed_value": float(value),
            "unit": unit,
            "time_window": time_range,
        }

    return raw_outputs


# 4. Evidence structure
class Evidence(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    metric: str
    observed_value: float
    unit: str
    time_window: str

    @model_validator(mode="after")
    def validate_evidence(self):
        if self.metric not in ALLOWED_METRICS:
            raise ValueError(
                f"Unauthorized metric: {self.metric}"
            )

        if not math.isfinite(self.observed_value):
            raise ValueError(
                "Evidence value must be finite"
            )

        if self.time_window not in ALLOWED_TIME_WINDOWS:
            raise ValueError(
                f"Unauthorized time window: {self.time_window}"
            )

        if not self.unit.strip():
            raise ValueError("Unit cannot be empty")

        return self


# 5. Recommendation structure
# Canonical schema approved by Rohith
class Recommendation(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    action: str
    reason: str
    risk: Literal["low", "medium", "high"]
    requires_human_approval: Literal[True]


# 6. Complete agent response structure
class AgentResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    status: Literal[
        "healthy",
        "warning",
        "critical",
        "insufficient_data",
        "blocked",
    ]

    observation: str
    evidence: list[Evidence]
    possible_causes: list[str]
    recommendations: list[Recommendation]
    missing_information: list[str]
    limitations: list[str]


# 7. Validate evidence against raw telemetry
def validate_evidence_against_raw(
    item: Evidence,
    raw_tool_outputs: dict,
) -> None:

    if item.metric not in raw_tool_outputs:
        raise ValueError(
            f"No raw tool output for metric: {item.metric}"
        )

    raw_metric = raw_tool_outputs[item.metric]

    if not isinstance(raw_metric, dict):
        raise ValueError(
            f"Raw output for {item.metric} must be a dictionary"
        )

    required_fields = {
        "observed_value",
        "unit",
        "time_window",
    }

    if not required_fields.issubset(raw_metric):
        raise ValueError(
            f"Raw output for {item.metric} is missing required fields"
        )

    actual_value = raw_metric["observed_value"]
    actual_unit = raw_metric["unit"]
    actual_window = raw_metric["time_window"]

    if (
        isinstance(actual_value, bool)
        or not isinstance(actual_value, (int, float))
        or not math.isfinite(actual_value)
    ):
        raise ValueError(
            f"Invalid raw numeric value for {item.metric}"
        )

    if item.observed_value != actual_value:
        raise ValueError(
            f"Evidence mismatch for {item.metric}"
        )

    if item.unit != actual_unit:
        raise ValueError(
            f"Unit mismatch for {item.metric}"
        )

    if item.time_window != actual_window:
        raise ValueError(
            f"Time window mismatch for {item.metric}"
        )



# 8. Anti-hallucination validator
def validate_agent_response(
    model_output: str | dict,
    raw_tool_outputs: dict,
) -> dict:

    try:
        if isinstance(model_output, str):
            response = AgentResponse.model_validate_json(model_output)
        else:
            response = AgentResponse.model_validate(model_output)

        if not isinstance(raw_tool_outputs, dict):
            raise ValueError("Raw tool outputs must be a dictionary")

        # Validate raw telemetry metric names
        for metric in raw_tool_outputs:
            if metric not in ALLOWED_METRICS:
                raise ValueError(
                    f"Unauthorized raw telemetry metric: {metric}"
                )
        # Reject healthy status when required quality metrics are unavailable.
        required_quality_metrics = {
            "avg_latency",
            "error_rate"
        }

        unavailable_quality_metrics = (
            required_quality_metrics - set(raw_tool_outputs.keys())
        )

        if (
            response.status == "healthy"
            and unavailable_quality_metrics
        ):
            raise ValueError(
                "Status cannot be healthy when required metrics "
                "are unavailable: "
                + ", ".join(sorted(unavailable_quality_metrics))
            )

        # Allow empty evidence only when no telemetry is available
        # and the agent reports insufficient_data
        if not response.evidence:
            if not (
                response.status == "insufficient_data"
                and not raw_tool_outputs
            ):
                raise ValueError("Evidence list cannot be empty")

        # Reject duplicate evidence metrics
        evidence_metrics = [
            item.metric for item in response.evidence
        ]

        if len(evidence_metrics) != len(set(evidence_metrics)):
            raise ValueError(
                "Duplicate evidence metrics are not allowed"
            )

        # Require evidence for every available raw metric
        missing_metrics = (
            set(raw_tool_outputs.keys()) - set(evidence_metrics)
        )

        if missing_metrics:
            raise ValueError(
                "Missing evidence for available metrics: "
                f"{sorted(missing_metrics)}"
            )

        # Validate every evidence item against raw telemetry
        for item in response.evidence:
            validate_evidence_against_raw(
                item,
                raw_tool_outputs,
            )

        return {
            "valid": True,
            "result": response.model_dump(),
            "errors": [],
        }

    except (ValidationError, ValueError, TypeError) as exc:
        return {
            "valid": False,
            "result": None,
            "errors": [str(exc)],
        }



# 9. Local self-check
if __name__ == "__main__":

    sample_raw_outputs = {
        "cpu_usage": {
            "observed_value": 75.5,
            "unit": "%",
            "time_window": "5m",
        }
    }

    sample_response = {
        "status": "warning",
        "observation": "CPU usage is elevated.",
        "evidence": [
            {
                "metric": "cpu_usage",
                "observed_value": 75.5,
                "unit": "%",
                "time_window": "5m",
            }
        ],
        "possible_causes": [
            "Increased workload may contribute to elevated CPU usage."
        ],
        "recommendations": [
            {
                "action": "Review CPU utilization.",
                "reason": "CPU usage is elevated.",
                "risk": "low",
                "requires_human_approval": True,
            }
        ],
        "missing_information": [],
        "limitations": [
            "Read-only telemetry analysis."
        ],
    }

    result = validate_agent_response(
        sample_response,
        sample_raw_outputs,
    )

    print("VALIDATOR SELF-CHECK")
    print(result)
