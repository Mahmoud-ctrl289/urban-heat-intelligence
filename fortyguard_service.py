import os
import urllib.parse
import urllib.request
import json


def fetch_fortyguard_temperature(zone: str) -> float | None:
    api_key = os.getenv("FORTYGUARD_API_KEY")
    base_url = os.getenv("FORTYGUARD_API_URL", "https://api.fortyguard.com/v1/temperature")

    if not api_key:
        return None

    query = urllib.parse.urlencode({"zone": zone})
    url = f"{base_url}?{query}"
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
        },
    )

    with urllib.request.urlopen(req, timeout=10) as response:
        payload = json.loads(response.read().decode("utf-8"))

    for key in ("temperature_c", "temperature", "temp_c", "temp"):
        if key in payload and payload[key] is not None:
            return float(payload[key])

    return None
