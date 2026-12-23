"""Over-tracking detection and hour-boundary shift helpers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


def normalize_to_kwh(value: float, unit: str | None) -> float:
    """Convert Wh or kWh delta to kWh."""
    if unit == "Wh":
        return value / 1000.0
    if unit == "MWh":
        return value * 1000.0
    return value


def kwh_to_unit(value_kwh: float, unit: str | None) -> float:
    """Convert kWh adjustment back to the statistic's native unit."""
    if unit == "Wh":
        return value_kwh * 1000.0
    if unit == "MWh":
        return value_kwh / 1000.0
    return value_kwh


@dataclass(frozen=True)
class OvertrackingItem:
    """Single hour where total individual device consumption exceeds grid consumption."""

    start_ts: float
    next_ts: float
    grid_statistic_id: str
    grid_unit: str | None
    grid_kwh: float
    devices_kwh: float
    over_kwh: float
    next_room_kwh: float
    likely_timing_shift: bool
    top_device_id: str | None
    top_device_kwh: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "start_ts": self.start_ts,
            "next_ts": self.next_ts,
            "grid_statistic_id": self.grid_statistic_id,
            "grid_unit": self.grid_unit,
            "grid_kwh": round(self.grid_kwh, 4),
            "devices_kwh": round(self.devices_kwh, 4),
            "over_kwh": round(self.over_kwh, 4),
            "next_room_kwh": round(self.next_room_kwh, 4),
            "likely_timing_shift": self.likely_timing_shift,
            "top_device_id": self.top_device_id,
            "top_device_kwh": round(self.top_device_kwh, 4),
        }


def find_overtracking_hours(
    *,
    grid_deltas_by_id: dict[str, dict[float, float]],
    grid_units_by_id: dict[str, str | None],
    device_deltas_by_id: dict[str, dict[float, float]],
    device_units_by_id: dict[str, str | None],
    primary_grid_id: str,
    threshold_kwh: float = 0.005,
) -> list[OvertrackingItem]:
    """Find hourly intervals where sum(devices) > sum(grid) by more than threshold_kwh."""
    if not primary_grid_id or not grid_deltas_by_id or not device_deltas_by_id:
        return []

    grid_by_ts: dict[float, float] = {}
    for sid, ts_map in grid_deltas_by_id.items():
        unit = grid_units_by_id.get(sid)
        for ts, delta in ts_map.items():
            grid_by_ts[ts] = grid_by_ts.get(ts, 0.0) + normalize_to_kwh(delta, unit)

    dev_by_ts: dict[float, float] = {}
    top_dev_by_ts: dict[float, tuple[str, float]] = {}
    for sid, ts_map in device_deltas_by_id.items():
        unit = device_units_by_id.get(sid)
        for ts, delta in ts_map.items():
            norm = normalize_to_kwh(delta, unit)
            if norm <= 0:
                continue
            dev_by_ts[ts] = dev_by_ts.get(ts, 0.0) + norm
            prev_top = top_dev_by_ts.get(ts)
            if prev_top is None or norm > prev_top[1]:
                top_dev_by_ts[ts] = (sid, norm)

    primary_unit = grid_units_by_id.get(primary_grid_id)
    results: list[OvertrackingItem] = []

    effective_threshold = max(float(threshold_kwh), 0.00005)
    for ts in sorted(dev_by_ts.keys()):
        if ts not in grid_by_ts:
            continue
        grid_kwh = grid_by_ts[ts]
        devices_kwh = dev_by_ts[ts]
        over_kwh = devices_kwh - grid_kwh
        if over_kwh <= effective_threshold:
            continue

        next_ts = ts + 3600.0
        has_next = next_ts in grid_by_ts
        next_room = (grid_by_ts.get(next_ts, 0.0) - dev_by_ts.get(next_ts, 0.0)) if has_next else 0.0
        likely_shift = bool(has_next and next_room >= over_kwh * 0.5)
        top_dev = top_dev_by_ts.get(ts)

        results.append(
            OvertrackingItem(
                start_ts=ts,
                next_ts=next_ts,
                grid_statistic_id=primary_grid_id,
                grid_unit=primary_unit,
                grid_kwh=grid_kwh,
                devices_kwh=devices_kwh,
                over_kwh=over_kwh,
                next_room_kwh=next_room,
                likely_timing_shift=likely_shift,
                top_device_id=top_dev[0] if top_dev else None,
                top_device_kwh=top_dev[1] if top_dev else 0.0,
            )
        )

    results.sort(key=lambda r: r.start_ts, reverse=True)
    return results
