"""Tests for the October 2023 replay — a reconstruction, not a record of what happened."""
import json
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.services.replay import DATA_START, FRAME_HOURS, build_frames, wave_arrival_at
from app.services.risk_engine import compute_risk

SAMPLE_DATA = Path(__file__).resolve().parent.parent.parent / "sample-data"


def _load_villages():
    items = json.loads((SAMPLE_DATA / "villages.json").read_text())["items"]
    return [SimpleNamespace(**v) for v in items]


def _load_risk_points():
    items = json.loads((SAMPLE_DATA / "risk_points.json").read_text())["items"]
    return [SimpleNamespace(**rp) for rp in items]


def _load_hourly():
    return json.loads((SAMPLE_DATA / "replay_2023_10.json").read_text())["hourly_mm"]


def _load_scenario():
    return json.loads((SAMPLE_DATA / "replay_2023_scenario.json").read_text())


@pytest.fixture
def replay_inputs():
    return _load_villages(), _load_risk_points(), _load_hourly(), _load_scenario()


def test_build_frames_produces_37_hourly_frames(replay_inputs):
    villages, risk_points, hourly, scenario = replay_inputs
    frames, _ = build_frames(villages, risk_points, hourly, scenario)
    assert len(frames) == FRAME_HOURS == 37


def test_wave_arrival_increases_downstream(replay_inputs):
    _, _, _, scenario = replay_inputs
    t_chungthang = wave_arrival_at(scenario, 65)
    t_dikchu = wave_arrival_at(scenario, 110)
    t_singtam = wave_arrival_at(scenario, 135)
    t_rangpo = wave_arrival_at(scenario, 150)
    assert t_chungthang < t_dikchu < t_singtam < t_rangpo


def test_off_river_villages_unaffected_by_surge(replay_inputs):
    villages, risk_points, hourly, scenario = replay_inputs
    frames, summary = build_frames(villages, risk_points, hourly, scenario)

    off_river_ids = {v.id for v in villages if v.river_km is None}
    assert off_river_ids  # sanity: sample data has off-river villages

    for row in summary:
        if row.village_id in off_river_ids:
            assert row.wave_arrival_at is None
            assert row.lead_time_minutes is None

    # an off-river village's river/glof components are gated on river_km being set,
    # so the gauge surge in a frame must not change its score at all versus computing
    # risk directly with the original, un-surged gauges for the same rainfall
    last_frame = frames[-1]
    offset = int((last_frame.time - DATA_START).total_seconds() // 3600)
    for v in villages:
        if v.id not in off_river_ids:
            continue
        series = hourly.get(v.id, [])
        r24 = round(sum(series[max(0, offset - 24):offset]), 1)
        r72 = round(sum(series[max(0, offset - 72):offset]), 1)
        direct = compute_risk(v, risk_points, r24, r72)
        from_frame = next(s.score for s in last_frame.villages if s.village_id == v.id)
        assert from_frame == direct.score


def test_chungthang_reaches_severe_no_later_than_wave_arrival(replay_inputs):
    """Frames are hourly, so detection can lag the continuous arrival instant by up
    to one frame step — it must never lag by more than that."""
    villages, risk_points, hourly, scenario = replay_inputs
    _, summary = build_frames(villages, risk_points, hourly, scenario)

    chungthang = next(row for row in summary if row.village_id == "chungthang")
    assert chungthang.first_severe_at is not None
    assert chungthang.wave_arrival_at is not None
    assert chungthang.first_severe_at <= chungthang.wave_arrival_at + timedelta(hours=1)


def test_lead_time_from_upstream_gauge_propagation(replay_inputs):
    """An upstream gauge crossing danger level already raises a downstream village's
    score (the risk engine's existing surge formula), before that village's own wave
    arrives — this is the mechanism the headline lead-time number comes from."""
    villages, risk_points, hourly, scenario = replay_inputs
    _, summary = build_frames(villages, risk_points, hourly, scenario)

    singtam = next(row for row in summary if row.village_id == "singtam")
    assert singtam.first_high_at is not None
    assert singtam.wave_arrival_at is not None
    assert singtam.first_high_at < singtam.wave_arrival_at
    assert singtam.lead_time_minutes is not None
    assert singtam.lead_time_minutes > 0
