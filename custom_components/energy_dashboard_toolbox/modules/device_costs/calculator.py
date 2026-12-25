"""Pure calculation helpers for read-only per-device cost breakdowns."""

from __future__ import annotations

from calendar import monthrange
from collections import defaultdict
from datetime import date, datetime, timezone
from typing import Any

from ..cost_backfill.periods import PricePeriod


def unit_to_kwh(value: float, unit: str | None) -> float:
    """Convert Wh/kWh/MWh values to kWh."""
    u = str(unit or "kWh").strip()
    if u == "Wh":
        return value / 1000.0
    if u == "MWh":
        return value * 1000.0
    return value


def sum_net_deltas(deltas: dict[float, float]) -> float:
    """Return the net change across hourly deltas (including negative corrections/resets).

    Matches Home Assistant's Energy Dashboard (`last_sum - first_sum`) instead of
    dropping negative deltas, which inflates totals whenever a statistic dips to 0
    or is corrected downward.
    """
    return float(sum(deltas.values()))


def _price_for_local_dt(
    local_dt: datetime, periods: list[PricePeriod], flat_price: float | None
) -> float:
    day = local_dt.date()
    for p in periods:
        if p.covers(day):
            eff, _ = p.price_for_hour(local_dt)
            return eff
    return float(flat_price) if flat_price is not None else 0.0


def _estimate_base_fee_for_dates(
    start_day: date, end_day: date, fee_configs: list[dict[str, Any]]
) -> float:
    """Estimate total electricity base fee across [start_day, end_day] inclusive."""
    if end_day < start_day or not fee_configs:
        return 0.0
    total = 0.0
    for cfg in fee_configs:
        if str(cfg.get("energy_type") or "") != "electricity":
            continue
        periods = cfg.get("periods") or []
        if not isinstance(periods, list):
            continue
        # Iterate month-by-month proportionally by covered days
        cur_y, cur_m = start_day.year, start_day.month
        while (cur_y, cur_m) <= (end_day.year, end_day.month):
            days_in_m = monthrange(cur_y, cur_m)[1]
            m_first = date(cur_y, cur_m, 1)
            m_last = date(cur_y, cur_m, days_in_m)
            eff_start = max(start_day, m_first)
            eff_end = min(end_day, m_last)
            covered_days = (eff_end - eff_start).days + 1
            mid_iso = date(cur_y, cur_m, min(15, days_in_m)).isoformat()
            matched = next(
                (
                    p
                    for p in periods
                    if isinstance(p, dict)
                    and str(p.get("start") or "") <= mid_iso
                    and (not p.get("end") or mid_iso <= str(p.get("end")))
                ),
                None,
            )
            if matched is not None:
                fee_val = float(matched.get("fee") or 0.0)
                cycle = str(matched.get("billing_cycle") or "monthly")
                if cycle == "daily":
                    total += fee_val * covered_days
                elif cycle == "yearly":
                    total += (fee_val / 12.0) * (covered_days / days_in_m)
                else:
                    total += fee_val * (covered_days / days_in_m)
            if cur_m == 12:
                cur_y += 1
                cur_m = 1
            else:
                cur_m += 1
    return round(total, 2)


