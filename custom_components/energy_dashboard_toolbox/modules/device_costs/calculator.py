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
    currency: str = "EUR",
) -> dict[str, Any]:
    """Compute total cost (incl. base fee) and per-device cost breakdown (excl. base fee)."""
    grid_kwh = 0.0
    grid_cost = 0.0
    min_day: date | None = None
    max_day: date | None = None

    for ts, delta in grid_deltas_kwh.items():
        if delta <= 0:
            continue
        local_dt = to_local(datetime.fromtimestamp(ts, tz=timezone.utc))
        d = local_dt.date()
        min_day = d if min_day is None or d < min_day else min_day
        max_day = d if max_day is None or d > max_day else max_day
        price = _price_for_local_dt(local_dt, price_periods, flat_price)
        grid_kwh += delta
        grid_cost += delta * price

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
            price = _price_for_local_dt(local_dt, price_periods, flat_price)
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
        _estimate_base_fee_for_dates(min_day, max_day, base_fee_configs)
        if min_day and max_day
        else 0.0
    )

    return {
        "currency": currency,
        "uses_profile_prices": bool(price_periods),
        "flat_price": flat_price,
        "grid_kwh": round(grid_kwh, 3),
        "grid_cost": round(grid_cost, 2),
        "base_fee_cost": round(base_fee_cost, 2),
        "total_cost": round(grid_cost + base_fee_cost, 2),
        "devices_total_kwh": round(devices_total_kwh, 3),
        "devices_total_cost": round(devices_total_cost, 2),
        "devices": devices_out,
    }
