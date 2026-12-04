
import json
from pathlib import Path

from validator import (
    normalize_telemetry_output,
    validate_agent_response
)

# Load Sandhya's actual controller output
with open("test_case_2_high_latency.json", "r", encoding="utf-8") as file:
    agent_output = json.load(file)

# Normalize real Prometheus telemetry
raw_outputs = normalize_telemetry_output(agent_output)

# Validate the model's actual response
result = validate_agent_response(
    agent_output["final_result"],
    raw_outputs
)

print("\nLIVE TELEMETRY VALIDATION")
print("Normalized metrics:", list(raw_outputs.keys()))
print("Validation result:", result["valid"])
print("Errors:", result["errors"])

if result["valid"]:
    print("\nLIVE OUTPUT VALIDATION PASSED")
else:
    print("\nLIVE OUTPUT VALIDATION FAILED")
