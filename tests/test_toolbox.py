"""Unit tests for the unified core backup manager, detector, planner, and fee calculator."""

from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from custom_components.energy_dashboard_toolbox.const import (
    ANOMALY_NEGATIVE_JUMP,
    ANOMALY_ZERO_DROP,
    BILLING_CYCLE_MONTHLY,
    BOOKING_MODE_PRO_RATA,
    MODULE_SPIKE_CLEANER,
    STRATEGY_REMOVE_SPIKE,
)
from custom_components.energy_dashboard_toolbox.core.backup import (
    create_backup,
    find_newer_overlapping_backups,
    list_backups,
    load_backup,
    mark_backup_reverted,
    prune_backups,
)
from custom_components.energy_dashboard_toolbox.core.models import (
    BackupEntry,
    DetectionConfig,
    StatPoint,
)
from custom_components.energy_dashboard_toolbox.modules.base_fee.fee_calculator import (
    FeePeriod,
    hourly_fee_for,
    hours_in_local_month,
)
from custom_components.energy_dashboard_toolbox.modules.cost_backfill.calculator import (
    compute_cost_backfill,
    find_uncovered_ranges,
    validate_price_periods,
)
from custom_components.energy_dashboard_toolbox.modules.cost_backfill.periods import PricePeriod
from custom_components.energy_dashboard_toolbox.modules.data_repair.tools import (
    detect_and_plan_gaps,
    plan_factor_scale,
    plan_time_shift,
)
from custom_components.energy_dashboard_toolbox.modules.bill_check.calculator import (
    compute_bill_check,
)
from custom_components.energy_dashboard_toolbox.modules.tariff_sim.calculator import (
    simulate_tariff,
)
from custom_components.energy_dashboard_toolbox.modules.device_costs.calculator import (
    compute_device_costs,
    sum_net_deltas,
)
from custom_components.energy_dashboard_toolbox.modules.meter_reading.reconciler import (
    MODE_SINGLE,
    MODE_SPREAD,
    REF_STATE,
    plan_meter_reading_correction,
)
from custom_components.energy_dashboard_toolbox.modules.meter_replace.merger import (
    plan_meter_merge,
)
from custom_components.energy_dashboard_toolbox.modules.overtracking.analyzer import (
    find_overtracking_hours,
)
from custom_components.energy_dashboard_toolbox.modules.payback.calculator import (
    compute_device_replacement_payback,
    compute_pv_battery_payback,
)
from custom_components.energy_dashboard_toolbox.modules.spike_cleaner.detector import (
    detect_anomalies,
)
from custom_components.energy_dashboard_toolbox.modules.spike_cleaner.planner import (
    build_fix_plan,
    simulate_sum_propagation,
)


def test_backup_lifecycle(tmp_path: Path) -> None:
    entry = BackupEntry(
        statistic_id="sensor.grid_energy",
        table="statistics",
        unit_of_measurement="kWh",
        start_ts=1700000000.0,
        old_state=100.0,
        new_state=10.0,
        old_sum=100.0,
        applied_adjustment=-90.0,
        state_updated=True,
    )
    t1 = datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc)
    rec1 = create_backup(
        tmp_path,
        module=MODULE_SPIKE_CLEANER,
        strategy=STRATEGY_REMOVE_SPIKE,
        update_state=True,
        entries=[entry],
        now=t1,
    )
    assert load_backup(tmp_path, rec1.backup_id).module == MODULE_SPIKE_CLEANER

    t2 = datetime(2026, 12, 2, 10, 0, tzinfo=timezone.utc)
    rec2 = create_backup(
        tmp_path,
        module=MODULE_SPIKE_CLEANER,
        strategy=STRATEGY_REMOVE_SPIKE,
        update_state=False,
        entries=[entry],
        now=t2,
    )
    assert find_newer_overlapping_backups(tmp_path, rec1) == [rec2.backup_id]
    mark_backup_reverted(tmp_path, rec2.backup_id, now=t2)
    assert find_newer_overlapping_backups(tmp_path, rec1) == []
    assert len(list_backups(tmp_path)) == 2
    assert len(prune_backups(tmp_path, max_count=1, max_age_days=90, now=t2)) == 1


def test_detect_and_plan_zero_drop_and_negative_jump() -> None:
    base = 1700000000.0
    points = [
        StatPoint(base, 10.0, 10.0),
        StatPoint(base + 3600, 0.0, 10.0),
        StatPoint(base + 7200, 11.0, 11.0),
        StatPoint(base + 10800, 2.0, 2.0),
    ]
    anomalies = detect_anomalies("sensor.plug", points, DetectionConfig(), unit_of_measurement="kWh")
    types = [a.anomaly_type for a in anomalies]
    assert ANOMALY_ZERO_DROP in types
    assert ANOMALY_NEGATIVE_JUMP in types

    plan = build_fix_plan(anomalies, {"sensor.plug": points}, strategy=STRATEGY_REMOVE_SPIKE)
    sim = simulate_sum_propagation(points, plan)
    assert sim[-1].sum >= sim[0].sum


def test_fee_calculator_dst_pro_rata() -> None:
    tz = ZoneInfo("Europe/Berlin")
    period = FeePeriod(
        start=date(2026, 3, 1),
        end=date(2026, 3, 31),
        monthly_fee=12.0,
        billing_cycle=BILLING_CYCLE_MONTHLY,
    )
    hours_march = hours_in_local_month(2026, 3, str(tz), tz)
    assert hours_march == 743  # DST spring-forward month in Europe/Berlin
    fee = hourly_fee_for(
        datetime(2026, 3, 15, 12, 0, tzinfo=timezone.utc),
        [period],
        tz,
        BOOKING_MODE_PRO_RATA,
    )
    assert fee is not None
    assert round(fee * hours_march, 6) == 12.0


def test_price_period_off_peak_overnight() -> None:
    p = PricePeriod(
        start=date(2026, 1, 1),
        end=None,
        price=0.35,
        off_peak_price=0.22,
        off_peak_start="22:00",
        off_peak_end="06:00",
    )
    assert p.price_for_hour(datetime(2026, 6, 1, 23, 0)) == (0.22, True)
    assert p.price_for_hour(datetime(2026, 6, 1, 14, 0)) == (0.35, False)


def test_find_overtracking_hours_timing_shift() -> None:
    t0 = 1700000000.0
    t1 = t0 + 3600.0
    items = find_overtracking_hours(
        grid_deltas_by_id={"sensor.grid": {t0: 0.600, t1: 0.500}},
        grid_units_by_id={"sensor.grid": "kWh"},
        device_deltas_by_id={
            "sensor.dishwasher": {t0: 490.0, t1: 100.0},
            "sensor.fridge": {t0: 136.0, t1: 100.0},
        },
        device_units_by_id={"sensor.dishwasher": "Wh", "sensor.fridge": "Wh"},
        primary_grid_id="sensor.grid",
    )
    assert len(items) == 1
    assert round(items[0].over_kwh, 3) == 0.026
    assert items[0].likely_timing_shift is True
    assert items[0].top_device_id == "sensor.dishwasher"


