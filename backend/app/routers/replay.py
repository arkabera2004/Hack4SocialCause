"""October 2023 GLOF replay: computed once and cached in memory. A reconstruction,
not a record of what actually happened — see app/services/replay.py."""
import json
from dataclasses import asdict
from pathlib import Path

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.models import RiskPoint, Village
from app.services.replay import build_frames

router = APIRouter(tags=["replay"])

_SAMPLE_DIR = Path(__file__).resolve().parent.parent.parent / settings.sample_data_dir
_cache: dict | None = None


def _load_json(filename: str) -> dict:
    return json.loads((_SAMPLE_DIR / filename).read_text(encoding="utf-8"))


@router.get("/replay/2023")
def get_replay_2023(db: Session = Depends(get_db)):
    global _cache
    if _cache is not None:
        return _cache

    villages = db.query(Village).all()
    risk_points = db.query(RiskPoint).all()
    hourly = _load_json("replay_2023_10.json")["hourly_mm"]
    scenario = _load_json("replay_2023_scenario.json")

    frames, summary = build_frames(villages, risk_points, hourly, scenario)

    _cache = {
        "note": (
            "Reconstruction of 3-4 October 2023 using historical rainfall and an "
            "assumed flood-wave speed. Not official data."
        ),
        "assumptions": scenario,
        "frames": [asdict(f) for f in frames],
        "summary": [asdict(row) for row in summary],
    }
    return _cache
