"""Pure helpers to merge an old meter/plug statistic seamlessly into a new one."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ...core.models import StatPoint

ENERGY_UNITS = {"Wh": 0.001, "kWh": 1.0, "MWh": 1000.0}
VOLUME_UNITS = {"L": 0.001, "m³": 1.0}


def unit_family(unit: str | None) -> str | None:
    """Return 'energy', 'volume', or None for an unknown unit."""
    u = str(unit or "").strip()
    if u in ENERGY_UNITS:
        return "energy"
    if u in VOLUME_UNITS:
        return "volume"
    return None


def convert_unit(value: float, from_unit: str | None, to_unit: str | None) -> float:
    """Convert value between compatible energy (Wh/kWh/MWh) or volume (L/m³) units."""
    f_u = str(from_unit or "").strip()
    t_u = str(to_unit or "").strip()
    if not f_u or not t_u or f_u == t_u:
        return value
    if f_u in ENERGY_UNITS and t_u in ENERGY_UNITS:
        return value * (ENERGY_UNITS[f_u] / ENERGY_UNITS[t_u])
    if f_u in VOLUME_UNITS and t_u in VOLUME_UNITS:
        return value * (VOLUME_UNITS[f_u] / VOLUME_UNITS[t_u])
    return value


@dataclass(slots=True)
class MeterMergePlan:
    """Computed merge plan between an old sensor and its replacement."""

    old_statistic_id: str
    new_statistic_id: str
    old_unit: str | None
    new_unit: str | None
    cutoff_ts: float
    old_first_ts: float
    old_last_ts: float
    new_first_ts: float
    new_last_ts: float
    old_end_sum: float
    new_start_sum: float
    offset: float
    gap_hours: float
    overlap_hours: int
    copied_rows: list[tuple[float, float, float | None]]
    shifted_rows: list[tuple[float, float, float | None]]

    def summary_dict(self) -> dict[str, Any]:
        return {
            "old_statistic_id": self.old_statistic_id,
            "new_statistic_id": self.new_statistic_id,
            "old_unit": self.old_unit,
            "new_unit": self.new_unit,
            "cutoff_ts": self.cutoff_ts,
            "old_first_ts": self.old_first_ts,
            "old_last_ts": self.old_last_ts,
            "new_first_ts": self.new_first_ts,
            "new_last_ts": self.new_last_ts,
            "old_end_sum": round(self.old_end_sum, 4),
            "new_start_sum": round(self.new_start_sum, 4),
            "offset": round(self.offset, 4),
            "gap_hours": round(self.gap_hours, 1),
            "overlap_hours": self.overlap_hours,
            "copied_count": len(self.copied_rows),
            "shifted_count": len(self.shifted_rows),
        }


def plan_meter_merge(
    *,
    old_statistic_id: str,
    new_statistic_id: str,
    old_unit: str | None,
    new_unit: str | None,
    old_points: list[StatPoint],
    new_points: list[StatPoint],
) -> MeterMergePlan:
    """Build a lossless merge plan copying old history before new_points[0] into new_statistic_id."""
    if old_statistic_id == new_statistic_id:
        raise ValueError("Old and new sensor must be different.")

    old_fam = unit_family(old_unit)
    new_fam = unit_family(new_unit)
    if old_fam and new_fam and old_fam != new_fam:
        raise ValueError(f"Incompatible units: {old_unit} vs {new_unit}.")

    old_valid = sorted([p for p in old_points if p.sum is not None], key=lambda p: p.start_ts)
    new_valid = sorted([p for p in new_points if p.sum is not None], key=lambda p: p.start_ts)
    if not old_valid:
        raise ValueError("No long-term statistics found for the old sensor.")
    if not new_valid:
        raise ValueError("No long-term statistics found for the new sensor.")

    cutoff_ts = new_valid[0].start_ts
    old_before = [p for p in old_valid if p.start_ts < cutoff_ts]
    if not old_before:
        raise ValueError(
            "Old sensor has no data before the new sensor started."
        )

    overlap_hours = sum(1 for p in old_valid if p.start_ts >= cutoff_ts)
    last_old_before = old_before[-1]
    assert last_old_before.sum is not None
    old_end_sum = convert_unit(float(last_old_before.sum), old_unit, new_unit)
    first_old_sum = convert_unit(float(old_before[0].sum or 0.0), old_unit, new_unit)
    # Normalize old history relative to 0 at start so no unexpected baseline jump appears
    old_base = first_old_sum if first_old_sum < 0 else 0.0
    effective_old_end = old_end_sum - old_base

    gap_hours = max(0.0, (cutoff_ts - last_old_before.start_ts) / 3600.0 - 1.0)
    new_first_sum = float(new_valid[0].sum or 0.0)
    # Keep continuity: new series starts right after old_end_sum
    offset = round(effective_old_end - new_first_sum, 6)

    copied_rows: list[tuple[float, float, float | None]] = []
    for p in old_before:
        assert p.sum is not None
        s_conv = round(convert_unit(float(p.sum), old_unit, new_unit) - old_base, 6)
        st_conv = (
            round(convert_unit(float(p.state), old_unit, new_unit), 6)
            if p.state is not None
            else None
        )
        copied_rows.append((p.start_ts, s_conv, st_conv))

    shifted_rows: list[tuple[float, float, float | None]] = []
    for p in new_valid:
        assert p.sum is not None
        s_shift = round(float(p.sum) + offset, 6)
        st_val = round(float(p.state), 6) if p.state is not None else None
        shifted_rows.append((p.start_ts, s_shift, st_val))

    return MeterMergePlan(
        old_statistic_id=old_statistic_id,
        new_statistic_id=new_statistic_id,
        old_unit=old_unit,
        new_unit=new_unit,
        cutoff_ts=cutoff_ts,
        old_first_ts=old_valid[0].start_ts,
        old_last_ts=old_valid[-1].start_ts,
        new_first_ts=new_valid[0].start_ts,
        new_last_ts=new_valid[-1].start_ts,
        old_end_sum=effective_old_end,
        new_start_sum=new_first_sum,
        offset=offset,
        gap_hours=gap_hours,
        overlap_hours=overlap_hours,
        copied_rows=copied_rows,
        shifted_rows=shifted_rows,
    )
