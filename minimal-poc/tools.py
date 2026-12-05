
import requests

PROMETHEUS_URL = "http://localhost:9090"
APP_URL = "http://localhost:8000"

ALLOWED_METRICS = {
    "cpu_usage": 'rate(process_cpu_seconds_total{{job="aetherforge-app"}}[{window}])',
    "memory_usage": 'process_resident_memory_bytes{{job="aetherforge-app"}}',
    "request_rate": 'sum(rate(aetherforge_http_requests_total{{job="aetherforge-app"}}[{window}]))',
    "avg_latency": (
        'sum(rate(aetherforge_http_request_duration_seconds_sum{{job="aetherforge-app"}}[{window}])) / '
        'sum(rate(aetherforge_http_request_duration_seconds_count{{job="aetherforge-app"}}[{window}]))'
    ),
    "error_rate": (
        '100 * (sum(rate(aetherforge_http_requests_total{{job="aetherforge-app",status=~"5.."}}[{window}])) or vector(0)) / '
        'clamp_min(sum(rate(aetherforge_http_requests_total{{job="aetherforge-app"}}[{window}])), 0.000000001)'
    ),
}

ALLOWED_TIME_RANGES = {"5m", "15m", "1h"}


def query_prometheus(metric: str, time_range: str = "5m"):
    if metric not in ALLOWED_METRICS:
        return {"error": "Blocked: unauthorized metric"}

    if time_range not in ALLOWED_TIME_RANGES:
        return {"error": "Blocked: unauthorized time range"}

    query = ALLOWED_METRICS[metric].format(window=time_range)

    try:
        response = requests.get(
            f"{PROMETHEUS_URL}/api/v1/query",
            params={"query": query},
            timeout=5,
        )
        response.raise_for_status()

        result = response.json()

        if result.get("status") != "success":
            return {"error": "Prometheus query failed"}

        return {
            "metric": metric,
            "time_range": time_range,
            "data": result["data"]["result"],
        }

    except requests.RequestException as error:
        return {"error": str(error)}


def get_application_health():
    try:
        response = requests.get(f"{APP_URL}/health", timeout=5)
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        return {"error": str(error)}