def test_compute_cost_backfill_ht_nt_and_selected_months() -> None:
    p = PricePeriod(
        start=date(2026, 1, 1),
        end=None,
        price=0.40,
        off_peak_price=0.20,
        off_peak_start="22:00",
        off_peak_end="06:00",
    )
    validate_price_periods([p])

    t0 = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc)
    t1 = datetime(2026, 1, 10, 13, 0, tzinfo=timezone.utc)  # HT: 2 kWh * 0.40 = 0.80
    t2 = datetime(2026, 1, 10, 23, 0, tzinfo=timezone.utc)  # NT: 3 kWh * 0.20 = 0.60
    t3 = datetime(2026, 2, 5, 10, 0, tzinfo=timezone.utc)   # HT Feb: 5 kWh * 0.40 = 2.00
    cutoff = datetime(2026, 3, 1, 0, 0, tzinfo=timezone.utc)

    res_all = compute_cost_backfill(
        source_statistic="sensor.grid_kwh",
        cost_statistic="sensor.grid_cost",
        energy_sums=[(t0, 0.0), (t1, 2.0), (t2, 5.0), (t3, 10.0)],
        existing_cost_sums=[],
        periods=[p],
        cutoff=cutoff,
        to_local=lambda dt: dt,
        dry_run=True,
        unit="kWh",
        currency="EUR",
    )
    assert round(res_all.new_cost, 2) == 3.40
    assert [m.month for m in res_all.monthly] == ["2026-01", "2026-02"]

    res_jan = compute_cost_backfill(
        source_statistic="sensor.grid_kwh",
        cost_statistic="sensor.grid_cost",
        energy_sums=[(t0, 0.0), (t1, 2.0), (t2, 5.0), (t3, 10.0)],
        existing_cost_sums=[],
        periods=[p],
        cutoff=cutoff,
        to_local=lambda dt: dt,
        dry_run=True,
        selected_months={"2026-01"},
        unit="kWh",
        currency="EUR",
    )
    assert round(res_jan.new_cost, 2) == 1.40
    assert res_jan.hours == 2

    gaps = find_uncovered_ranges(
        date(2025, 12, 1),
        date(2026, 2, 1),
        [p],
    )
    assert gaps == [(date(2025, 12, 1), date(2025, 12, 31))]

    # start_bound excludes January hours when fixing only February
    res_fix_feb = compute_cost_backfill(
        source_statistic="sensor.grid_kwh",
        cost_statistic="sensor.grid_cost",
        energy_sums=[(t0, 0.0), (t1, 2.0), (t2, 5.0), (t3, 10.0)],
        existing_cost_sums=[],
        periods=[p],
        cutoff=cutoff,
        start_bound=datetime(2026, 2, 1, 0, 0, tzinfo=timezone.utc),
        to_local=lambda dt: dt,
        dry_run=True,
        unit="kWh",
        currency="EUR",
    )
    assert round(res_fix_feb.new_cost, 2) == 2.00
    assert res_fix_feb.hours == 1


def test_compute_device_costs_with_base_fee() -> None:
    t0 = datetime(2026, 1, 10, 10, 0, tzinfo=timezone.utc).timestamp()
    t1 = datetime(2026, 1, 10, 14, 0, tzinfo=timezone.utc).timestamp()
    report = compute_device_costs(
        grid_deltas_kwh={t0: 10.0, t1: 5.0},
        device_deltas_kwh={
            "sensor.dryer": {t0: 6.0},
            "sensor.fridge": {t1: 2.0},
        },
        price_periods=[PricePeriod(start=date(2026, 1, 1), end=None, price=0.40)],
        flat_price=None,
        base_fee_configs=[
            {
                "energy_type": "electricity",
                "periods": [{"start": "2026-01-01", "end": None, "fee": 31.0, "billing_cycle": "monthly"}],
            }
        ],
        to_local=lambda dt: dt,
        currency="EUR",
    )
    assert report["grid_kwh"] == 15.0
    assert report["grid_cost"] == 6.0
    assert report["base_fee_cost"] == 1.0  # 1 covered day out of 31 in Jan
    assert report["total_cost"] == 7.0
    assert report["devices_total_kwh"] == 8.0
    assert report["devices_total_cost"] == 3.2
    assert report["devices"][0]["statistic_id"] == "sensor.dryer"
    assert report["devices"][0]["share_pct"] == 75.0


def test_plan_meter_merge_gap_and_unit_conversion() -> None:
    t0 = 1700000000.0
    plan = plan_meter_merge(
        old_statistic_id="sensor.old_plug",
        new_statistic_id="sensor.new_plug",
        old_unit="Wh",
        new_unit="kWh",
        old_points=[
            StatPoint(t0, 1000.0, 1000.0),
            StatPoint(t0 + 3600.0, 2500.0, 2500.0),
        ],
        new_points=[
            StatPoint(t0 + 3 * 3600.0, 0.0, 0.0),
            StatPoint(t0 + 4 * 3600.0, 1.2, 1.2),
        ],
    )
    assert len(plan.copied_rows) == 2
    assert plan.copied_rows[-1][1] == 2.5
    assert plan.gap_hours == 1.0
    assert plan.overlap_hours == 0
    assert plan.offset == 2.5
    assert plan.shifted_rows[0][1] == 2.5
    assert plan.shifted_rows[1][1] == 3.7


def test_sum_net_deltas_handles_drop_and_correction() -> None:
    # Series: 100 -> 102 -> 0 -> 103 -> 105 (deltas: +2, -102, +103, +2)
    assert sum_net_deltas({1.0: 2.0, 2.0: -102.0, 3.0: 103.0, 4.0: 2.0}) == 5.0
    # Series: 100 -> 7102 -> 103 -> 105 (spike + downward correction)
    assert sum_net_deltas({1.0: 7002.0, 2.0: -6999.0, 3.0: 2.0}) == 5.0


