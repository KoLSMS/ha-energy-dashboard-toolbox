"""Pure helpers for device replacement and PV/battery payback calculations."""

from __future__ import annotations

from typing import Any


def compute_device_replacement_payback(
    *,
    current_yearly_kwh: float,
    unit_price: float,
    purchase_price: float,
    new_yearly_kwh: float,
) -> dict[str, Any]:
    """Compute annual savings, payback duration, and 5/10-year net balance for replacing a device."""
    cur_kwh = max(0.0, float(current_yearly_kwh or 0.0))
    new_kwh = max(0.0, float(new_yearly_kwh or 0.0))
    price = max(0.0, float(unit_price or 0.0))
    buy = max(0.0, float(purchase_price or 0.0))

    cur_cost = cur_kwh * price
    new_cost = new_kwh * price
    saved_kwh = cur_kwh - new_kwh
    annual_savings = cur_cost - new_cost

    if annual_savings > 0.01 and buy > 0:
        payback_years: float | None = buy / annual_savings
        payback_months: int | None = int(round(payback_years * 12.0))
        if payback_years <= 5.0:
            verdict = "fast"
        elif payback_years <= 10.0:
            verdict = "reasonable"
        else:
            verdict = "slow"
    elif annual_savings > 0.01 and buy == 0:
        payback_years = 0.0
        payback_months = 0
        verdict = "fast"
    else:
        payback_years = None
        payback_months = None
        verdict = "none"

    net_5y = (annual_savings * 5.0) - buy
    net_10y = (annual_savings * 10.0) - buy

    return {
        "current_yearly_kwh": round(cur_kwh, 2),
        "new_yearly_kwh": round(new_kwh, 2),
        "saved_yearly_kwh": round(saved_kwh, 2),
        "current_yearly_cost": round(cur_cost, 2),
        "new_yearly_cost": round(new_cost, 2),
        "annual_savings": round(annual_savings, 2),
        "purchase_price": round(buy, 2),
        "payback_years": round(payback_years, 2) if payback_years is not None else None,
        "payback_months": payback_months,
        "net_5y": round(net_5y, 2),
        "net_10y": round(net_10y, 2),
        "verdict": verdict,
    }


def compute_pv_battery_payback(
    *,
    solar_kwh: float,
    grid_to_kwh: float,
    grid_from_kwh: float,
    battery_charge_kwh: float,
    battery_discharge_kwh: float,
    unit_price: float,
    feed_in_tariff: float,
    investment_cost: float,
    subsidy: float = 0.0,
    months_covered: float = 12.0,
) -> dict[str, Any]:
    """Compute PV/battery self-consumption, autarky, battery losses, and remaining payback time."""
    sol = max(0.0, float(solar_kwh or 0.0))
    exp = max(0.0, float(grid_to_kwh or 0.0))
    imp = max(0.0, float(grid_from_kwh or 0.0))
    b_in = max(0.0, float(battery_charge_kwh or 0.0))
    b_out = max(0.0, float(battery_discharge_kwh or 0.0))
    price = max(0.0, float(unit_price or 0.0))
    fit = max(0.0, float(feed_in_tariff or 0.0))
    net_inv = max(0.0, float(investment_cost or 0.0) - max(0.0, float(subsidy or 0.0)))
    months = max(0.01, float(months_covered or 12.0))

    self_consumed_kwh = max(0.0, sol - exp)
    total_consumption_kwh = imp + self_consumed_kwh

    self_consumption_pct = (self_consumed_kwh / sol) * 100.0 if sol > 0.01 else 0.0
    autarky_pct = (self_consumed_kwh / total_consumption_kwh) * 100.0 if total_consumption_kwh > 0.01 else 0.0

    saved_grid_cost = self_consumed_kwh * price
    feed_in_revenue = exp * fit
    total_savings = saved_grid_cost + feed_in_revenue
    annualized_savings = (total_savings / months) * 12.0

    battery_loss_kwh = max(0.0, b_in - b_out) if b_in > 0 else 0.0
    battery_efficiency_pct = min(100.0, (b_out / b_in) * 100.0) if b_in > 0.01 else None
    battery_loss_cost = battery_loss_kwh * price

    if net_inv > 0:
        amortized_pct = min(100.0, (total_savings / net_inv) * 100.0)
        remaining = max(0.0, net_inv - total_savings)
        remaining_years = (remaining / annualized_savings) if annualized_savings > 0.01 else None
    else:
        amortized_pct = 0.0
        remaining = 0.0
        remaining_years = None

    return {
        "solar_kwh": round(sol, 2),
        "grid_to_kwh": round(exp, 2),
        "grid_from_kwh": round(imp, 2),
        "self_consumed_kwh": round(self_consumed_kwh, 2),
        "total_consumption_kwh": round(total_consumption_kwh, 2),
        "self_consumption_pct": round(self_consumption_pct, 1),
        "autarky_pct": round(autarky_pct, 1),
        "saved_grid_cost": round(saved_grid_cost, 2),
        "feed_in_revenue": round(feed_in_revenue, 2),
        "total_savings": round(total_savings, 2),
        "annualized_savings": round(annualized_savings, 2),
        "battery_charge_kwh": round(b_in, 2),
        "battery_discharge_kwh": round(b_out, 2),
        "battery_loss_kwh": round(battery_loss_kwh, 2),
        "battery_loss_cost": round(battery_loss_cost, 2),
        "battery_efficiency_pct": round(battery_efficiency_pct, 1) if battery_efficiency_pct is not None else None,
        "net_investment": round(net_inv, 2),
        "amortized_pct": round(amortized_pct, 1),
        "remaining_investment": round(remaining, 2),
        "remaining_years": round(remaining_years, 1) if remaining_years is not None else None,
        "months_covered": round(months, 1),
    }
