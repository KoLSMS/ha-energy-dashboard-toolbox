"""Pure calculation helpers for simulating alternative tariffs on real HA usage."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from typing import Any


def _is_off_peak_hour(hour: int, start_hour: int, end_hour: int) -> bool:
    """Return True if local hour falls inside [start_hour, end_hour), wrapping midnight."""
    s = int(start_hour) % 24
    e = int(end_hour) % 24
    if s == e:
        return False
    if s < e:
        return s <= hour < e
    return hour >= s or hour < e


def simulate_tariff(
    *,
    energy_type: str,
    unit: str,
    currency: str,
    hourly_usage: dict[float, float],
    hourly_current_cost: dict[float, float],
    to_local: Any,
    period_months: float,
    current_base_fee_cost: float,
    current_total_cost_override: float | None,
    alt_unit_price: float,
    alt_base_fee_monthly: float,
    alt_off_peak_price: float | None = None,
    alt_off_peak_start: int | None = None,
    alt_off_peak_end: int | None = None,
    alt_bonus: float = 0.0,
    term_months: int | None = None,
) -> dict[str, Any]:
    """Compare real period costs against an alternative flat or HT/NT tariff."""
    use_ht_nt = (
        alt_off_peak_price is not None
        and alt_off_peak_start is not None
        and alt_off_peak_end is not None
    )
    total_usage = 0.0
    peak_usage = 0.0
    off_peak_usage = 0.0
    alt_energy_cost = 0.0
    cur_energy_cost_sum = 0.0
    monthly_map: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0, 0.0])

    for ts, delta in hourly_usage.items():
        if delta <= 0:
            continue
        local_dt = to_local(datetime.fromtimestamp(ts, tz=timezone.utc))
        m_key = f"{local_dt.year:04d}-{local_dt.month:02d}"
        if use_ht_nt and _is_off_peak_hour(local_dt.hour, int(alt_off_peak_start), int(alt_off_peak_end)):
            price = float(alt_off_peak_price)
            off_peak_usage += delta
        else:
            price = float(alt_unit_price)
            peak_usage += delta
        ac = delta * price
        total_usage += delta
        alt_energy_cost += ac
        monthly_map[m_key][0] += delta
        monthly_map[m_key][2] += ac

    # Include ALL hourly cost deltas (including negative corrections) so spikes cancel out cleanly.
    for ts, cost_delta in hourly_current_cost.items():
        cc = float(cost_delta)
        local_dt = to_local(datetime.fromtimestamp(ts, tz=timezone.utc))
        m_key = f"{local_dt.year:04d}-{local_dt.month:02d}"
        cur_energy_cost_sum += cc
        monthly_map[m_key][1] += cc

    eff_months = max(0.01, float(period_months))
    alt_base_fee_cost = max(0.0, float(alt_base_fee_monthly)) * eff_months
    alt_total_cost = alt_energy_cost + alt_base_fee_cost

    bonus_val = max(0.0, float(alt_bonus or 0.0))
    eff_term = int(term_months) if term_months is not None and int(term_months) > 0 else None
    bonus_basis_months = float(eff_term) if eff_term is not None else 12.0
    alt_bonus_prorated = (bonus_val / bonus_basis_months) * eff_months if bonus_val > 0 else 0.0
    alt_effective_total_cost = max(0.0, alt_total_cost - alt_bonus_prorated)
    alt_effective_monthly = alt_effective_total_cost / eff_months

    if current_total_cost_override is not None and current_total_cost_override > 0:
        cur_total_cost = float(current_total_cost_override)
    else:
        cur_total_cost = cur_energy_cost_sum + max(0.0, float(current_base_fee_cost))

    diff = alt_effective_total_cost - cur_total_cost
    yearly_diff = (diff / eff_months) * 12.0 if eff_months > 0 else diff

    monthly_rows = []
    cur_bf_month = max(0.0, float(current_base_fee_cost)) / eff_months
    alt_bf_month = max(0.0, float(alt_base_fee_monthly))
    for m_key, vals in sorted(monthly_map.items(), reverse=True):
        c_m = vals[1] + cur_bf_month
        a_m = vals[2] + alt_bf_month
        monthly_rows.append(
            {
                "month": m_key,
                "usage": round(vals[0], 2),
                "current_cost": round(c_m, 2),
                "alt_cost": round(a_m, 2),
                "diff": round(a_m - c_m, 2),
            }
        )

    return {
        "energy_type": energy_type,
        "unit": unit,
        "currency": currency,
        "period_months": round(eff_months, 2),
        "uses_ht_nt": use_ht_nt,
        "total_usage": round(total_usage, 2),
        "peak_usage": round(peak_usage, 2),
        "off_peak_usage": round(off_peak_usage, 2),
        "current_total_cost": round(cur_total_cost, 2),
        "current_base_fee_cost": round(max(0.0, float(current_base_fee_cost)), 2),
        "current_avg_price": round(cur_total_cost / total_usage, 4) if total_usage > 0 else None,
        "alt_energy_cost": round(alt_energy_cost, 2),
        "alt_base_fee_cost": round(alt_base_fee_cost, 2),
        "alt_total_cost": round(alt_total_cost, 2),
        "alt_bonus": round(bonus_val, 2),
        "alt_bonus_prorated": round(alt_bonus_prorated, 2),
        "term_months": eff_term,
        "alt_effective_total_cost": round(alt_effective_total_cost, 2),
        "alt_effective_monthly": round(alt_effective_monthly, 2),
        "alt_avg_price": round(alt_effective_total_cost / total_usage, 4) if total_usage > 0 else None,
        "diff": round(diff, 2),
        "yearly_diff": round(yearly_diff, 2),
        "monthly": monthly_rows,
    }
