import os
import time
from datetime import datetime
import requests

CALIFORNIA_ZONES = {
    "los angeles": [[-118.2500, 34.0450], [-118.2400, 34.0450], [-118.2400, 34.0550], [-118.2500, 34.0550], [-118.2500, 34.0450]],
    "san francisco": [[-122.4200, 37.7700], [-122.4100, 37.7700], [-122.4100, 37.7800], [-122.4200, 37.7800], [-122.4200, 37.7700]],
    "san diego": [[-117.1650, 32.7100], [-117.1550, 32.7100], [-117.1550, 32.7200], [-117.1650, 32.7200], [-117.1650, 32.7100]],
    "san jose": [[-121.8950, 37.3300], [-121.8850, 37.3300], [-121.8850, 37.3400], [-121.8950, 37.3400], [-121.8950, 37.3300]],
    "california": [[-118.2500, 34.0450], [-118.2400, 34.0450], [-118.2400, 34.0550], [-118.2500, 34.0550], [-118.2500, 34.0450]],
}

def _extract_temperature(payload: dict) -> float | None:
    if not isinstance(payload, dict):
        return None
    for key in ("temperature_c", "temperature", "temp_c", "temp", "mean_temperature", "average_temperature"):
        if key in payload and payload[key] is not None:
            try:
                return round(float(payload[key]), 1)
            except (TypeError, ValueError):
                pass
    tf = payload.get("temperature_frequency")
    if isinstance(tf, dict):
        xs = tf.get("x_axis") or []
        ys = tf.get("y_axis") or []
        if xs and ys and len(xs) == len(ys) and sum(ys) > 0:
            weighted = sum(float(x) * float(y) for x, y in zip(xs, ys)) / sum(float(y) for y in ys)
            return round(weighted, 1)
        if xs:
            return round(sum(float(x) for x in xs) / len(xs), 1)
    for val in payload.values():
        if isinstance(val, dict):
            found = _extract_temperature(val)
            if found is not None:
                return found
    return None

def fetch_fortyguard_temperature(zone: str) -> float | None:
    api_key = os.getenv("FORTYGUARD_API_KEY")
    base_url = os.getenv("FORTYGUARD_API_URL", "https://api.fortyguard.com/v1").rstrip("/")
    if not api_key:
        return None

    now = datetime.now()
    today_str = now.strftime("%Y-%m-%d")
    current_time_str = now.strftime("%H:%M")
    coords = CALIFORNIA_ZONES.get(zone.strip().lower(), CALIFORNIA_ZONES["los angeles"])
    headers = {"api-key": api_key, "Content-Type": "application/json"}
    body = {
        "polygon_aoi": {
            "type": "FeatureCollection",
            "features": [{
                "type": "Feature",
                "properties": {},
                "geometry": {"type": "Polygon", "coordinates": [coords]}
            }]
        },
        "date_time": {"start_date": today_str, "start_time": current_time_str, "filter_type": 1},
        "granularity": 100
    }

    try:
        submit_res = requests.post(f"{base_url}/heatmap", json=body, headers=headers, timeout=15)
        if not submit_res.ok:
            return None
        submit_data = submit_res.json()
        direct_temp = _extract_temperature(submit_data)
        if direct_temp is not None:
            return direct_temp

        activity_id = (submit_data.get("data") or {}).get("activity_id") or submit_data.get("activity_id")
        if not activity_id:
            return None

        for _ in range(10):
            time.sleep(2)
            status_res = requests.get(f"{base_url}/status/{activity_id}", headers=headers, timeout=15)
            if status_res.ok:
                temp = _extract_temperature(status_res.json())
                if temp is not None:
                    return temp
    except Exception:
        pass
    return None