def test_compute_device_costs_insights_and_trends() -> None:
    base_ts = datetime(2026, 2, 1, 0, 0, tzinfo=timezone.utc).timestamp()
    # 48 hours of steady load -> always_on + rising trend vs. 90-day baseline
    router_deltas = {base_ts + i * 3600.0: 0.05 for i in range(48)}
    # 48 hours with low night standby (02:00-04:00) and daytime peak
    tv_deltas = {}
    for i in range(48):
        h = i % 24
        tv_deltas[base_ts + i * 3600.0] = 0.01 if 2 <= h < 5 else (0.20 if h == 20 else 0.0)
    report = compute_device_costs(
        grid_deltas_kwh=router_deltas,
        device_deltas_kwh={"sensor.router": router_deltas, "sensor.tv": tv_deltas},
        price_periods=[],
        flat_price=0.40,
        base_fee_configs=[],
        to_local=lambda dt: dt,
        currency="EUR",
        baseline_device_deltas_kwh={"sensor.router": {base_ts - 86400.0: 45.0}},  # 0.5 kWh/day vs 1.2 kWh/day
        period_days=2.0,  # kept < 3 only for edge guard test -> test with 10 days below
        baseline_days=90.0,
    )
    by_id = {d["statistic_id"]: d for d in report["devices"]}
    assert by_id["sensor.router"]["pattern"] == "always_on"
    assert by_id["sensor.tv"]["pattern"] is None  # only 6 night hours < 12 threshold

    report2 = compute_device_costs(
        grid_deltas_kwh=router_deltas,
        device_deltas_kwh={"sensor.router": router_deltas},
        price_periods=[],
        flat_price=0.40,
        base_fee_configs=[],
        to_local=lambda dt: dt,
        currency="EUR",
        baseline_device_deltas_kwh={"sensor.router": {base_ts - 86400.0: 10.0}},
        period_days=3.0,
        baseline_days=90.0,
    )
    r_dev = report2["devices"][0]
    assert r_dev["trend_pct"] is not None and r_dev["trend_pct"] > 500.0
    assert report2["insights"]["always_on_count"] == 1
    assert len(report2["insights"]["trend_alerts"]) == 1


def test_compute_bill_check_prognosis_and_invoice() -> None:
    res = compute_bill_check(
        energy_type="electricity",
        unit="kWh",
        currency="EUR",
        start_day=date(2026, 1, 1),
        end_day=date(2026, 12, 31),
        today=date(2026, 6, 30),  # 181 of 365 days elapsed
        monthly_prepayment=85.0,
        ha_usage=1500.0,
        ha_energy_cost=450.0,
        ha_base_fee_cost=120.0,
        invoice_usage=None,
        invoice_total=None,
    )
    assert res["prepayment_total"] == 1020.0
    assert res["projected_total_cost"] > 1000.0
    assert res["recommended_monthly"] > 0

    inv = compute_bill_check(
        energy_type="gas",
        unit="m³",
        currency="EUR",
        start_day=date(2025, 1, 1),
        end_day=date(2025, 12, 31),
        today=date(2026, 1, 10),
        monthly_prepayment=100.0,
        ha_usage=1000.0,
        ha_energy_cost=900.0,
        ha_base_fee_cost=180.0,
        invoice_usage=1010.0,
        invoice_total=1090.0,
    )
    assert inv["is_complete"] is True
    assert inv["balance"] == 120.0  # 1200 prepaid - 1080 total = +120 credit
    assert inv["hint_code"] == "aligned"

    checked = compute_bill_check(
        energy_type="electricity",
        unit="kWh",
        currency="EUR",
        start_day=date(2025, 1, 1),
        end_day=date(2025, 12, 31),
        today=date(2026, 1, 10),
        monthly_prepayment=90.0,
        ha_usage=2000.0,
        ha_energy_cost=600.0,
        ha_base_fee_cost=180.0,
        invoice_usage=2000.0,
        invoice_total=850.0,  # should be 2000*0.30 + 12*15 = 780 -> diff +70
        invoice_unit_price=0.30,
        invoice_base_fee_monthly=15.0,
    )
    assert checked["inv_expected_total"] == 780.0
    assert checked["inv_math_diff"] == 70.0
    assert checked["inv_math_status"] == "diff"


def test_simulate_tariff_flat_and_ht_nt() -> None:
    t_day = datetime(2026, 3, 1, 14, 0, tzinfo=timezone.utc).timestamp()
    t_night = datetime(2026, 3, 1, 23, 0, tzinfo=timezone.utc).timestamp()
    res = simulate_tariff(
        energy_type="electricity",
        unit="kWh",
        currency="EUR",
        hourly_usage={t_day: 100.0, t_night: 100.0},
        hourly_current_cost={t_day: 35.0, t_night: 35.0},
        to_local=lambda dt: dt,
        period_months=1.0,
        current_base_fee_cost=15.0,
        current_total_cost_override=85.0,
        alt_unit_price=0.32,
        alt_base_fee_monthly=10.0,
        alt_off_peak_price=0.20,
        alt_off_peak_start=22,
        alt_off_peak_end=6,
    )
    assert res["peak_usage"] == 100.0
    assert res["off_peak_usage"] == 100.0
    assert res["alt_energy_cost"] == 52.0
    assert res["alt_base_fee_cost"] == 10.0
    assert res["alt_total_cost"] == 62.0
    assert res["diff"] == -23.0  # saves 23 EUR/month
    assert res["yearly_diff"] == -276.0


def test_plan_meter_reading_single_and_spread() -> None:
    t0 = 1700000000.0
    points = [
        StatPoint(t0, 100.0, 50.0),
        StatPoint(t0 + 3600.0, 101.0, 51.0),
        StatPoint(t0 + 7200.0, 102.0, 52.0),
    ]
    single = plan_meter_reading_correction(
        statistic_id="sensor.grid_kwh",
        unit="kWh",
        points=points,
        reading_value=112.0,
        reading_ts=t0 + 7200.0,
        mode=MODE_SINGLE,
        reference_mode=REF_STATE,
    )
    assert single.reference_used == "state"
    assert single.diff == 10.0
    assert single.adjustments == [(t0 + 7200.0, 10.0)]

    spread = plan_meter_reading_correction(
        statistic_id="sensor.grid_kwh",
        unit="kWh",
        points=points,
        reading_value=112.0,
        reading_ts=t0 + 7200.0,
        mode=MODE_SPREAD,
        spread_start_ts=t0,
        reference_mode=REF_STATE,
    )
    assert spread.hours_count == 3
    assert round(sum(d for _, d in spread.adjustments), 6) == 10.0

    # Fallback to sum when state is None
    no_state = [StatPoint(t0, None, 40.0)]
    fb = plan_meter_reading_correction(
        statistic_id="sensor.water_m3",
        unit="m³",
        points=no_state,
        reading_value=40.0,
        reading_ts=t0,
        mode=MODE_SINGLE,
        reference_mode=REF_STATE,
    )
    assert fb.reference_used == "sum"
    assert fb.diff == 0.0
    assert fb.adjustments == []


