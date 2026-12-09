"""Compare our sample village coordinates against OpenStreetMap Nominatim.

Read-only: prints a table of our lat/lng vs OSM's and the distance between them.
Never changes sample-data/villages.json automatically — a human confirms any
correction first (see docs/prompts/04-improvements.md, Task 6).

Run from the repo root: `python scripts/check_coordinates.py`
"""
import json
import math
import time
from pathlib import Path

import httpx

REPO_ROOT = Path(__file__).resolve().parent.parent
VILLAGES_PATH = REPO_ROOT / "sample-data" / "villages.json"

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "TeestaGuard-hackathon (github.com/arkabera2004/Hack4SocialCause)"
FLAG_DISTANCE_KM = 3.0


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def lookup(name: str) -> tuple[float, float] | None:
    resp = httpx.get(
        NOMINATIM_URL,
        params={"q": f"{name}, Sikkim, India", "format": "json", "limit": 1},
        headers={"User-Agent": USER_AGENT},
        timeout=15,
    )
    resp.raise_for_status()
    results = resp.json()
    if not results:
        return None
    return float(results[0]["lat"]), float(results[0]["lon"])


def main() -> int:
    villages = json.loads(VILLAGES_PATH.read_text(encoding="utf-8"))["items"]

    print(f"{'village':<22}{'our lat,lng':<22}{'OSM lat,lng':<22}{'distance_km':<12}")
    flagged = []
    for i, v in enumerate(villages):
        try:
            osm = lookup(v["name"])
        except httpx.HTTPError as exc:
            print(f"BLOCKED: Nominatim request failed: {exc}")
            return 1

        our = (v["lat"], v["lng"])
        if osm is None:
            print(f"{v['name']:<22}{our[0]},{our[1]:<10}{'not found':<22}{'-':<12}")
        else:
            distance = haversine_km(our[0], our[1], osm[0], osm[1])
            print(f"{v['name']:<22}{our[0]},{our[1]:<10}{osm[0]:.3f},{osm[1]:.3f}{'':<6}{distance:.2f}")
            if distance > FLAG_DISTANCE_KM:
                flagged.append((v, osm, distance))

        if i < len(villages) - 1:
            time.sleep(1)  # Nominatim usage policy: max 1 request/second

    if flagged:
        print(f"\n{len(flagged)} village(s) more than {FLAG_DISTANCE_KM} km from OSM's match:")
        for v, osm, distance in flagged:
            print(
                f"  {v['name']}: ours ({v['lat']}, {v['lng']}) vs OSM ({osm[0]:.4f}, {osm[1]:.4f}), "
                f"{distance:.2f} km apart — proposed correction: lat={osm[0]:.4f}, lng={osm[1]:.4f}"
            )
        print("\nNo file has been changed. Confirm corrections before updating sample-data/villages.json.")
    else:
        print("\nNo village is more than "
              f"{FLAG_DISTANCE_KM} km from its OSM match.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