def compute_device_costs(
    *,
    grid_deltas_kwh: dict[float, float],
    device_deltas_kwh: dict[str, dict[float, float]],
    price_periods: list[PricePeriod],
    flat_price: float | None,
    base_fee_configs: list[dict[str, Any]],
    to_local: Any,
    recorded_grid_cost: float | None = None,
    recorded_base_fee_cost: float | None = None,
    price_source: str = "none",
    currency: str = "EUR",
) -> dict[str, Any]:
    """Compute total cost (incl. base fee) and per-device cost breakdown (excl. base fee)."""
    grid_kwh = 0.0
    computed_grid_cost = 0.0
    min_day: date | None = None
    max_day: date | None = None

    has_positive_periods = any(
        p.price > 0 or (p.off_peak_price is not None and p.off_peak_price > 0)
        for p in price_periods
    )
    eff_periods = price_periods if has_positive_periods else []
    eff_flat = float(flat_price) if flat_price is not None and float(flat_price) > 0 else None

    for ts, delta in grid_deltas_kwh.items():
        if delta <= 0:
            continue
        local_dt = to_local(datetime.fromtimestamp(ts, tz=timezone.utc))
        d = local_dt.date()
        min_day = d if min_day is None or d < min_day else min_day
        max_day = d if max_day is None or d > max_day else max_day
        grid_kwh += delta
        computed_grid_cost += delta * _price_for_local_dt(local_dt, eff_periods, eff_flat)

    # Prefer real recorded Energy Dashboard cost statistic whenever available
    if recorded_grid_cost is not None and recorded_grid_cost > 0:
        grid_cost = recorded_grid_cost
    else:
        grid_cost = computed_grid_cost

    # Automatic fallback for devices: derive real average unit price from Energy Dashboard
    resolved_source = price_source
    if not eff_periods and eff_flat is None and recorded_grid_cost is not None and recorded_grid_cost > 0 and grid_kwh > 0:
        eff_flat = recorded_grid_cost / grid_kwh
        resolved_source = "average"
    elif eff_periods and resolved_source == "none":
        resolved_source = "profile"
    elif eff_flat is not None and resolved_source == "none":
        resolved_source = "energy_dashboard"

    devices_out: list[dict[str, Any]] = []
    devices_total_kwh = 0.0
    devices_total_cost = 0.0

    for stat_id, deltas in device_deltas_kwh.items():
        dev_kwh = 0.0
        dev_cost = 0.0
        monthly_map: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
        for ts, delta in deltas.items():
            if delta <= 0:
                continue
            local_dt = to_local(datetime.fromtimestamp(ts, tz=timezone.utc))
            d = local_dt.date()
            min_day = d if min_day is None or d < min_day else min_day
            max_day = d if max_day is None or d > max_day else max_day
            price = _price_for_local_dt(local_dt, eff_periods, eff_flat)
            c = delta * price
            dev_kwh += delta
            dev_cost += c
            m_key = f"{local_dt.year:04d}-{local_dt.month:02d}"
            monthly_map[m_key][0] += delta
            monthly_map[m_key][1] += c

        devices_total_kwh += dev_kwh
        devices_total_cost += dev_cost
        monthly_rows = [
            {
                "month": m_key,
                "kwh": round(vals[0], 3),
                "cost": round(vals[1], 2),
            }
            for m_key, vals in sorted(monthly_map.items(), reverse=True)
        ]
        devices_out.append(
            {
                "statistic_id": stat_id,
                "kwh": round(dev_kwh, 3),
                "cost": round(dev_cost, 2),
                "monthly": monthly_rows,
            }
        )

    devices_out.sort(key=lambda r: (r["cost"], r["kwh"]), reverse=True)
    for row in devices_out:
        row["share_pct"] = (
            round((row["cost"] / devices_total_cost) * 100.0, 1)
            if devices_total_cost > 0
            else 0.0
        )

    base_fee_cost = (
        recorded_base_fee_cost
        if recorded_base_fee_cost is not None and recorded_base_fee_cost > 0
        else (
            _estimate_base_fee_for_dates(min_day, max_day, base_fee_configs)
            if min_day and max_day
            else 0.0
        )
    )

    return {
        "currency": currency,
        "uses_profile_prices": bool(eff_periods),
        "price_source": resolved_source,
        "flat_price": round(eff_flat, 4) if eff_flat is not None else None,
        "grid_kwh": round(grid_kwh, 3),
        "grid_cost": round(grid_cost, 2),
        "base_fee_cost": round(base_fee_cost, 2),
        "total_cost": round(grid_cost + base_fee_cost, 2),
        "devices_total_kwh": round(devices_total_kwh, 3),
        "devices_total_cost": round(devices_total_cost, 2),
        "devices": devices_out,
    }
