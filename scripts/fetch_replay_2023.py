"""One-off fetch of historical hourly rainfall for the October 2023 GLOF replay.

Run from the repo root: `python scripts/fetch_replay_2023.py`
Writes sample-data/replay_2023_10.json. Requires network access to
archive-api.open-meteo.com; never fabricates rainfall if the request fails.
"""
import json
import sys
from pathlib import Path

import httpx

REPO_ROOT = Path(__file__).resolve().parent.parent
VILLAGES_PATH = REPO_ROOT / "sample-data" / "villages.json"
OUT_PATH = REPO_ROOT / "sample-data" / "replay_2023_10.json"

START_DATE = "2023-10-01"
END_DATE = "2023-10-04"


def main() -> int:
    villages = json.loads(VILLAGES_PATH.read_text(encoding="utf-8"))["items"]
    ids = [v["id"] for v in villages]
    lats = ",".join(str(v["lat"]) for v in villages)
    lngs = ",".join(str(v["lng"]) for v in villages)

    url = (
        "https://archive-api.open-meteo.com/v1/archive"
        f"?latitude={lats}&longitude={lngs}"
        f"&start_date={START_DATE}&end_date={END_DATE}"
        "&hourly=precipitation&timezone=Asia%2FKolkata"
    )

    try:
        resp = httpx.get(url, timeout=30)
        resp.raise_for_status()
        payload = resp.json()
    except (httpx.HTTPError, ValueError) as exc:
        print(f"BLOCKED: historical rainfall request failed: {exc}", file=sys.stderr)
        return 1

    entries = payload if isinstance(payload, list) else [payload]
    if len(entries) != len(villages):
        print(
            f"BLOCKED: expected {len(villages)} entries, got {len(entries)}",
            file=sys.stderr,
        )
        return 1

    hourly_mm: dict[str, list[float]] = {}
    for village_id, entry in zip(ids, entries):
        values = entry.get("hourly", {}).get("precipitation")
        if not values or len(values) < 96:
            print(f"BLOCKED: missing/short precipitation series for {village_id}", file=sys.stderr)
            return 1
        hourly_mm[village_id] = [float(v) for v in values[:96]]

    out = {
        "note": (
            "Hourly precipitation from Open-Meteo historical archive (ERA5 reanalysis, "
            "~25 km grid, coarse for mountain valleys). Reconstruction for demonstration, "
            "not official data."
        ),
        "source": "https://open-meteo.com/en/docs/historical-weather-api",
        "licence": "CC BY 4.0",
        "timezone": "Asia/Kolkata",
        "start": "2023-10-01T00:00",
        "hourly_mm": hourly_mm,
    }
    OUT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
