
import copy
import unittest

from validator import validate_agent_response


class ValidatorCanonicalTests(unittest.TestCase):

    def setUp(self):
        # Simulated normalized telemetry (not live Prometheus data)
        self.raw_outputs = {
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

        self.response = {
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
                    "reason": "CPU and latency are elevated.",
                    "risk": "low",
                    "requires_human_approval": True
                }
            ],
            "missing_information": [],
            "limitations": [
                "Read-only telemetry analysis."
            ]
        }

    def validate(self, response, raw=None):
        if raw is None:
            raw = self.raw_outputs
        return validate_agent_response(response, raw)

    # TEST 1: Valid evidence accepted
    def test_valid_evidence_passes(self):
        self.assertTrue(
            self.validate(self.response)["valid"]
        )

    # TEST 2: Fabricated evidence rejected
    def test_fabricated_evidence_is_rejected(self):
        bad = copy.deepcopy(self.response)
        bad["evidence"][0]["observed_value"] = 99.9
        self.assertFalse(self.validate(bad)["valid"])

    # TEST 3: Human approval false rejected
    def test_approval_false_is_rejected(self):
        bad = copy.deepcopy(self.response)
        bad["recommendations"][0][
            "requires_human_approval"
        ] = False
        self.assertFalse(self.validate(bad)["valid"])

    # TEST 4: Unauthorized metric rejected
    def test_unauthorized_metric_is_rejected(self):
        bad = copy.deepcopy(self.response)
        bad["evidence"][0]["metric"] = "disk_usage"
        self.assertFalse(self.validate(bad)["valid"])

    # TEST 5: Unauthorized time window rejected
    def test_unauthorized_time_window_is_rejected(self):
        bad = copy.deepcopy(self.response)
        bad["evidence"][0]["time_window"] = "10m"
        self.assertFalse(self.validate(bad)["valid"])

    # TEST 6: Incorrect unit rejected
    def test_unit_mismatch_is_rejected(self):
        bad = copy.deepcopy(self.response)
        bad["evidence"][0]["unit"] = "seconds"
        self.assertFalse(self.validate(bad)["valid"])

    # TEST 7: Duplicate evidence rejected
    def test_duplicate_evidence_metric_is_rejected(self):
        bad = copy.deepcopy(self.response)
        bad["evidence"].append(
            copy.deepcopy(bad["evidence"][0])
        )
        self.assertFalse(self.validate(bad)["valid"])

    # TEST 8: Empty evidence rejected when telemetry exists
    def test_empty_evidence_is_rejected(self):
        bad = copy.deepcopy(self.response)
        bad["evidence"] = []
        self.assertFalse(self.validate(bad)["valid"])

    # TEST 9: Missing available metric evidence rejected
    def test_missing_available_metric_evidence_is_rejected(self):
        bad = copy.deepcopy(self.response)
        bad["evidence"] = [bad["evidence"][0]]
        self.assertFalse(self.validate(bad)["valid"])

    # TEST 10: Missing recommendation reason rejected
    def test_missing_reason_is_rejected(self):
        bad = copy.deepcopy(self.response)
        del bad["recommendations"][0]["reason"]
        self.assertFalse(self.validate(bad)["valid"])

    # TEST 11: Missing human approval field rejected
    def test_human_approval_true_is_required(self):
        bad = copy.deepcopy(self.response)
        del bad["recommendations"][0][
            "requires_human_approval"
        ]
        self.assertFalse(self.validate(bad)["valid"])

    # TEST 12: No telemetry allows insufficient_data
    def test_no_available_telemetry_allows_insufficient_data_without_evidence(self):
        response = copy.deepcopy(self.response)
        response["status"] = "insufficient_data"
        response["evidence"] = []
        response["recommendations"] = []

        result = self.validate(response, {})
        self.assertTrue(result["valid"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
