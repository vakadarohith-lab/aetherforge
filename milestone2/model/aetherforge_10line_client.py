import json, os
from urllib.request import Request, urlopen
from aetherforge_sprint_model_client import ENDPOINT, TIMEOUT_SECONDS, build_payload
payload = build_payload("Request CPU usage for the last 5 minutes.")
headers = {"Authorization": "Bearer " + os.environ["GROQ_API_KEY"], "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
request = Request(ENDPOINT, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
with urlopen(request, timeout=TIMEOUT_SECONDS) as r:
    response = json.load(r)
print(json.dumps(response, indent=2))
assert response["choices"][0]["message"].get("tool_calls"), "No tool request returned"
