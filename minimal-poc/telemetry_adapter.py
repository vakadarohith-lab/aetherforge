
from tools import query_prometheus, get_application_health

METRICS = {
    "cpu_usage": {
        "unit": "cpu_cores",
        "description": "CPU usage in CPU cores",
    },
    "memory_usage": {
        "unit": "bytes",
        "description": "Resident memory in bytes",
    },
    "request_rate": {
        "unit": "requests_per_second",
        "description": "HTTP requests per second",
    },
    "avg_latency": {
        "unit": "seconds",
        "description": "Average HTTP request latency in seconds",
    },
    "error_rate": {
        "unit": "percent",
        "description": "HTTP 5xx error rate percentage",
    },
}


def collect_telemetry():
    tool_outputs = []
    unavailable = []

    for metric, metadata in METRICS.items():
        result = query_prometheus(metric, "5m")

        measurement = None

        if "error" not in result:
            rows = result.get("data", [])

            if rows:
                raw_value = rows[0].get("value", [None, None])[1]

                try:
                    numeric_value = float(raw_value)

                    if numeric_value == numeric_value and abs(numeric_value) != float("inf"):
                        measurement = numeric_value
                except (TypeError, ValueError):
                    pass

        if measurement is None:
            normalized_result = {
                "metric": metric,
                "measurement_status": "unavailable",
                "unit": metadata["unit"],
                "time_range": "5m",
            }
            unavailable.append(metric)
        else:
            normalized_result = {
                "metric": metric,
                "measurement_status": "available",
                "measurement": measurement,
                "unit": metadata["unit"],
                "time_range": "5m",
            }

        tool_outputs.append({
            "tool_name": "query_prometheus",
            "result": normalized_result,
        })

    return {
        "application_health": get_application_health(),
        "tool_outputs": tool_outputs,
        "unavailable_metrics": unavailable,
    }
