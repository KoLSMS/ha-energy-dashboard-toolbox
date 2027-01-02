"""Pure calculation helpers for read-only per-device cost breakdowns."""

from __future__ import annotations

from calendar import monthrange
from collections import defaultdict
from datetime import date, datetime, timezone
from typing import Any

from ..cost_backfill.periods import PricePeriod


def unit_to_kwh(value: float, unit: str | None) -> float:
    """Convert Wh/kWh/MWh/J/kJ/MJ/GJ energy values to kWh."""
    u = str(unit or "kWh").strip()
    if u == "Wh":
        return value / 1000.0
    if u == "MWh":
        return value * 1000.0
    if u == "GJ":
        return value * (1_000_000_000.0 / 3_600_000.0)
    if u == "MJ":
        return value * (1_000_000.0 / 3_600_000.0)
    if u == "kJ":
        return value * (1_000.0 / 3_600_000.0)
    if u == "J":
        return value / 3_600_000.0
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


def _resolve_fixed_cost_amount(
    item: dict[str, Any],
    resolve_entity_amount: Any = None,
) -> float | None:
    """Resolve the configured numeric amount for a single native fixed_cost entry."""
    amount: float | None = None
    if item.get("number_amount") is not None:
        try:
            amount = float(item["number_amount"])
        except (TypeError, ValueError):
            amount = None
    elif item.get("entity_amount") and callable(resolve_entity_amount):
        try:
            raw = resolve_entity_amount(str(item["entity_amount"]))
            amount = float(raw) if raw is not None else None
        except (TypeError, ValueError):
            amount = None
    if amount is None or amount <= 0:
        return None
    return amount


def _estimate_single_native_fixed_cost(
    start_day: date,
    end_day: date,
    period: str,
    amount: float,
) -> float:
    """Pro-rate a single native fixed_cost item across [start_day, end_day] inclusive."""
    if end_day < start_day or amount <= 0:
        return 0.0
    total = 0.0
    cur_y, cur_m = start_day.year, start_day.month
    while (cur_y, cur_m) <= (end_day.year, end_day.month):
        days_in_m = monthrange(cur_y, cur_m)[1]
        m_first = date(cur_y, cur_m, 1)
        m_last = date(cur_y, cur_m, days_in_m)
        eff_start = max(start_day, m_first)
        eff_end = min(end_day, m_last)
        covered_days = (eff_end - eff_start).days + 1
        if period == "day":
            total += amount * covered_days
        elif period == "year":
            total += (amount / 12.0) * (covered_days / days_in_m)
        else:
            total += amount * (covered_days / days_in_m)
        if cur_m == 12:
            cur_y += 1
            cur_m = 1
        else:
            cur_m += 1
    return total


def _period_start_date(d: date, period: str) -> date:
    """Return the start date of the billing period containing ``d``."""
    if period == "year":
        return date(d.year, 1, 1)
    if period == "month":
        return date(d.year, d.month, 1)
    return d


def _count_future_period_starts(after_day: date, end_day: date, period: str) -> int:
    """Count period start dates strictly after ``after_day`` and <= ``end_day``."""
    if end_day <= after_day:
        return 0
    if period == "day":
        return (end_day - after_day).days
    if period == "year":
        return sum(
            1
            for y in range(after_day.year + 1, end_day.year + 1)
            if after_day < date(y, 1, 1) <= end_day
        )
    # period == "month"
    count = 0
    cur_y, cur_m = after_day.year, after_day.month + 1
    if cur_m > 12:
        cur_y += 1
        cur_m = 1
    while (cur_y, cur_m) <= (end_day.year, end_day.month):
        if after_day < date(cur_y, cur_m, 1) <= end_day:
            count += 1
        cur_m += 1
        if cur_m > 12:
            cur_y += 1
            cur_m = 1
    return count


def estimate_native_fixed_costs_for_dates(
    start_day: date,
    end_day: date,
    native_fixed_costs: list[dict[str, Any]],
    *,
    resource: str = "electricity",
    resolve_entity_amount: Any = None,
) -> float:
    """Estimate total native HA 2027.1+ fixed costs across [start_day, end_day] inclusive."""
    if end_day < start_day or not native_fixed_costs:
        return 0.0
    total = 0.0
    for item in native_fixed_costs:
        if str(item.get("resource") or "") != resource:
            continue
        amount = _resolve_fixed_cost_amount(item, resolve_entity_amount)
        if amount is None:
            continue
        period = str(item.get("period") or "month")
        total += _estimate_single_native_fixed_cost(start_day, end_day, period, amount)
    return round(total, 2)


