"""Pure helpers for gap smoothing, factor scaling, and hourly time shifting."""

from __future__ import annotations

from dataclasses import dataclass
from statistics import median
from typing import Any

from ...core.models import StatPoint


@dataclass(slots=True)
class DetectedGap:
    """Missing-hours gap followed by a catch-up bar."""

    prev_ts: float
    catchup_ts: float
    prev_sum: float
    catchup_sum: float
    missing_hours: int
    catchup_delta: float
    per_hour_slice: float
    inserted_rows: list[tuple[float, float]]

    def to_dict(self) -> dict[str, Any]:
        return {
            "prev_ts": self.prev_ts,
            "catchup_ts": self.catchup_ts,
            "prev_sum": round(self.prev_sum, 4),
            "catchup_sum": round(self.catchup_sum, 4),
            "missing_hours": self.missing_hours,
            "catchup_delta": round(self.catchup_delta, 4),
            "per_hour_slice": round(self.per_hour_slice, 4),
        }


def detect_and_plan_gaps(
    points: list[StatPoint],
    *,
    min_missing_hours: int = 2,
    min_catchup_delta: float = 0.05,
    start_ts: float | None = None,
    end_ts: float | None = None,
    max_gaps: int = 100,
) -> list[DetectedGap]:
    """Detect missing-hour gaps followed by a catch-up delta and build lossless fill rows."""
    valid = sorted([p for p in points if p.sum is not None], key=lambda p: p.start_ts)
    if len(valid) < 2:
        return []

    hourly_deltas: list[float] = []
    for i in range(1, len(valid)):
        dt_s = valid[i].start_ts - valid[i - 1].start_ts
        if 3000.0 <= dt_s <= 4200.0:
            assert valid[i].sum is not None and valid[i - 1].sum is not None
            d = float(valid[i].sum) - float(valid[i - 1].sum)
            if d > 0:
                hourly_deltas.append(d)
    med = median(hourly_deltas) if hourly_deltas else 0.0
    threshold = max(float(min_catchup_delta), med * 1.5)

    gaps: list[DetectedGap] = []
    for i in range(1, len(valid)):
        prev_p = valid[i - 1]
        cur_p = valid[i]
        if start_ts is not None and cur_p.start_ts < start_ts:
            continue
        if end_ts is not None and cur_p.start_ts > end_ts:
            continue
        dt_h = (cur_p.start_ts - prev_p.start_ts) / 3600.0
        missing = int(round(dt_h)) - 1
        if missing < max(1, int(min_missing_hours)):
            continue
        assert prev_p.sum is not None and cur_p.sum is not None
        catchup_delta = float(cur_p.sum) - float(prev_p.sum)
        if catchup_delta < threshold or catchup_delta <= 0:
            continue
        slice_val = catchup_delta / float(missing + 1)
        rows = [
            (prev_p.start_ts + step * 3600.0, round(float(prev_p.sum) + step * slice_val, 6))
            for step in range(1, missing + 1)
        ]
        gaps.append(
            DetectedGap(
                prev_ts=prev_p.start_ts,
                catchup_ts=cur_p.start_ts,
                prev_sum=float(prev_p.sum),
                catchup_sum=float(cur_p.sum),
                missing_hours=missing,
                catchup_delta=catchup_delta,
                per_hour_slice=slice_val,
                inserted_rows=rows,
            )
        )
        if len(gaps) >= max_gaps:
            break
    return gaps


def plan_factor_scale(
    points: list[StatPoint],
    *,
    start_ts: float,
    end_ts: float,
    factor: float,
    epsilon: float = 0.000001,
) -> dict[str, Any]:
    """Scale hourly deltas inside [start_ts, end_ts] by `factor` using cumulative sum adjustments."""
    if factor <= 0:
        raise ValueError("Scale factor must be greater than zero.")
    if end_ts < start_ts:
        raise ValueError("End time must not be before start time.")

    valid = sorted([p for p in points if p.sum is not None], key=lambda p: p.start_ts)
    if len(valid) < 2:
        raise ValueError("Not enough long-term statistics points found.")

    adjustments: list[tuple[float, float]] = []
    old_total = 0.0
    new_total = 0.0
    for i in range(1, len(valid)):
        cur_p = valid[i]
        prev_p = valid[i - 1]
        if cur_p.start_ts < start_ts or cur_p.start_ts > end_ts:
            continue
        assert cur_p.sum is not None and prev_p.sum is not None
        old_d = float(cur_p.sum) - float(prev_p.sum)
        new_d = old_d * float(factor)
        adj = round(new_d - old_d, 6)
        old_total += old_d
        new_total += new_d
        if abs(adj) > epsilon:
            adjustments.append((cur_p.start_ts, adj))

    return {
        "factor": float(factor),
        "hours_count": len(adjustments),
        "old_total": round(old_total, 4),
        "new_total": round(new_total, 4),
        "total_adjustment": round(sum(a for _, a in adjustments), 4),
        "adjustments": adjustments,
    }


def plan_time_shift(
    points: list[StatPoint],
    *,
    start_ts: float,
    end_ts: float,
    shift_hours: int,
    epsilon: float = 0.000001,
) -> dict[str, Any]:
    """Shift hourly deltas inside [start_ts, end_ts] by ±shift_hours while preserving total cumulative sum."""
    shift = int(shift_hours)
    if shift == 0:
        raise ValueError("Shift hours must not be zero.")
    if abs(shift) > 24:
        raise ValueError("Shift must be between -24 and +24 hours.")
    if end_ts < start_ts:
        raise ValueError("End time must not be before start time.")

    valid = sorted([p for p in points if p.sum is not None], key=lambda p: p.start_ts)
    if len(valid) < 2:
        raise ValueError("Not enough long-term statistics points found.")

    ts_list = [p.start_ts for p in valid]
    old_deltas: dict[float, float] = {}
    for i in range(1, len(valid)):
        assert valid[i].sum is not None and valid[i - 1].sum is not None
        old_deltas[valid[i].start_ts] = float(valid[i].sum) - float(valid[i - 1].sum)

    # Work only on existing timestamps inside [start_ts, end_ts]
    window_ts = [ts for ts in ts_list[1:] if start_ts <= ts <= end_ts]
    if len(window_ts) < abs(shift) + 1:
        raise ValueError("Selected time range is too short for this shift.")

    window_set = set(window_ts)
    shift_sec = shift * 3600.0
    new_deltas: dict[float, float] = {ts: 0.0 for ts in window_ts}
    overflow = 0.0
    for ts in window_ts:
        d = old_deltas.get(ts, 0.0)
        target = ts + shift_sec
        if target in window_set:
            new_deltas[target] += d
        else:
            overflow += d

    # Keep total cumulative sum strictly lossless by folding boundary overflow onto nearest edge
    if abs(overflow) > 0:
        edge_ts = window_ts[-1] if shift > 0 else window_ts[0]
        new_deltas[edge_ts] += overflow

    adjustments: list[tuple[float, float]] = []
    for ts in window_ts:
        adj = round(new_deltas[ts] - old_deltas.get(ts, 0.0), 6)
        if abs(adj) > epsilon:
            adjustments.append((ts, adj))

    return {
        "shift_hours": shift,
        "window_hours": len(window_ts),
        "hours_count": len(adjustments),
        "net_adjustment": round(sum(a for _, a in adjustments), 6),
        "adjustments": adjustments,
    }