def test_simulate_tariff_term_and_bonus() -> None:
    t_day = datetime(2026, 3, 1, 14, 0, tzinfo=timezone.utc).timestamp()
    res = simulate_tariff(
        energy_type="electricity",
        unit="kWh",
        currency="EUR",
        hourly_usage={t_day: 2400.0},
        hourly_current_cost={t_day: 800.0},
        to_local=lambda dt: dt,
        period_months=12.0,
        current_base_fee_cost=120.0,
        current_total_cost_override=920.0,
        alt_unit_price=0.30,
        alt_base_fee_monthly=12.0,
        alt_bonus=240.0,
        term_months=24,
    )
    # 2400 * 0.30 = 720 + 144 base fee = 864; bonus prorated 12/24 * 240 = 120 -> eff 744
    assert res["alt_total_cost"] == 864.0
    assert res["alt_bonus_prorated"] == 120.0
    assert res["alt_effective_total_cost"] == 744.0
    assert res["alt_effective_monthly"] == 62.0
    assert res["diff"] == -176.0


def test_simulate_tariff_cancels_negative_cost_corrections() -> None:
    t1 = datetime(2026, 7, 10, 10, 0, tzinfo=timezone.utc).timestamp()
    t2 = datetime(2026, 7, 10, 11, 0, tzinfo=timezone.utc).timestamp()
    res = simulate_tariff(
        energy_type="electricity",
        unit="kWh",
        currency="EUR",
        hourly_usage={t1: 2.0, t2: 2.0},
        hourly_current_cost={t1: 3400.60, t2: -3399.40},  # spike + correction = net 1.20
        to_local=lambda dt: dt,
        period_months=1.0,
        current_base_fee_cost=0.0,
        current_total_cost_override=None,
        alt_unit_price=0.30,
        alt_base_fee_monthly=0.0,
    )
    assert res["monthly"][0]["month"] == "2026-07"
    assert res["monthly"][0]["current_cost"] == 1.2
    assert res["current_total_cost"] == 1.2


def test_compute_bill_check_seasonal_vs_linear() -> None:
    # Linear fallback when no prior-year data is provided
    lin = compute_bill_check(
        energy_type="gas",
        unit="m³",
        currency="EUR",
        start_day=date(2026, 1, 1),
        end_day=date(2026, 12, 31),
        today=date(2026, 6, 30),
        monthly_prepayment=100.0,
        ha_usage=600.0,
        ha_energy_cost=600.0,
        ha_base_fee_cost=120.0,
    )
    assert lin["forecast_method"] == "linear"

    # Seasonal weighting using winter-heavy heating profile (12 months)
    prior = {1: 200, 2: 180, 3: 120, 4: 60, 5: 20, 6: 10, 7: 10, 8: 10, 9: 30, 10: 90, 11: 150, 12: 200}
    seas = compute_bill_check(
        energy_type="gas",
        unit="m³",
        currency="EUR",
        start_day=date(2026, 1, 1),
        end_day=date(2026, 12, 31),
        today=date(2026, 6, 30),
        monthly_prepayment=100.0,
        ha_usage=590.0,
        ha_energy_cost=590.0,
        ha_base_fee_cost=120.0,
        prior_year_monthly_usage=prior,
    )
    assert seas["forecast_method"] == "seasonal"
    # First 6 months = 590, full year = 1080 -> projected usage should match ~1080 (not ~1189 linear)
    assert 1070 <= seas["projected_usage"] <= 1095


def test_payback_device_and_pv_battery() -> None:
    dev = compute_device_replacement_payback(
        current_yearly_kwh=400.0,
        unit_price=0.35,
        purchase_price=420.0,
        new_yearly_kwh=100.0,
    )
    assert dev["saved_yearly_kwh"] == 300.0
    assert dev["annual_savings"] == 105.0
    assert dev["payback_years"] == 4.0
    assert dev["verdict"] == "fast"
    assert dev["net_10y"] == 630.0

    pv = compute_pv_battery_payback(
        solar_kwh=5000.0,
        grid_to_kwh=3000.0,
        grid_from_kwh=2000.0,
        battery_charge_kwh=1000.0,
        battery_discharge_kwh=850.0,
        unit_price=0.30,
        feed_in_tariff=0.08,
        investment_cost=12000.0,
        subsidy=2000.0,
        months_covered=12.0,
    )
    assert pv["self_consumed_kwh"] == 2000.0
    assert pv["self_consumption_pct"] == 40.0
    assert pv["autarky_pct"] == 50.0
    assert pv["total_savings"] == 840.0  # 2000*0.30 + 3000*0.08
    assert pv["battery_loss_kwh"] == 150.0
    assert pv["battery_efficiency_pct"] == 85.0
    assert pv["net_investment"] == 10000.0
    assert pv["amortized_pct"] == 8.4


def test_data_repair_gaps_scale_and_shift() -> None:
    t0 = 1700000000.0
    # Gap of 3 missing hours followed by 4.0 kWh catch-up bar (sum 10 -> 14)
    gap_pts = [
        StatPoint(t0, 9.0, 9.0),
        StatPoint(t0 + 3600.0, 10.0, 10.0),
        StatPoint(t0 + 5 * 3600.0, 14.0, 14.0),
    ]
    gaps = detect_and_plan_gaps(gap_pts, min_missing_hours=2, min_catchup_delta=0.1)
    assert len(gaps) == 1
    assert gaps[0].missing_hours == 3
    assert len(gaps[0].inserted_rows) == 3
    assert round(gaps[0].inserted_rows[-1][1], 4) == 13.0

    # Factor scale Wh -> kWh (÷ 1000)
    scale_pts = [
        StatPoint(t0, 1000.0, 1000.0),
        StatPoint(t0 + 3600.0, 2000.0, 2000.0),
        StatPoint(t0 + 7200.0, 3500.0, 3500.0),
    ]
    sc = plan_factor_scale(scale_pts, start_ts=t0 + 3600.0, end_ts=t0 + 7200.0, factor=0.001)
    assert sc["old_total"] == 2500.0
    assert sc["new_total"] == 2.5
    assert sc["hours_count"] == 2

    # Lossless +1h shift
    shift_pts = [
        StatPoint(t0, 10.0, 10.0),
        StatPoint(t0 + 3600.0, 12.0, 12.0),   # +2
        StatPoint(t0 + 7200.0, 13.0, 13.0),   # +1
        StatPoint(t0 + 10800.0, 13.0, 13.0),  # +0
    ]
    sh = plan_time_shift(shift_pts, start_ts=t0 + 3600.0, end_ts=t0 + 10800.0, shift_hours=1)
    assert sh["net_adjustment"] == 0.0
    assert sh["hours_count"] == 3


