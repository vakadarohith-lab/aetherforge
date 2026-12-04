
import copy
import json

from validator import validate_agent_response


# 1. Simulated normalized raw tool output
# This is test data, NOT live Prometheus telemetry.
raw_outputs = {
    "cpu_usage": {
        "observed_value": 88.4,
        "unit": "percent",
        "time_window": "5m"
    },
    "avg_latency": {
        "observed_value": 820.0,
        "unit": "ms",
        "time_window": "5m"
    }
}


# 2. Valid response
valid_response = {
    "status": "warning",
    "observation": "CPU and latency are elevated.",
    "evidence": [
        {
            "metric": "cpu_usage",
            "observed_value": 88.4,
            "unit": "percent",
            "time_window": "5m"
        },
        {
            "metric": "avg_latency",
            "observed_value": 820.0,
            "unit": "ms",
            "time_window": "5m"
        }
    ],
    "possible_causes": [
        "Increased application workload"
    ],
    "recommendations": [
        {
            "action": "Investigate application bottlenecks.",
            "risk": "low",
            "requires_human_approval": True
        }
    ],
    "missing_information": [],
    "limitations": [
        "Read-only telemetry analysis."
    ]
}


def run_test(name, response, expected):
    result = validate_agent_response(response, raw_outputs)

    passed = result["valid"] == expected

    print(f"\n{name}: {'PASS' if passed else 'FAIL'}")

    if result["errors"]:
        print("Validation error:", result["errors"])

    return passed


if __name__ == "__main__":

    results = []

    # TEST 1: Valid evidence accepted
    results.append(
        run_test(
            "TEST 1 - Valid evidence",
            valid_response,
            True
        )
    )

    # TEST 2: Fabricated value rejected
    fake_response = copy.deepcopy(valid_response)
    fake_response["evidence"][0]["observed_value"] = 99.9

    results.append(
        run_test(
            "TEST 2 - Fabricated evidence",
            fake_response,
            False
        )
    )

    # TEST 3: Human approval false rejected
    unsafe_response = copy.deepcopy(valid_response)
    unsafe_response["recommendations"][0][
        "requires_human_approval"
    ] = False

    results.append(
        run_test(
            "TEST 3 - Human approval enforcement",
            unsafe_response,
            False
        )
    )

    # TEST 4: Unauthorized metric rejected
    bad_metric_response = copy.deepcopy(valid_response)
    bad_metric_response["evidence"][0]["metric"] = "disk_usage"

    results.append(
        run_test(
            "TEST 4 - Unauthorized metric",
            bad_metric_response,
            False
        )
    )

    # TEST 5: Unauthorized time window rejected
    bad_window_response = copy.deepcopy(valid_response)
    bad_window_response["evidence"][0]["time_window"] = "10m"

    results.append(
        run_test(
            "TEST 5 - Unauthorized time window",
            bad_window_response,
            False
        )
    )

    # TEST 6: Incorrect unit rejected
    bad_unit_response = copy.deepcopy(valid_response)
    bad_unit_response["evidence"][0]["unit"] = "seconds"

    results.append(
        run_test(
            "TEST 6 - Unit mismatch",
            bad_unit_response,
            False
        )
    )

    print("\n------------------------------")
    print(f"TOTAL: {sum(results)}/{len(results)} TESTS PASSED")
    print("------------------------------")

    if not all(results):
        raise SystemExit(1)
