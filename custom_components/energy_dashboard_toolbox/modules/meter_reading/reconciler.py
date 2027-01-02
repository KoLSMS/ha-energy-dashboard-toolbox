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


def compute_meter_drift(
    *,
    statistic_id: str,
    unit: str | None,
    points: list[StatPoint],
    ref_value: float,
    ref_ts: float,
    reference_mode: str = REF_STATE,
    threshold_pct: float = 2.0,
) -> dict[str, Any]:
    """Compare a stored physical meter reference reading against HA long-term statistics.

    Returns baseline difference at the reference timestamp, delta accumulated in HA since
    then, projected current physical meter reading, percentage drift, and alert flag.
    """
    if reference_mode not in REFERENCES:
        raise ValueError(f"Unsupported reference mode: {reference_mode}")

    valid = sorted(
        [p for p in points if p.sum is not None or p.state is not None],
        key=lambda p: p.start_ts,
    )
    if not valid:
        raise ValueError("No long-term statistics found for this sensor.")

    at_or_before = [p for p in valid if p.start_ts <= ref_ts]
    ref_pt = at_or_before[-1] if at_or_before else valid[0]
    latest_pt = valid[-1]

    def _pick(pt: StatPoint, preferred: str) -> tuple[float, str]:
        if preferred == REF_STATE and pt.state is not None:
            return float(pt.state), REF_STATE
        if preferred == REF_SUM and pt.sum is not None:
            return float(pt.sum), REF_SUM
        if pt.sum is not None:
            return float(pt.sum), REF_SUM
        if pt.state is not None:
            return float(pt.state), REF_STATE
        raise ValueError("No numeric state or sum value found.")

    ref_ha_val, ref_used = _pick(ref_pt, reference_mode)
    latest_ha_val, _ = _pick(latest_pt, ref_used)

    baseline_diff = round(float(ref_value) - ref_ha_val, 4)
    recorded_delta = round(latest_ha_val - ref_ha_val, 4)
    projected_meter_now = round(float(ref_value) + recorded_delta, 4)

    if abs(float(ref_value)) > 1e-9:
        drift_pct: float | None = round((baseline_diff / abs(float(ref_value))) * 100.0, 2)
    elif abs(baseline_diff) <= 1e-4:
        drift_pct = 0.0
    else:
        drift_pct = None

    thr = max(0.0, float(threshold_pct))
    alert = bool(thr > 0.0 and drift_pct is not None and abs(drift_pct) >= thr)
    return {
        "statistic_id": statistic_id,
        "unit": unit,
        "ref_ts": ref_ts,
        "ref_target_ts": ref_pt.start_ts,
        "ref_value": round(float(ref_value), 4),
        "ref_ha_value": round(ref_ha_val, 4),
        "reference_used": ref_used,
        "baseline_diff": baseline_diff,
        "recorded_delta": recorded_delta,
        "latest_ts": latest_pt.start_ts,
        "latest_ha_value": round(latest_ha_val, 4),
        "projected_meter_now": projected_meter_now,
        "drift_pct": drift_pct,
        "threshold_pct": thr,
        "alert": alert,
        "status": "alert" if alert else "ok",
    }