def test_extract_source_entries_v1_and_gas_devices() -> None:
    from custom_components.energy_dashboard_toolbox.core.energy_sources import (
        extract_source_entries,
    )

    data = {
        "energy_sources": [
            {
                "type": "grid",
                "flow_from": [
                    {
                        "stat_energy_from": "sensor.grid_in",
                        "stat_cost": "sensor.grid_in_cost",
                        "entity_energy_price": "sensor.price",
                        "number_energy_price": None,
                    }
                ],
                "flow_to": [
                    {
                        "stat_energy_to": "sensor.grid_out",
                        "stat_compensation": "sensor.grid_comp",
                        "entity_energy_price": None,
                        "number_energy_price": 0.08,
                    }
                ],
            },
            {"type": "solar", "stat_energy_from": "sensor.pv"},
            {"type": "battery", "stat_energy_from": "sensor.bat_out", "stat_energy_to": "sensor.bat_in"},
            {"type": "gas", "stat_energy_from": "sensor.gas", "stat_cost": "sensor.gas_cost"},
            {"type": "water", "stat_energy_from": "sensor.water", "stat_cost": None},
        ],
        "device_consumption": [{"stat_consumption": "sensor.fridge", "name": "Fridge"}],
        "device_consumption_water": [{"stat_consumption": "sensor.shower"}],
        "device_consumption_gas": [{"stat_consumption": "sensor.boiler"}],
    }
    entries = extract_source_entries(data)
    by_cat = {(e["category"], e["statistic_id"]): e for e in entries}
    assert ("grid_from", "sensor.grid_in") in by_cat
    assert by_cat[("grid_from", "sensor.grid_in")]["entity_energy_price"] == "sensor.price"
    assert by_cat[("grid_to", "sensor.grid_out")]["number_energy_price"] == 0.08
    assert ("solar", "sensor.pv") in by_cat
    assert ("battery", "sensor.bat_out") in by_cat
    assert by_cat[("battery", "sensor.bat_out")]["direction"] == "discharge"
    assert ("battery", "sensor.bat_in") in by_cat
    assert by_cat[("battery", "sensor.bat_in")]["direction"] == "charge"
    assert ("gas", "sensor.gas") in by_cat
    assert ("water", "sensor.water") in by_cat
    assert ("device_consumption", "sensor.fridge") in by_cat
    assert ("device_consumption_water", "sensor.shower") in by_cat
    assert ("device_consumption_gas", "sensor.boiler") in by_cat


def test_extract_source_entries_v2_schema_with_heat() -> None:
    from custom_components.energy_dashboard_toolbox.core.energy_sources import (
        extract_native_fixed_costs,
        extract_source_entries,
    )

    data = {
        "sources": [
            {
                "resource": "electricity",
                "type": "meter",
                "stat_energy_from": "sensor.grid_in",
                "stat_energy_to": "sensor.grid_out",
                "stat_cost": "sensor.grid_cost",
                "entity_energy_price": "sensor.imp_price",
                "number_energy_price": None,
                "stat_compensation": "sensor.grid_comp",
                "entity_energy_price_export": "sensor.exp_price",
                "number_energy_price_export": 0.075,
            },
            {"resource": "electricity", "type": "production", "stat_energy_from": "sensor.pv"},
            {"resource": "electricity", "type": "home", "stat_energy_to": "sensor.whole_home"},
            {
                "resource": "electricity",
                "type": "storage",
                "stat_energy_from_grid": "sensor.bat_from_grid",
                "stat_energy_from_solar": "sensor.bat_from_solar",
                "stat_energy_to_home": "sensor.bat_to_home",
                "stat_energy_to_grid": "sensor.bat_to_grid",
                "stat_soc": "sensor.bat_soc",
            },
            {"resource": "gas", "type": "meter", "stat_energy_from": "sensor.gas", "stat_cost": "sensor.gas_cost"},
            {"resource": "water", "type": "meter", "stat_energy_from": "sensor.water", "stat_cost": None},
            {"resource": "heat", "type": "meter", "stat_energy_from": "sensor.heat", "stat_cost": "sensor.heat_cost"},
        ],
        "devices": [
            {"resource": "electricity", "stat_consumption": "sensor.washer", "name": "Washer"},
            {"resource": "water", "stat_consumption": "sensor.garden"},
            {"resource": "gas", "stat_consumption": "sensor.stove"},
            {"resource": "heat", "stat_consumption": "sensor.radiator"},
        ],
        "fixed_costs": [
            {"id": "fc1", "resource": "electricity", "name": "Grid fee", "number_amount": 15.0, "entity_amount": None, "period": "month"},
            {"id": "fc2", "resource": "heat", "name": "District heat", "number_amount": 40.0, "entity_amount": None, "period": "month"},
        ],
    }

    entries = extract_source_entries(data)
    by_cat = {(e["category"], e["statistic_id"]): e for e in entries}
    assert by_cat[("grid_from", "sensor.grid_in")]["entity_energy_price"] == "sensor.imp_price"
    assert by_cat[("grid_to", "sensor.grid_out")]["entity_energy_price"] == "sensor.exp_price"
    assert by_cat[("grid_to", "sensor.grid_out")]["number_energy_price"] == 0.075
    assert ("solar", "sensor.pv") in by_cat
    assert ("battery", "sensor.bat_from_grid") in by_cat
    assert by_cat[("battery", "sensor.bat_from_grid")]["direction"] == "charge"
    assert ("battery", "sensor.bat_from_solar") in by_cat
    assert by_cat[("battery", "sensor.bat_from_solar")]["direction"] == "charge"
    assert ("battery", "sensor.bat_to_home") in by_cat
    assert by_cat[("battery", "sensor.bat_to_home")]["direction"] == "discharge"
    assert ("battery", "sensor.bat_to_grid") in by_cat
    assert by_cat[("battery", "sensor.bat_to_grid")]["direction"] == "discharge"
    assert ("heat", "sensor.heat") in by_cat
    assert by_cat[("heat", "sensor.heat")]["cost_statistic_id"] == "sensor.heat_cost"
    assert ("device_consumption", "sensor.washer") in by_cat
    assert ("device_consumption_water", "sensor.garden") in by_cat
    assert ("device_consumption_gas", "sensor.stove") in by_cat
    assert ("device_consumption_heat", "sensor.radiator") in by_cat
    # Whole-home meter remains ignored
    all_ids = {e["statistic_id"] for e in entries}
    assert "sensor.whole_home" not in all_ids

    fixed = extract_native_fixed_costs(data)
    assert [(f["id"], f["resource"]) for f in fixed] == [
        ("fc1", "electricity"),
        ("fc2", "heat"),
    ]


