"""Replay the October 2023 GLOF through the real risk engine, hour by hour.

Pure functions, no DB or HTTP calls. A reconstruction, not a record of what
actually happened: gauge levels are a step function driven by an assumed
flood-wave speed and breach time (see sample-data/replay_2023_scenario.json),
not real telemetry.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta
from types import SimpleNamespace
from typing import Any

from app.services.risk_engine import compute_risk

DATA_START = datetime.fromisoformat("2023-10-01T00:00")
FRAME_START = datetime.fromisoformat("2023-10-03T00:00")
FRAME_END = datetime.fromisoformat("2023-10-04T12:00")
FRAME_HOURS = int((FRAME_END - FRAME_START).total_seconds() // 3600) + 1  # 37


@dataclass
class VillageFrameScore:
    village_id: str
    score: int
    level: str


@dataclass
class Frame:
    time: datetime
    villages: list[VillageFrameScore]


@dataclass
class VillageSummary:
    village_id: str
    name: str
    first_high_at: datetime | None
    first_severe_at: datetime | None
    wave_arrival_at: datetime | None
    lead_time_minutes: int | None


def wave_arrival_at(scenario: dict, river_km: float) -> datetime:
    """When the flood wave reaches a point `river_km` downstream of the lake."""
    breach = datetime.fromisoformat(scenario["lake_breach_time"])
    return breach + timedelta(hours=river_km / scenario["wave_speed_kmh"])


def _trailing_sum(hourly: list[float], end_index: int, hours: int) -> float:
    """Sum of the `hours` values ending just before `end_index` (exclusive)."""
    start = max(0, end_index - hours)
    return round(sum(hourly[start:end_index]), 1)


def _gauge_level_at(gauge: Any, scenario: dict, frame_time: datetime) -> float | None:
    """Step function: normal until the wave arrives at this gauge, then danger + peak."""
    if gauge.river_km is None or gauge.danger_level_m is None:
        return gauge.current_level_m
    arrival = wave_arrival_at(scenario, gauge.river_km)
    if frame_time < arrival:
        return gauge.normal_level_m
    return gauge.danger_level_m + scenario["peak_level_above_danger_m"]


def _risk_points_at(risk_points: list, scenario: dict, frame_time: datetime) -> list:
    """Risk points with river-gauge levels overridden for this frame; never mutates the input."""
    frame_points = []
    for rp in risk_points:
        if rp.kind != "river_gauge":
            frame_points.append(rp)
            continue
        frame_points.append(SimpleNamespace(
            id=rp.id, name=rp.name, kind=rp.kind, lat=rp.lat, lng=rp.lng,
            river_km=rp.river_km, hazard=rp.hazard,
            normal_level_m=rp.normal_level_m, danger_level_m=rp.danger_level_m,
            current_level_m=_gauge_level_at(rp, scenario, frame_time),
        ))
    return frame_points


def build_frames(
    villages: list, risk_points: list, hourly: dict[str, list[float]], scenario: dict
) -> tuple[list[Frame], list[VillageSummary]]:
    """One frame per hour from FRAME_START to FRAME_END, plus a per-village summary."""
    frames: list[Frame] = []
    first_high: dict[str, datetime] = {}
    first_severe: dict[str, datetime] = {}

    for h in range(FRAME_HOURS):
        frame_time = FRAME_START + timedelta(hours=h)
        offset = int((frame_time - DATA_START).total_seconds() // 3600)
        frame_points = _risk_points_at(risk_points, scenario, frame_time)

        scores = []
        for v in villages:
            series = hourly.get(v.id, [])
            rain_24h = _trailing_sum(series, offset, 24)
            rain_72h = _trailing_sum(series, offset, 72)
            result = compute_risk(v, frame_points, rain_24h, rain_72h)
            scores.append(VillageFrameScore(village_id=v.id, score=result.score, level=result.level))

            if result.level in ("High", "Severe"):
                first_high.setdefault(v.id, frame_time)
            if result.level == "Severe":
                first_severe.setdefault(v.id, frame_time)

        frames.append(Frame(time=frame_time, villages=scores))

    summary = []
    for v in villages:
        arrival = wave_arrival_at(scenario, v.river_km) if v.river_km is not None else None
        fh = first_high.get(v.id)
        lead_time_minutes = None
        if arrival is not None and fh is not None:
            delta = int((arrival - fh).total_seconds() // 60)
            if delta >= 0:
                lead_time_minutes = delta
        summary.append(VillageSummary(
            village_id=v.id,
            name=v.name,
            first_high_at=fh,
            first_severe_at=first_severe.get(v.id),
            wave_arrival_at=arrival,
            lead_time_minutes=lead_time_minutes,
        ))

    return frames, summary
