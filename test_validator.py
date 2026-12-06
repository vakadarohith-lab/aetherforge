import unittest

from validator import validate_agent_response


class ValidatorCanonicalTests(unittest.TestCase):
    def setUp(self):
        self.raw = {
            "cpu_usage": {
                "observed_value": 75.5,
                "unit": "%",
                "time_window": "5m",
            },
            "memory_usage": {
                "observed_value": 512.0,
                "unit": "MB",
                "time_window": "5m",
            },
        }
        self.response = {
            "status": "warning",
            "observation": "CPU usage is elevated.",
            "evidence": [
                {
                    "metric": "cpu_usage",
                    "observed_value": 75.5,
                    "unit": "%",
                    "time_window": "5m",
                },
                {
                    "metric": "memory_usage",
                    "observed_value": 512.0,
                    "unit": "MB",
                    "time_window": "5m",
                },
            ],
            "possible_causes": ["Increased workload may contribute."],
            "recommendations": [
                {
                    "action": "Review CPU utilization.",
                    "reason": "CPU usage is elevated.",
                    "risk": "low",
                    "requires_human_approval": True,
                }
            ],
            "missing_information": [],
            "limitations": ["Read-only telemetry analysis."],
        }

    def validate(self, response=None, raw=None):
        return validate_agent_response(
            self.response if response is None else response,
            self.raw if raw is None else raw,
        )

    # Original six checks
    def test_valid_evidence_passes(self):
        self.assertTrue(self.validate()["valid"])

    def test_fabricated_evidence_is_rejected(self):
        bad = {**self.response, "evidence": [dict(x) for x in self.response["evidence"]]}
        bad["evidence"][0]["observed_value"] = 99.0
        result = self.validate(bad)
        self.assertFalse(result["valid"])
        self.assertIn("Evidence mismatch", result["errors"][0])

    def test_human_approval_true_is_required(self):
        bad = {**self.response, "recommendations": [dict(self.response["recommendations"][0])]}
        bad["recommendations"][0]["requires_human_approval"] = False
        self.assertFalse(self.validate(bad)["valid"])

    def test_unauthorized_metric_is_rejected(self):
        bad = {**self.response, "evidence": [dict(x) for x in self.response["evidence"]]}
        bad["evidence"][0]["metric"] = "disk_usage"
        result = self.validate(bad)
        self.assertFalse(result["valid"])

    def test_unauthorized_time_window_is_rejected(self):
        bad = {**self.response, "evidence": [dict(x) for x in self.response["evidence"]]}
        bad["evidence"][0]["time_window"] = "24h"
        self.assertFalse(self.validate(bad)["valid"])

    def test_unit_mismatch_is_rejected(self):
        bad = {**self.response, "evidence": [dict(x) for x in self.response["evidence"]]}
        bad["evidence"][0]["unit"] = "MB"
        self.assertFalse(self.validate(bad)["valid"])

    # New review-requested checks
    def test_missing_reason_is_rejected(self):
        bad = {**self.response, "recommendations": [dict(self.response["recommendations"][0])]}
        del bad["recommendations"][0]["reason"]
        self.assertFalse(self.validate(bad)["valid"])

    def test_empty_evidence_is_rejected(self):
        bad = {**self.response, "evidence": []}
        self.assertFalse(self.validate(bad)["valid"])

    def test_missing_available_metric_evidence_is_rejected(self):
        bad = {**self.response, "evidence": [dict(self.response["evidence"][0])]}
        result = self.validate(bad)
        self.assertFalse(result["valid"])
        self.assertIn("Missing evidence", result["errors"][0])

    def test_duplicate_evidence_metric_is_rejected(self):
        bad = {**self.response, "evidence": [dict(x) for x in self.response["evidence"]]}
        bad["evidence"].append(dict(bad["evidence"][0]))
        self.assertFalse(self.validate(bad)["valid"])

    def test_approval_false_is_rejected(self):
        bad = {**self.response, "recommendations": [dict(self.response["recommendations"][0])]}
        bad["recommendations"][0]["requires_human_approval"] = False
        self.assertFalse(self.validate(bad)["valid"])

    def test_no_available_telemetry_allows_insufficient_data_without_evidence(self):
        response = {**self.response, "status": "insufficient_data", "evidence": []}
        result = self.validate(response, raw={})
        self.assertTrue(result["valid"], result["errors"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