def test_unit_to_kwh_heat_units_and_legacy_heat_extraction() -> None:
    from custom_components.energy_dashboard_toolbox.core.energy_sources import (
        extract_source_entries,
    )
    from custom_components.energy_dashboard_toolbox.modules.device_costs.calculator import (
        unit_to_kwh,
    )

    assert unit_to_kwh(1000.0, "Wh") == 1.0
    assert unit_to_kwh(2.5, "kWh") == 2.5
    assert unit_to_kwh(1.0, "MWh") == 1000.0
    assert abs(unit_to_kwh(3.6, "GJ") - 1000.0) < 1e-6
    assert abs(unit_to_kwh(3.6, "MJ") - 1.0) < 1e-6
    assert abs(unit_to_kwh(3600.0, "kJ") - 1.0) < 1e-6
    assert abs(unit_to_kwh(3_600_000.0, "J") - 1.0) < 1e-6

    legacy = {
        "energy_sources": [
            {"type": "heat", "stat_energy_from": "sensor.legacy_heat", "stat_cost": None}
        ],
        "device_consumption_heat": [
            {"stat_consumption": "sensor.legacy_radiator", "name": "Radiator"}
        ],
    }
    entries = extract_source_entries(legacy)
    by_cat = {(e["category"], e["statistic_id"]) for e in entries}
    assert ("heat", "sensor.legacy_heat") in by_cat
    assert ("device_consumption_heat", "sensor.legacy_radiator") in by_cat


def test_base_fee_energy_sensor_gas_unit_and_heat() -> None:
    from unittest.mock import MagicMock

    from homeassistant.components.sensor import SensorDeviceClass
    from homeassistant.const import UnitOfEnergy, UnitOfVolume

    from custom_components.energy_dashboard_toolbox.sensor import BaseFeeEnergySensor

    hass = MagicMock()

    # Default gas -> m³ with device_class=gas
    s_gas_m3 = BaseFeeEnergySensor(
        hass, "entry1", "f1", {"name": "Gas Fee", "energy_type": "gas"}
    )
    assert s_gas_m3.device_class == SensorDeviceClass.GAS
    assert s_gas_m3.native_unit_of_measurement == UnitOfVolume.CUBIC_METERS
    assert s_gas_m3.icon == "mdi:fire"

    # Gas in kWh -> device_class=energy (avoids HA "Unexpected unit of measurement" warning!)
    s_gas_kwh = BaseFeeEnergySensor(
        hass,
        "entry1",
        "f2",
        {"name": "Gas Fee kWh", "energy_type": "gas", "gas_unit": "kWh"},
    )
    assert s_gas_kwh.device_class == SensorDeviceClass.ENERGY
    assert s_gas_kwh.native_unit_of_measurement == UnitOfEnergy.KILO_WATT_HOUR
    assert s_gas_kwh.icon == "mdi:fire"

    # Live reconfiguration m³ -> kWh -> m³ triggers state write only when changed
    s_gas_m3.hass = hass
    s_gas_m3.async_write_ha_state = MagicMock()
    s_gas_m3.apply_unit_config("gas", "kWh")
    assert s_gas_m3.device_class == SensorDeviceClass.ENERGY
    assert s_gas_m3.native_unit_of_measurement == UnitOfEnergy.KILO_WATT_HOUR
    s_gas_m3.async_write_ha_state.assert_called_once()

    s_gas_m3.async_write_ha_state.reset_mock()
    s_gas_m3.apply_unit_config("gas", "kWh")
    s_gas_m3.async_write_ha_state.assert_not_called()

    s_gas_m3.apply_unit_config("gas", "m³")
    assert s_gas_m3.device_class == SensorDeviceClass.GAS
    assert s_gas_m3.native_unit_of_measurement == UnitOfVolume.CUBIC_METERS
    s_gas_m3.async_write_ha_state.assert_called_once()

    # Heat -> device_class=energy, kWh, radiator icon
    s_heat = BaseFeeEnergySensor(
        hass, "entry1", "f3", {"name": "Heat Fee", "energy_type": "heat"}
    )
    assert s_heat.device_class == SensorDeviceClass.ENERGY
    assert s_heat.native_unit_of_measurement == UnitOfEnergy.KILO_WATT_HOUR
    assert s_heat.icon == "mdi:radiator"

    # Electricity & Water unchanged
    s_elec = BaseFeeEnergySensor(
        hass, "entry1", "f4", {"name": "Power Fee", "energy_type": "electricity"}
    )
    assert s_elec.device_class == SensorDeviceClass.ENERGY
    assert s_elec.native_unit_of_measurement == UnitOfEnergy.KILO_WATT_HOUR
    assert s_elec.icon == "mdi:lightning-bolt-outline"

    s_water = BaseFeeEnergySensor(
        hass, "entry1", "f5", {"name": "Water Fee", "energy_type": "water"}
    )
    assert s_water.device_class == SensorDeviceClass.WATER
    assert s_water.native_unit_of_measurement == UnitOfVolume.CUBIC_METERS
    assert s_water.icon == "mdi:water"


def test_compute_meter_drift_ok_alert_projected_and_edge_cases() -> None:
    from custom_components.energy_dashboard_toolbox.core.models import StatPoint
    from custom_components.energy_dashboard_toolbox.modules.meter_reading.reconciler import (
        compute_meter_drift,
    )

    t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc).timestamp()
    t1 = datetime(2026, 12, 15, 12, 0, tzinfo=timezone.utc).timestamp()
    t2 = datetime(2027, 1, 1, 12, 0, tzinfo=timezone.utc).timestamp()
    points = [
        StatPoint(start_ts=t0, state=1000.0, sum=500.0),
        StatPoint(start_ts=t1, state=1200.0, sum=700.0),
        StatPoint(start_ts=t2, state=1500.0, sum=1000.0),
    ]

    # 1. Small drift (1.0 %) below default 2.0 % threshold -> ok
    ok_res = compute_meter_drift(
        statistic_id="sensor.grid_in",
        unit="kWh",
        points=points,
        ref_value=1010.0,
        ref_ts=t0,
        reference_mode="state",
        threshold_pct=2.0,
    )
    assert ok_res["status"] == "ok"
    assert ok_res["alert"] is False
    assert ok_res["baseline_diff"] == 10.0
    assert ok_res["recorded_delta"] == 500.0
    assert ok_res["projected_meter_now"] == 1510.0
    assert abs(ok_res["drift_pct"] - 0.99) < 0.01

    # 2. Large negative drift (-5.26 %) >= 2.0 % -> alert
    alert_res = compute_meter_drift(
        statistic_id="sensor.grid_in",
        unit="kWh",
        points=points,
        ref_value=950.0,
        ref_ts=t0,
        reference_mode="state",
        threshold_pct=2.0,
    )
    assert alert_res["status"] == "alert"
    assert alert_res["alert"] is True
    assert alert_res["baseline_diff"] == -50.0
    assert alert_res["projected_meter_now"] == 1450.0
    assert alert_res["drift_pct"] == -5.26

    # 3. Threshold 0 disables alerts even for large drift
    disabled = compute_meter_drift(
        statistic_id="sensor.grid_in",
        unit="kWh",
        points=points,
        ref_value=900.0,
        ref_ts=t0,
        threshold_pct=0.0,
    )
    assert disabled["alert"] is False
    assert disabled["status"] == "ok"

    # 4. Sum reference mode
    sum_res = compute_meter_drift(
        statistic_id="sensor.grid_in",
        unit="kWh",
        points=points,
        ref_value=520.0,
        ref_ts=t0,
        reference_mode="sum",
        threshold_pct=2.0,
    )
    assert sum_res["reference_used"] == "sum"
    assert sum_res["baseline_diff"] == 20.0
    assert sum_res["projected_meter_now"] == 1020.0
    assert sum_res["alert"] is True

    # 5. Zero reference value edge cases
    zero_exact = compute_meter_drift(
        statistic_id="sensor.zero",
        unit="kWh",
        points=[StatPoint(start_ts=t0, state=0.0, sum=0.0)],
        ref_value=0.0,
        ref_ts=t0,
    )
    assert zero_exact["drift_pct"] == 0.0
    assert zero_exact["alert"] is False

    zero_nonzero = compute_meter_drift(
        statistic_id="sensor.zero",
        unit="kWh",
        points=[StatPoint(start_ts=t0, state=5.0, sum=5.0)],
        ref_value=0.0,
        ref_ts=t0,
    )
    assert zero_nonzero["drift_pct"] is None
    assert zero_nonzero["alert"] is False


