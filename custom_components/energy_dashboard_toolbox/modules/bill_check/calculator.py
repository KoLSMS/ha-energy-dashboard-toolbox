"""Pure calculation helpers for bill reconciliation and prepayment prognosis."""

from __future__ import annotations

from calendar import monthrange
from datetime import date
import math
from typing import Any


def count_billing_months(start_day: date, end_day: date) -> float:
    """Return number of billing months across [start_day, end_day] inclusive."""
    if end_day < start_day:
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
        total += covered_days / days_in_m
        if cur_m == 12:
            cur_y += 1
            cur_m = 1
        else:
            cur_m += 1
    return total


def estimate_base_fee_for_type(
    start_day: date,
    end_day: date,
    energy_type: str,
    fee_configs: list[dict[str, Any]],
) -> float:
    """Estimate total configured base fee for the given energy type across [start_day, end_day]."""
    if end_day < start_day or not fee_configs:
        return 0.0
    total = 0.0
    for cfg in fee_configs:
        if str(cfg.get("energy_type") or "") != energy_type:
            continue
        periods = cfg.get("periods") or []
        if not isinstance(periods, list):
            continue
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


def compute_bill_check(
    *,
    energy_type: str,
    unit: str,
    currency: str,
    start_day: date,
    end_day: date,
    today: date,
    monthly_prepayment: float,
    ha_usage: float,
    ha_energy_cost: float,
    ha_base_fee_cost: float,
    invoice_usage: float | None = None,
    invoice_total: float | None = None,
    invoice_unit_price: float | None = None,
    invoice_base_fee_monthly: float | None = None,
    has_sources: bool = True,
    prior_year_monthly_usage: dict[int, float] | None = None,
) -> dict[str, Any]:
    """Compute prepayment balance, yearly/period projection, and optional invoice diff."""
    if end_day < start_day:
        raise ValueError("End date must not be before start date.")

    period_days = (end_day - start_day).days + 1
    months_count = max(0.01, count_billing_months(start_day, end_day))
    is_complete = today >= end_day
    if today < start_day:
        elapsed_days = 0
    elif is_complete:
        elapsed_days = period_days
    else:
        elapsed_days = (today - start_day).days + 1

    ha_total_cost = max(0.0, ha_energy_cost) + max(0.0, ha_base_fee_cost)
    forecast_method = "actual" if is_complete else "linear"
    if is_complete:
        projected_usage = max(0.0, ha_usage)
        projected_energy_cost = max(0.0, ha_energy_cost)
    elif elapsed_days >= 1:
        scale = period_days / elapsed_days
        if prior_year_monthly_usage:
            valid_months = {
                int(m): float(v)
                for m, v in prior_year_monthly_usage.items()
                if 1 <= int(m) <= 12 and float(v) > 0
            }
            if len(valid_months) >= 6:
                avg_m = sum(valid_months.values()) / len(valid_months)
                total_w = 0.0
                elapsed_w = 0.0
                cur_y, cur_m = start_day.year, start_day.month
                while (cur_y, cur_m) <= (end_day.year, end_day.month):
                    days_in_m = monthrange(cur_y, cur_m)[1]
                    m_first = date(cur_y, cur_m, 1)
                    m_last = date(cur_y, cur_m, days_in_m)
                    eff_start = max(start_day, m_first)
                    eff_end = min(end_day, m_last)
                    w = valid_months.get(cur_m, avg_m)
                    cov_days = (eff_end - eff_start).days + 1
                    total_w += w * (cov_days / days_in_m)
                    if eff_start <= today:
                        el_end = min(today, eff_end)
                        el_days = (el_end - eff_start).days + 1
                        elapsed_w += w * (el_days / days_in_m)
                    if cur_m == 12:
                        cur_y += 1
                        cur_m = 1
                    else:
                        cur_m += 1
                if elapsed_w > 0 and total_w >= elapsed_w:
                    scale = total_w / elapsed_w
                    forecast_method = "seasonal"
        projected_usage = max(0.0, ha_usage) * scale
        projected_energy_cost = max(0.0, ha_energy_cost) * scale
    else:
        projected_usage = 0.0
        projected_energy_cost = 0.0

    projected_total_cost = projected_energy_cost + max(0.0, ha_base_fee_cost)
    prepay = max(0.0, float(monthly_prepayment or 0.0))
    prepayment_total = prepay * months_count
    balance = prepayment_total - projected_total_cost
    recommended_monthly = (
        float(math.ceil(projected_total_cost / months_count))
        if projected_total_cost > 0 and months_count > 0
        else 0.0
    )

    usage_diff: float | None = None
    usage_diff_pct: float | None = None
    cost_diff: float | None = None
    cost_diff_pct: float | None = None
    inv_avg_price: float | None = None
    ha_avg_price: float | None = (ha_energy_cost / ha_usage) if ha_usage > 0 else None
    hint_code = "no_invoice"

    has_inv_usage = invoice_usage is not None and float(invoice_usage) > 0
    has_inv_total = invoice_total is not None and float(invoice_total) > 0
    has_inv_unit = invoice_unit_price is not None and float(invoice_unit_price) >= 0
    has_inv_base = invoice_base_fee_monthly is not None and float(invoice_base_fee_monthly) >= 0

    inv_expected_total: float | None = None
    inv_math_diff: float | None = None
    inv_math_status: str | None = None
    if has_inv_usage and has_inv_unit:
        bf_part = (float(invoice_base_fee_monthly) * months_count) if has_inv_base else 0.0
        inv_expected_total = float(invoice_usage) * float(invoice_unit_price) + bf_part
        if has_inv_total:
            inv_math_diff = float(invoice_total) - inv_expected_total
            inv_math_status = "ok" if abs(inv_math_diff) <= max(2.0, float(invoice_total) * 0.01) else "diff"

    if has_inv_usage:
        inv_u = float(invoice_usage)
        usage_diff = ha_usage - inv_u
        usage_diff_pct = ((ha_usage - inv_u) / inv_u) * 100.0
    if has_inv_total:
        inv_c = float(invoice_total)
        cost_diff = ha_total_cost - inv_c
        cost_diff_pct = ((ha_total_cost - inv_c) / inv_c) * 100.0
        if has_inv_usage and float(invoice_usage) > 0:
            inv_avg_price = inv_c / float(invoice_usage)
        if abs(cost_diff_pct) <= 2.0:
            hint_code = "aligned"
        elif cost_diff < 0 and ha_base_fee_cost <= 0.01:
            hint_code = "missing_base_fee"
        elif cost_diff < 0:
            hint_code = "ha_lower"
        else:
            hint_code = "ha_higher"

    return {
        "energy_type": energy_type,
        "unit": unit,
        "currency": currency,
        "has_sources": has_sources,
        "start": start_day.isoformat(),
        "end": end_day.isoformat(),
        "period_days": period_days,
        "elapsed_days": elapsed_days,
        "months_count": round(months_count, 2),
        "is_complete": is_complete,
        "monthly_prepayment": round(prepay, 2),
        "prepayment_total": round(prepayment_total, 2),
        "ha_usage": round(max(0.0, ha_usage), 2),
        "ha_energy_cost": round(max(0.0, ha_energy_cost), 2),
        "ha_base_fee_cost": round(max(0.0, ha_base_fee_cost), 2),
        "ha_total_cost": round(ha_total_cost, 2),
        "projected_usage": round(projected_usage, 2),
        "projected_total_cost": round(projected_total_cost, 2),
        "forecast_method": forecast_method,
        "balance": round(balance, 2),
        "recommended_monthly": round(recommended_monthly, 2),
        "invoice_usage": round(float(invoice_usage), 2) if has_inv_usage else None,
        "invoice_total": round(float(invoice_total), 2) if has_inv_total else None,
        "invoice_unit_price": round(float(invoice_unit_price), 4) if has_inv_unit else None,
        "invoice_base_fee_monthly": round(float(invoice_base_fee_monthly), 2) if has_inv_base else None,
        "inv_expected_total": round(inv_expected_total, 2) if inv_expected_total is not None else None,
        "inv_math_diff": round(inv_math_diff, 2) if inv_math_diff is not None else None,
        "inv_math_status": inv_math_status,
        "usage_diff": round(usage_diff, 2) if usage_diff is not None else None,
        "usage_diff_pct": round(usage_diff_pct, 1) if usage_diff_pct is not None else None,
        "cost_diff": round(cost_diff, 2) if cost_diff is not None else None,
        "cost_diff_pct": round(cost_diff_pct, 1) if cost_diff_pct is not None else None,
        "inv_avg_price": round(inv_avg_price, 4) if inv_avg_price is not None else None,
        "ha_avg_price": round(ha_avg_price, 4) if ha_avg_price is not None else None,
        "hint_code": hint_code,
    }