def resolve_native_fixed_costs_for_window(
    start_day: date,
    end_day: date,
    native_fixed_costs: list[dict[str, Any]],
    *,
    resource: str = "electricity",
    recorded_by_id: dict[str, tuple[float, date | None]] | None = None,
    resolve_entity_amount: Any = None,
    project_remaining: bool = False,
    today: date | None = None,
) -> dict[str, Any]:
    """Resolve HA 2027.1+ native fixed costs using real Recorder stats with hybrid fallback.

    ``recorded_by_id`` maps ``fixed_cost_id -> (recorded_sum, first_positive_day)``.
    Modes:
    - ``recorded``: 100 % from Recorder statistics across the full window.
    - ``partial``: Hybrid of real Recorder statistics plus estimated uncovered/remaining periods.
    - ``estimated``: Pure estimate (e.g. sensor not yet created, no charges recorded, HA <= 2026.12).
    - ``none``: No matching fixed cost configured or total is 0.
    """
    matching = [
        item for item in (native_fixed_costs or []) if str(item.get("resource") or "") == resource
    ]
    if end_day < start_day or not matching:
        return {"amount": 0.0, "mode": "none", "recorded_amount": 0.0, "estimated_amount": 0.0}

    recorded_map = recorded_by_id or {}
    recorded_total = 0.0
    estimated_total = 0.0
    any_recorded = False
    any_estimated = False

    for item in matching:
        fc_id = str(item.get("id") or "")
        period = str(item.get("period") or "month")
        amount = _resolve_fixed_cost_amount(item, resolve_entity_amount)
        rec_info = recorded_map.get(fc_id)
        rec_sum = float(rec_info[0]) if rec_info else 0.0
        first_day = rec_info[1] if rec_info else None

        if rec_info is not None and first_day is not None:
            recorded_total += rec_sum
            any_recorded = True

            # Align first covered day to its billing period start so a sensor created
            # mid-month/mid-year does not double-count the current period already charged.
            covered_start = _period_start_date(first_day, period)
            if covered_start > start_day and amount is not None:
                earlier_end = min(end_day, date.fromordinal(covered_start.toordinal() - 1))
                est_earlier = _estimate_single_native_fixed_cost(
                    start_day, earlier_end, period, amount
                )
                if est_earlier > 0:
                    estimated_total += est_earlier
                    any_estimated = True

            if project_remaining and today is not None and today < end_day and amount is not None:
                remaining_periods = _count_future_period_starts(today, end_day, period)
                if remaining_periods > 0:
                    estimated_total += amount * remaining_periods
                    any_estimated = True
        elif amount is not None:
            est_full = _estimate_single_native_fixed_cost(start_day, end_day, period, amount)
            if est_full > 0:
                estimated_total += est_full
                any_estimated = True

    total = round(recorded_total + estimated_total, 2)
    if any_recorded and any_estimated:
        mode = "partial"
    elif any_recorded:
        mode = "recorded"
    elif total > 0 or any_estimated:
        mode = "estimated"
    else:
        mode = "none"

    return {
        "amount": total,
        "mode": mode,
        "recorded_amount": round(recorded_total, 2),
        "estimated_amount": round(estimated_total, 2),
    }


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
    native_fixed_cost_amount: float = 0.0,
    native_fixed_cost_mode: str | None = None,
    price_source: str = "none",
    currency: str = "EUR",
    baseline_device_deltas_kwh: dict[str, dict[float, float]] | None = None,
    period_days: float | None = None,
    baseline_days: float | None = None,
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
    baseline_map = baseline_device_deltas_kwh or {}
    eff_base_days = float(baseline_days) if baseline_days is not None and baseline_days > 0 else 0.0
    eff_period_days_hint = float(period_days) if period_days is not None and period_days > 0 else 0.0

    for stat_id, deltas in device_deltas_kwh.items():
        dev_kwh = 0.0
        dev_cost = 0.0
        total_hours = 0
        active_hours = 0
        night_hours = 0
        night_active_hours = 0
        night_kwh_sum = 0.0
        peak_kwh = 0.0
        monthly_map: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
        for ts, delta in deltas.items():
            if delta < 0:
                continue
            local_dt = to_local(datetime.fromtimestamp(ts, tz=timezone.utc))
            total_hours += 1
            if delta > 0.0005:
                active_hours += 1
            if delta > peak_kwh:
                peak_kwh = delta
            if 2 <= local_dt.hour < 5:
                night_hours += 1
                night_kwh_sum += delta
                if delta > 0.0005:
                    night_active_hours += 1
            if delta <= 0:
                continue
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
        avg_unit_price = (dev_cost / dev_kwh) if dev_kwh > 0 else (eff_flat or 0.0)

        # Determine effective number of days for trend & yearly projection
        eff_days = eff_period_days_hint
        if eff_days <= 0 and min_day and max_day:
            eff_days = float((max_day - min_day).days + 1)

        yearly_est_cost = round((dev_cost / eff_days) * 365.0, 2) if eff_days >= 3 and dev_cost > 0 else None

        # Level 1: Trend vs. previous 90-day baseline (self-comparison, no device label needed)
        trend_pct: float | None = None
        trend_monthly_delta_cost: float | None = None
        if eff_base_days >= 14 and eff_days >= 3 and stat_id in baseline_map:
            base_kwh = sum(v for v in baseline_map[stat_id].values() if v > 0)
            if base_kwh >= 0.05:
                cur_daily = dev_kwh / eff_days
                base_daily = base_kwh / eff_base_days
                if base_daily > 0:
                    trend_pct = round(((cur_daily - base_daily) / base_daily) * 100.0, 1)
                    trend_monthly_delta_cost = round((cur_daily - base_daily) * 30.0 * avg_unit_price, 2)

        # Level 2: Behavior pattern from hourly load profile (no guessing from names)
        pattern: str | None = None
        night_standby_yearly_cost: float | None = None
        if total_hours >= 24 and dev_kwh >= 0.05:
            active_ratio = active_hours / total_hours
            if active_ratio >= 0.90:
                pattern = "always_on"
            elif night_hours >= 12:
                avg_night_kwh = night_kwh_sum / night_hours
                night_active_ratio = night_active_hours / night_hours
                if (
                    night_active_ratio >= 0.70
                    and 0.001 <= avg_night_kwh <= 0.025
                    and peak_kwh >= 0.03
                ):
                    pattern = "night_standby"
                    night_standby_yearly_cost = round(avg_night_kwh * 24.0 * 365.0 * avg_unit_price, 2)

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
                "yearly_est_cost": yearly_est_cost,
                "trend_pct": trend_pct,
                "trend_monthly_delta_cost": trend_monthly_delta_cost,
                "pattern": pattern,
                "night_standby_yearly_cost": night_standby_yearly_cost,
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

    always_on_rows = [r for r in devices_out if r.get("pattern") == "always_on"]
    always_on_yearly_cost = round(
        sum(float(r.get("yearly_est_cost") or 0.0) for r in always_on_rows), 2
    )
    night_standby_devices = sorted(
        [
            {
                "statistic_id": r["statistic_id"],
                "yearly_cost": float(r.get("night_standby_yearly_cost") or 0.0),
            }
            for r in devices_out
            if r.get("pattern") == "night_standby" and (r.get("night_standby_yearly_cost") or 0.0) >= 1.0
        ],
        key=lambda x: x["yearly_cost"],
        reverse=True,
    )[:5]
    trend_alerts = sorted(
        [
            {
                "statistic_id": r["statistic_id"],
                "trend_pct": float(r["trend_pct"]),
                "monthly_delta_cost": float(r["trend_monthly_delta_cost"]),
            }
            for r in devices_out
            if r.get("trend_pct") is not None
            and r.get("trend_monthly_delta_cost") is not None
            and float(r["trend_pct"]) >= 25.0
            and float(r["trend_monthly_delta_cost"]) >= 1.0
        ],
        key=lambda x: x["monthly_delta_cost"],
        reverse=True,
    )[:5]

    has_recorded_bf = recorded_base_fee_cost is not None and recorded_base_fee_cost > 0
    # Respect an explicit 0.00 EUR native HA fixed cost when mode indicates active coverage.
    has_native_bf = (
        native_fixed_cost_mode in ("recorded", "partial", "estimated")
        or (native_fixed_cost_amount is not None and float(native_fixed_cost_amount) > 0)
    )
    est_toolbox_bf = (
        _estimate_base_fee_for_dates(min_day, max_day, base_fee_configs)
        if min_day and max_day
        else 0.0
    )
    has_toolbox_bf = est_toolbox_bf > 0

    # Never double-count base fees: prefer recorded sensor > HA native fixed_costs > Toolbox config estimate
    if has_recorded_bf:
        base_fee_cost = float(recorded_base_fee_cost)
        base_fee_source = "recorded_sensor"
        effective_native_mode = None
        native_fixed_cost_overlap = has_native_bf
    elif has_native_bf:
        base_fee_cost = float(native_fixed_cost_amount or 0.0)
        base_fee_source = "ha_native"
        effective_native_mode = native_fixed_cost_mode or "estimated"
        native_fixed_cost_overlap = has_toolbox_bf
    elif has_toolbox_bf:
        base_fee_cost = est_toolbox_bf
        base_fee_source = "toolbox_config"
        effective_native_mode = None
        native_fixed_cost_overlap = False
    else:
        base_fee_cost = 0.0
        base_fee_source = "none"
        effective_native_mode = None
        native_fixed_cost_overlap = False

    return {
        "currency": currency,
        "uses_profile_prices": bool(eff_periods),
        "price_source": resolved_source,
        "flat_price": round(eff_flat, 4) if eff_flat is not None else None,
        "grid_kwh": round(grid_kwh, 3),
        "grid_cost": round(grid_cost, 2),
        "base_fee_cost": round(base_fee_cost, 2),
        "base_fee_source": base_fee_source,
        "native_fixed_cost_mode": effective_native_mode,
        "native_fixed_cost_overlap": native_fixed_cost_overlap,
        "total_cost": round(grid_cost + base_fee_cost, 2),
        "devices_total_kwh": round(devices_total_kwh, 3),
        "devices_total_cost": round(devices_total_cost, 2),
        "devices": devices_out,
        "insights": {
            "always_on_count": len(always_on_rows),
            "always_on_yearly_cost": always_on_yearly_cost,
            "night_standby_devices": night_standby_devices,
            "trend_alerts": trend_alerts,
        },
    }