def test_native_fixed_costs_estimation_and_no_double_counting() -> None:
    from custom_components.energy_dashboard_toolbox.modules.device_costs.calculator import (
        estimate_native_fixed_costs_for_dates,
    )

    fcs = [
        {"resource": "electricity", "number_amount": 15.0, "entity_amount": None, "period": "month"},
        {"resource": "electricity", "number_amount": None, "entity_amount": "sensor.daily_fee", "period": "day"},
        {"resource": "electricity", "number_amount": 120.0, "entity_amount": None, "period": "year"},
    ]
    # Full 31-day January: 15 (month) + 31*1 (day) + 10 (year/12) = 56.00
    est = estimate_native_fixed_costs_for_dates(
        date(2027, 1, 1),
        date(2027, 1, 31),
        fcs,
        resource="electricity",
        resolve_entity_amount=lambda eid: 1.0 if eid == "sensor.daily_fee" else None,
    )
    assert est == 56.0

    t0 = datetime(2027, 1, 5, 10, 0, tzinfo=timezone.utc).timestamp()
    toolbox_cfg = [
        {"energy_type": "electricity", "periods": [{"start": "2026-01-01", "end": None, "fee": 12.0, "billing_cycle": "monthly"}]}
    ]

    # Case 1: Only native HA fixed cost -> included in total_cost, no overlap warning
    r1 = compute_device_costs(
        grid_deltas_kwh={t0: 10.0},
        device_deltas_kwh={},
        price_periods=[],
        flat_price=0.30,
        base_fee_configs=[],
        to_local=lambda dt: dt,
        native_fixed_cost_amount=15.0,
    )
    assert r1["base_fee_source"] == "ha_native"
    assert r1["native_fixed_cost_overlap"] is False
    assert r1["base_fee_cost"] == 15.0
    assert r1["total_cost"] == 18.0

    # Case 2: Native + Toolbox config -> native used, NO double-counting, overlap flagged
    r2 = compute_device_costs(
        grid_deltas_kwh={t0: 10.0},
        device_deltas_kwh={},
        price_periods=[],
        flat_price=0.30,
        base_fee_configs=toolbox_cfg,
        to_local=lambda dt: dt,
        native_fixed_cost_amount=15.0,
    )
    assert r2["base_fee_source"] == "ha_native"
    assert r2["native_fixed_cost_overlap"] is True
    assert r2["base_fee_cost"] == 15.0
    assert r2["total_cost"] == 18.0

    # Case 3: Recorded external/Toolbox sensor + Native -> recorded sensor used, NO double-counting, overlap flagged
    r3 = compute_device_costs(
        grid_deltas_kwh={t0: 10.0},
        device_deltas_kwh={},
        price_periods=[],
        flat_price=0.30,
        base_fee_configs=toolbox_cfg,
        to_local=lambda dt: dt,
        recorded_base_fee_cost=12.0,
        native_fixed_cost_amount=15.0,
    )
    assert r3["base_fee_source"] == "recorded_sensor"
    assert r3["native_fixed_cost_overlap"] is True
    assert r3["base_fee_cost"] == 12.0
    assert r3["total_cost"] == 15.0


def test_v1_flat_grid_export_no_import_price_leak_and_battery_dirs() -> None:
    from custom_components.energy_dashboard_toolbox.core.energy_sources import (
        extract_source_entries,
    )

    data = {
        "energy_sources": [
            {
                "type": "grid",
                "stat_energy_from": "sensor.grid_in",
                "stat_energy_to": "sensor.grid_out",
                "stat_cost": "sensor.grid_cost",
                "stat_compensation": "sensor.grid_comp",
                "entity_energy_price": "sensor.import_price",
                "number_energy_price": 0.35,
            },
            {
                "type": "grid",
                "stat_energy_from": "sensor.grid_in_2",
                "stat_energy_to": "sensor.grid_out_2",
                "entity_energy_price": "sensor.import_price_2",
                "number_energy_price": 0.32,
                "entity_energy_price_export": "sensor.export_price_2",
                "number_energy_price_export": 0.08,
            },
            {
                "type": "battery",
                "stat_energy_from_grid": "sensor.v1_bat_from_grid",
                "stat_energy_from_solar": "sensor.v1_bat_from_solar",
                "stat_energy_to_home": "sensor.v1_bat_to_home",
                "stat_energy_to_grid": "sensor.v1_bat_to_grid",
            },
        ]
    }
    entries = extract_source_entries(data)
    by_cat = {(e["category"], e["statistic_id"]): e for e in entries}
    # Flat v1 grid MUST NOT leak import prices onto grid_to when export keys are absent
    assert by_cat[("grid_from", "sensor.grid_in")]["number_energy_price"] == 0.35
    assert by_cat[("grid_to", "sensor.grid_out")]["entity_energy_price"] is None
    assert by_cat[("grid_to", "sensor.grid_out")]["number_energy_price"] is None
    # Explicit *_export keys in flat v1 grid ARE preserved
    assert by_cat[("grid_to", "sensor.grid_out_2")]["entity_energy_price"] == "sensor.export_price_2"
    assert by_cat[("grid_to", "sensor.grid_out_2")]["number_energy_price"] == 0.08
    # Directional battery keys work even in v1/mixed dicts
    assert by_cat[("battery", "sensor.v1_bat_from_grid")]["direction"] == "charge"
    assert by_cat[("battery", "sensor.v1_bat_from_solar")]["direction"] == "charge"
    assert by_cat[("battery", "sensor.v1_bat_to_home")]["direction"] == "discharge"
    assert by_cat[("battery", "sensor.v1_bat_to_grid")]["direction"] == "discharge"


