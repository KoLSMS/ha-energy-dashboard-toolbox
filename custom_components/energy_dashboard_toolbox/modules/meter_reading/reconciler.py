"""Pure helpers to reconcile a physical meter reading against Home Assistant statistics."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ...core.models import StatPoint

MODE_SINGLE = "single"
MODE_SPREAD = "spread"
MODES = (MODE_SINGLE, MODE_SPREAD)

REF_STATE = "state"
REF_SUM = "sum"
REFERENCES = (REF_STATE, REF_SUM)


@dataclass(slots=True)
class MeterReadingPlan:
    """Computed reconciliation plan between a physical meter reading and HA statistics."""

    statistic_id: str
    unit: str | None
    reading_ts: float
    target_ts: float
    reading_value: float
    ha_value: float
    ha_state: float | None
    ha_sum: float | None
    reference_used: str
    diff: float
    mode: str
    spread_start_ts: float | None
    first_ts: float
    last_ts: float
    latest_state: float | None
    latest_sum: float | None
    adjustments: list[tuple[float, float]]

    @property
    def hours_count(self) -> int:
        return len(self.adjustments)

    @property
    def per_hour_delta(self) -> float:
        if not self.adjustments:
            return 0.0
        return self.diff / len(self.adjustments)

    def summary_dict(self) -> dict[str, Any]:
        return {
            "statistic_id": self.statistic_id,
            "unit": self.unit,
            "reading_ts": self.reading_ts,
            "target_ts": self.target_ts,
            "reading_value": round(self.reading_value, 4),
            "ha_value": round(self.ha_value, 4),
            "ha_state": round(self.ha_state, 4) if self.ha_state is not None else None,
            "ha_sum": round(self.ha_sum, 4) if self.ha_sum is not None else None,
            "reference_used": self.reference_used,
            "diff": round(self.diff, 4),
            "mode": self.mode,
            "spread_start_ts": self.spread_start_ts,
            "hours_count": self.hours_count,
            "per_hour_delta": round(self.per_hour_delta, 6),
            "first_ts": self.first_ts,
            "last_ts": self.last_ts,
            "latest_state": round(self.latest_state, 4) if self.latest_state is not None else None,
            "latest_sum": round(self.latest_sum, 4) if self.latest_sum is not None else None,
        }


def plan_meter_reading_correction(
    *,
    statistic_id: str,
    unit: str | None,
    points: list[StatPoint],
    reading_value: float,
    reading_ts: float,
    mode: str = MODE_SINGLE,
    spread_start_ts: float | None = None,
    reference_mode: str = REF_STATE,
    epsilon: float = 0.0001,
) -> MeterReadingPlan:
    """Compare a physical meter reading with the closest recorded statistic and build adjustments."""
    if mode not in MODES:
        raise ValueError(f"Unsupported correction mode: {mode}")
    if reference_mode not in REFERENCES:
        raise ValueError(f"Unsupported reference mode: {reference_mode}")

    valid = sorted(
        [p for p in points if p.sum is not None or p.state is not None],
        key=lambda p: p.start_ts,
    )
    if not valid:
        raise ValueError("No long-term statistics found for this sensor.")

    # Pick the latest point at or before reading_ts; if reading precedes all data, pick earliest.
    at_or_before = [p for p in valid if p.start_ts <= reading_ts]
    target = at_or_before[-1] if at_or_before else valid[0]

    ha_state = float(target.state) if target.state is not None else None
    ha_sum = float(target.sum) if target.sum is not None else None

    if reference_mode == REF_STATE and ha_state is not None:
        ref_used = REF_STATE
        ha_value = ha_state
    elif ha_sum is not None:
        ref_used = REF_SUM
        ha_value = ha_sum
    elif ha_state is not None:
        ref_used = REF_STATE
        ha_value = ha_state
    else:
        raise ValueError("No numeric state or sum value found at the selected timestamp.")

    diff = round(float(reading_value) - ha_value, 6)
    adjustments: list[tuple[float, float]] = []
    effective_mode = mode
    effective_spread_start: float | None = None

    if abs(diff) > epsilon:
        if mode == MODE_SPREAD and spread_start_ts is not None:
            window = [
                p
                for p in valid
                if p.sum is not None
                and spread_start_ts <= p.start_ts <= target.start_ts
            ]
            if len(window) >= 2:
                per_hour = round(diff / len(window), 6)
                running = 0.0
                for idx, p in enumerate(window):
                    if idx == len(window) - 1:
                        step = round(diff - running, 6)
                    else:
                        step = per_hour
                        running += step
                    if abs(step) > 0:
                        adjustments.append((p.start_ts, step))
                effective_spread_start = window[0].start_ts
            else:
                effective_mode = MODE_SINGLE
                adjustments.append((target.start_ts, diff))
        else:
            effective_mode = MODE_SINGLE
            adjustments.append((target.start_ts, diff))

    latest = valid[-1]
    return MeterReadingPlan(
        statistic_id=statistic_id,
        unit=unit,
        reading_ts=reading_ts,
        target_ts=target.start_ts,
        reading_value=float(reading_value),
        ha_value=ha_value,
        ha_state=ha_state,
        ha_sum=ha_sum,
        reference_used=ref_used,
        diff=diff,
        mode=effective_mode,
        spread_start_ts=effective_spread_start,
        first_ts=valid[0].start_ts,
        last_ts=latest.start_ts,
        latest_state=float(latest.state) if latest.state is not None else None,
        latest_sum=float(latest.sum) if latest.sum is not None else None,
        adjustments=adjustments,
    )