def test_get_native_fixed_cost_sensors_mapping() -> None:
    from types import SimpleNamespace

    from custom_components.energy_dashboard_toolbox.core.energy_sources import (
        get_native_fixed_cost_sensors,
    )

    assert get_native_fixed_cost_sensors(SimpleNamespace(data={})) == {}
    assert get_native_fixed_cost_sensors(SimpleNamespace(data={"energy": None})) == {}
    hass = SimpleNamespace(
        data={
            "energy": {
                "fixed_cost_sensors": {
                    "fc-1": "sensor.strom_grundgebuehr_fixed_cost",
                    "": "sensor.ignored",
                    "fc-2": "",
                }
            }
        }
    )
    assert get_native_fixed_cost_sensors(hass) == {
        "fc-1": "sensor.strom_grundgebuehr_fixed_cost"
    }


def test_resolve_native_fixed_costs_recorded_partial_estimated() -> None:
    from custom_components.energy_dashboard_toolbox.modules.device_costs.calculator import (
        resolve_native_fixed_costs_for_window,
    )

    items = [
        {
            "id": "fc-month",
            "resource": "electricity",
            "name": "Grundgebühr",
            "number_amount": 15.0,
            "entity_amount": None,
            "period": "month",
        }
    ]

    # Full recorded coverage: uses actual Recorder sum even if historical fee differed (12 EUR vs 15 EUR now)
    rec = resolve_native_fixed_costs_for_window(
        date(2027, 1, 1),
        date(2027, 1, 31),
        items,
        resource="electricity",
        recorded_by_id={"fc-month": (12.0, date(2027, 1, 1))},
    )
    assert rec == {
        "amount": 12.0,
        "mode": "recorded",
        "recorded_amount": 12.0,
        "estimated_amount": 0.0,
    }

    # Partial coverage: sensor created mid-month (2027-01-06) must NOT double-count Jan 1..5
    part = resolve_native_fixed_costs_for_window(
        date(2026, 7, 1),
        date(2027, 1, 31),
        items,
        resource="electricity",
        recorded_by_id={"fc-month": (15.0, date(2027, 1, 6))},
    )
    assert part == {
        "amount": 105.0,  # 6 months estimated (90 EUR) + Jan recorded (15 EUR)
        "mode": "partial",
        "recorded_amount": 15.0,
        "estimated_amount": 90.0,
    }

    # Fallback when no Recorder stats exist yet
    est = resolve_native_fixed_costs_for_window(
        date(2027, 1, 1),
        date(2027, 1, 31),
        items,
        resource="electricity",
        recorded_by_id=None,
    )
    assert est == {
        "amount": 15.0,
        "mode": "estimated",
        "recorded_amount": 0.0,
        "estimated_amount": 15.0,
    }


def test_resolve_native_fixed_costs_bill_check_and_precedence() -> None:
    from custom_components.energy_dashboard_toolbox.modules.device_costs.calculator import (
        resolve_native_fixed_costs_for_window,
    )

    # Ongoing billing year checked on 2027-01-15: yearly lump sum must NOT be linearly scaled 24x
    yearly_item = [
        {"id": "fc-y", "resource": "electricity", "number_amount": 180.0, "period": "year"}
    ]
    res_y = resolve_native_fixed_costs_for_window(
        date(2027, 1, 1),
        date(2027, 12, 31),
        yearly_item,
        resource="electricity",
        recorded_by_id={"fc-y": (180.0, date(2027, 1, 1))},
        project_remaining=True,
        today=date(2027, 1, 15),
    )
    assert res_y == {
        "amount": 180.0,
        "mode": "recorded",
        "recorded_amount": 180.0,
        "estimated_amount": 0.0,
    }

    # Ongoing billing year checked on 2027-01-15: monthly fee = Jan recorded + 11 future months
    monthly_item = [
        {"id": "fc-m", "resource": "electricity", "number_amount": 15.0, "period": "month"}
    ]
    res_m = resolve_native_fixed_costs_for_window(
        date(2027, 1, 1),
        date(2027, 12, 31),
        monthly_item,
        resource="electricity",
        recorded_by_id={"fc-m": (15.0, date(2027, 1, 1))},
        project_remaining=True,
        today=date(2027, 1, 15),
    )
    assert res_m == {
        "amount": 180.0,
        "mode": "partial",
        "recorded_amount": 15.0,
        "estimated_amount": 165.0,
    }

    # Hybrid ongoing bill_check crossing HA 2027.1 upgrade date (2026-07-01..2027-06-30)
    res_hybrid = resolve_native_fixed_costs_for_window(
        date(2026, 7, 1),
        date(2027, 6, 30),
        monthly_item,
        resource="electricity",
        recorded_by_id={"fc-m": (15.0, date(2027, 1, 6))},
        project_remaining=True,
        today=date(2027, 1, 15),
    )
    assert res_hybrid == {
        "amount": 180.0,  # 6*15 earlier + 15 recorded + 5*15 remaining
        "mode": "partial",
        "recorded_amount": 15.0,
        "estimated_amount": 165.0,
    }

    # Daily fee on ongoing year
    daily_item = [
        {"id": "fc-d", "resource": "electricity", "number_amount": 0.50, "period": "day"}
    ]
    res_d = resolve_native_fixed_costs_for_window(
        date(2027, 1, 1),
        date(2027, 12, 31),
        daily_item,
        resource="electricity",
        recorded_by_id={"fc-d": (7.50, date(2027, 1, 1))},
        project_remaining=True,
        today=date(2027, 1, 15),
    )
    assert res_d == {
        "amount": 182.5,
        "mode": "partial",
        "recorded_amount": 7.5,
        "estimated_amount": 175.0,
    }

    # Device costs propagates native_fixed_cost_mode without double-counting
    t0 = datetime(2027, 1, 10, 12, 0, tzinfo=timezone.utc).timestamp()
    dc = compute_device_costs(
        grid_deltas_kwh={t0: 10.0},
        device_deltas_kwh={},
        price_periods=[],
        flat_price=0.30,
        base_fee_configs=[
            {
                "energy_type": "electricity",
                "periods": [
                    {
                        "start": "2026-01-01",
                        "end": None,
                        "fee": 10.0,
                        "billing_cycle": "monthly",
                    }
                ],
            }
        ],
        to_local=lambda dt: dt,
        native_fixed_cost_amount=15.0,
        native_fixed_cost_mode="recorded",
    )
    assert dc["base_fee_source"] == "ha_native"
    assert dc["native_fixed_cost_mode"] == "recorded"
    assert dc["native_fixed_cost_overlap"] is True
    assert dc["base_fee_cost"] == 15.0
