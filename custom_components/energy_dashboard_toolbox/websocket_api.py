"""WebSocket API for the Energy Dashboard Toolbox sidebar panel."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
import json
import logging
from pathlib import Path
from typing import Any
import uuid

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.util import dt as dt_util

_LOGGER = logging.getLogger(__name__)

from .const import (
    BILLING_CYCLES,
    BOOKING_MODES,
    CONF_BACKUP_RETENTION_COUNT,
    CONF_BACKUP_RETENTION_DAYS,
    CONF_BASE_FEES,
    CONF_COST_PROFILES,
    CONF_DEFAULT_LOOKBACK_DAYS,
    CONF_DEFAULT_STRATEGY,
    CONF_DETECT_NEGATIVE_JUMPS,
    CONF_DETECT_ZERO_DROPS,
    CONF_EXCLUDED_STATISTICS,
    CONF_MOOD_RED_THRESHOLD,
    CONF_OUTLIER_ENABLED,
    CONF_OUTLIER_MIN_ABS_DELTA,
    CONF_OVERTRACKING_MIN_KWH,
    CONF_PERIOD_CYCLE,
    CONF_PERIOD_END,
    CONF_PERIOD_FEE,
    CONF_PERIOD_OFF_PEAK_END,
    CONF_PERIOD_OFF_PEAK_PRICE,
    CONF_BILL_CHECKS,
    CONF_BILL_CHECK_ENTRIES,
    CONF_METER_DRIFT_THRESHOLD_PCT,
    CONF_METER_REFERENCES,
    CONF_SIM_TARIFFS,
    CONF_PERIOD_OFF_PEAK_START,
    CONF_PAYBACK_INVESTMENTS,
    CONF_PAYBACK_SCENARIOS,
    CONF_PERIOD_PRICE,
    CONF_PERIOD_START,
    CONF_SHOW_SENSOR_IDS,
    CONF_WHATS_NEW_SEEN_ID,
    CONF_UI_STATE,
    CONF_STALE_SCAN_DAYS,
    CONF_STALE_SENSOR_HOURS,
    CONF_STARTUP_REMINDER_ENABLED,
    DEFAULT_BACKUP_RETENTION_COUNT,
    DEFAULT_BACKUP_RETENTION_DAYS,
    DEFAULT_DETECT_NEGATIVE_JUMPS,
    DEFAULT_DETECT_ZERO_DROPS,
    DEFAULT_LOOKBACK_DAYS,
    DEFAULT_MOOD_RED_THRESHOLD,
    DEFAULT_OUTLIER_ENABLED,
    DEFAULT_OUTLIER_MIN_ABS_DELTA,
    DEFAULT_OVERTRACKING_MIN_KWH,
    DEFAULT_METER_DRIFT_THRESHOLD_PCT,
    DEFAULT_SHOW_SENSOR_IDS,
    DEFAULT_STALE_SCAN_DAYS,
    DEFAULT_STALE_SENSOR_HOURS,
    DEFAULT_STARTUP_REMINDER_ENABLED,
    DEFAULT_STRATEGY,
    DOMAIN,
    ENERGY_TYPES,
    CONF_GAS_UNIT,
    GAS_UNIT_M3,
    GAS_UNITS,
    MODULE_BASE_FEE,
    MODULE_COST_BACKFILL,
    MODULE_DATA_REPAIR,
    MODULE_METER_READING,
    MODULE_METER_REPLACE,
    MODULE_OVERTRACKING,
    MODULE_SPIKE_CLEANER,
    REPAIR_STRATEGIES,
    STORAGE_SUBDIR,
    TABLE_STATISTICS,
    VERSION,
    signal_base_fee_sync,
)
from .core.backup import (
    _atomic_write_json,
    create_backup,
    delete_backup,
    find_newer_overlapping_backups,
    list_backups,
    load_backup,
    mark_backup_reverted,
    prune_backups,
    update_backup_status,
)
from .core.energy_sources import (
    async_get_energy_dashboard_data,
    async_get_energy_dashboard_statistic_ids,
    extract_native_fixed_costs,
    extract_source_entries,
    get_native_fixed_cost_sensors,
)
from .core.health import async_run_health_check
from .core.orphaned_stats import (
    async_delete_orphaned_statistics,
    async_scan_orphaned_statistics,
)
from .core.models import (
    BACKUP_STATUS_APPLIED,
    BACKUP_STATUS_FAILED,
    BACKUP_STATUS_PENDING,
    BackupEntry,
    DetectionConfig,
)
from .core.recorder_io import (
    apply_sum_adjustment,
    async_delete_statistic_rows,
    async_load_earliest_statistic_ts,
    async_load_statistic_rows_map,
    async_load_statistic_ts_bounds,
    async_load_statistics_series,
    async_restore_statistic_rows,
    async_update_statistic_state,
    async_verify_rows_deleted,
    async_verify_statistic_rows,
    async_wait_recorder_done,
    build_statistic_metadata,
)
from .modules.base_fee.fee_calculator import (
    BaseFeeError,
    FeePeriod,
    async_backfill_base_fee,
    period_for_day,
    validate_periods,
)
from .modules.bill_check.calculator import (
    compute_bill_check,
    estimate_base_fee_for_type,
)
from .modules.cost_backfill.calculator import (
    CostBackfillError,
    async_backfill_historic_costs,
    async_detect_statistic_range,
    validate_price_periods,
)
from .modules.cost_backfill.periods import PricePeriod
from .modules.data_repair.tools import (
    detect_and_plan_gaps,
    plan_factor_scale,
    plan_time_shift,
)
from .modules.device_costs.calculator import (
    compute_device_costs,
    resolve_native_fixed_costs_for_window,
    sum_net_deltas,
    unit_to_kwh,
)
from .modules.meter_reading.reconciler import (
    MODE_SINGLE,
    MODES,
    REF_STATE,
    REFERENCES,
    compute_meter_drift,
    plan_meter_reading_correction,
)
from .modules.meter_replace.merger import plan_meter_merge, unit_family
from .modules.overtracking.analyzer import find_overtracking_hours, kwh_to_unit
from .modules.payback.calculator import (
    compute_device_replacement_payback,
    compute_pv_battery_payback,
)
from .modules.spike_cleaner.detector import detect_anomalies
from .modules.spike_cleaner.planner import build_fix_plan
from .modules.tariff_sim.calculator import simulate_tariff


def _backup_dir(hass: HomeAssistant) -> Path:
    return Path(hass.config.path(".storage", STORAGE_SUBDIR))


def _last_scan_path(hass: HomeAssistant) -> Path:
    return Path(hass.config.path(".storage", DOMAIN, "last_scan.json"))


def _overtracking_path(hass: HomeAssistant) -> Path:
    return Path(hass.config.path(".storage", DOMAIN, "overtracking_scan.json"))


def _series_to_deltas(points) -> dict[float, float]:
    """Convert ordered StatPoint series into {start_ts: positive_or_zero_delta} map."""
    deltas: dict[float, float] = {}
    ordered = sorted(points, key=lambda p: p.start_ts)
    for idx in range(1, len(ordered)):
        prev_s = ordered[idx - 1].sum
        curr_s = ordered[idx].sum
        if prev_s is None or curr_s is None:
            continue
        deltas[ordered[idx].start_ts] = curr_s - prev_s
    return deltas


def _ignored_path(hass: HomeAssistant) -> Path:
    return Path(hass.config.path(".storage", DOMAIN, "ignored_anomalies.json"))


def _load_ignored(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def _save_ignored(path: Path, items: list[dict[str, Any]]) -> None:
    _atomic_write_json(path, items)  # type: ignore[arg-type]


def _ignored_key_set(items: list[dict[str, Any]]) -> set[tuple[str, float]]:
    return {
        (str(i.get("statistic_id") or ""), round(float(i.get("start_ts", 0)), 3))
        for i in items
        if isinstance(i, dict)
    }


def _save_last_scan(path: Path, payload: dict[str, Any]) -> None:
    _atomic_write_json(path, payload)


def _load_last_scan(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def _get_entry(hass: HomeAssistant) -> ConfigEntry | None:
    entry_id = hass.data.get(DOMAIN, {}).get("entry_id")
    if entry_id:
        return hass.config_entries.async_get_entry(entry_id)
    entries = hass.config_entries.async_entries(DOMAIN)
    return entries[0] if entries else None


def _current_options(hass: HomeAssistant) -> dict[str, Any]:
    entry = _get_entry(hass)
    opts = dict(entry.options) if entry else {}
    raw_excluded = opts.get(CONF_EXCLUDED_STATISTICS) or []
    excluded = [str(s) for s in raw_excluded if s] if isinstance(raw_excluded, list) else []
    return {
        CONF_DEFAULT_LOOKBACK_DAYS: int(
            opts.get(CONF_DEFAULT_LOOKBACK_DAYS, DEFAULT_LOOKBACK_DAYS)
        ),
        CONF_DEFAULT_STRATEGY: str(opts.get(CONF_DEFAULT_STRATEGY, DEFAULT_STRATEGY)),
        CONF_BACKUP_RETENTION_COUNT: int(
            opts.get(CONF_BACKUP_RETENTION_COUNT, DEFAULT_BACKUP_RETENTION_COUNT)
        ),
        CONF_BACKUP_RETENTION_DAYS: int(
            opts.get(CONF_BACKUP_RETENTION_DAYS, DEFAULT_BACKUP_RETENTION_DAYS)
        ),
        CONF_STALE_SCAN_DAYS: int(opts.get(CONF_STALE_SCAN_DAYS, DEFAULT_STALE_SCAN_DAYS)),
        CONF_STALE_SENSOR_HOURS: int(opts.get(CONF_STALE_SENSOR_HOURS, DEFAULT_STALE_SENSOR_HOURS)),
        CONF_DETECT_NEGATIVE_JUMPS: bool(
            opts.get(CONF_DETECT_NEGATIVE_JUMPS, DEFAULT_DETECT_NEGATIVE_JUMPS)
        ),
        CONF_DETECT_ZERO_DROPS: bool(
            opts.get(CONF_DETECT_ZERO_DROPS, DEFAULT_DETECT_ZERO_DROPS)
        ),
        CONF_OUTLIER_ENABLED: bool(
            opts.get(CONF_OUTLIER_ENABLED, DEFAULT_OUTLIER_ENABLED)
        ),
        CONF_OUTLIER_MIN_ABS_DELTA: float(
            opts.get(CONF_OUTLIER_MIN_ABS_DELTA, DEFAULT_OUTLIER_MIN_ABS_DELTA)
        ),
        CONF_EXCLUDED_STATISTICS: excluded,
        CONF_OVERTRACKING_MIN_KWH: float(
            opts.get(CONF_OVERTRACKING_MIN_KWH, DEFAULT_OVERTRACKING_MIN_KWH)
        ),
        CONF_METER_DRIFT_THRESHOLD_PCT: float(
            opts.get(CONF_METER_DRIFT_THRESHOLD_PCT, DEFAULT_METER_DRIFT_THRESHOLD_PCT)
        ),
        CONF_STARTUP_REMINDER_ENABLED: bool(
            opts.get(CONF_STARTUP_REMINDER_ENABLED, DEFAULT_STARTUP_REMINDER_ENABLED)
        ),
        CONF_MOOD_RED_THRESHOLD: int(
            opts.get(CONF_MOOD_RED_THRESHOLD, DEFAULT_MOOD_RED_THRESHOLD)
        ),
        CONF_SHOW_SENSOR_IDS: bool(
            opts.get(CONF_SHOW_SENSOR_IDS, DEFAULT_SHOW_SENSOR_IDS)
        ),
        CONF_WHATS_NEW_SEEN_ID: str(opts.get(CONF_WHATS_NEW_SEEN_ID) or ""),
        CONF_UI_STATE: dict(opts.get(CONF_UI_STATE) or {}) if isinstance(opts.get(CONF_UI_STATE), dict) else {},
    }


def _backup_storage_bytes(backup_dir: Path) -> int:
    if not backup_dir.is_dir():
        return 0
    total = 0
    for path in backup_dir.glob("*.json"):
        if path.name.startswith(".tmp_"):
            continue
        try:
            total += path.stat().st_size
        except OSError:
            continue
    return total


async def async_resolve_native_fixed_cost(
    hass: HomeAssistant,
    ed_data: dict[str, Any],
    start_day: date,
    end_day: date,
    resource: str,
    *,
    project_remaining: bool = False,
    today: date | None = None,
) -> dict[str, Any]:
    """Resolve native HA 2027.1+ fixed costs from Recorder stats with hybrid fallback."""
    native_fixed_costs = extract_native_fixed_costs(ed_data)
    if not native_fixed_costs or end_day < start_day:
        return {"amount": 0.0, "mode": "none", "recorded_amount": 0.0, "estimated_amount": 0.0}

    matching = [
        item for item in native_fixed_costs if str(item.get("resource") or "") == resource
    ]
    if not matching:
        return {"amount": 0.0, "mode": "none", "recorded_amount": 0.0, "estimated_amount": 0.0}

    sensor_map = get_native_fixed_cost_sensors(hass)
    fc_id_to_stat = {
        str(item.get("id") or ""): sensor_map[str(item.get("id") or "")]
        for item in matching
        if str(item.get("id") or "") in sensor_map
    }
    recorded_by_id: dict[str, tuple[float, date | None]] = {}
    if fc_id_to_stat:
        try:
            start_utc = dt_util.as_utc(
                dt_util.start_of_local_day(datetime.combine(start_day, datetime.min.time()))
            )
            end_utc = dt_util.as_utc(
                dt_util.start_of_local_day(
                    datetime.combine(end_day + timedelta(days=1), datetime.min.time())
                )
            )
            start_ts = start_utc.timestamp()
            end_ts = end_utc.timestamp()
            series_map = await async_load_statistics_series(
                hass,
                sorted(set(fc_id_to_stat.values())),
                start_time=start_utc - timedelta(hours=1),
                end_time=end_utc,
                table=TABLE_STATISTICS,
            )
            for fc_id, stat_id in fc_id_to_stat.items():
                ser = series_map.get(stat_id)
                earliest_ts, latest_ts = await async_load_statistic_ts_bounds(
                    hass, statistic_id=stat_id, table=TABLE_STATISTICS
                )
                if earliest_ts is None or latest_ts is None:
                    continue
                rec_sum = 0.0
                pos_ts: list[float] = []
                if ser and ser.points:
                    deltas = _series_to_deltas(ser.points)
                    filtered = {ts: val for ts, val in deltas.items() if start_ts <= ts < end_ts}
                    if filtered:
                        rec_sum = sum_net_deltas(filtered)
                        pos_ts = [ts for ts, val in filtered.items() if val > 0]
                if pos_ts:
                    # Align coverage to the first actual positive charge so a zero-point
                    # baseline row written just before midnight does not mark the prior month covered.
                    covered_day = dt_util.as_local(
                        datetime.fromtimestamp(min(pos_ts), tz=timezone.utc)
                    ).date()
                    recorded_by_id[fc_id] = (rec_sum, covered_day)
                elif latest_ts >= start_ts:
                    # No positive charges in window: only treat as recorded zero-charge
                    # when the sensor still has history inside or after the query window
                    # (a sensor that stopped before `start_ts` is missing coverage, not 0 EUR).
                    covered_day = dt_util.as_local(
                        datetime.fromtimestamp(earliest_ts, tz=timezone.utc)
                    ).date()
                    recorded_by_id[fc_id] = (rec_sum, covered_day)
        except Exception as err:  # pragma: no cover - defensive for stripped HA envs
            _LOGGER.debug("Could not load native fixed cost stats for %s: %s", resource, err)

    def _resolve_fc_entity(ent_id: str) -> float | None:
        st = hass.states.get(ent_id)
        if st is None:
            return None
        try:
            return float(st.state)
        except (TypeError, ValueError):
            return None

    return resolve_native_fixed_costs_for_window(
        start_day,
        end_day,
        native_fixed_costs,
        resource=resource,
        recorded_by_id=recorded_by_id or None,
        resolve_entity_amount=_resolve_fc_entity,
        project_remaining=project_remaining,
        today=today,
    )


def _select_base_fee(
    *,
    recorded_bf: float,
    native_bf_info: dict[str, Any],
    estimated_bf: float,
) -> tuple[float, str, str | None, bool]:
    """Select authoritative base fee without double-counting.

    Precedence: recorded_sensor > ha_native > toolbox_config > none.
    Returns ``(amount, base_fee_source, native_fixed_cost_mode, overlap_warning)``.
    """
    native_amount = float(native_bf_info.get("amount") or 0.0)
    native_mode = str(native_bf_info.get("mode") or "none")
    has_recorded = recorded_bf > 0
    # Respect an explicit 0.00 EUR native HA fixed cost whenever mode indicates coverage.
    has_native = native_mode in ("recorded", "partial", "estimated") or native_amount > 0
    has_toolbox = estimated_bf > 0
    if has_recorded:
        return recorded_bf, "recorded_sensor", None, has_native
    if has_native:
        return native_amount, "ha_native", native_mode, has_toolbox
    if has_toolbox:
        return estimated_bf, "toolbox_config", None, False
    return 0.0, "none", None, False


def _is_base_fee_source(stat_id: str | None, cost_id: str | None = None) -> bool:
    """Return True if a statistic looks like a virtual 0-consumption base fee sensor."""
    combined = f"{stat_id or ''} {cost_id or ''}".lower()
    return any(
        tok in combined
        for tok in ("base_fee", "grundgeb", "0_verbrauch", "0_consumption", "energy_base_fee")
    )


def _format_local_time(ts: float) -> str:
    return dt_util.as_local(datetime.fromtimestamp(ts, tz=timezone.utc)).strftime(
        "%Y-%m-%d %H:%M"
    )


@callback
def async_register_websocket_commands(hass: HomeAssistant) -> None:
    """Register all toolbox WebSocket commands."""
    websocket_api.async_register_command(hass, ws_overview)
    websocket_api.async_register_command(hass, ws_spike_scan)
    websocket_api.async_register_command(hass, ws_spike_last_scan)
    websocket_api.async_register_command(hass, ws_spike_ignore)
    websocket_api.async_register_command(hass, ws_spike_unignore)
    websocket_api.async_register_command(hass, ws_spike_fix)
    websocket_api.async_register_command(hass, ws_backups_list)
    websocket_api.async_register_command(hass, ws_backup_details)
    websocket_api.async_register_command(hass, ws_backup_create)
    websocket_api.async_register_command(hass, ws_backup_delete)
    websocket_api.async_register_command(hass, ws_backup_undo)
    websocket_api.async_register_command(hass, ws_settings_update)
    websocket_api.async_register_command(hass, ws_base_fee_list)
    websocket_api.async_register_command(hass, ws_base_fee_save)
    websocket_api.async_register_command(hass, ws_base_fee_delete)
    websocket_api.async_register_command(hass, ws_base_fee_backfill)
    websocket_api.async_register_command(hass, ws_cost_backfill_list)
    websocket_api.async_register_command(hass, ws_cost_backfill_detect)
    websocket_api.async_register_command(hass, ws_cost_backfill_save)
    websocket_api.async_register_command(hass, ws_cost_backfill_delete)
    websocket_api.async_register_command(hass, ws_cost_backfill_run)
    websocket_api.async_register_command(hass, ws_device_costs_report)
    websocket_api.async_register_command(hass, ws_energy_report)
    websocket_api.async_register_command(hass, ws_payback_overview)
    websocket_api.async_register_command(hass, ws_payback_save_pv)
    websocket_api.async_register_command(hass, ws_payback_save_scenario)
    websocket_api.async_register_command(hass, ws_payback_delete_scenario)
    websocket_api.async_register_command(hass, ws_data_repair_gaps_scan)
    websocket_api.async_register_command(hass, ws_data_repair_gaps_apply)
    websocket_api.async_register_command(hass, ws_data_repair_scale_preview)
    websocket_api.async_register_command(hass, ws_data_repair_scale_apply)
    websocket_api.async_register_command(hass, ws_data_repair_shift_preview)
    websocket_api.async_register_command(hass, ws_data_repair_shift_apply)
    websocket_api.async_register_command(hass, ws_bill_check_get)
    websocket_api.async_register_command(hass, ws_bill_check_list)
    websocket_api.async_register_command(hass, ws_bill_check_save)
    websocket_api.async_register_command(hass, ws_bill_check_delete)
    websocket_api.async_register_command(hass, ws_tariff_simulate)
    websocket_api.async_register_command(hass, ws_tariff_sim_list)
    websocket_api.async_register_command(hass, ws_tariff_sim_save)
    websocket_api.async_register_command(hass, ws_tariff_sim_delete)
    websocket_api.async_register_command(hass, ws_whats_new_ack)
    websocket_api.async_register_command(hass, ws_ui_state_save)
    websocket_api.async_register_command(hass, ws_meter_replace_sources)
    websocket_api.async_register_command(hass, ws_meter_replace_preview)
    websocket_api.async_register_command(hass, ws_meter_replace_execute)
    websocket_api.async_register_command(hass, ws_meter_reading_preview)
    websocket_api.async_register_command(hass, ws_meter_reading_apply)
    websocket_api.async_register_command(hass, ws_meter_ref_list)
    websocket_api.async_register_command(hass, ws_meter_ref_save)
    websocket_api.async_register_command(hass, ws_meter_ref_delete)
    websocket_api.async_register_command(hass, ws_orphaned_stats_scan)
    websocket_api.async_register_command(hass, ws_orphaned_stats_delete)
    websocket_api.async_register_command(hass, ws_overtracking_scan)
    websocket_api.async_register_command(hass, ws_overtracking_last_scan)
    websocket_api.async_register_command(hass, ws_overtracking_fix)


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/overview",
    }
)
@websocket_api.async_response
async def ws_overview(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return toolbox overview, health check, module settings, and backup summary."""
    health = await async_run_health_check(hass)
    b_dir = _backup_dir(hass)
    backups = await hass.async_add_executor_job(list_backups, b_dir)
    backup_bytes = await hass.async_add_executor_job(_backup_storage_bytes, b_dir)
    last_scan = await hass.async_add_executor_job(_load_last_scan, _last_scan_path(hass))
    by_stat: dict[str, int] = {}
    anomaly_count = 0
    scanned_at: str | None = None
    if last_scan and isinstance(last_scan.get("plan"), list):
        scanned_at = last_scan.get("scanned_at")
        anomaly_count = len(last_scan["plan"])
        for row in last_scan["plan"]:
            sid = str(row.get("statistic_id") or "")
            if sid:
                by_stat[sid] = by_stat.get(sid, 0) + 1

    entry = _get_entry(hass)
    raw_fees = [
        item for item in (entry.options.get(CONF_BASE_FEES) or []) if isinstance(item, dict)
    ] if entry else []
    entity_map = hass.data.get(DOMAIN, {}).get("base_fee_entity_map", {})
    ed_data = await async_get_energy_dashboard_data(hass)
    ed_sources = extract_source_entries(ed_data)
    native_fixed_costs = extract_native_fixed_costs(ed_data)
    native_fc_resources = {str(item.get("resource") or "") for item in native_fixed_costs}
    unlinked_fees: list[str] = []
    if raw_fees:
        ed_stat_ids = {s["statistic_id"] for s in ed_sources}
        ed_cost_ids = {s.get("cost_statistic_id") for s in ed_sources if s.get("cost_statistic_id")}
        for cfg in raw_fees:
            fid = str(cfg.get("id") or "")
            e_map = entity_map.get(fid, {})
            e_id = e_map.get("energy_entity_id")
            c_id = e_map.get("cost_entity_id")
            if not (e_id and c_id and e_id in ed_stat_ids and c_id in ed_cost_ids):
                unlinked_fees.append(str(cfg.get("name") or fid))

    # Detect potential double-counting between HA 2027.1 native fixed_costs and Toolbox/external base fees
    duplicate_bf_resources: set[str] = set()
    if native_fc_resources:
        for cfg in raw_fees:
            et = str(cfg.get("energy_type") or "")
            if et in native_fc_resources:
                duplicate_bf_resources.add(et)
        for s in ed_sources:
            if _is_base_fee_source(s.get("statistic_id"), s.get("cost_statistic_id")):
                cat = str(s.get("category") or "")
                res_key = "electricity" if cat in ("grid_from", "grid_to") else cat
                if res_key in native_fc_resources:
                    duplicate_bf_resources.add(res_key)

    over_scan = await hass.async_add_executor_job(_load_last_scan, _overtracking_path(hass))
    over_count = len(over_scan.get("items") or []) if over_scan else 0

    options = _current_options(hass)
    connection.send_result(
        msg["id"],
        {
            "version": VERSION,
            "options": options,
            "health": health,
            "backup_count": len(backups),
            "backup_storage_bytes": backup_bytes,
            "latest_backup": backups[0].to_summary_dict() if backups else None,
            "last_scan_summary": {
                "scanned_at": scanned_at,
                "anomaly_count": anomaly_count,
                "by_statistic": by_stat,
            },
            "overtracking_summary": {
                "scanned_at": over_scan.get("scanned_at") if over_scan else None,
                "count": over_count,
                "affected_sensors": len(
                    {
                        str(i.get("top_device_id"))
                        for i in ((over_scan or {}).get("items") or [])
                        if isinstance(i, dict) and i.get("top_device_id")
                    }
                ),
            },
            "unlinked_base_fees": unlinked_fees,
            "native_fixed_costs": native_fixed_costs,
            "has_native_fixed_costs": bool(native_fixed_costs),
            "duplicate_base_fee_warning": sorted(duplicate_bf_resources),
            "expiring_tariffs": _find_expiring_tariffs((entry.options.get(CONF_SIM_TARIFFS) or []) if entry else []),
            "silent_sensors": await _check_silent_sensors(
                hass,
                ed_sources,
                int(options.get(CONF_STALE_SENSOR_HOURS, DEFAULT_STALE_SENSOR_HOURS)),
            ),
            "meter_drift_alerts": [
                item
                for item in await _compute_meter_drift_items(hass)
                if item.get("alert")
            ],
            "onboarding": {
                "has_energy_sources": len(health.get("sources") or []) > 0,
                "has_scan": scanned_at is not None,
                "has_base_fee": bool(raw_fees) or bool(native_fixed_costs) or any(
                    _is_base_fee_source(s.get("statistic_id"), s.get("cost_statistic_id"))
                    for s in (health.get("sources") or [])
                ),
                "has_prepay_or_tariff": bool(
                    (entry.options.get(CONF_BILL_CHECK_ENTRIES) or [])
                    or (entry.options.get(CONF_SIM_TARIFFS) or [])
                ) if entry else False,
            },
        },
    )


async def _check_silent_sensors(
    hass: HomeAssistant,
    ed_entries: list[dict[str, Any]],
    stale_hours: int,
) -> list[dict[str, Any]]:
    """Detect unavailable, stale, or broken-price sensors configured in the Energy Dashboard."""
    if stale_hours < 0:
        stale_hours = DEFAULT_STALE_SENSOR_HOURS
    results: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    now_ts = dt_util.utcnow().timestamp()
    real_sids: list[str] = []

    for e in ed_entries:
        sid = str(e.get("statistic_id") or "")
        if not sid or _is_base_fee_source(sid, e.get("cost_statistic_id")):
            continue
        if sid not in seen_ids:
            seen_ids.add(sid)
            real_sids.append(sid)
            st = hass.states.get(sid)
            if st is not None and st.state in ("unavailable", "unknown"):
                results.append(
                    {
                        "statistic_id": sid,
                        "category": str(e.get("category") or ""),
                        "reason": st.state,
                        "hours_stale": None,
                        "is_price": False,
                    }
                )
        price_ent = e.get("entity_energy_price")
        if price_ent:
            pid = str(price_ent)
            if pid not in seen_ids:
                seen_ids.add(pid)
                pst = hass.states.get(pid)
                if pst is None or pst.state in ("unavailable", "unknown"):
                    results.append(
                        {
                            "statistic_id": pid,
                            "category": str(e.get("category") or ""),
                            "reason": "price_unavailable",
                            "hours_stale": None,
                            "is_price": True,
                        }
                    )
                else:
                    try:
                        if float(pst.state) <= 0:
                            results.append(
                                {
                                    "statistic_id": pid,
                                    "category": str(e.get("category") or ""),
                                    "reason": "price_zero",
                                    "hours_stale": None,
                                    "is_price": True,
                                }
                            )
                    except (TypeError, ValueError):
                        pass

    if stale_hours > 0 and real_sids:
        flagged = {r["statistic_id"] for r in results}
        try:
            from functools import partial
            from homeassistant.components.recorder import get_instance
            from homeassistant.components.recorder.statistics import get_last_statistics

            instance = get_instance(hass)
            for sid in real_sids:
                if sid in flagged:
                    continue
                last_map = await instance.async_add_executor_job(
                    partial(get_last_statistics, hass, 1, sid, True, {"start"})
                )
                rows = last_map.get(sid) or []
                if not rows:
                    continue
                last_start = rows[0].get("start")
                if last_start is None:
                    continue
                ts_val = last_start.timestamp() if hasattr(last_start, "timestamp") else float(last_start)
                age_h = (now_ts - ts_val) / 3600.0
                if age_h >= float(stale_hours):
                    results.append(
                        {
                            "statistic_id": sid,
                            "category": next(
                                (str(x.get("category") or "") for x in ed_entries if str(x.get("statistic_id")) == sid),
                                "",
                            ),
                            "reason": "stale",
                            "hours_stale": int(round(age_h)),
                            "is_price": False,
                        }
                    )
        except Exception:  # pragma: no cover - defensive for stripped HA envs
            pass

    return results


def _find_expiring_tariffs(raw_tariffs: list[Any], within_days: int = 90) -> list[dict[str, Any]]:
    """Return current saved tariffs whose valid_to date is within within_days (or past)."""
    today = dt_util.now().date()
    expiring: list[dict[str, Any]] = []
    for cfg in raw_tariffs:
        if not isinstance(cfg, dict) or not cfg.get("is_current"):
            continue
        raw_to = str(cfg.get("valid_to") or "").strip()
        if not raw_to:
            continue
        try:
            end_day = date.fromisoformat(raw_to)
        except ValueError:
            continue
        days_left = (end_day - today).days
        if days_left <= within_days:
            expiring.append(
                {
                    "tariff_id": str(cfg.get("tariff_id") or ""),
                    "name": str(cfg.get("name") or ""),
                    "energy_type": str(cfg.get("energy_type") or "electricity"),
                    "valid_to": raw_to,
                    "days_left": days_left,
                }
            )
    expiring.sort(key=lambda x: int(x["days_left"]))
    return expiring


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/spike_scan",
        vol.Optional("statistic_ids"): [str],
        vol.Optional("lookback_days"): vol.All(int, vol.Range(min=0, max=3650)),
        vol.Optional("strategy", default=DEFAULT_STRATEGY): vol.In(REPAIR_STRATEGIES),
    }
)
@websocket_api.async_response
async def ws_spike_scan(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Scan Energy Dashboard or explicit statistics for anomalies (read-only)."""
    opts = _current_options(hass)
    excluded_set = set(opts[CONF_EXCLUDED_STATISTICS])
    raw_ids = msg.get("statistic_ids") or await async_get_energy_dashboard_statistic_ids(hass)
    stat_ids = [sid for sid in raw_ids if sid not in excluded_set]
    lookback = int(msg.get("lookback_days", opts[CONF_DEFAULT_LOOKBACK_DAYS]))
    strategy = str(msg.get("strategy", opts[CONF_DEFAULT_STRATEGY]))
    start_time = (
        datetime.now(timezone.utc) - timedelta(days=lookback)
        if lookback > 0
        else None
    )

    series_map = await async_load_statistics_series(
        hass, stat_ids, start_time=start_time, table=TABLE_STATISTICS
    )
    cfg = DetectionConfig(
        detect_negative_jumps=opts[CONF_DETECT_NEGATIVE_JUMPS],
        detect_zero_drops=opts[CONF_DETECT_ZERO_DROPS],
        outlier_enabled=opts[CONF_OUTLIER_ENABLED],
        outlier_min_abs_delta=opts[CONF_OUTLIER_MIN_ABS_DELTA],
    )
    all_anomalies = []
    points_by_id = {}
    for stat_id, series in series_map.items():
        points_by_id[stat_id] = series.points
        found = detect_anomalies(
            stat_id,
            series.points,
            cfg,
            table=TABLE_STATISTICS,
            unit_of_measurement=series.unit_of_measurement,
        )
        all_anomalies.extend(found)

    plan = build_fix_plan(all_anomalies, points_by_id, strategy=strategy)
    ignored_items = await hass.async_add_executor_job(_load_ignored, _ignored_path(hass))
    ignored_keys = _ignored_key_set(ignored_items)
    serialized_plan = []
    for item in plan:
        if (item.statistic_id, round(item.start_ts, 3)) in ignored_keys:
            continue
        row = item.to_dict()
        row["local_time"] = _format_local_time(item.start_ts)
        serialized_plan.append(row)

    payload = {
        "scanned_at": datetime.now(timezone.utc).isoformat(),
        "scanned_statistics": len(series_map),
        "lookback_days": lookback,
        "strategy": strategy,
        "anomaly_count": len(serialized_plan),
        "plan": serialized_plan,
    }
    await hass.async_add_executor_job(_save_last_scan, _last_scan_path(hass), payload)
    connection.send_result(msg["id"], payload)


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/spike_last_scan",
    }
)
@websocket_api.async_response
async def ws_spike_last_scan(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return the persisted result of the most recent scan and ignored items."""
    data = await hass.async_add_executor_job(_load_last_scan, _last_scan_path(hass))
    ignored = await hass.async_add_executor_job(_load_ignored, _ignored_path(hass))
    connection.send_result(msg["id"], {"scan": data, "ignored": ignored})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/spike_ignore",
        vol.Required("targets"): [
            vol.Schema(
                {
                    vol.Required("statistic_id"): str,
                    vol.Required("start_ts"): vol.Coerce(float),
                }
            )
        ],
    }
)
@websocket_api.async_response
async def ws_spike_ignore(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Persistently ignore selected anomalies so they no longer appear as issues."""
    target_keys = {(t["statistic_id"], round(float(t["start_ts"]), 3)) for t in msg["targets"]}
    last_path = _last_scan_path(hass)
    ign_path = _ignored_path(hass)

    prev_scan = await hass.async_add_executor_job(_load_last_scan, last_path)
    ignored = await hass.async_add_executor_job(_load_ignored, ign_path)
    existing_keys = _ignored_key_set(ignored)
    now_iso = datetime.now(timezone.utc).isoformat()

    row_lookup: dict[tuple[str, float], dict[str, Any]] = {}
    if prev_scan and isinstance(prev_scan.get("plan"), list):
        for row in prev_scan["plan"]:
            key = (str(row.get("statistic_id") or ""), round(float(row.get("start_ts", 0)), 3))
            row_lookup[key] = row

    added = 0
    for key in sorted(target_keys):
        if key in existing_keys:
            continue
        src = row_lookup.get(key, {})
        ignored.append(
            {
                "statistic_id": key[0],
                "start_ts": float(src.get("start_ts", key[1])),
                "local_time": src.get("local_time") or _format_local_time(key[1]),
                "anomaly_type": src.get("anomaly_type") or "",
                "delta_sum": src.get("delta_sum"),
                "unit_of_measurement": src.get("unit_of_measurement"),
                "ignored_at": now_iso,
            }
        )
        existing_keys.add(key)
        added += 1

    await hass.async_add_executor_job(_save_ignored, ign_path, ignored)

    if prev_scan and isinstance(prev_scan.get("plan"), list):
        remaining = [
            row
            for row in prev_scan["plan"]
            if (str(row.get("statistic_id") or ""), round(float(row.get("start_ts", 0)), 3))
            not in target_keys
        ]
        prev_scan["plan"] = remaining
        prev_scan["anomaly_count"] = len(remaining)
        await hass.async_add_executor_job(_save_last_scan, last_path, prev_scan)

    connection.send_result(
        msg["id"],
        {"added": added, "scan": prev_scan, "ignored": ignored},
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/spike_unignore",
        vol.Optional("targets"): [
            vol.Schema(
                {
                    vol.Required("statistic_id"): str,
                    vol.Required("start_ts"): vol.Coerce(float),
                }
            )
        ],
        vol.Optional("statistic_id"): str,
        vol.Optional("start_ts"): vol.Coerce(float),
        vol.Optional("all", default=False): bool,
    }
)
@websocket_api.async_response
async def ws_spike_unignore(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Restore one, multiple, or all previously ignored anomalies."""
    ign_path = _ignored_path(hass)
    ignored = await hass.async_add_executor_job(_load_ignored, ign_path)

    if msg.get("all"):
        updated: list[dict[str, Any]] = []
    elif msg.get("targets"):
        target_keys = {
            (str(t["statistic_id"]), round(float(t["start_ts"]), 3))
            for t in msg["targets"]
        }
        updated = [
            row
            for row in ignored
            if (str(row.get("statistic_id") or ""), round(float(row.get("start_ts", 0)), 3))
            not in target_keys
        ]
    else:
        target_key = (str(msg.get("statistic_id") or ""), round(float(msg.get("start_ts", 0)), 3))
        updated = [
            row
            for row in ignored
            if (str(row.get("statistic_id") or ""), round(float(row.get("start_ts", 0)), 3))
            != target_key
        ]

    await hass.async_add_executor_job(_save_ignored, ign_path, updated)
    connection.send_result(msg["id"], {"ignored": updated})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/spike_fix",
        vol.Required("targets"): [
            vol.Schema(
                {
                    vol.Required("statistic_id"): str,
                    vol.Required("start_ts"): vol.Coerce(float),
                }
            )
        ],
        vol.Optional("strategy", default=DEFAULT_STRATEGY): vol.In(REPAIR_STRATEGIES),
        vol.Optional("lookback_days"): vol.All(int, vol.Range(min=0, max=3650)),
        vol.Optional("update_state", default=False): bool,
        vol.Optional("dry_run", default=True): bool,
    }
)
@websocket_api.async_response
async def ws_spike_fix(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Preview or apply selected anomaly fixes with an automatic atomic backup."""
    opts = _current_options(hass)
    strategy = str(msg["strategy"])
    lookback = int(msg.get("lookback_days", opts[CONF_DEFAULT_LOOKBACK_DAYS]))
    update_state = bool(msg["update_state"])
    dry_run = bool(msg["dry_run"])
    target_keys = {(t["statistic_id"], round(float(t["start_ts"]), 3)) for t in msg["targets"]}
    target_ids = sorted({t["statistic_id"] for t in msg["targets"]})

    start_time = (
        datetime.now(timezone.utc) - timedelta(days=lookback)
        if lookback > 0
        else None
    )
    series_map = await async_load_statistics_series(
        hass, target_ids, start_time=start_time, table=TABLE_STATISTICS
    )
    cfg = DetectionConfig(
        detect_negative_jumps=opts[CONF_DETECT_NEGATIVE_JUMPS],
        detect_zero_drops=opts[CONF_DETECT_ZERO_DROPS],
        outlier_enabled=opts[CONF_OUTLIER_ENABLED],
        outlier_min_abs_delta=opts[CONF_OUTLIER_MIN_ABS_DELTA],
    )
    all_anomalies = []
    points_by_id = {}
    for stat_id, series in series_map.items():
        points_by_id[stat_id] = series.points
        all_anomalies.extend(
            detect_anomalies(
                stat_id,
                series.points,
                cfg,
                table=TABLE_STATISTICS,
                unit_of_measurement=series.unit_of_measurement,
            )
        )

    plan = [
        item
        for item in build_fix_plan(all_anomalies, points_by_id, strategy=strategy)
        if (item.statistic_id, round(item.start_ts, 3)) in target_keys
    ]

    if dry_run or not plan:
        connection.send_result(
            msg["id"],
            {
                "dry_run": True,
                "applied": 0,
                "backup_id": None,
                "plan": [item.to_dict() for item in plan],
            },
        )
        return

    entries = [
        BackupEntry(
            statistic_id=item.statistic_id,
            table=item.table,
            unit_of_measurement=item.unit_of_measurement,
            start_ts=item.start_ts,
            old_state=item.old_state,
            new_state=item.new_state,
            old_sum=item.old_sum,
            applied_adjustment=item.adjustment,
            state_updated=bool(update_state and item.new_state is not None),
        )
        for item in plan
    ]

    backup_dir = _backup_dir(hass)
    try:
        record = await hass.async_add_executor_job(
            lambda: create_backup(
                backup_dir,
                module=MODULE_SPIKE_CLEANER,
                strategy=strategy,
                update_state=update_state,
                entries=entries,
                status=BACKUP_STATUS_PENDING,
            )
        )
    except OSError as err:
        connection.send_error(msg["id"], "backup_failed", f"Could not persist backup: {err}")
        return

    try:
        for item in plan:
            if abs(item.adjustment) > 0:
                apply_sum_adjustment(
                    hass,
                    statistic_id=item.statistic_id,
                    start_ts=item.start_ts,
                    adjustment=item.adjustment,
                    unit_of_measurement=item.unit_of_measurement,
                )
            if update_state and item.new_state is not None:
                await async_update_statistic_state(
                    hass,
                    statistic_id=item.statistic_id,
                    start_ts=item.start_ts,
                    new_state=item.new_state,
                    table=item.table,
                )
        await async_wait_recorder_done(hass)
    except Exception as err:
        err_msg = str(err)
        await hass.async_add_executor_job(
            lambda: update_backup_status(
                backup_dir, record.backup_id, BACKUP_STATUS_FAILED, error=err_msg
            )
        )
        connection.send_error(msg["id"], "apply_failed", str(err))
        return

    await hass.async_add_executor_job(
        lambda: update_backup_status(backup_dir, record.backup_id, BACKUP_STATUS_APPLIED)
    )

    await hass.async_add_executor_job(
        lambda: prune_backups(
            backup_dir,
            max_count=opts[CONF_BACKUP_RETENTION_COUNT],
            max_age_days=opts[CONF_BACKUP_RETENTION_DAYS],
        )
    )

    last_path = _last_scan_path(hass)
    prev_scan = await hass.async_add_executor_job(_load_last_scan, last_path)
    if prev_scan and isinstance(prev_scan.get("plan"), list):
        remaining = [
            row
            for row in prev_scan["plan"]
            if (row.get("statistic_id"), round(float(row.get("start_ts", 0)), 3))
            not in target_keys
        ]
        prev_scan["plan"] = remaining
        prev_scan["anomaly_count"] = len(remaining)
        await hass.async_add_executor_job(_save_last_scan, last_path, prev_scan)

    connection.send_result(
        msg["id"],
        {
            "dry_run": False,
            "applied": len(plan),
            "backup_id": record.backup_id,
        },
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/backups_list",
    }
)
@websocket_api.async_response
async def ws_backups_list(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """List stored atomic backups sorted newest first."""
    records = await hass.async_add_executor_job(list_backups, _backup_dir(hass))
    connection.send_result(
        msg["id"],
        {"backups": [r.to_summary_dict() for r in records]},
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/backup_details",
        vol.Required("backup_id"): str,
    }
)
@websocket_api.async_response
async def ws_backup_details(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return full entry details for a stored backup/snapshot."""
    backup_id = str(msg["backup_id"])
    try:
        record = await hass.async_add_executor_job(load_backup, _backup_dir(hass), backup_id)
    except (FileNotFoundError, ValueError) as err:
        connection.send_error(msg["id"], "not_found", str(err))
        return

    entries = []
    for entry in record.entries:
        row = entry.to_dict()
        row["local_time"] = _format_local_time(entry.start_ts)
        entries.append(row)

    connection.send_result(
        msg["id"],
        {
            "backup_id": record.backup_id,
            "module": record.module,
            "strategy": record.strategy,
            "entries": entries,
        },
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/backup_create",
    }
)
@websocket_api.async_response
async def ws_backup_create(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Create a manual atomic snapshot of the latest state/sum of Energy Dashboard statistics."""
    opts = _current_options(hass)
    stat_ids = await async_get_energy_dashboard_statistic_ids(hass)
    series_map = await async_load_statistics_series(
        hass, stat_ids, start_time=None, table=TABLE_STATISTICS
    )

    entries: list[BackupEntry] = []
    for stat_id, series in sorted(series_map.items()):
        if not series.points:
            continue
        latest = series.points[-1]
        entries.append(
            BackupEntry(
                statistic_id=stat_id,
                table=TABLE_STATISTICS,
                unit_of_measurement=series.unit_of_measurement,
                start_ts=latest.start_ts,
                old_state=latest.state,
                new_state=latest.state,
                old_sum=latest.sum,
                applied_adjustment=0.0,
                state_updated=False,
            )
        )

    backup_dir = _backup_dir(hass)
    record = await hass.async_add_executor_job(
        lambda: create_backup(
            backup_dir,
            module="manual",
            strategy="manual_snapshot",
            update_state=False,
            entries=entries,
        )
    )
    await hass.async_add_executor_job(
        lambda: prune_backups(
            backup_dir,
            max_count=opts[CONF_BACKUP_RETENTION_COUNT],
            max_age_days=opts[CONF_BACKUP_RETENTION_DAYS],
        )
    )
    connection.send_result(msg["id"], {"backup": record.to_summary_dict()})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/backup_delete",
        vol.Required("backup_id"): str,
    }
)
@websocket_api.async_response
async def ws_backup_delete(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Delete a stored backup snapshot by ID."""
    backup_id = str(msg["backup_id"])
    try:
        deleted = await hass.async_add_executor_job(
            delete_backup, _backup_dir(hass), backup_id
        )
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_id", str(err))
        return
    if not deleted:
        connection.send_error(msg["id"], "not_found", f"Backup not found: {backup_id}")
        return
    connection.send_result(msg["id"], {"deleted": True, "backup_id": backup_id})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/backup_undo",
        vol.Required("backup_id"): str,
        vol.Optional("dry_run", default=True): bool,
        vol.Optional("force", default=False): bool,
    }
)
@websocket_api.async_response
async def ws_backup_undo(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Preview or apply conflict-safe undo for a stored backup snapshot."""
    backup_dir = _backup_dir(hass)
    backup_id = str(msg["backup_id"])
    dry_run = bool(msg["dry_run"])
    force = bool(msg.get("force", False))

    try:
        record = await hass.async_add_executor_job(load_backup, backup_dir, backup_id)
    except (FileNotFoundError, ValueError) as err:
        connection.send_error(msg["id"], "not_found", str(err))
        return

    overlapping = await hass.async_add_executor_job(
        find_newer_overlapping_backups, backup_dir, record
    )

    from dataclasses import replace as dc_replace

    def _vals_differ(expected: float | None, actual: float | None) -> bool:
        if expected is None and actual is None:
            return False
        if expected is None or actual is None:
            return True
        return abs(float(actual) - float(expected)) > 1e-4

    # Track entries by original index so per-entry `undone=True` progress is persisted
    # atomically after each verified step (prevents double-inverting legacy offsets on retry).
    indexed_entries: list[tuple[int, BackupEntry]] = [
        (idx, entry) for idx, entry in enumerate(record.entries) if not entry.undone
    ]
    all_entries: list[BackupEntry] = list(record.entries)

    # For `pending` / `failed` backups, strictly classify every non-undone entry as
    # `executed`, `not_executed`, or `ambiguous` against persisted old/expected-new values.
    # Never blindly invert an unproven `adjust` offset or overwrite an ambiguous row!
    is_recovery = record.status in (BACKUP_STATUS_PENDING, BACKUP_STATUS_FAILED)
    newly_done_recovery: list[tuple[int, BackupEntry]] = []
    narrowed_recovery_updates: list[tuple[int, BackupEntry]] = []
    if is_recovery:
        executed_indexed: list[tuple[int, BackupEntry]] = []
        ambiguous_details: list[dict[str, Any]] = []
        row_lookup_cache: dict[tuple[str, str], dict[float, tuple[float | None, float | None]]] = {}

        async def _get_cur_row(entry: BackupEntry) -> tuple[float | None, float | None] | None:
            key = (entry.statistic_id, entry.table)
            if key not in row_lookup_cache:
                group_ts = [
                    item.start_ts
                    for _, item in indexed_entries
                    if (item.statistic_id, item.table) == key
                ]
                row_lookup_cache[key] = await async_load_statistic_rows_map(
                    hass, statistic_id=entry.statistic_id, start_timestamps=group_ts, table=entry.table
                )
            return row_lookup_cache[key].get(entry.start_ts)

        for idx, e in indexed_entries:
            cur = await _get_cur_row(e)
            if e.action == "insert":
                if cur is None:
                    continue  # not_executed
                cur_state, cur_sum = cur
                check_sum = e.sum_recorded or (e.new_sum is not None)
                check_state = e.state_recorded or (e.new_state is not None)
                if not check_sum and not check_state:
                    ambiguous_details.append(
                        {"statistic_id": e.statistic_id, "table": e.table, "start_ts": e.start_ts, "action": "insert", "reason": "no_expected_value"}
                    )
                    continue
                sum_ok = (not check_sum) or (not _vals_differ(e.new_sum, cur_sum))
                state_ok = (not check_state) or (not _vals_differ(e.new_state, cur_state))
                if sum_ok and state_ok:
                    executed_indexed.append((idx, e))
                else:
                    ambiguous_details.append(
                        {
                            "statistic_id": e.statistic_id,
                            "table": e.table,
                            "start_ts": e.start_ts,
                            "action": "insert",
                            "reason": "row_does_not_match_insert",
                            "expected_sum": e.new_sum,
                            "actual_sum": cur_sum,
                            "expected_state": e.new_state,
                            "actual_state": cur_state,
                        }
                    )
            elif e.action == "overwrite":
                if cur is None:
                    ambiguous_details.append(
                        {
                            "statistic_id": e.statistic_id,
                            "table": e.table,
                            "start_ts": e.start_ts,
                            "action": "overwrite",
                            "reason": "missing_overwritten_row",
                            "old_sum": e.old_sum,
                            "expected_sum": e.new_sum,
                            "old_state": e.old_state,
                            "expected_state": e.new_state,
                        }
                    )
                    continue
                cur_state, cur_sum = cur
                check_sum = e.sum_recorded or (e.new_sum is not None)
                check_state = e.state_recorded or (e.new_state is not None)
                matches_new = (
                    ((not check_sum) or (not _vals_differ(e.new_sum, cur_sum)))
                    and ((not check_state) or (not _vals_differ(e.new_state, cur_state)))
                )
                matches_old = (
                    (not _vals_differ(e.old_sum, cur_sum))
                    and (not _vals_differ(e.old_state, cur_state))
                )
                if matches_new and not matches_old:
                    executed_indexed.append((idx, e))
                elif matches_old:
                    continue  # not_executed
                else:
                    ambiguous_details.append(
                        {
                            "statistic_id": e.statistic_id,
                            "table": e.table,
                            "start_ts": e.start_ts,
                            "action": "overwrite",
                            "reason": "row_matches_neither_old_nor_new",
                            "old_sum": e.old_sum,
                            "expected_sum": e.new_sum,
                            "actual_sum": cur_sum,
                            "old_state": e.old_state,
                            "expected_state": e.new_state,
                            "actual_state": cur_state,
                        }
                    )
            else:
                wants_sum = abs(e.applied_adjustment) > 0 and (e.sum_executed is not False)
                wants_state = bool(e.state_updated) and (e.state_executed is not False)
                if not wants_sum and not wants_state:
                    continue  # no-op
                if cur is None:
                    ambiguous_details.append(
                        {"statistic_id": e.statistic_id, "table": e.table, "start_ts": e.start_ts, "action": "adjust", "reason": "missing_row"}
                    )
                    continue
                cur_state, cur_sum = cur
                has_new_state = e.new_state is not None or e.state_recorded

                if e.undo_state == "in_progress":
                    # Classify SUM and STATE independently so a completed sum undo never
                    # hides a still-pending state restore (or an external state edit).
                    if not wants_sum:
                        s_stat = "done"
                    elif e.target_undo_sum is None or e.pre_undo_sum is None:
                        s_stat = "ambiguous"
                    elif not _vals_differ(e.target_undo_sum, cur_sum):
                        s_stat = "done"
                    elif not _vals_differ(e.pre_undo_sum, cur_sum):
                        s_stat = "pending"
                    else:
                        s_stat = "ambiguous"

                    if not wants_state:
                        st_stat = "done"
                    elif not _vals_differ(e.old_state, cur_state):
                        st_stat = "done"
                    elif has_new_state and not _vals_differ(e.new_state, cur_state):
                        st_stat = "pending"
                    else:
                        st_stat = "ambiguous"

                    if s_stat == "ambiguous" or st_stat == "ambiguous":
                        ambiguous_details.append(
                            {
                                "statistic_id": e.statistic_id,
                                "table": e.table,
                                "start_ts": e.start_ts,
                                "action": "adjust",
                                "reason": "ambiguous_after_interrupted_undo",
                                "sum_status": s_stat,
                                "state_status": st_stat,
                                "expected_sum": e.pre_undo_sum,
                                "target_undo_sum": e.target_undo_sum,
                                "actual_sum": cur_sum,
                                "old_state": e.old_state,
                                "expected_state": e.new_state,
                                "actual_state": cur_state,
                            }
                        )
                    elif s_stat == "done" and st_stat == "done":
                        newly_done_recovery.append((idx, e))
                    else:
                        executed_indexed.append((idx, e))
                    continue

                # Idle `adjust` entry in recovery: check SUM and STATE separately.
                # Unchanged sum MUST NEVER serve as proof for a state-only change!
                if not wants_sum:
                    s_stat = "skip"
                elif e.old_sum is None or cur_sum is None:
                    s_stat = "ambiguous"
                elif not _vals_differ(round(e.old_sum + e.applied_adjustment, 6), cur_sum):
                    s_stat = "executed"
                elif not _vals_differ(e.old_sum, cur_sum):
                    s_stat = "not_executed"
                else:
                    s_stat = "ambiguous"

                if not wants_state:
                    st_stat = "skip"
                elif has_new_state and not _vals_differ(e.old_state, e.new_state):
                    # No-op state change (old == new) must never serve as proof of execution.
                    st_stat = "not_executed" if not _vals_differ(e.old_state, cur_state) else "ambiguous"
                elif has_new_state and not _vals_differ(e.new_state, cur_state):
                    st_stat = "executed"
                elif not _vals_differ(e.old_state, cur_state):
                    st_stat = "not_executed"
                else:
                    st_stat = "ambiguous"

                if s_stat == "ambiguous" or st_stat == "ambiguous":
                    ambiguous_details.append(
                        {
                            "statistic_id": e.statistic_id,
                            "table": e.table,
                            "start_ts": e.start_ts,
                            "action": "adjust",
                            "reason": "row_matches_neither_old_nor_new",
                            "sum_status": s_stat,
                            "state_status": st_stat,
                            "old_sum": e.old_sum,
                            "expected_sum": round(e.old_sum + e.applied_adjustment, 6) if e.old_sum is not None else None,
                            "actual_sum": cur_sum,
                            "old_state": e.old_state,
                            "expected_state": e.new_state,
                            "actual_state": cur_state,
                        }
                    )
                elif s_stat == "executed" or st_stat == "executed":
                    sum_exec = s_stat == "executed"
                    state_exec = st_stat == "executed"
                    narrowed = dc_replace(
                        e,
                        sum_executed=sum_exec,
                        state_executed=state_exec,
                    )
                    executed_indexed.append((idx, narrowed))
                    if e.sum_executed != sum_exec or e.state_executed != state_exec:
                        narrowed_recovery_updates.append((idx, narrowed))
                # else: all requested fields are provably `not_executed` -> skip!

        if ambiguous_details:
            connection.send_error(
                msg["id"],
                "ambiguous_recovery",
                f"Recovery aborted: {len(ambiguous_details)} row(s) in '{backup_id}' are ambiguous and cannot be safely undone.",
            )
            return

        if newly_done_recovery and not dry_run:
            for idx, e in newly_done_recovery:
                all_entries[idx] = dc_replace(e, undone=True, undo_state="done")
            snap = list(all_entries)
            await hass.async_add_executor_job(
                lambda: update_backup_status(backup_dir, backup_id, record.status, entries=snap)
            )

        if not executed_indexed and newly_done_recovery and not dry_run:
            await hass.async_add_executor_job(mark_backup_reverted, backup_dir, backup_id)
            connection.send_result(
                msg["id"],
                {
                    "dry_run": False,
                    "backup_id": backup_id,
                    "reverted": len(newly_done_recovery),
                    "deleted_rows": 0,
                    "restored_rows": 0,
                    "conflicts": 0,
                    "forced": bool(force),
                    "overlapping_backups": overlapping,
                },
            )
            return

        if not (force and executed_indexed):
            connection.send_error(
                msg["id"],
                "invalid_status",
                f"Backup '{backup_id}' has status '{record.status}' and cannot be undone."
                if not executed_indexed
                else (
                    f"Backup '{backup_id}' is marked '{record.status}' but {len(executed_indexed)} "
                    "confirmed committed change(s) were found in Recorder; pass force=true to safely recover."
                ),
            )
            return
        if narrowed_recovery_updates and not dry_run:
            for idx, narrowed in narrowed_recovery_updates:
                all_entries[idx] = narrowed
            snap = list(all_entries)
            await hass.async_add_executor_job(
                lambda: update_backup_status(backup_dir, backup_id, record.status, entries=snap)
            )
        indexed_entries = executed_indexed

    # Phase 1: Group remaining entries & inspect ALL affected rows before making any change.
    inserts_by_key: dict[tuple[str, str], list[tuple[int, BackupEntry]]] = {}
    overwrites_by_key: dict[tuple[str, str], list[tuple[int, BackupEntry]]] = {}
    adjust_entries: list[tuple[int, BackupEntry]] = []
    for idx, entry in indexed_entries:
        if entry.action == "insert":
            inserts_by_key.setdefault((entry.statistic_id, entry.table), []).append((idx, entry))
        elif entry.action == "overwrite":
            overwrites_by_key.setdefault((entry.statistic_id, entry.table), []).append((idx, entry))
        else:
            adjust_entries.append((idx, entry))

    conflict_details: list[dict[str, Any]] = []
    for (stat_id, table), group in list(inserts_by_key.items()) + list(overwrites_by_key.items()):
        timestamps = [e.start_ts for _, e in group]
        cur_map = await async_load_statistic_rows_map(
            hass, statistic_id=stat_id, start_timestamps=timestamps, table=table
        )
        for _idx, e in group:
            if e.start_ts not in cur_map:
                conflict_details.append(
                    {
                        "statistic_id": stat_id,
                        "table": table,
                        "start_ts": e.start_ts,
                        "action": e.action,
                        "reason": "missing_row",
                        "expected_sum": e.new_sum,
                        "actual_sum": None,
                        "expected_state": e.new_state,
                        "actual_state": None,
                    }
                )
                continue
            cur_state, cur_sum = cur_map[e.start_ts]
            # Strictly detect NULL->number and number->NULL whenever the field was explicitly recorded.
            check_sum = e.sum_recorded or (e.new_sum is not None)
            check_state = e.state_recorded or (e.new_state is not None)
            sum_mismatch = _vals_differ(e.new_sum, cur_sum) if check_sum else False
            state_mismatch = _vals_differ(e.new_state, cur_state) if check_state else False
            if sum_mismatch or state_mismatch:
                conflict_details.append(
                    {
                        "statistic_id": stat_id,
                        "table": table,
                        "start_ts": e.start_ts,
                        "action": e.action,
                        "reason": "sum_mismatch" if sum_mismatch else "state_mismatch",
                        "expected_sum": e.new_sum,
                        "actual_sum": cur_sum,
                        "expected_state": e.new_state,
                        "actual_state": cur_state,
                    }
                )

    if dry_run or record.is_reverted:
        connection.send_result(
            msg["id"],
            {
                "dry_run": True,
                "backup_id": record.backup_id,
                "status": record.status,
                "already_reverted": record.is_reverted,
                "entry_count": len(record.entries),
                "pending_entry_count": len(indexed_entries),
                "insert_count": sum(1 for _, e in indexed_entries if e.action == "insert"),
                "overwrite_count": sum(1 for _, e in indexed_entries if e.action == "overwrite"),
                "adjust_count": sum(1 for _, e in indexed_entries if e.action == "adjust"),
                "conflicts": len(conflict_details),
                "conflict_details": conflict_details,
                "total_adjustment": record.total_adjustment,
                "overlapping_backups": overlapping,
            },
        )
        return

    # Never silently overwrite later edits unless the caller explicitly passes force=True.
    if conflict_details and not force:
        connection.send_error(
            msg["id"],
            "conflict",
            f"Undo aborted: {len(conflict_details)} row(s) changed or missing after backup '{backup_id}'. "
            "Review conflicts or pass force=true to override.",
        )
        return

    # Phase 2: Execute & verify per group / entry, persisting `undone=True` after each step
    # so retries after partial failure never double-invert offsets.
    deleted_rows = 0
    restored_rows = 0
    for (stat_id, table), group in inserts_by_key.items():
        ts_list = [e.start_ts for _, e in group]
        deleted_rows += await async_delete_statistic_rows(
            hass,
            statistic_id=stat_id,
            start_timestamps=ts_list,
            table=table,
        )
        ok, remaining = await async_verify_rows_deleted(
            hass, statistic_id=stat_id, start_timestamps=ts_list, table=table
        )
        if not ok:
            connection.send_error(
                msg["id"],
                "undo_verify_failed",
                f"Undo verification failed: {len(remaining)} inserted row(s) still present in {stat_id} ({table}).",
            )
            return
        for idx, e in group:
            all_entries[idx] = dc_replace(e, undone=True)
        await hass.async_add_executor_job(
            lambda: update_backup_status(
                backup_dir, backup_id, record.status, entries=list(all_entries)
            )
        )

    for (stat_id, table), group in overwrites_by_key.items():
        restore_rows = [(e.start_ts, e.old_state, e.old_sum) for _, e in group]
        restored_rows += await async_restore_statistic_rows(
            hass, statistic_id=stat_id, rows=restore_rows, table=table
        )
        expected = [(e.start_ts, e.old_state, e.old_sum) for _, e in group]
        ok, mismatches, _ = await async_verify_statistic_rows(
            hass, statistic_id=stat_id, expected_rows=expected, table=table
        )
        if not ok:
            connection.send_error(
                msg["id"],
                "undo_verify_failed",
                f"Undo verification failed: {len(mismatches)} restored row(s) mismatch in {stat_id} ({table}).",
            )
            return
        for idx, e in group:
            all_entries[idx] = dc_replace(e, undone=True)
        await hass.async_add_executor_job(
            lambda: update_backup_status(
                backup_dir, backup_id, record.status, entries=list(all_entries)
            )
        )

    # Also guard normal `adjust` entries when a newer overlapping backup exists
    if adjust_entries and overlapping and not force and not is_recovery:
        connection.send_error(
            msg["id"],
            "conflict",
            f"Undo aborted: {len(overlapping)} newer overlapping backup(s) modified the same statistic(s). "
            "Review overlaps or pass force=true to override.",
        )
        return

    for idx, entry in adjust_entries:
        cur_map = await async_load_statistic_rows_map(
            hass,
            statistic_id=entry.statistic_id,
            start_timestamps=[entry.start_ts],
            table=entry.table,
        )
        cur_row = cur_map.get(entry.start_ts)
        # Never invert an offset or update state when the anchor row is missing.
        if cur_row is None:
            connection.send_error(
                msg["id"],
                "ambiguous_undo",
                f"Undo aborted: anchor row missing for {entry.statistic_id} at {entry.start_ts}.",
            )
            return
        cur_state, cur_sum = cur_row
        wants_sum = abs(entry.applied_adjustment) > 0 and (entry.sum_executed is not False)
        wants_state = bool(entry.state_updated) and (entry.state_executed is not False)

        if wants_sum and cur_sum is None:
            connection.send_error(
                msg["id"],
                "ambiguous_undo",
                f"Undo aborted: anchor row sum is NULL for {entry.statistic_id} at {entry.start_ts}.",
            )
            return

        # Evaluate SUM and STATE independently so an interrupted undo that already
        # reverted `sum` still restores `state` (including NULL and state-only entries).
        need_sum = False
        need_state = False
        pre_sum: float | None = entry.pre_undo_sum
        target_sum: float | None = entry.target_undo_sum

        if entry.undo_state == "in_progress":
            if wants_sum:
                if target_sum is None or pre_sum is None:
                    connection.send_error(
                        msg["id"],
                        "ambiguous_undo",
                        f"Undo aborted: interrupted offset for {entry.statistic_id} at {entry.start_ts} "
                        "lacks persisted pre/target sums.",
                    )
                    return
                if not _vals_differ(target_sum, cur_sum):
                    need_sum = False  # sum already reverted before crash
                elif not _vals_differ(pre_sum, cur_sum):
                    need_sum = True  # sum not yet reverted before crash
                else:
                    connection.send_error(
                        msg["id"],
                        "ambiguous_undo",
                        f"Undo aborted: interrupted offset for {entry.statistic_id} at {entry.start_ts} "
                        "is neither at pre-undo nor target-undo sum.",
                    )
                    return
            if wants_state:
                need_state = _vals_differ(entry.old_state, cur_state)
        else:
            pre_sum = cur_sum
            target_sum = (
                round(cur_sum - entry.applied_adjustment, 6)
                if wants_sum and cur_sum is not None
                else cur_sum
            )
            need_sum = wants_sum
            need_state = wants_state and _vals_differ(entry.old_state, cur_state)

            in_progress_entry = dc_replace(
                entry,
                undo_state="in_progress",
                pre_undo_sum=pre_sum,
                target_undo_sum=target_sum,
            )
            all_entries[idx] = in_progress_entry
            snap = list(all_entries)
            await hass.async_add_executor_job(
                lambda: update_backup_status(backup_dir, backup_id, record.status, entries=snap)
            )
            entry = in_progress_entry

        if need_sum:
            apply_sum_adjustment(
                hass,
                statistic_id=entry.statistic_id,
                start_ts=entry.start_ts,
                adjustment=-entry.applied_adjustment,
                unit_of_measurement=entry.unit_of_measurement,
            )
        if need_state:
            await async_update_statistic_state(
                hass,
                statistic_id=entry.statistic_id,
                start_ts=entry.start_ts,
                new_state=entry.old_state,
                table=entry.table,
            )
        if need_sum or need_state:
            await async_wait_recorder_done(hass)

        # Always verify BOTH requested fields (sum and/or state, including state-only and NULL).
        if wants_sum or wants_state:
            ok, mismatches, _ = await async_verify_statistic_rows(
                hass,
                statistic_id=entry.statistic_id,
                expected_rows=[
                    (
                        entry.start_ts,
                        entry.old_state if wants_state else None,
                        target_sum if wants_sum else None,
                    )
                ],
                table=entry.table,
                check_state=wants_state,
                check_sum=wants_sum,
            )
            if not ok:
                connection.send_error(
                    msg["id"],
                    "undo_verify_failed",
                    f"Undo verification failed for {entry.statistic_id}: {len(mismatches)} mismatch(es).",
                )
                return

        all_entries[idx] = dc_replace(entry, undone=True, undo_state="done")
        snap = list(all_entries)
        await hass.async_add_executor_job(
            lambda: update_backup_status(backup_dir, backup_id, record.status, entries=snap)
        )

    await hass.async_add_executor_job(mark_backup_reverted, backup_dir, backup_id)
    connection.send_result(
        msg["id"],
        {
            "dry_run": False,
            "backup_id": backup_id,
            "reverted": len(record.entries),
            "deleted_rows": deleted_rows,
            "restored_rows": restored_rows,
            "conflicts": len(conflict_details),
            "forced": bool(conflict_details and force),
            "overlapping_backups": overlapping,
        },
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/settings_update",
        vol.Optional(CONF_DEFAULT_LOOKBACK_DAYS): vol.All(int, vol.Range(min=0, max=3650)),
        vol.Optional(CONF_DEFAULT_STRATEGY): vol.In(REPAIR_STRATEGIES),
        vol.Optional(CONF_BACKUP_RETENTION_COUNT): vol.All(int, vol.Range(min=0, max=200)),
        vol.Optional(CONF_BACKUP_RETENTION_DAYS): vol.All(int, vol.Range(min=0, max=3650)),
        vol.Optional(CONF_STALE_SCAN_DAYS): vol.All(int, vol.Range(min=0, max=365)),
        vol.Optional(CONF_STALE_SENSOR_HOURS): vol.All(int, vol.Range(min=0, max=720)),
        vol.Optional(CONF_DETECT_NEGATIVE_JUMPS): bool,
        vol.Optional(CONF_DETECT_ZERO_DROPS): bool,
        vol.Optional(CONF_OUTLIER_ENABLED): bool,
        vol.Optional(CONF_OUTLIER_MIN_ABS_DELTA): vol.All(vol.Coerce(float), vol.Range(min=0.0, max=10000.0)),
        vol.Optional(CONF_EXCLUDED_STATISTICS): [str],
        vol.Optional(CONF_OVERTRACKING_MIN_KWH): vol.All(vol.Coerce(float), vol.Range(min=0.0, max=100.0)),
        vol.Optional(CONF_METER_DRIFT_THRESHOLD_PCT): vol.All(vol.Coerce(float), vol.Range(min=0.0, max=100.0)),
        vol.Optional(CONF_STARTUP_REMINDER_ENABLED): bool,
        vol.Optional(CONF_MOOD_RED_THRESHOLD): vol.All(int, vol.Range(min=1, max=1000)),
        vol.Optional(CONF_SHOW_SENSOR_IDS): bool,
    }
)
@websocket_api.async_response
async def ws_settings_update(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Update global toolbox options directly from the sidebar panel."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Config entry not found")
        return

    new_opts = dict(entry.options)
    for key in (
        CONF_DEFAULT_LOOKBACK_DAYS,
        CONF_DEFAULT_STRATEGY,
        CONF_BACKUP_RETENTION_COUNT,
        CONF_BACKUP_RETENTION_DAYS,
        CONF_STALE_SCAN_DAYS,
        CONF_STALE_SENSOR_HOURS,
        CONF_DETECT_NEGATIVE_JUMPS,
        CONF_DETECT_ZERO_DROPS,
        CONF_OUTLIER_ENABLED,
        CONF_OUTLIER_MIN_ABS_DELTA,
        CONF_EXCLUDED_STATISTICS,
        CONF_OVERTRACKING_MIN_KWH,
        CONF_METER_DRIFT_THRESHOLD_PCT,
        CONF_STARTUP_REMINDER_ENABLED,
        CONF_MOOD_RED_THRESHOLD,
        CONF_SHOW_SENSOR_IDS,
    CONF_WHATS_NEW_SEEN_ID,
    CONF_UI_STATE,
    ):
        if key in msg:
            new_opts[key] = msg[key]

    hass.config_entries.async_update_entry(entry, options=new_opts)
    connection.send_result(msg["id"], {"options": _current_options(hass)})


def _parse_fee_periods(raw_periods: list[dict[str, Any]]) -> list[FeePeriod]:
    periods: list[FeePeriod] = []
    for item in raw_periods:
        end_val = item.get(CONF_PERIOD_END) or None
        periods.append(
            FeePeriod(
                start=date.fromisoformat(str(item[CONF_PERIOD_START])),
                end=date.fromisoformat(str(end_val)) if end_val else None,
                monthly_fee=float(item[CONF_PERIOD_FEE]),
                billing_cycle=str(item.get(CONF_PERIOD_CYCLE, "monthly")),
            )
        )
    periods.sort(key=lambda p: p.start)
    return periods


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/base_fee_list",
    }
)
@websocket_api.async_response
async def ws_base_fee_list(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """List configured base fees with live entity IDs and Energy Dashboard linkage."""
    entry = _get_entry(hass)
    raw_list = list(entry.options.get(CONF_BASE_FEES) or []) if entry else []
    entity_map = hass.data.get(DOMAIN, {}).get("base_fee_entity_map", {})

    ed_data = await async_get_energy_dashboard_data(hass)
    ed_sources = extract_source_entries(ed_data)
    ed_stat_ids = {s["statistic_id"] for s in ed_sources}
    ed_cost_ids = {s.get("cost_statistic_id") for s in ed_sources if s.get("cost_statistic_id")}

    today = dt_util.now().date()
    currency = hass.config.currency or "EUR"
    items: list[dict[str, Any]] = []
    for cfg in raw_list:
        if not isinstance(cfg, dict):
            continue
        fee_id = str(cfg.get("id") or "")
        e_map = entity_map.get(fee_id, {})
        energy_eid = e_map.get("energy_entity_id")
        cost_eid = e_map.get("cost_entity_id")
        linked = bool(
            energy_eid
            and cost_eid
            and energy_eid in ed_stat_ids
            and cost_eid in ed_cost_ids
        )
        active_fee = None
        active_cycle = None
        try:
            active_period = period_for_day(today, _parse_fee_periods(cfg.get("periods") or []))
            if active_period is not None:
                active_fee = active_period.monthly_fee
                active_cycle = active_period.billing_cycle
        except (KeyError, ValueError, TypeError):
            pass

        items.append(
            {
                **cfg,
                "energy_entity_id": energy_eid,
                "cost_entity_id": cost_eid,
                "linked": linked,
                "active_fee": active_fee,
                "active_cycle": active_cycle,
                "currency": currency,
            }
        )

    managed_eids = {
        str(i.get("energy_entity_id") or "")
        for i in items
        if i.get("energy_entity_id")
    }
    external_base_fees: list[dict[str, str]] = []
    for s in ed_sources:
        sid = str(s.get("statistic_id") or "")
        cid = str(s.get("cost_statistic_id") or "")
        if sid and sid not in managed_eids and _is_base_fee_source(sid, cid):
            external_base_fees.append(
                {
                    "statistic_id": sid,
                    "cost_statistic_id": cid,
                }
            )

    connection.send_result(
        msg["id"],
        {"currency": currency, "items": items, "external_base_fees": external_base_fees},
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/base_fee_save",
        vol.Optional("fee_id"): str,
        vol.Required("name"): str,
        vol.Required("energy_type"): vol.In(ENERGY_TYPES),
        vol.Optional(CONF_GAS_UNIT, default=GAS_UNIT_M3): vol.In(GAS_UNITS),
        vol.Required("booking_mode"): vol.In(BOOKING_MODES),
        vol.Required("periods"): [
            vol.Schema(
                {
                    vol.Required(CONF_PERIOD_START): str,
                    vol.Optional(CONF_PERIOD_END): vol.Any(str, None),
                    vol.Required(CONF_PERIOD_FEE): vol.Coerce(float),
                    vol.Optional(CONF_PERIOD_CYCLE, default="monthly"): vol.In(BILLING_CYCLES),
                }
            )
        ],
    }
)
@websocket_api.async_response
async def ws_base_fee_save(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Create or update a base fee configuration."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Config entry not found")
        return

    name = msg["name"].strip()
    if not name:
        connection.send_error(msg["id"], "invalid_input", "Name must not be empty.")
        return

    try:
        parsed_periods = _parse_fee_periods(msg["periods"])
    except (KeyError, ValueError, TypeError) as err:
        connection.send_error(msg["id"], "invalid_input", f"Invalid period: {err}")
        return

    err_msg = validate_periods(parsed_periods)
    if err_msg:
        connection.send_error(msg["id"], "invalid_input", err_msg)
        return

    fee_id = str(msg.get("fee_id") or "").strip() or uuid.uuid4().hex[:8]
    normalized_periods = [
        {
            CONF_PERIOD_START: p.start.isoformat(),
            CONF_PERIOD_END: p.end.isoformat() if p.end else None,
            CONF_PERIOD_FEE: round(p.monthly_fee, 4),
            CONF_PERIOD_CYCLE: p.billing_cycle,
        }
        for p in parsed_periods
    ]
    energy_type = str(msg["energy_type"])
    gas_unit = str(msg.get(CONF_GAS_UNIT) or GAS_UNIT_M3)
    if energy_type != "gas":
        gas_unit = GAS_UNIT_M3
    new_item = {
        "id": fee_id,
        "name": name,
        "energy_type": energy_type,
        CONF_GAS_UNIT: gas_unit,
        "booking_mode": str(msg["booking_mode"]),
        "periods": normalized_periods,
    }

    current_list = [
        item for item in (entry.options.get(CONF_BASE_FEES) or []) if isinstance(item, dict)
    ]
    updated_list = [item for item in current_list if item.get("id") != fee_id]
    updated_list.append(new_item)

    new_opts = dict(entry.options)
    new_opts[CONF_BASE_FEES] = updated_list
    hass.config_entries.async_update_entry(entry, options=new_opts)
    connection.send_result(msg["id"], {"item": new_item})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/base_fee_delete",
        vol.Required("fee_id"): str,
    }
)
@websocket_api.async_response
async def ws_base_fee_delete(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Delete a base fee configuration and remove its registered entities."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Config entry not found")
        return

    fee_id = str(msg["fee_id"])
    current_list = [
        item for item in (entry.options.get(CONF_BASE_FEES) or []) if isinstance(item, dict)
    ]
    updated_list = [item for item in current_list if item.get("id") != fee_id]
    if len(updated_list) == len(current_list):
        connection.send_error(msg["id"], "not_found", f"Base fee not found: {fee_id}")
        return

    ent_reg = er.async_get(hass)
    for suffix in ("energy", "cost"):
        unique_id = f"{DOMAIN}_base_fee_{fee_id}_{suffix}"
        if entity_id := ent_reg.async_get_entity_id("sensor", DOMAIN, unique_id):
            ent_reg.async_remove(entity_id)

    dev_reg = dr.async_get(hass)
    if device := dev_reg.async_get_device(identifiers={(DOMAIN, f"base_fee_{fee_id}")}):
        dev_reg.async_remove_device(device.id)

    hass.data.get(DOMAIN, {}).get("base_fee_entity_map", {}).pop(fee_id, None)
    hass.data.get(DOMAIN, {}).get("base_fee_entities_ids", set()).discard(fee_id)

    new_opts = dict(entry.options)
    new_opts[CONF_BASE_FEES] = updated_list
    hass.config_entries.async_update_entry(entry, options=new_opts)
    connection.send_result(msg["id"], {"deleted": True, "id": fee_id})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/base_fee_backfill",
        vol.Required("fee_id"): str,
        vol.Optional("dry_run", default=True): bool,
    }
)
@websocket_api.async_response
async def ws_base_fee_backfill(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Preview or write historic hourly base fee statistics."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Config entry not found")
        return

    fee_id = str(msg["fee_id"])
    dry_run = bool(msg["dry_run"])
    cfg = next(
        (
            item
            for item in (entry.options.get(CONF_BASE_FEES) or [])
            if isinstance(item, dict) and item.get("id") == fee_id
        ),
        None,
    )
    if cfg is None:
        connection.send_error(msg["id"], "not_found", f"Base fee not found: {fee_id}")
        return

    entity_map = hass.data.get(DOMAIN, {}).get("base_fee_entity_map", {}).get(fee_id, {})
    cost_eid = entity_map.get("cost_entity_id")
    if not cost_eid:
        connection.send_error(
            msg["id"], "not_ready", "Cost sensor is not registered yet. Wait a moment and retry."
        )
        return

    backup_dir = _backup_dir(hass)
    pending_backup_id: list[str] = []

    async def _create_pending_bf(entries: list[BackupEntry]) -> None:
        rec = await hass.async_add_executor_job(
            lambda: create_backup(
                backup_dir,
                module=MODULE_BASE_FEE,
                strategy="base_fee_backfill",
                update_state=True,
                entries=entries,
                status=BACKUP_STATUS_PENDING,
            )
        )
        pending_backup_id.append(rec.backup_id)

    try:
        periods = _parse_fee_periods(cfg.get("periods") or [])
        earliest = periods[0].start
        start_dt = dt_util.start_of_local_day(datetime(earliest.year, earliest.month, earliest.day))
        cutoff_dt = dt_util.utcnow().replace(minute=0, second=0, microsecond=0)
        result = await async_backfill_base_fee(
            hass,
            cost_statistic=cost_eid,
            start=start_dt,
            cutoff=cutoff_dt,
            periods=periods,
            dry_run=dry_run,
            booking_mode=str(cfg.get("booking_mode") or "pro_rata"),
            before_write=_create_pending_bf if not dry_run else None,
        )
    except OSError as err:
        connection.send_error(msg["id"], "backup_failed", f"Could not persist backup: {err}")
        return
    except Exception as err:
        from homeassistant.exceptions import HomeAssistantError

        if pending_backup_id:
            err_msg = str(err)
            await hass.async_add_executor_job(
                lambda: update_backup_status(
                    backup_dir, pending_backup_id[0], BACKUP_STATUS_FAILED, error=err_msg
                )
            )
        if isinstance(err, (BaseFeeError, IndexError, ValueError, HomeAssistantError)):
            connection.send_error(msg["id"], "backfill_error", str(err))
            return
        raise

    backup_id: str | None = pending_backup_id[0] if pending_backup_id else None
    if backup_id is not None:
        opts = _current_options(hass)
        await hass.async_add_executor_job(
            lambda: update_backup_status(backup_dir, backup_id, BACKUP_STATUS_APPLIED)
        )
        await hass.async_add_executor_job(
            lambda: prune_backups(
                backup_dir,
                max_count=opts[CONF_BACKUP_RETENTION_COUNT],
                max_age_days=opts[CONF_BACKUP_RETENTION_DAYS],
            )
        )
        async_dispatcher_send(hass, signal_base_fee_sync(fee_id), result.new_total)

    payload = result.as_dict()
    payload["backup_id"] = backup_id
    connection.send_result(msg["id"], payload)


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/overtracking_scan",
    }
)
@websocket_api.async_response
async def ws_overtracking_scan(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Scan hourly statistics to find hours where sum(devices) exceeds grid consumption."""
    opts = _current_options(hass)
    lookback = int(opts[CONF_DEFAULT_LOOKBACK_DAYS])
    start_time = (
        datetime.now(timezone.utc) - timedelta(days=lookback)
        if lookback > 0
        else None
    )

    ed_data = await async_get_energy_dashboard_data(hass)
    entries = extract_source_entries(ed_data)
    grid_ids = sorted(
        {
            e["statistic_id"]
            for e in entries
            if e["category"] == "grid_from"
            and not _is_base_fee_source(e.get("statistic_id"), e.get("cost_statistic_id"))
        }
    )
    device_ids = sorted(
        {e["statistic_id"] for e in entries if e["category"] == "device_consumption"}
    )

    if not grid_ids or not device_ids:
        payload = {
            "scanned_at": datetime.now(timezone.utc).isoformat(),
            "grid_count": len(grid_ids),
            "device_count": len(device_ids),
            "item_count": 0,
            "items": [],
        }
        await hass.async_add_executor_job(_save_last_scan, _overtracking_path(hass), payload)
        connection.send_result(msg["id"], payload)
        return

    all_ids = sorted(set(grid_ids) | set(device_ids))
    series_map = await async_load_statistics_series(
        hass, all_ids, start_time=start_time, table=TABLE_STATISTICS
    )

    grid_deltas = {sid: _series_to_deltas(series_map[sid].points) for sid in grid_ids if sid in series_map}
    grid_units = {sid: series_map[sid].unit_of_measurement for sid in grid_ids if sid in series_map}
    dev_deltas = {sid: _series_to_deltas(series_map[sid].points) for sid in device_ids if sid in series_map}
    dev_units = {sid: series_map[sid].unit_of_measurement for sid in device_ids if sid in series_map}

    found = find_overtracking_hours(
        grid_deltas_by_id=grid_deltas,
        grid_units_by_id=grid_units,
        device_deltas_by_id=dev_deltas,
        device_units_by_id=dev_units,
        primary_grid_id=grid_ids[0],
        threshold_kwh=float(opts[CONF_OVERTRACKING_MIN_KWH]),
    )
    items = [item.to_dict() for item in found]
    payload = {
        "scanned_at": datetime.now(timezone.utc).isoformat(),
        "grid_count": len(grid_ids),
        "device_count": len(device_ids),
        "item_count": len(items),
        "items": items,
    }
    await hass.async_add_executor_job(_save_last_scan, _overtracking_path(hass), payload)
    connection.send_result(msg["id"], payload)


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/overtracking_last_scan",
    }
)
@websocket_api.async_response
async def ws_overtracking_last_scan(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return the persisted result of the last over-tracking scan."""
    data = await hass.async_add_executor_job(_load_last_scan, _overtracking_path(hass))
    connection.send_result(msg["id"], {"scan": data})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/overtracking_fix",
        vol.Required("start_timestamps"): [vol.Coerce(float)],
    }
)
@websocket_api.async_response
async def ws_overtracking_fix(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Shift over-tracked kWh between hour t and hour t+1 on the primary grid sensor."""
    ot_path = _overtracking_path(hass)
    scan = await hass.async_add_executor_job(_load_last_scan, ot_path)
    if not scan or not isinstance(scan.get("items"), list):
        connection.send_error(msg["id"], "not_found", "No over-tracking scan found. Run a check first.")
        return

    target_set = {round(float(ts), 3) for ts in msg["start_timestamps"]}
    to_fix = [
        item
        for item in scan["items"]
        if round(float(item.get("start_ts", 0)), 3) in target_set
    ]
    if not to_fix:
        connection.send_result(msg["id"], {"applied": 0, "backup_id": None, "scan": scan})
        return

    backup_entries: list[BackupEntry] = []
    for item in to_fix:
        sid = str(item["grid_statistic_id"])
        unit = item.get("grid_unit")
        start_ts = float(item["start_ts"])
        next_ts = float(item.get("next_ts", start_ts + 3600.0))
        adj = round(kwh_to_unit(float(item["over_kwh"]), unit), 6)
        if abs(adj) <= 0:
            continue
        # Shift +adj into hour t and -adj out of hour t+1 so cumulative total stays exact
        backup_entries.append(
            BackupEntry(
                statistic_id=sid,
                table=TABLE_STATISTICS,
                unit_of_measurement=unit,
                start_ts=start_ts,
                old_state=None,
                new_state=None,
                old_sum=None,
                applied_adjustment=adj,
                state_updated=False,
            )
        )
        backup_entries.append(
            BackupEntry(
                statistic_id=sid,
                table=TABLE_STATISTICS,
                unit_of_measurement=unit,
                start_ts=next_ts,
                old_state=None,
                new_state=None,
                old_sum=None,
                applied_adjustment=-adj,
                state_updated=False,
            )
        )

    opts = _current_options(hass)
    backup_dir = _backup_dir(hass)
    try:
        record = await hass.async_add_executor_job(
            lambda: create_backup(
                backup_dir,
                module=MODULE_OVERTRACKING,
                strategy="shift_next_hour",
                update_state=False,
                entries=backup_entries,
                status=BACKUP_STATUS_PENDING,
            )
        )
    except OSError as err:
        connection.send_error(msg["id"], "backup_failed", f"Could not persist backup: {err}")
        return

    try:
        for entry in backup_entries:
            apply_sum_adjustment(
                hass,
                statistic_id=entry.statistic_id,
                start_ts=entry.start_ts,
                adjustment=entry.applied_adjustment,
                unit_of_measurement=entry.unit_of_measurement,
            )
        await async_wait_recorder_done(hass)
    except Exception as err:
        err_msg = str(err)
        await hass.async_add_executor_job(
            lambda: update_backup_status(
                backup_dir, record.backup_id, BACKUP_STATUS_FAILED, error=err_msg
            )
        )
        connection.send_error(msg["id"], "overtracking_fix_failed", str(err))
        return

    await hass.async_add_executor_job(
        lambda: update_backup_status(backup_dir, record.backup_id, BACKUP_STATUS_APPLIED)
    )

    await hass.async_add_executor_job(
        lambda: prune_backups(
            backup_dir,
            max_count=opts[CONF_BACKUP_RETENTION_COUNT],
            max_age_days=opts[CONF_BACKUP_RETENTION_DAYS],
        )
    )

    remaining = [
        item
        for item in scan["items"]
        if round(float(item.get("start_ts", 0)), 3) not in target_set
    ]
    scan["items"] = remaining
    scan["item_count"] = len(remaining)
    await hass.async_add_executor_job(_save_last_scan, ot_path, scan)

    connection.send_result(
        msg["id"],
        {
            "applied": len(to_fix),
            "backup_id": record.backup_id,
            "scan": scan,
        },
    )


def _parse_price_periods(raw_periods: list[dict[str, Any]]) -> list[PricePeriod]:
    parsed: list[PricePeriod] = []
    for raw in raw_periods:
        end_val = raw.get(CONF_PERIOD_END)
        off_price = raw.get(CONF_PERIOD_OFF_PEAK_PRICE)
        parsed.append(
            PricePeriod(
                start=date.fromisoformat(str(raw[CONF_PERIOD_START])),
                end=date.fromisoformat(str(end_val)) if end_val else None,
                price=float(raw[CONF_PERIOD_PRICE]),
                off_peak_price=float(off_price) if off_price not in (None, "") else None,
                off_peak_start=str(raw[CONF_PERIOD_OFF_PEAK_START])
                if raw.get(CONF_PERIOD_OFF_PEAK_START)
                else None,
                off_peak_end=str(raw[CONF_PERIOD_OFF_PEAK_END])
                if raw.get(CONF_PERIOD_OFF_PEAK_END)
                else None,
            )
        )
    validate_price_periods(parsed)
    return parsed


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/cost_backfill_list",
    }
)
@websocket_api.async_response
async def ws_cost_backfill_list(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """List saved historic cost profiles and Energy Dashboard sources with cost tracking."""
    entry = _get_entry(hass)
    raw_profiles = [
        item for item in (entry.options.get(CONF_COST_PROFILES) or []) if isinstance(item, dict)
    ] if entry else []

    ed_data = await async_get_energy_dashboard_data(hass)
    ed_sources = extract_source_entries(ed_data)
    ed_by_stat: dict[str, dict[str, Any]] = {str(s["statistic_id"]): s for s in ed_sources}

    available_sources: list[dict[str, Any]] = []
    all_energy_sources: list[dict[str, Any]] = []
    seen_stats: set[str] = set()
    all_cost_statistics: list[str] = []

    for s in ed_sources:
        stat_id = str(s["statistic_id"])
        cat = str(s["category"])
        if cat not in ("grid_from", "grid_to", "gas", "water", "heat"):
            continue
        has_cost = bool(
            s.get("cost_statistic_id")
            or s.get("entity_energy_price")
            or s.get("number_energy_price") is not None
        )
        cost_id = s.get("cost_statistic_id")
        if not cost_id and has_cost:
            suffix = "_compensation" if cat.endswith("_to") else "_cost"
            cost_id = f"{stat_id}{suffix}"
        row = {
            "category": cat,
            "statistic_id": stat_id,
            "cost_statistic_id": str(cost_id) if cost_id else "",
            "has_cost_tracking": has_cost,
            "unit": "m³" if cat in ("gas", "water") else "kWh",
        }
        if has_cost:
            available_sources.append(row)
        if stat_id not in seen_stats:
            all_energy_sources.append(row)
            seen_stats.add(stat_id)

    try:
        from homeassistant.components.recorder.statistics import async_list_statistic_ids

        sum_stats = await async_list_statistic_ids(hass, statistic_type="sum")
        for st in sum_stats:
            sid = str(st.get("statistic_id") or "")
            if not sid:
                continue
            unit = str(st.get("statistics_unit_of_measurement") or "")
            unit_class = str(st.get("unit_class") or "")
            if sid in ed_by_stat:
                for entry_row in all_energy_sources:
                    if entry_row["statistic_id"] == sid and unit:
                        entry_row["unit"] = unit
                continue
            if unit_class not in ("energy", "volume") and unit not in ("kWh", "Wh", "MWh", "GJ", "MJ", "kJ", "J", "m³", "L", "ft³"):
                all_cost_statistics.append(sid)
    except Exception:  # pragma: no cover - defensive for stripped HA envs
        pass

    # Include resolved cost IDs in all_cost_statistics and deduplicate
    for src in all_energy_sources:
        cid = src.get("cost_statistic_id")
        if cid and cid not in all_cost_statistics:
            all_cost_statistics.append(cid)
    all_cost_statistics = sorted(set(all_cost_statistics))

    today = dt_util.now().date()
    items: list[dict[str, Any]] = []
    for cfg in raw_profiles:
        active_price: float | None = None
        active_off_peak: float | None = None
        try:
            periods = _parse_price_periods(cfg.get("periods") or [])
            for p in periods:
                if p.covers(today):
                    active_price = p.price
                    active_off_peak = p.off_peak_price
                    break
        except (CostBackfillError, ValueError, KeyError, TypeError):
            pass
        items.append(
            {
                **cfg,
                "active_price": active_price,
                "active_off_peak_price": active_off_peak,
                "currency": hass.config.currency or "EUR",
            }
        )

    connection.send_result(
        msg["id"],
        {
            "items": items,
            "available_sources": available_sources,
            "all_energy_sources": all_energy_sources,
            "all_cost_statistics": all_cost_statistics,
            "currency": hass.config.currency or "EUR",
        },
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/cost_backfill_detect",
        vol.Required("source_statistic"): str,
        vol.Required("cost_statistic"): str,
    }
)
@websocket_api.async_response
async def ws_cost_backfill_detect(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Detect earliest source and cost statistic hours for guided mode setup."""
    info = await async_detect_statistic_range(
        hass,
        str(msg["source_statistic"]).strip(),
        str(msg["cost_statistic"]).strip(),
    )
    connection.send_result(msg["id"], info)


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/cost_backfill_save",
        vol.Optional("profile_id"): str,
        vol.Required("name"): str,
        vol.Required("source_statistic"): str,
        vol.Required("cost_statistic"): str,
        vol.Optional("mode", default="backfill"): vol.In(["backfill", "fix"]),
        vol.Optional("range_start"): vol.Any(str, None),
        vol.Optional("range_cutoff"): vol.Any(str, None),
        vol.Required("periods"): [
            vol.Schema(
                {
                    vol.Required(CONF_PERIOD_START): str,
                    vol.Optional(CONF_PERIOD_END): vol.Any(str, None),
                    vol.Required(CONF_PERIOD_PRICE): vol.Coerce(float),
                    vol.Optional(CONF_PERIOD_OFF_PEAK_PRICE): vol.Any(vol.Coerce(float), None),
                    vol.Optional(CONF_PERIOD_OFF_PEAK_START): vol.Any(str, None),
                    vol.Optional(CONF_PERIOD_OFF_PEAK_END): vol.Any(str, None),
                }
            )
        ],
    }
)
@websocket_api.async_response
async def ws_cost_backfill_save(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Create or update a historic cost profile in entry options."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_ready", "Integration entry not loaded.")
        return
    name = str(msg["name"]).strip()
    if not name:
        connection.send_error(msg["id"], "invalid_input", "Name is required.")
        return
    try:
        parsed_periods = _parse_price_periods(msg["periods"])
    except (CostBackfillError, ValueError, KeyError, TypeError) as err:
        connection.send_error(msg["id"], "invalid_periods", str(err))
        return

    norm_periods = [
        {
            CONF_PERIOD_START: p.start.isoformat(),
            CONF_PERIOD_END: p.end.isoformat() if p.end else None,
            CONF_PERIOD_PRICE: p.price,
            CONF_PERIOD_OFF_PEAK_PRICE: p.off_peak_price,
            CONF_PERIOD_OFF_PEAK_START: p.off_peak_start,
            CONF_PERIOD_OFF_PEAK_END: p.off_peak_end,
        }
        for p in sorted(parsed_periods, key=lambda x: x.start)
    ]

    profile_id = str(msg.get("profile_id") or "").strip() or uuid.uuid4().hex[:8]
    new_item = {
        "id": profile_id,
        "name": name,
        "source_statistic": str(msg["source_statistic"]).strip(),
        "cost_statistic": str(msg["cost_statistic"]).strip(),
        "mode": str(msg.get("mode") or "backfill"),
        "range_start": str(msg["range_start"]).strip() if msg.get("range_start") else None,
        "range_cutoff": str(msg["range_cutoff"]).strip() if msg.get("range_cutoff") else None,
        "periods": norm_periods,
    }

    existing = [
        item for item in (entry.options.get(CONF_COST_PROFILES) or []) if isinstance(item, dict)
    ]
    replaced = False
    updated: list[dict[str, Any]] = []
    for item in existing:
        if item.get("id") == profile_id:
            updated.append(new_item)
            replaced = True
        else:
            updated.append(item)
    if not replaced:
        updated.append(new_item)

    new_opts = dict(entry.options)
    new_opts[CONF_COST_PROFILES] = updated
    hass.config_entries.async_update_entry(entry, options=new_opts)
    connection.send_result(msg["id"], {"profile_id": profile_id, "item": new_item})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/cost_backfill_delete",
        vol.Required("profile_id"): str,
    }
)
@websocket_api.async_response
async def ws_cost_backfill_delete(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Delete a saved historic cost profile."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_ready", "Integration entry not loaded.")
        return
    profile_id = str(msg["profile_id"])
    existing = [
        item for item in (entry.options.get(CONF_COST_PROFILES) or []) if isinstance(item, dict)
    ]
    updated = [item for item in existing if item.get("id") != profile_id]
    new_opts = dict(entry.options)
    new_opts[CONF_COST_PROFILES] = updated
    hass.config_entries.async_update_entry(entry, options=new_opts)
    connection.send_result(msg["id"], {"deleted": profile_id})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/cost_backfill_run",
        vol.Required("profile_id"): str,
        vol.Optional("dry_run", default=True): bool,
        vol.Optional("selected_months"): [str],
    }
)
@websocket_api.async_response
async def ws_cost_backfill_run(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Preview or apply historic cost recalculation for a saved profile."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_ready", "Integration entry not loaded.")
        return
    profile_id = str(msg["profile_id"])
    dry_run = bool(msg["dry_run"])
    sel_list = msg.get("selected_months")
    selected_months = set(str(m) for m in sel_list) if isinstance(sel_list, list) and sel_list else None

    cfg = next(
        (
            item
            for item in (entry.options.get(CONF_COST_PROFILES) or [])
            if isinstance(item, dict) and item.get("id") == profile_id
        ),
        None,
    )
    if cfg is None:
        connection.send_error(msg["id"], "not_found", f"Profile not found: {profile_id}")
        return

    try:
        periods = _parse_price_periods(cfg.get("periods") or [])
        now_hour = dt_util.utcnow().replace(minute=0, second=0, microsecond=0)
        raw_cutoff = cfg.get("range_cutoff")
        if raw_cutoff:
            parsed_c = dt_util.parse_datetime(str(raw_cutoff))
            if parsed_c is not None:
                cutoff_dt = dt_util.as_utc(parsed_c).replace(minute=0, second=0, microsecond=0)
            else:
                d_c = date.fromisoformat(str(raw_cutoff)[:10])
                cutoff_dt = dt_util.as_utc(
                    dt_util.start_of_local_day(datetime(d_c.year, d_c.month, d_c.day))
                )
        else:
            cutoff_dt = now_hour
        if cutoff_dt > now_hour:
            cutoff_dt = now_hour

        start_bound: datetime | None = None
        raw_start = cfg.get("range_start")
        if raw_start and cfg.get("mode") == "fix":
            parsed_s = dt_util.parse_datetime(str(raw_start))
            if parsed_s is not None:
                start_bound = dt_util.as_utc(parsed_s).replace(minute=0, second=0, microsecond=0)
            else:
                d_s = date.fromisoformat(str(raw_start)[:10])
                start_bound = dt_util.as_utc(
                    dt_util.start_of_local_day(datetime(d_s.year, d_s.month, d_s.day))
                )
    except (CostBackfillError, IndexError, ValueError, KeyError, TypeError) as err:
        connection.send_error(msg["id"], "cost_backfill_error", str(err))
        return

    backup_dir = _backup_dir(hass)
    pending_backup_id: list[str] = []

    async def _create_pending_cb(entries: list[BackupEntry]) -> None:
        rec = await hass.async_add_executor_job(
            lambda: create_backup(
                backup_dir,
                module=MODULE_COST_BACKFILL,
                strategy="cost_backfill",
                update_state=True,
                entries=entries,
                status=BACKUP_STATUS_PENDING,
            )
        )
        pending_backup_id.append(rec.backup_id)

    try:
        result = await async_backfill_historic_costs(
            hass,
            source_statistic=str(cfg["source_statistic"]),
            cost_statistic=str(cfg["cost_statistic"]),
            periods=periods,
            cutoff=cutoff_dt,
            start_bound=start_bound,
            dry_run=dry_run,
            selected_months=selected_months,
            before_write=_create_pending_cb if not dry_run else None,
        )
    except OSError as err:
        connection.send_error(msg["id"], "backup_failed", f"Could not persist backup: {err}")
        return
    except Exception as err:
        from homeassistant.exceptions import HomeAssistantError

        if pending_backup_id:
            err_msg = str(err)
            await hass.async_add_executor_job(
                lambda: update_backup_status(
                    backup_dir, pending_backup_id[0], BACKUP_STATUS_FAILED, error=err_msg
                )
            )
        if isinstance(
            err,
            (CostBackfillError, IndexError, ValueError, KeyError, TypeError, HomeAssistantError),
        ):
            connection.send_error(msg["id"], "cost_backfill_error", str(err))
            return
        raise

    backup_id: str | None = pending_backup_id[0] if pending_backup_id else None
    if backup_id is not None:
        opts = _current_options(hass)
        await hass.async_add_executor_job(
            lambda: update_backup_status(backup_dir, backup_id, BACKUP_STATUS_APPLIED)
        )
        await hass.async_add_executor_job(
            lambda: prune_backups(
                backup_dir,
                max_count=opts[CONF_BACKUP_RETENTION_COUNT],
                max_age_days=opts[CONF_BACKUP_RETENTION_DAYS],
            )
        )

    payload = result.as_dict()
    payload["backup_id"] = backup_id
    connection.send_result(msg["id"], payload)


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/device_costs_report",
        vol.Optional("range_key", default="this_month"): vol.In(
            ["this_month", "last_month", "last_30_days", "this_year", "last_year", "all"]
        ),
        vol.Optional("baseline_days", default=90): vol.In([30, 90, 180, 365]),
        vol.Optional("flat_price"): vol.Any(vol.Coerce(float), None),
    }
)
@websocket_api.async_response
async def ws_device_costs_report(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Compute read-only total cost (incl. base fee) and per-device cost breakdown (excl. base fee)."""
    range_key = str(msg["range_key"])
    now_local = dt_util.now()
    start_dt: datetime | None = None
    end_dt: datetime = dt_util.as_utc(now_local)

    if range_key == "this_month":
        start_dt = dt_util.as_utc(
            dt_util.start_of_local_day(datetime(now_local.year, now_local.month, 1))
        )
    elif range_key == "last_month":
        this_m_start = datetime(now_local.year, now_local.month, 1)
        prev_m_end = this_m_start - timedelta(days=1)
        prev_m_start = datetime(prev_m_end.year, prev_m_end.month, 1)
        start_dt = dt_util.as_utc(dt_util.start_of_local_day(prev_m_start))
        end_dt = dt_util.as_utc(dt_util.start_of_local_day(this_m_start))
    elif range_key == "last_30_days":
        start_dt = dt_util.as_utc(now_local - timedelta(days=30))
    elif range_key == "this_year":
        start_dt = dt_util.as_utc(
            dt_util.start_of_local_day(datetime(now_local.year, 1, 1))
        )
    elif range_key == "last_year":
        start_dt = dt_util.as_utc(
            dt_util.start_of_local_day(datetime(now_local.year - 1, 1, 1))
        )
        end_dt = dt_util.as_utc(
            dt_util.start_of_local_day(datetime(now_local.year, 1, 1))
        )

    ed_data = await async_get_energy_dashboard_data(hass)
    entries = extract_source_entries(ed_data)
    all_grid_entries = [e for e in entries if e["category"] == "grid_from"]
    base_fee_grid_entries = [
        e for e in all_grid_entries if _is_base_fee_source(e.get("statistic_id"), e.get("cost_statistic_id"))
    ]
    grid_entries = [
        e for e in all_grid_entries if not _is_base_fee_source(e.get("statistic_id"), e.get("cost_statistic_id"))
    ]
    if not grid_entries:
        grid_entries = all_grid_entries
    grid_ids = sorted({str(e["statistic_id"]) for e in grid_entries})
    device_ids = sorted(
        {str(e["statistic_id"]) for e in entries if e["category"] == "device_consumption"}
    )

    entry = _get_entry(hass)
    opts = dict(entry.options) if entry else {}
    cost_profiles = [
        item for item in (opts.get(CONF_COST_PROFILES) or []) if isinstance(item, dict)
    ]
    base_fee_configs = [
        item for item in (opts.get(CONF_BASE_FEES) or []) if isinstance(item, dict)
    ]

    # Reuse electricity price periods from Historic Costs only if they contain a price > 0
    price_periods: list[PricePeriod] = []
    price_source = "none"
    for prof in cost_profiles:
        if str(prof.get("source_statistic") or "") in grid_ids:
            try:
                parsed = _parse_price_periods(prof.get("periods") or [])
                if any(
                    p.price > 0 or (p.off_peak_price is not None and p.off_peak_price > 0)
                    for p in parsed
                ):
                    price_periods = parsed
                    price_source = "profile"
                    break
            except (CostBackfillError, ValueError, KeyError, TypeError):
                pass

    # Fallback price: user-supplied flat_price (> 0), or Energy Dashboard fixed/entity price
    raw_flat = msg.get("flat_price")
    flat_price: float | None = float(raw_flat) if raw_flat is not None and float(raw_flat) > 0 else None
    if flat_price is not None:
        price_source = "manual"
    elif not price_periods:
        for ge in grid_entries:
            if ge.get("number_energy_price") is not None:
                try:
                    val = float(ge["number_energy_price"])
                    if val > 0:
                        flat_price = val
                        price_source = "energy_dashboard"
                        break
                except (TypeError, ValueError):
                    pass
            ent_price_id = ge.get("entity_energy_price")
            if ent_price_id and (st := hass.states.get(str(ent_price_id))) is not None:
                try:
                    val = float(st.state)
                    if val > 0:
                        flat_price = val
                        price_source = "energy_dashboard"
                        break
                except (TypeError, ValueError):
                    pass

    grid_cost_stat_ids: list[str] = []
    for ge in grid_entries:
        cid = ge.get("cost_statistic_id") or (
            f"{ge['statistic_id']}_cost"
            if (ge.get("entity_energy_price") or ge.get("number_energy_price") is not None)
            else None
        )
        if cid:
            grid_cost_stat_ids.append(str(cid))
    ext_fee_cost_ids: list[str] = [
        str(fe["cost_statistic_id"]) for fe in base_fee_grid_entries if fe.get("cost_statistic_id")
    ]

    all_ids = sorted(set(grid_ids) | set(device_ids) | set(grid_cost_stat_ids) | set(ext_fee_cost_ids))
    if not all_ids:
        connection.send_result(
            msg["id"],
            {
                "range_key": range_key,
                "currency": hass.config.currency or "EUR",
                "uses_profile_prices": bool(price_periods),
                "price_source": price_source,
                "flat_price": flat_price,
                "grid_kwh": 0.0,
                "grid_cost": 0.0,
                "base_fee_cost": 0.0,
                "total_cost": 0.0,
                "devices_total_kwh": 0.0,
                "devices_total_cost": 0.0,
                "devices": [],
            },
        )
        return

    baseline_days = float(msg.get("baseline_days", 90)) if start_dt is not None else 0.0
    baseline_start_dt = start_dt - timedelta(days=int(msg.get("baseline_days", 90))) if start_dt is not None else None
    fetch_start = baseline_start_dt - timedelta(hours=1) if baseline_start_dt is not None else None
    min_delta_ts = start_dt.timestamp() if start_dt is not None else None
    min_base_ts = baseline_start_dt.timestamp() if baseline_start_dt is not None else None
    max_delta_ts = end_dt.timestamp()
    period_days = max(1.0, (max_delta_ts - min_delta_ts) / 86400.0) if min_delta_ts is not None else None
    series_map = await async_load_statistics_series(
        hass, all_ids, start_time=fetch_start, end_time=end_dt, table=TABLE_STATISTICS
    )

    def _filtered_deltas(points) -> dict[float, float]:
        raw = _series_to_deltas(points)
        return {
            ts: val
            for ts, val in raw.items()
            if (min_delta_ts is None or ts >= min_delta_ts) and ts < max_delta_ts
        }

    def _baseline_deltas(points) -> dict[float, float]:
        if min_base_ts is None or min_delta_ts is None:
            return {}
        raw = _series_to_deltas(points)
        return {
            ts: val
            for ts, val in raw.items()
            if min_base_ts <= ts < min_delta_ts
        }

    grid_deltas_kwh: dict[float, float] = {}
    for gid in grid_ids:
        if gid not in series_map:
            continue
        s = series_map[gid]
        raw = _filtered_deltas(s.points)
        for ts, val in raw.items():
            grid_deltas_kwh[ts] = grid_deltas_kwh.get(ts, 0.0) + unit_to_kwh(val, s.unit_of_measurement)

    recorded_grid_cost: float | None = None
    c_total = 0.0
    for cid in sorted(set(grid_cost_stat_ids)):
        if cid in series_map:
            c_deltas = _filtered_deltas(series_map[cid].points)
            c_total += sum_net_deltas(c_deltas)
    if c_total > 0:
        recorded_grid_cost = c_total

    recorded_base_fee_cost: float | None = None
    bf_total = 0.0
    for fid in sorted(set(ext_fee_cost_ids)):
        if fid in series_map:
            bf_deltas = _filtered_deltas(series_map[fid].points)
            bf_total += sum_net_deltas(bf_deltas)
    if bf_total > 0:
        recorded_base_fee_cost = bf_total

    dev_deltas_kwh: dict[str, dict[float, float]] = {}
    baseline_dev_deltas_kwh: dict[str, dict[float, float]] = {}
    for did in device_ids:
        if did not in series_map:
            continue
        s = series_map[did]
        raw = _filtered_deltas(s.points)
        dev_deltas_kwh[did] = {ts: unit_to_kwh(val, s.unit_of_measurement) for ts, val in raw.items()}
        if baseline_start_dt is not None:
            braw = _baseline_deltas(s.points)
            baseline_dev_deltas_kwh[did] = {
                ts: unit_to_kwh(val, s.unit_of_measurement) for ts, val in braw.items()
            }

    native_fixed_cost_amount = 0.0
    native_fixed_cost_mode: str | None = None
    fc_days = [
        dt_util.as_local(datetime.fromtimestamp(ts, tz=timezone.utc)).date()
        for ts in grid_deltas_kwh
    ]
    if start_dt is not None:
        fc_start = dt_util.as_local(start_dt).date()
        fc_end = dt_util.as_local(end_dt - timedelta(seconds=1)).date()
    elif fc_days:
        fc_start, fc_end = min(fc_days), max(fc_days)
    else:
        fc_start = fc_end = None
    if fc_start is not None and fc_end is not None and fc_end >= fc_start:
        native_fc_res = await async_resolve_native_fixed_cost(
            hass, ed_data, fc_start, fc_end, "electricity"
        )
        native_fixed_cost_amount = float(native_fc_res["amount"])
        native_fixed_cost_mode = (
            str(native_fc_res["mode"]) if native_fc_res["mode"] != "none" else None
        )

    report = compute_device_costs(
        grid_deltas_kwh=grid_deltas_kwh,
        device_deltas_kwh=dev_deltas_kwh,
        price_periods=price_periods,
        flat_price=flat_price,
        base_fee_configs=base_fee_configs,
        to_local=dt_util.as_local,
        recorded_grid_cost=recorded_grid_cost,
        recorded_base_fee_cost=recorded_base_fee_cost,
        native_fixed_cost_amount=native_fixed_cost_amount,
        native_fixed_cost_mode=native_fixed_cost_mode,
        price_source=price_source,
        currency=hass.config.currency or "EUR",
        baseline_device_deltas_kwh=baseline_dev_deltas_kwh or None,
        period_days=period_days,
        baseline_days=baseline_days if baseline_dev_deltas_kwh else None,
    )
    report["range_key"] = range_key
    report["baseline_days"] = int(msg.get("baseline_days", 90))

    # Resolve Home Assistant Areas (Entity -> Device -> Area) for area breakdown view
    area_map: dict[str, tuple[str | None, str | None]] = {}
    try:
        from homeassistant.helpers import (
            area_registry as ar,
            device_registry as dr,
            entity_registry as er,
        )

        ent_reg = er.async_get(hass)
        dev_reg = dr.async_get(hass)
        area_reg = ar.async_get(hass)
        for d_row in report.get("devices") or []:
            sid = str(d_row.get("statistic_id") or "")
            aid: str | None = None
            aname: str | None = None
            ent_entry = ent_reg.async_get(sid)
            if ent_entry is not None:
                aid = ent_entry.area_id
                if not aid and ent_entry.device_id:
                    dev_entry = dev_reg.async_get(ent_entry.device_id)
                    if dev_entry is not None:
                        aid = dev_entry.area_id
            if aid:
                a_entry = area_reg.async_get_area(aid)
                if a_entry is not None:
                    aname = str(a_entry.name)
                else:
                    aid = None
            area_map[sid] = (aid, aname)
    except Exception:  # pragma: no cover - defensive for stripped HA envs
        pass

    grouped_areas: dict[str, dict[str, Any]] = {}
    dev_total_cost = float(report.get("devices_total_cost") or 0.0)
    for d_row in report.get("devices") or []:
        sid = str(d_row.get("statistic_id") or "")
        aid, aname = area_map.get(sid, (None, None))
        d_row["area_id"] = aid
        d_row["area_name"] = aname
        key = aid or "__none__"
        bucket = grouped_areas.setdefault(
            key,
            {
                "area_key": key,
                "area_id": aid,
                "area_name": aname,
                "kwh": 0.0,
                "cost": 0.0,
                "base_kwh": 0.0,
                "yearly_est_cost": 0.0,
                "device_count": 0,
                "always_on_count": 0,
                "night_standby_count": 0,
                "devices": [],
            },
        )
        d_kwh = float(d_row.get("kwh") or 0.0)
        d_cost = float(d_row.get("cost") or 0.0)
        bucket["kwh"] += d_kwh
        bucket["cost"] += d_cost
        bucket["yearly_est_cost"] += float(d_row.get("yearly_est_cost") or 0.0)
        bucket["device_count"] += 1
        if d_row.get("pattern") == "always_on":
            bucket["always_on_count"] += 1
        elif d_row.get("pattern") == "night_standby":
            bucket["night_standby_count"] += 1
        if sid in baseline_dev_deltas_kwh:
            bucket["base_kwh"] += sum(v for v in baseline_dev_deltas_kwh[sid].values() if v > 0)
        bucket["devices"].append(
            {
                "statistic_id": sid,
                "kwh": d_kwh,
                "cost": d_cost,
                "share_pct": float(d_row.get("share_pct") or 0.0),
                "trend_pct": d_row.get("trend_pct"),
                "pattern": d_row.get("pattern"),
            }
        )

    eff_base_days = float(baseline_days) if baseline_dev_deltas_kwh and baseline_days else 0.0
    eff_period_days = float(period_days) if period_days else 0.0
    areas_out: list[dict[str, Any]] = []
    for b in grouped_areas.values():
        b_kwh = b["kwh"]
        b_cost = b["cost"]
        b_base = b.pop("base_kwh", 0.0)
        trend_pct: float | None = None
        trend_monthly_delta_cost: float | None = None
        if eff_base_days >= 14 and eff_period_days >= 3 and b_base >= 0.05:
            cur_daily = b_kwh / eff_period_days
            base_daily = b_base / eff_base_days
            if base_daily > 0:
                avg_unit = (b_cost / b_kwh) if b_kwh > 0 else float(report.get("flat_price") or 0.0)
                trend_pct = round(((cur_daily - base_daily) / base_daily) * 100.0, 1)
                trend_monthly_delta_cost = round((cur_daily - base_daily) * 30.0 * avg_unit, 2)
        b["kwh"] = round(b_kwh, 3)
        b["cost"] = round(b_cost, 2)
        b["yearly_est_cost"] = round(b["yearly_est_cost"], 2) if b["yearly_est_cost"] > 0 else None
        b["share_pct"] = round((b_cost / dev_total_cost) * 100.0, 1) if dev_total_cost > 0 else 0.0
        b["trend_pct"] = trend_pct
        b["trend_monthly_delta_cost"] = trend_monthly_delta_cost
        b["devices"].sort(key=lambda r: (r["cost"], r["kwh"]), reverse=True)
        areas_out.append(b)
    areas_out.sort(key=lambda r: (r["cost"], r["kwh"]), reverse=True)
    report["areas"] = areas_out

    connection.send_result(msg["id"], report)


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/meter_replace_sources",
    }
)
@websocket_api.async_response
async def ws_meter_replace_sources(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """List all energy/volume statistics in Recorder (incl. unavailable/replaced ones)."""
    ed_data = await async_get_energy_dashboard_data(hass)
    ed_ids = {str(e["statistic_id"]) for e in extract_source_entries(ed_data)}
    sources: list[dict[str, Any]] = []
    try:
        from homeassistant.components.recorder.statistics import async_list_statistic_ids

        sum_stats = await async_list_statistic_ids(hass, statistic_type="sum")
        for st in sum_stats:
            sid = str(st.get("statistic_id") or "")
            if not sid or _is_base_fee_source(sid):
                continue
            unit = str(st.get("statistics_unit_of_measurement") or "")
            fam = unit_family(unit)
            if fam is None:
                continue
            sources.append(
                {
                    "statistic_id": sid,
                    "name": str(st.get("name") or sid),
                    "unit": unit,
                    "family": fam,
                    "in_energy_dashboard": sid in ed_ids,
                }
            )
    except Exception:  # pragma: no cover - defensive for stripped HA envs
        pass
    sources.sort(key=lambda r: r["name"].lower())
    connection.send_result(msg["id"], {"sources": sources})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/meter_replace_preview",
        vol.Required("old_statistic_id"): str,
        vol.Required("new_statistic_id"): str,
    }
)
@websocket_api.async_response
async def ws_meter_replace_preview(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Compute a dry-run merge plan from an old sensor to its replacement."""
    old_id = str(msg["old_statistic_id"]).strip()
    new_id = str(msg["new_statistic_id"]).strip()
    series_map = await async_load_statistics_series(
        hass, [old_id, new_id], start_time=None, table=TABLE_STATISTICS
    )
    if old_id not in series_map:
        connection.send_error(msg["id"], "not_found", f"No statistics found for '{old_id}'.")
        return
    if new_id not in series_map:
        connection.send_error(msg["id"], "not_found", f"No statistics found for '{new_id}'.")
        return

    old_s = series_map[old_id]
    new_s = series_map[new_id]
    try:
        plan = plan_meter_merge(
            old_statistic_id=old_id,
            new_statistic_id=new_id,
            old_unit=old_s.unit_of_measurement,
            new_unit=new_s.unit_of_measurement,
            old_points=old_s.points,
            new_points=new_s.points,
        )
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_merge", str(err))
        return

    ed_data = await async_get_energy_dashboard_data(hass)
    ed_ids = {str(e["statistic_id"]) for e in extract_source_entries(ed_data)}
    summary = plan.summary_dict()
    summary["old_in_energy_dashboard"] = old_id in ed_ids
    connection.send_result(msg["id"], summary)


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/meter_replace_execute",
        vol.Required("old_statistic_id"): str,
        vol.Required("new_statistic_id"): str,
    }
)
@websocket_api.async_response
async def ws_meter_replace_execute(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Copy old sensor history into the new sensor and shift new sums seamlessly (with backup)."""
    from functools import partial

    from homeassistant.components.recorder import get_instance
    from homeassistant.components.recorder.models import StatisticData
    from homeassistant.components.recorder.statistics import (
        async_add_external_statistics,
        async_import_statistics,
        get_metadata,
    )
    from homeassistant.exceptions import HomeAssistantError

    old_id = str(msg["old_statistic_id"]).strip()
    new_id = str(msg["new_statistic_id"]).strip()
    series_map = await async_load_statistics_series(
        hass, [old_id, new_id], start_time=None, table=TABLE_STATISTICS
    )
    if old_id not in series_map or new_id not in series_map:
        connection.send_error(msg["id"], "not_found", "Both sensors must have long-term statistics.")
        return

    old_s = series_map[old_id]
    new_s = series_map[new_id]
    try:
        plan = plan_meter_merge(
            old_statistic_id=old_id,
            new_statistic_id=new_id,
            old_unit=old_s.unit_of_measurement,
            new_unit=new_s.unit_of_measurement,
            old_points=old_s.points,
            new_points=new_s.points,
        )
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_merge", str(err))
        return

    instance = get_instance(hass)
    meta_map = await instance.async_add_executor_job(
        partial(get_metadata, hass, statistic_ids={new_id})
    )
    new_meta = dict(meta_map[new_id][1]) if new_id in meta_map else {}
    is_external = ":" in new_id
    metadata = build_statistic_metadata(
        statistic_id=new_id,
        unit_of_measurement=new_s.unit_of_measurement,
        existing_meta=new_meta,
        has_sum=True,
    )

    stat_rows: list[StatisticData] = []
    for ts, s_val, st_val in plan.copied_rows:
        stat_rows.append(
            StatisticData(
                start=datetime.fromtimestamp(ts, tz=timezone.utc),
                sum=s_val,
                state=st_val if st_val is not None else s_val,
            )
        )
    for ts, s_val, st_val in plan.shifted_rows:
        stat_rows.append(
            StatisticData(
                start=datetime.fromtimestamp(ts, tz=timezone.utc),
                sum=s_val,
                state=st_val if st_val is not None else s_val,
            )
        )

    # Snapshot exact pre-write rows & persist write-ahead `pending` backup
    # BEFORE any Recorder write (if backup fails, zero DB rows are touched).
    write_timestamps = [ts for ts, _, _ in plan.copied_rows] + [ts for ts, _, _ in plan.shifted_rows]
    existing_before_write = await async_load_statistic_rows_map(
        hass,
        statistic_id=new_id,
        start_timestamps=write_timestamps,
        table=TABLE_STATISTICS,
    )

    backup_entries: list[BackupEntry] = []
    adj_recorded = False
    for ts, s_val, st_val in plan.copied_rows + plan.shifted_rows:
        new_st = st_val if st_val is not None else s_val
        if ts in existing_before_write:
            old_state, old_sum = existing_before_write[ts]
            apply_adj = 0.0
            if not adj_recorded and ts >= plan.cutoff_ts and abs(plan.offset) > 1e-9:
                apply_adj = plan.offset
                adj_recorded = True
            backup_entries.append(
                BackupEntry(
                    statistic_id=new_id,
                    table=TABLE_STATISTICS,
                    unit_of_measurement=new_s.unit_of_measurement,
                    start_ts=ts,
                    old_state=old_state,
                    new_state=new_st,
                    old_sum=old_sum,
                    applied_adjustment=apply_adj,
                    state_updated=(old_state != new_st),
                    action="overwrite",
                    new_sum=s_val,
                )
            )
        else:
            backup_entries.append(
                BackupEntry(
                    statistic_id=new_id,
                    table=TABLE_STATISTICS,
                    unit_of_measurement=new_s.unit_of_measurement,
                    start_ts=ts,
                    old_state=None,
                    new_state=new_st,
                    old_sum=None,
                    applied_adjustment=0.0,
                    state_updated=False,
                    action="insert",
                    new_sum=s_val,
                )
            )

    opts = _current_options(hass)
    backup_dir = _backup_dir(hass)
    try:
        record = await hass.async_add_executor_job(
            lambda: create_backup(
                backup_dir,
                module=MODULE_METER_REPLACE,
                strategy="merge_history",
                update_state=False,
                entries=backup_entries,
                status=BACKUP_STATUS_PENDING,
            )
        )
    except OSError as err:
        connection.send_error(msg["id"], "backup_failed", f"Could not persist backup: {err}")
        return

    expected_merge_rows = [
        (e.start_ts, e.new_state, e.new_sum) for e in backup_entries
    ]
    import_dispatched = False
    try:
        if is_external:
            async_add_external_statistics(hass, metadata, stat_rows)
        else:
            async_import_statistics(hass, metadata, stat_rows)
        import_dispatched = True
        ok, mismatches, _matched = await async_verify_statistic_rows(
            hass,
            statistic_id=new_id,
            expected_rows=expected_merge_rows,
            table=TABLE_STATISTICS,
        )
        if not ok:
            raise HomeAssistantError(
                f"Recorder verification failed: {len(mismatches)} mismatch(es) in {new_id}."
            )
    except (HomeAssistantError, ValueError, TypeError) as err:
        err_msg = str(err)
        final_status = BACKUP_STATUS_FAILED
        if import_dispatched:
            _ok2, _mm2, matched2 = await async_verify_statistic_rows(
                hass,
                statistic_id=new_id,
                expected_rows=expected_merge_rows,
                table=TABLE_STATISTICS,
                timeout=1.0,
            )
            if matched2 > 0:
                # Rows actually committed despite verification error: keep recoverable via Undo!
                final_status = BACKUP_STATUS_APPLIED
        await hass.async_add_executor_job(
            lambda: update_backup_status(
                backup_dir, record.backup_id, final_status, error=err_msg
            )
        )
        connection.send_error(msg["id"], "merge_failed", str(err))
        return

    await hass.async_add_executor_job(
        lambda: update_backup_status(backup_dir, record.backup_id, BACKUP_STATUS_APPLIED)
    )

    await hass.async_add_executor_job(
        lambda: prune_backups(
            backup_dir,
            max_count=opts[CONF_BACKUP_RETENTION_COUNT],
            max_age_days=opts[CONF_BACKUP_RETENTION_DAYS],
        )
    )

    ed_data = await async_get_energy_dashboard_data(hass)
    ed_ids = {str(e["statistic_id"]) for e in extract_source_entries(ed_data)}
    summary = plan.summary_dict()
    summary["backup_id"] = record.backup_id
    summary["old_in_energy_dashboard"] = old_id in ed_ids
    connection.send_result(msg["id"], summary)


def _volume_to_m3(value: float, unit: str | None) -> float:
    u = str(unit or "m³").strip()
    if u in ("L", "l", "gal"):
        return value / 1000.0 if u in ("L", "l") else value * 0.00378541
    return value


def _default_bill_period(today: date) -> tuple[date, date]:
    return date(today.year, 1, 1), date(today.year, 12, 31)


async def _compute_bill_check_payload(
    hass: HomeAssistant,
    energy_type: str,
    overrides: dict[str, Any] | None = None,
) -> dict[str, Any]:
    entry = _get_entry(hass)
    opts = dict(entry.options) if entry else {}
    saved_all = dict(opts.get(CONF_BILL_CHECKS) or {})
    saved = dict(saved_all.get(energy_type) or {})
    if overrides:
        for k, v in overrides.items():
            if v is not None:
                saved[k] = v

    today = dt_util.now().date()
    def_start, def_end = _default_bill_period(today)
    try:
        start_day = date.fromisoformat(str(saved.get("start") or def_start.isoformat()))
    except ValueError:
        start_day = def_start
    try:
        end_day = date.fromisoformat(str(saved.get("end") or def_end.isoformat()))
    except ValueError:
        end_day = def_end
    if end_day < start_day:
        end_day = start_day

    monthly_prepayment = float(saved.get("monthly_prepayment") or 0.0)
    raw_inv_u = saved.get("invoice_usage")
    raw_inv_c = saved.get("invoice_total")
    raw_inv_p = saved.get("invoice_unit_price")
    raw_inv_bf = saved.get("invoice_base_fee_monthly")
    inv_usage = float(raw_inv_u) if raw_inv_u not in (None, "") else None
    inv_total = float(raw_inv_c) if raw_inv_c not in (None, "") else None
    inv_unit_price = float(raw_inv_p) if raw_inv_p not in (None, "") else None
    inv_base_fee = float(raw_inv_bf) if raw_inv_bf not in (None, "") else None

    ed_data = await async_get_energy_dashboard_data(hass)
    entries = extract_source_entries(ed_data)
    cat = "grid_from" if energy_type == "electricity" else energy_type
    all_cat_entries = [e for e in entries if e["category"] == cat]
    ext_fee_entries = [
        e for e in all_cat_entries if _is_base_fee_source(e.get("statistic_id"), e.get("cost_statistic_id"))
    ]
    real_entries = [
        e for e in all_cat_entries if not _is_base_fee_source(e.get("statistic_id"), e.get("cost_statistic_id"))
    ]
    has_sources = bool(real_entries)
    unit = "kWh" if energy_type in ("electricity", "heat") else "m³"

    start_dt = dt_util.as_utc(dt_util.start_of_local_day(datetime(start_day.year, start_day.month, start_day.day)))
    end_excl_day = end_day + timedelta(days=1)
    end_dt = dt_util.as_utc(dt_util.start_of_local_day(datetime(end_excl_day.year, end_excl_day.month, end_excl_day.day)))
    now_utc = dt_util.as_utc(dt_util.now())
    query_end = min(end_dt, now_utc)

    source_ids = sorted({str(e["statistic_id"]) for e in real_entries})
    cost_ids: list[str] = []
    for ge in real_entries:
        cid = ge.get("cost_statistic_id") or (
            f"{ge['statistic_id']}_cost"
            if (ge.get("entity_energy_price") or ge.get("number_energy_price") is not None)
            else None
        )
        if cid:
            cost_ids.append(str(cid))
    ext_fee_cost_ids = [str(fe["cost_statistic_id"]) for fe in ext_fee_entries if fe.get("cost_statistic_id")]
    all_ids = sorted(set(source_ids) | set(cost_ids) | set(ext_fee_cost_ids))

    ha_usage = 0.0
    ha_energy_cost = 0.0
    recorded_bf = 0.0

    if all_ids and query_end > start_dt:
        fetch_start = start_dt - timedelta(hours=1)
        min_ts = start_dt.timestamp()
        max_ts = query_end.timestamp()
        series_map = await async_load_statistics_series(
            hass, all_ids, start_time=fetch_start, end_time=query_end, table=TABLE_STATISTICS
        )

        def _net(sid: str) -> float:
            if sid not in series_map:
                return 0.0
            raw = _series_to_deltas(series_map[sid].points)
            return sum_net_deltas({ts: v for ts, v in raw.items() if min_ts <= ts < max_ts})

        for sid in source_ids:
            if sid not in series_map:
                continue
            val = _net(sid)
            u = series_map[sid].unit_of_measurement
            ha_usage += unit_to_kwh(val, u) if energy_type in ("electricity", "heat") else _volume_to_m3(val, u)

        for cid in sorted(set(cost_ids)):
            ha_energy_cost += _net(cid)

        for fid in sorted(set(ext_fee_cost_ids)):
            recorded_bf += _net(fid)

    # Fallback energy cost if cost statistic isn't present yet
    if ha_energy_cost <= 0 and ha_usage > 0:
        flat_price: float | None = None
        for ge in real_entries:
            if ge.get("number_energy_price") is not None:
                try:
                    val = float(ge["number_energy_price"])
                    if val > 0:
                        flat_price = val
                        break
                except (TypeError, ValueError):
                    pass
            ent_price_id = ge.get("entity_energy_price")
            if ent_price_id and (st := hass.states.get(str(ent_price_id))) is not None:
                try:
                    val = float(st.state)
                    if val > 0:
                        flat_price = val
                        break
                except (TypeError, ValueError):
                    pass
        if flat_price is not None:
            ha_energy_cost = ha_usage * flat_price

    fee_configs = [item for item in (opts.get(CONF_BASE_FEES) or []) if isinstance(item, dict)]
    estimated_bf = estimate_base_fee_for_type(start_day, end_day, energy_type, fee_configs)
    native_bf_info = await async_resolve_native_fixed_cost(
        hass,
        ed_data,
        start_day,
        end_day,
        energy_type,
        project_remaining=True,
        today=today,
    )
    scaled_recorded_bf = 0.0
    if recorded_bf > 0:
        # Scale external recorded base fee to the full billing period if still ongoing
        period_days = max(1, (end_day - start_day).days + 1)
        elapsed_days = max(1, min(period_days, (today - start_day).days + 1)) if today >= start_day else 1
        scaled_recorded_bf = recorded_bf if today >= end_day else (recorded_bf * period_days / elapsed_days)
    ha_base_fee_cost, bc_bf_source, bc_native_mode, bc_native_overlap = _select_base_fee(
        recorded_bf=scaled_recorded_bf,
        native_bf_info=native_bf_info,
        estimated_bf=estimated_bf,
    )

    prior_year_monthly_usage: dict[int, float] = {}
    if has_sources and today < end_day and source_ids:
        try:
            prev_end_dt = dt_util.as_utc(dt_util.start_of_local_day(datetime(start_day.year, start_day.month, 1)))
            prev_start_dt = prev_end_dt - timedelta(days=366)
            prev_series = await async_load_statistics_series(
                hass, source_ids, start_time=prev_start_dt - timedelta(hours=1), end_time=prev_end_dt, table=TABLE_STATISTICS
            )
            for sid in source_ids:
                ser = prev_series.get(sid)
                if not ser:
                    continue
                raw_p = _series_to_deltas(ser.points)
                u_p = ser.unit_of_measurement
                for ts_p, val_p in raw_p.items():
                    if ts_p < prev_start_dt.timestamp() or ts_p >= prev_end_dt.timestamp() or val_p <= 0:
                        continue
                    conv_p = unit_to_kwh(val_p, u_p) if energy_type in ("electricity", "heat") else _volume_to_m3(val_p, u_p)
                    m_num = dt_util.as_local(datetime.fromtimestamp(ts_p, tz=timezone.utc)).month
                    prior_year_monthly_usage[m_num] = prior_year_monthly_usage.get(m_num, 0.0) + conv_p
        except Exception:  # pragma: no cover
            prior_year_monthly_usage = {}

    result = compute_bill_check(
        energy_type=energy_type,
        unit=unit,
        currency=hass.config.currency or "EUR",
        start_day=start_day,
        end_day=end_day,
        today=today,
        monthly_prepayment=monthly_prepayment,
        ha_usage=ha_usage,
        ha_energy_cost=ha_energy_cost,
        ha_base_fee_cost=ha_base_fee_cost,
        invoice_usage=inv_usage,
        invoice_total=inv_total,
        invoice_unit_price=inv_unit_price,
        invoice_base_fee_monthly=inv_base_fee,
        has_sources=has_sources,
        prior_year_monthly_usage=prior_year_monthly_usage or None,
    )
    result["base_fee_source"] = bc_bf_source
    result["native_fixed_cost_mode"] = bc_native_mode
    result["native_fixed_cost_overlap"] = bc_native_overlap
    result["available_types"] = {
        "electricity": any(
            e["category"] == "grid_from" and not _is_base_fee_source(e.get("statistic_id"), e.get("cost_statistic_id"))
            for e in entries
        ),
        "gas": any(e["category"] == "gas" for e in entries),
        "water": any(e["category"] == "water" for e in entries),
        "heat": any(e["category"] == "heat" for e in entries),
    }
    return result


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/bill_check_get",
        vol.Optional("energy_type", default="electricity"): vol.In(ENERGY_TYPES),
        vol.Optional("start"): vol.Any(str, None),
        vol.Optional("end"): vol.Any(str, None),
        vol.Optional("monthly_prepayment"): vol.Any(vol.Coerce(float), None),
        vol.Optional("invoice_usage"): vol.Any(vol.Coerce(float), None),
        vol.Optional("invoice_total"): vol.Any(vol.Coerce(float), None),
        vol.Optional("invoice_unit_price"): vol.Any(vol.Coerce(float), None),
        vol.Optional("invoice_base_fee_monthly"): vol.Any(vol.Coerce(float), None),
    }
)
@websocket_api.async_response
async def ws_bill_check_get(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return bill reconciliation & prepayment prognosis for electricity, gas, or water."""
    overrides = {
        k: msg[k]
        for k in (
            "start",
            "end",
            "monthly_prepayment",
            "invoice_usage",
            "invoice_total",
            "invoice_unit_price",
            "invoice_base_fee_monthly",
        )
        if k in msg
    }
    payload = await _compute_bill_check_payload(hass, str(msg["energy_type"]), overrides)
    connection.send_result(msg["id"], payload)


def _load_bill_check_entries_raw(opts: dict[str, Any]) -> list[dict[str, Any]]:
    """Load saved bill check entries, auto-migrating legacy per-type dict if present."""
    raw = opts.get(CONF_BILL_CHECK_ENTRIES)
    if isinstance(raw, list):
        return [dict(item) for item in raw if isinstance(item, dict) and item.get("entry_id")]
    legacy = opts.get(CONF_BILL_CHECKS)
    migrated: list[dict[str, Any]] = []
    if isinstance(legacy, dict):
        for et, cfg in legacy.items():
            if not isinstance(cfg, dict) or et not in ENERGY_TYPES:
                continue
            item = dict(cfg)
            item["entry_id"] = f"legacy_{et}"
            item["energy_type"] = et
            migrated.append(item)
    return migrated


async def _compute_all_bill_checks(hass: HomeAssistant) -> tuple[list[dict[str, Any]], dict[str, bool]]:
    entry = _get_entry(hass)
    opts = dict(entry.options) if entry else {}
    raw_items = _load_bill_check_entries_raw(opts)
    items: list[dict[str, Any]] = []
    avail: dict[str, bool] = {"electricity": False, "gas": False, "water": False, "heat": False}
    for r in raw_items:
        et = str(r.get("energy_type") or "electricity")
        if et not in ENERGY_TYPES:
            continue
        res = await _compute_bill_check_payload(hass, et, overrides=r)
        res["entry_id"] = str(r["entry_id"])
        avail = res.get("available_types", avail)
        items.append(res)
    if not raw_items:
        ed_data = await async_get_energy_dashboard_data(hass)
        entries = extract_source_entries(ed_data)
        avail = {
            "electricity": any(
                e["category"] == "grid_from" and not _is_base_fee_source(e.get("statistic_id"), e.get("cost_statistic_id"))
                for e in entries
            ),
            "gas": any(e["category"] == "gas" for e in entries),
            "water": any(e["category"] == "water" for e in entries),
            "heat": any(e["category"] == "heat" for e in entries),
        }
    items.sort(key=lambda x: (str(x.get("start") or ""), str(x.get("energy_type") or "")), reverse=True)
    return items, avail


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/bill_check_list",
    }
)
@websocket_api.async_response
async def ws_bill_check_list(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """List all saved bill check entries with live computed prognosis and diffs."""
    items, avail = await _compute_all_bill_checks(hass)
    connection.send_result(msg["id"], {"items": items, "available_types": avail})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/bill_check_save",
        vol.Optional("entry_id"): vol.Any(str, None),
        vol.Required("energy_type"): vol.In(ENERGY_TYPES),
        vol.Required("start"): str,
        vol.Required("end"): str,
        vol.Required("monthly_prepayment"): vol.Coerce(float),
        vol.Optional("invoice_usage"): vol.Any(vol.Coerce(float), None),
        vol.Optional("invoice_total"): vol.Any(vol.Coerce(float), None),
        vol.Optional("invoice_unit_price"): vol.Any(vol.Coerce(float), None),
        vol.Optional("invoice_base_fee_monthly"): vol.Any(vol.Coerce(float), None),
    }
)
@websocket_api.async_response
async def ws_bill_check_save(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Create or update a saved bill check entry."""
    import uuid

    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Config entry not found.")
        return
    et = str(msg["energy_type"])
    eid = str(msg.get("entry_id") or "").strip() or f"bc_{uuid.uuid4().hex[:8]}"
    record = {
        "entry_id": eid,
        "energy_type": et,
        "start": str(msg["start"]),
        "end": str(msg["end"]),
        "monthly_prepayment": max(0.0, float(msg["monthly_prepayment"])),
        "invoice_usage": float(msg["invoice_usage"]) if msg.get("invoice_usage") not in (None, "") else None,
        "invoice_total": float(msg["invoice_total"]) if msg.get("invoice_total") not in (None, "") else None,
        "invoice_unit_price": float(msg["invoice_unit_price"]) if msg.get("invoice_unit_price") not in (None, "") else None,
        "invoice_base_fee_monthly": float(msg["invoice_base_fee_monthly"]) if msg.get("invoice_base_fee_monthly") not in (None, "") else None,
    }
    opts = dict(entry.options)
    entries = _load_bill_check_entries_raw(opts)
    replaced = False
    for idx, cur in enumerate(entries):
        if str(cur.get("entry_id")) == eid:
            entries[idx] = record
            replaced = True
            break
    if not replaced:
        entries.append(record)
    opts[CONF_BILL_CHECK_ENTRIES] = entries
    hass.config_entries.async_update_entry(entry, options=opts)
    items, avail = await _compute_all_bill_checks(hass)
    connection.send_result(msg["id"], {"entry_id": eid, "items": items, "available_types": avail})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/bill_check_delete",
        vol.Required("entry_id"): str,
    }
)
@websocket_api.async_response
async def ws_bill_check_delete(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Delete a saved bill check entry."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Config entry not found.")
        return
    eid = str(msg["entry_id"]).strip()
    opts = dict(entry.options)
    entries = [e for e in _load_bill_check_entries_raw(opts) if str(e.get("entry_id")) != eid]
    opts[CONF_BILL_CHECK_ENTRIES] = entries
    # Clear legacy entry with matching migrated id so it does not reappear
    if eid.startswith("legacy_") and isinstance(opts.get(CONF_BILL_CHECKS), dict):
        leg = dict(opts[CONF_BILL_CHECKS])
        leg.pop(eid.removeprefix("legacy_"), None)
        opts[CONF_BILL_CHECKS] = leg
    hass.config_entries.async_update_entry(entry, options=opts)
    items, avail = await _compute_all_bill_checks(hass)
    connection.send_result(msg["id"], {"items": items, "available_types": avail})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/whats_new_ack",
        vol.Required("version_id"): str,
    }
)
@websocket_api.async_response
async def ws_whats_new_ack(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Persist the last acknowledged What's New dialog ID across all devices."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Config entry not found.")
        return
    vid = str(msg["version_id"]).strip()
    opts = dict(entry.options)
    opts[CONF_WHATS_NEW_SEEN_ID] = vid
    hass.config_entries.async_update_entry(entry, options=opts)
    connection.send_result(msg["id"], {CONF_WHATS_NEW_SEEN_ID: vid})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/ui_state_save",
        vol.Optional("nav_collapsed"): vol.Any(dict, None),
        vol.Optional("expanded_categories"): vol.Any([str], None),
        vol.Optional("onboarding_dismissed"): vol.Any(bool, None),
    }
)
@websocket_api.async_response
async def ws_ui_state_save(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Persist cross-device UI collapse/expand state (sidebar groups & overview categories)."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Config entry not found.")
        return
    opts = dict(entry.options)
    cur_state = dict(opts.get(CONF_UI_STATE) or {}) if isinstance(opts.get(CONF_UI_STATE), dict) else {}
    if msg.get("nav_collapsed") is not None:
        cur_state["nav_collapsed"] = {
            str(k): bool(v)
            for k, v in dict(msg["nav_collapsed"]).items()
            if str(k) in ("repair", "costs", "system")
        }
    if msg.get("expanded_categories") is not None:
        cur_state["expanded_categories"] = [str(x) for x in msg["expanded_categories"]][:30]
    if msg.get("onboarding_dismissed") is not None:
        cur_state["onboarding_dismissed"] = bool(msg["onboarding_dismissed"])
    opts[CONF_UI_STATE] = cur_state
    hass.config_entries.async_update_entry(entry, options=opts)
    connection.send_result(msg["id"], {CONF_UI_STATE: cur_state})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/tariff_simulate",
        vol.Optional("energy_type", default="electricity"): vol.In(ENERGY_TYPES),
        vol.Optional("range_key", default="last_12_months"): vol.In(
            ["last_12_months", "this_year", "last_year", "last_30_days"]
        ),
        vol.Required("alt_unit_price"): vol.Coerce(float),
        vol.Optional("alt_base_fee_monthly", default=0.0): vol.Coerce(float),
        vol.Optional("alt_off_peak_price"): vol.Any(vol.Coerce(float), None),
        vol.Optional("alt_off_peak_start"): vol.Any(vol.Coerce(int), None),
        vol.Optional("alt_off_peak_end"): vol.Any(vol.Coerce(int), None),
    }
)
@websocket_api.async_response
async def ws_tariff_simulate(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Simulate an alternative flat or HT/NT tariff across real HA hourly usage."""
    energy_type = str(msg["energy_type"])
    range_key = str(msg["range_key"])
    now_local = dt_util.now()
    end_dt = dt_util.as_utc(now_local)
    if range_key == "this_year":
        start_dt = dt_util.as_utc(dt_util.start_of_local_day(datetime(now_local.year, 1, 1)))
    elif range_key == "last_year":
        start_dt = dt_util.as_utc(dt_util.start_of_local_day(datetime(now_local.year - 1, 1, 1)))
        end_dt = dt_util.as_utc(dt_util.start_of_local_day(datetime(now_local.year, 1, 1)))
    elif range_key == "last_30_days":
        start_dt = dt_util.as_utc(now_local - timedelta(days=30))
    else:
        start_dt = dt_util.as_utc(now_local - timedelta(days=365))

    ed_data = await async_get_energy_dashboard_data(hass)
    entries = extract_source_entries(ed_data)
    cat = "grid_from" if energy_type == "electricity" else energy_type
    all_cat_entries = [e for e in entries if e["category"] == cat]
    ext_fee_entries = [
        e for e in all_cat_entries if _is_base_fee_source(e.get("statistic_id"), e.get("cost_statistic_id"))
    ]
    real_entries = [
        e for e in all_cat_entries if not _is_base_fee_source(e.get("statistic_id"), e.get("cost_statistic_id"))
    ]
    unit = "kWh" if energy_type in ("electricity", "heat") else "m³"
    if not real_entries:
        connection.send_result(
            msg["id"],
            {
                "has_sources": False,
                "energy_type": energy_type,
                "range_key": range_key,
                "unit": unit,
                "currency": hass.config.currency or "EUR",
            },
        )
        return

    source_ids = sorted({str(e["statistic_id"]) for e in real_entries})
    cost_ids: list[str] = []
    for ge in real_entries:
        cid = ge.get("cost_statistic_id") or (
            f"{ge['statistic_id']}_cost"
            if (ge.get("entity_energy_price") or ge.get("number_energy_price") is not None)
            else None
        )
        if cid:
            cost_ids.append(str(cid))
    ext_fee_cost_ids = [str(fe["cost_statistic_id"]) for fe in ext_fee_entries if fe.get("cost_statistic_id")]
    all_ids = sorted(set(source_ids) | set(cost_ids) | set(ext_fee_cost_ids))

    fetch_start = start_dt - timedelta(hours=1)
    min_ts = start_dt.timestamp()
    max_ts = end_dt.timestamp()
    series_map = await async_load_statistics_series(
        hass, all_ids, start_time=fetch_start, end_time=end_dt, table=TABLE_STATISTICS
    )

    hourly_usage: dict[float, float] = {}
    for sid in source_ids:
        if sid not in series_map:
            continue
        raw = _series_to_deltas(series_map[sid].points)
        u = series_map[sid].unit_of_measurement
        for ts, val in raw.items():
            if min_ts <= ts < max_ts:
                conv = unit_to_kwh(val, u) if energy_type in ("electricity", "heat") else _volume_to_m3(val, u)
                hourly_usage[ts] = hourly_usage.get(ts, 0.0) + conv

    hourly_cost: dict[float, float] = {}
    net_recorded_cost = 0.0
    for cid in sorted(set(cost_ids)):
        if cid not in series_map:
            continue
        raw = _series_to_deltas(series_map[cid].points)
        filt = {ts: val for ts, val in raw.items() if min_ts <= ts < max_ts}
        net_recorded_cost += sum_net_deltas(filt)
        for ts, val in filt.items():
            hourly_cost[ts] = hourly_cost.get(ts, 0.0) + val

    recorded_bf = 0.0
    for fid in sorted(set(ext_fee_cost_ids)):
        if fid not in series_map:
            continue
        raw = _series_to_deltas(series_map[fid].points)
        recorded_bf += sum_net_deltas({ts: val for ts, val in raw.items() if min_ts <= ts < max_ts})

    # Fallback flat price for current costs if no cost statistic exists
    if net_recorded_cost <= 0 and sum(v for v in hourly_usage.values() if v > 0) > 0:
        flat_cur: float | None = None
        for ge in real_entries:
            if ge.get("number_energy_price") is not None:
                try:
                    val = float(ge["number_energy_price"])
                    if val > 0:
                        flat_cur = val
                        break
                except (TypeError, ValueError):
                    pass
            ent_price_id = ge.get("entity_energy_price")
            if ent_price_id and (st := hass.states.get(str(ent_price_id))) is not None:
                try:
                    val = float(st.state)
                    if val > 0:
                        flat_cur = val
                        break
                except (TypeError, ValueError):
                    pass
        if flat_cur is not None:
            for ts, val in hourly_usage.items():
                if val > 0:
                    hourly_cost[ts] = val * flat_cur
            net_recorded_cost = sum(hourly_cost.values())

    entry = _get_entry(hass)
    opts = dict(entry.options) if entry else {}
    fee_configs = [item for item in (opts.get(CONF_BASE_FEES) or []) if isinstance(item, dict)]
    start_day = dt_util.as_local(start_dt).date()
    end_day = dt_util.as_local(end_dt - timedelta(seconds=1)).date()
    native_bf_info = await async_resolve_native_fixed_cost(
        hass, ed_data, start_day, end_day, energy_type
    )
    estimated_bf = estimate_base_fee_for_type(start_day, end_day, energy_type, fee_configs)
    cur_bf, ts_bf_source, ts_native_mode, ts_native_overlap = _select_base_fee(
        recorded_bf=recorded_bf,
        native_bf_info=native_bf_info,
        estimated_bf=estimated_bf,
    )
    period_months = max(0.01, (end_dt - start_dt).total_seconds() / (86400.0 * 30.4375))
    cur_total_override = (net_recorded_cost + cur_bf) if net_recorded_cost > 0 else None

    result = simulate_tariff(
        energy_type=energy_type,
        unit=unit,
        currency=hass.config.currency or "EUR",
        hourly_usage=hourly_usage,
        hourly_current_cost=hourly_cost,
        to_local=dt_util.as_local,
        period_months=period_months,
        current_base_fee_cost=cur_bf,
        current_total_cost_override=cur_total_override,
        alt_unit_price=max(0.0, float(msg["alt_unit_price"])),
        alt_base_fee_monthly=max(0.0, float(msg.get("alt_base_fee_monthly") or 0.0)),
        alt_off_peak_price=float(msg["alt_off_peak_price"]) if msg.get("alt_off_peak_price") not in (None, "") else None,
        alt_off_peak_start=int(msg["alt_off_peak_start"]) if msg.get("alt_off_peak_start") not in (None, "") else None,
        alt_off_peak_end=int(msg["alt_off_peak_end"]) if msg.get("alt_off_peak_end") not in (None, "") else None,
    )
    result["base_fee_source"] = ts_bf_source
    result["native_fixed_cost_mode"] = ts_native_mode
    result["native_fixed_cost_overlap"] = ts_native_overlap
    result["has_sources"] = True
    result["range_key"] = range_key
    connection.send_result(msg["id"], result)


async def _compute_single_tariff_sim(
    hass: HomeAssistant,
    cfg: dict[str, Any],
    range_key: str,
) -> dict[str, Any]:
    energy_type = str(cfg.get("energy_type") or "electricity")
    now_local = dt_util.now()
    end_dt = dt_util.as_utc(now_local)
    if range_key == "this_year":
        start_dt = dt_util.as_utc(dt_util.start_of_local_day(datetime(now_local.year, 1, 1)))
    elif range_key == "last_year":
        start_dt = dt_util.as_utc(dt_util.start_of_local_day(datetime(now_local.year - 1, 1, 1)))
        end_dt = dt_util.as_utc(dt_util.start_of_local_day(datetime(now_local.year, 1, 1)))
    elif range_key == "last_30_days":
        start_dt = dt_util.as_utc(now_local - timedelta(days=30))
    else:
        start_dt = dt_util.as_utc(now_local - timedelta(days=365))

    ed_data = await async_get_energy_dashboard_data(hass)
    entries = extract_source_entries(ed_data)
    cat = "grid_from" if energy_type == "electricity" else energy_type
    all_cat_entries = [e for e in entries if e["category"] == cat]
    ext_fee_entries = [
        e for e in all_cat_entries if _is_base_fee_source(e.get("statistic_id"), e.get("cost_statistic_id"))
    ]
    real_entries = [
        e for e in all_cat_entries if not _is_base_fee_source(e.get("statistic_id"), e.get("cost_statistic_id"))
    ]
    unit = "kWh" if energy_type in ("electricity", "heat") else "m³"
    base_meta = {
        "tariff_id": str(cfg.get("tariff_id") or ""),
        "name": str(cfg.get("name") or ""),
        "energy_type": energy_type,
        "alt_unit_price": float(cfg.get("alt_unit_price") or 0.0),
        "alt_base_fee_monthly": float(cfg.get("alt_base_fee_monthly") or 0.0),
        "alt_off_peak_price": cfg.get("alt_off_peak_price"),
        "alt_off_peak_start": cfg.get("alt_off_peak_start"),
        "alt_off_peak_end": cfg.get("alt_off_peak_end"),
        "is_current": bool(cfg.get("is_current", False)),
        "term_months": int(cfg["term_months"]) if cfg.get("term_months") not in (None, "") else None,
        "valid_from": str(cfg["valid_from"]).strip() if cfg.get("valid_from") else None,
        "valid_to": str(cfg["valid_to"]).strip() if cfg.get("valid_to") else None,
        "bonus": float(cfg.get("bonus") or 0.0),
        "range_key": range_key,
    }
    if not real_entries:
        return {**base_meta, "has_sources": False, "unit": unit, "currency": hass.config.currency or "EUR"}

    source_ids = sorted({str(e["statistic_id"]) for e in real_entries})
    cost_ids: list[str] = []
    for ge in real_entries:
        cid = ge.get("cost_statistic_id") or (
            f"{ge['statistic_id']}_cost"
            if (ge.get("entity_energy_price") or ge.get("number_energy_price") is not None)
            else None
        )
        if cid:
            cost_ids.append(str(cid))
    ext_fee_cost_ids = [str(fe["cost_statistic_id"]) for fe in ext_fee_entries if fe.get("cost_statistic_id")]
    all_ids = sorted(set(source_ids) | set(cost_ids) | set(ext_fee_cost_ids))

    fetch_start = start_dt - timedelta(hours=1)
    min_ts = start_dt.timestamp()
    max_ts = end_dt.timestamp()
    series_map = await async_load_statistics_series(
        hass, all_ids, start_time=fetch_start, end_time=end_dt, table=TABLE_STATISTICS
    )

    hourly_usage: dict[float, float] = {}
    for sid in source_ids:
        if sid not in series_map:
            continue
        raw = _series_to_deltas(series_map[sid].points)
        u = series_map[sid].unit_of_measurement
        for ts, val in raw.items():
            if min_ts <= ts < max_ts:
                conv = unit_to_kwh(val, u) if energy_type in ("electricity", "heat") else _volume_to_m3(val, u)
                hourly_usage[ts] = hourly_usage.get(ts, 0.0) + conv

    hourly_cost: dict[float, float] = {}
    net_recorded_cost = 0.0
    for cid in sorted(set(cost_ids)):
        if cid not in series_map:
            continue
        raw = _series_to_deltas(series_map[cid].points)
        filt = {ts: val for ts, val in raw.items() if min_ts <= ts < max_ts}
        net_recorded_cost += sum_net_deltas(filt)
        for ts, val in filt.items():
            hourly_cost[ts] = hourly_cost.get(ts, 0.0) + val

    recorded_bf = 0.0
    for fid in sorted(set(ext_fee_cost_ids)):
        if fid not in series_map:
            continue
        raw = _series_to_deltas(series_map[fid].points)
        recorded_bf += sum_net_deltas({ts: val for ts, val in raw.items() if min_ts <= ts < max_ts})

    if net_recorded_cost <= 0 and sum(v for v in hourly_usage.values() if v > 0) > 0:
        flat_cur: float | None = None
        for ge in real_entries:
            if ge.get("number_energy_price") is not None:
                try:
                    val = float(ge["number_energy_price"])
                    if val > 0:
                        flat_cur = val
                        break
                except (TypeError, ValueError):
                    pass
            ent_price_id = ge.get("entity_energy_price")
            if ent_price_id and (st := hass.states.get(str(ent_price_id))) is not None:
                try:
                    val = float(st.state)
                    if val > 0:
                        flat_cur = val
                        break
                except (TypeError, ValueError):
                    pass
        if flat_cur is not None:
            for ts, val in hourly_usage.items():
                if val > 0:
                    hourly_cost[ts] = val * flat_cur
            net_recorded_cost = sum(hourly_cost.values())

    entry = _get_entry(hass)
    opts = dict(entry.options) if entry else {}
    fee_configs = [item for item in (opts.get(CONF_BASE_FEES) or []) if isinstance(item, dict)]
    start_day = dt_util.as_local(start_dt).date()
    end_day = dt_util.as_local(end_dt - timedelta(seconds=1)).date()
    native_bf_info = await async_resolve_native_fixed_cost(
        hass, ed_data, start_day, end_day, energy_type
    )
    estimated_bf = estimate_base_fee_for_type(start_day, end_day, energy_type, fee_configs)
    cur_bf, ts_bf_source, ts_native_mode, ts_native_overlap = _select_base_fee(
        recorded_bf=recorded_bf,
        native_bf_info=native_bf_info,
        estimated_bf=estimated_bf,
    )
    period_months = max(0.01, (end_dt - start_dt).total_seconds() / (86400.0 * 30.4375))
    cur_total_override = (net_recorded_cost + cur_bf) if net_recorded_cost > 0 else None

    res = simulate_tariff(
        energy_type=energy_type,
        unit=unit,
        currency=hass.config.currency or "EUR",
        hourly_usage=hourly_usage,
        hourly_current_cost=hourly_cost,
        to_local=dt_util.as_local,
        period_months=period_months,
        current_base_fee_cost=cur_bf,
        current_total_cost_override=cur_total_override,
        alt_unit_price=max(0.0, float(cfg.get("alt_unit_price") or 0.0)),
        alt_base_fee_monthly=max(0.0, float(cfg.get("alt_base_fee_monthly") or 0.0)),
        alt_off_peak_price=float(cfg["alt_off_peak_price"]) if cfg.get("alt_off_peak_price") not in (None, "") else None,
        alt_off_peak_start=int(cfg["alt_off_peak_start"]) if cfg.get("alt_off_peak_start") not in (None, "") else None,
        alt_off_peak_end=int(cfg["alt_off_peak_end"]) if cfg.get("alt_off_peak_end") not in (None, "") else None,
        alt_bonus=float(cfg.get("bonus") or 0.0),
        term_months=int(cfg["term_months"]) if cfg.get("term_months") not in (None, "") else None,
    )
    return {
        **base_meta,
        **res,
        "base_fee_source": ts_bf_source,
        "native_fixed_cost_mode": ts_native_mode,
        "native_fixed_cost_overlap": ts_native_overlap,
        "has_sources": True,
    }


async def _compute_all_sim_tariffs(hass: HomeAssistant, range_key: str) -> list[dict[str, Any]]:
    entry = _get_entry(hass)
    opts = dict(entry.options) if entry else {}
    raw = opts.get(CONF_SIM_TARIFFS) or []
    items: list[dict[str, Any]] = []
    for cfg in raw:
        if isinstance(cfg, dict) and cfg.get("tariff_id"):
            items.append(await _compute_single_tariff_sim(hass, cfg, range_key))

    # Re-anchor comparisons per energy type against the marked current tariff if available.
    current_by_type: dict[str, dict[str, Any]] = {}
    for it in items:
        if it.get("is_current") and it.get("has_sources"):
            current_by_type[str(it.get("energy_type"))] = it

    for it in items:
        et = str(it.get("energy_type"))
        cur = current_by_type.get(et)
        if cur and it.get("has_sources"):
            eff_months = max(0.01, float(it.get("period_months") or 1.0))
            cur_eff = float(cur.get("alt_effective_total_cost") or cur.get("alt_total_cost") or 0.0)
            it_eff = float(it.get("alt_effective_total_cost") or it.get("alt_total_cost") or 0.0)
            diff = it_eff - cur_eff
            it["comparison_source"] = "current_tariff"
            it["current_tariff_name"] = cur.get("name")
            it["current_total_cost"] = round(cur_eff, 2)
            it["current_avg_price"] = cur.get("alt_avg_price")
            it["current_base_fee_cost"] = cur.get("alt_base_fee_cost")
            it["diff"] = round(diff, 2)
            it["yearly_diff"] = round((diff / eff_months) * 12.0, 2)
            cur_monthly_map = {
                str(m["month"]): float(m["alt_cost"])
                for m in (cur.get("monthly") or [])
                if isinstance(m, dict) and "month" in m
            }
            if isinstance(it.get("monthly"), list):
                updated_monthly = []
                for m in it["monthly"]:
                    mk = str(m.get("month"))
                    cm = cur_monthly_map.get(mk, float(m.get("current_cost") or 0.0))
                    am = float(m.get("alt_cost") or 0.0)
                    updated_monthly.append(
                        {
                            **m,
                            "current_cost": round(cm, 2),
                            "diff": round(am - cm, 2),
                        }
                    )
                it["monthly"] = updated_monthly
        else:
            it["comparison_source"] = "ha"
            it["current_tariff_name"] = None

    items.sort(
        key=lambda x: (
            not bool(x.get("has_sources")),
            float(x.get("alt_effective_total_cost") or x.get("alt_total_cost") or 99999999.0),
        )
    )
    return items


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/tariff_sim_list",
        vol.Optional("range_key", default="last_12_months"): vol.In(
            ["last_12_months", "this_year", "last_year", "last_30_days"]
        ),
    }
)
@websocket_api.async_response
async def ws_tariff_sim_list(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """List all saved comparison tariffs with live simulation results."""
    rk = str(msg["range_key"])
    items = await _compute_all_sim_tariffs(hass, rk)
    connection.send_result(msg["id"], {"range_key": rk, "items": items})

@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/tariff_sim_save",
        vol.Optional("tariff_id"): vol.Any(str, None),
        vol.Required("name"): str,
        vol.Optional("energy_type", default="electricity"): vol.In(ENERGY_TYPES),
        vol.Optional("range_key", default="last_12_months"): vol.In(
            ["last_12_months", "this_year", "last_year", "last_30_days"]
        ),
        vol.Required("alt_unit_price"): vol.Coerce(float),
        vol.Optional("alt_base_fee_monthly", default=0.0): vol.Coerce(float),
        vol.Optional("alt_off_peak_price"): vol.Any(vol.Coerce(float), None),
        vol.Optional("alt_off_peak_start"): vol.Any(vol.Coerce(int), None),
        vol.Optional("alt_off_peak_end"): vol.Any(vol.Coerce(int), None),
        vol.Optional("is_current", default=False): bool,
        vol.Optional("term_months"): vol.Any(vol.Coerce(int), None),
        vol.Optional("valid_from"): vol.Any(str, None),
        vol.Optional("valid_to"): vol.Any(str, None),
        vol.Optional("bonus"): vol.Any(vol.Coerce(float), None),
    }
)
@websocket_api.async_response
async def ws_tariff_sim_save(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Create or update a saved comparison tariff."""
    import uuid

    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Config entry not found.")
        return
    tid = str(msg.get("tariff_id") or "").strip() or f"ts_{uuid.uuid4().hex[:8]}"
    et = str(msg["energy_type"])
    is_current = bool(msg.get("is_current", False))
    raw_term = msg.get("term_months")
    term_val = int(raw_term) if raw_term not in (None, "") and int(raw_term) > 0 else None
    raw_bonus = msg.get("bonus")
    bonus_val = max(0.0, float(raw_bonus)) if raw_bonus not in (None, "") else 0.0
    record = {
        "tariff_id": tid,
        "name": str(msg["name"]).strip() or "Tariff",
        "energy_type": et,
        "alt_unit_price": max(0.0, float(msg["alt_unit_price"])),
        "alt_base_fee_monthly": max(0.0, float(msg.get("alt_base_fee_monthly") or 0.0)),
        "alt_off_peak_price": float(msg["alt_off_peak_price"]) if msg.get("alt_off_peak_price") not in (None, "") else None,
        "alt_off_peak_start": int(msg["alt_off_peak_start"]) if msg.get("alt_off_peak_start") not in (None, "") else None,
        "alt_off_peak_end": int(msg["alt_off_peak_end"]) if msg.get("alt_off_peak_end") not in (None, "") else None,
        "is_current": is_current,
        "term_months": term_val,
        "valid_from": str(msg["valid_from"]).strip() if msg.get("valid_from") else None,
        "valid_to": str(msg["valid_to"]).strip() if msg.get("valid_to") else None,
        "bonus": bonus_val,
    }
    opts = dict(entry.options)
    tariffs = [dict(t) for t in (opts.get(CONF_SIM_TARIFFS) or []) if isinstance(t, dict) and t.get("tariff_id")]
    if is_current:
        for cur in tariffs:
            if str(cur.get("energy_type")) == et and str(cur.get("tariff_id")) != tid:
                cur["is_current"] = False
    replaced = False
    for idx, cur in enumerate(tariffs):
        if str(cur.get("tariff_id")) == tid:
            tariffs[idx] = record
            replaced = True
            break
    if not replaced:
        tariffs.append(record)
    opts[CONF_SIM_TARIFFS] = tariffs
    hass.config_entries.async_update_entry(entry, options=opts)
    rk = str(msg["range_key"])
    items = await _compute_all_sim_tariffs(hass, rk)
    connection.send_result(msg["id"], {"tariff_id": tid, "range_key": rk, "items": items})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/tariff_sim_delete",
        vol.Required("tariff_id"): str,
        vol.Optional("range_key", default="last_12_months"): vol.In(
            ["last_12_months", "this_year", "last_year", "last_30_days"]
        ),
    }
)
@websocket_api.async_response
async def ws_tariff_sim_delete(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Delete a saved comparison tariff."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Config entry not found.")
        return
    tid = str(msg["tariff_id"]).strip()
    opts = dict(entry.options)
    tariffs = [dict(t) for t in (opts.get(CONF_SIM_TARIFFS) or []) if isinstance(t, dict) and str(t.get("tariff_id")) != tid]
    opts[CONF_SIM_TARIFFS] = tariffs
    hass.config_entries.async_update_entry(entry, options=opts)
    rk = str(msg["range_key"])
    items = await _compute_all_sim_tariffs(hass, rk)
    connection.send_result(msg["id"], {"range_key": rk, "items": items})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/energy_report",
        vol.Optional("range_key", default="this_year"): vol.In(
            ["this_year", "last_year", "this_month", "last_month", "last_30_days", "last_12_months"]
        ),
    }
)
@websocket_api.async_response
async def ws_energy_report(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Build a printable cross-energy summary report (with YoY comparison, top devices/areas, contracts & quality)."""
    from homeassistant.const import __version__ as ha_version

    range_key = str(msg["range_key"])
    now_local = dt_util.now()
    if range_key == "this_year":
        start_local = datetime(now_local.year, 1, 1)
        end_local = now_local
        period_label = str(now_local.year)
        prev_start_local = datetime(now_local.year - 1, 1, 1)
        prev_end_local = datetime(now_local.year - 1, now_local.month, min(now_local.day, 28))
    elif range_key == "last_year":
        start_local = datetime(now_local.year - 1, 1, 1)
        end_local = datetime(now_local.year, 1, 1)
        period_label = str(now_local.year - 1)
        prev_start_local = datetime(now_local.year - 2, 1, 1)
        prev_end_local = datetime(now_local.year - 1, 1, 1)
    elif range_key == "this_month":
        start_local = datetime(now_local.year, now_local.month, 1)
        end_local = now_local
        period_label = f"{now_local.year:04d}-{now_local.month:02d}"
        prev_start_local = datetime(now_local.year - 1, now_local.month, 1)
        prev_end_local = datetime(now_local.year - 1, now_local.month, min(now_local.day, 28))
    elif range_key == "last_month":
        this_m = datetime(now_local.year, now_local.month, 1)
        prev_m_end = this_m - timedelta(days=1)
        start_local = datetime(prev_m_end.year, prev_m_end.month, 1)
        end_local = this_m
        period_label = f"{start_local.year:04d}-{start_local.month:02d}"
        prev_start_local = datetime(start_local.year - 1, start_local.month, 1)
        prev_end_local = datetime(end_local.year - 1, end_local.month, 1)
    elif range_key == "last_30_days":
        start_local = now_local - timedelta(days=30)
        end_local = now_local
        period_label = "last_30_days"
        prev_start_local = start_local - timedelta(days=365)
        prev_end_local = end_local - timedelta(days=365)
    else:
        start_local = now_local - timedelta(days=365)
        end_local = now_local
        period_label = "last_12_months"
        prev_start_local = start_local - timedelta(days=365)
        prev_end_local = start_local

    start_utc = dt_util.as_utc(dt_util.start_of_local_day(start_local) if start_local.tzinfo is None else start_local)
    end_utc = dt_util.as_utc(dt_util.start_of_local_day(end_local) if end_local.tzinfo is None else end_local)
    prev_start_utc = dt_util.as_utc(dt_util.start_of_local_day(prev_start_local) if prev_start_local.tzinfo is None else prev_start_local)
    prev_end_utc = dt_util.as_utc(dt_util.start_of_local_day(prev_end_local) if prev_end_local.tzinfo is None else prev_end_local)

    ed_data = await async_get_energy_dashboard_data(hass)
    entries = extract_source_entries(ed_data)
    entry = _get_entry(hass)
    opts = dict(entry.options) if entry else {}
    fee_configs = [item for item in (opts.get(CONF_BASE_FEES) or []) if isinstance(item, dict)]
    currency = hass.config.currency or "EUR"

    # Gather all needed statistic IDs once
    ids_needed: set[str] = set()
    device_ids = sorted(
        {str(e["statistic_id"]) for e in entries if e["category"] == "device_consumption"}
    )
    ids_needed.update(device_ids)
    cat_meta: dict[str, dict[str, list[str]]] = {}
    for et in ENERGY_TYPES:
        cat = "grid_from" if et == "electricity" else et
        all_e = [e for e in entries if e["category"] == cat]
        ext_e = [e for e in all_e if _is_base_fee_source(e.get("statistic_id"), e.get("cost_statistic_id"))]
        real_e = [e for e in all_e if not _is_base_fee_source(e.get("statistic_id"), e.get("cost_statistic_id"))]
        s_ids = sorted({str(e["statistic_id"]) for e in real_e})
        c_ids = sorted(
            {
                str(e.get("cost_statistic_id") or f"{e['statistic_id']}_cost")
                for e in real_e
                if e.get("cost_statistic_id") or e.get("entity_energy_price") or e.get("number_energy_price") is not None
            }
        )
        f_ids = sorted({str(e["cost_statistic_id"]) for e in ext_e if e.get("cost_statistic_id")})
        ids_needed.update(s_ids)
        ids_needed.update(c_ids)
        ids_needed.update(f_ids)
        cat_meta[et] = {"sources": s_ids, "costs": c_ids, "fees": f_ids}

    series_map = await async_load_statistics_series(
        hass, sorted(ids_needed), start_time=prev_start_utc - timedelta(hours=1), end_time=end_utc, table=TABLE_STATISTICS
    )

    def _window_sum(sids: list[str], w_start: float, w_end: float, conv_et: str | None = None) -> float:
        total = 0.0
        for sid in sids:
            ser = series_map.get(sid)
            if not ser:
                continue
            deltas = {ts: val for ts, val in _series_to_deltas(ser.points).items() if w_start <= ts < w_end}
            if not deltas:
                continue
            val = sum_net_deltas(deltas)
            if conv_et in ("electricity", "heat"):
                val = unit_to_kwh(val, ser.unit_of_measurement)
            elif conv_et in ("gas", "water"):
                val = _volume_to_m3(val, ser.unit_of_measurement)
            total += val
        return total

    def _window_coverage(sids: list[str], w_start: float, w_end: float) -> tuple[int, str | None]:
        days: set[str] = set()
        first_ts: float | None = None
        for sid in sids:
            ser = series_map.get(sid)
            if not ser:
                continue
            for pt in ser.points:
                if w_start <= pt.start_ts < w_end and (pt.sum is not None or pt.state is not None):
                    if first_ts is None or pt.start_ts < first_ts:
                        first_ts = pt.start_ts
                    days.add(dt_util.as_local(datetime.fromtimestamp(pt.start_ts, tz=timezone.utc)).date().isoformat())
        first_iso = (
            dt_util.as_local(datetime.fromtimestamp(first_ts, tz=timezone.utc)).date().isoformat()
            if first_ts is not None
            else None
        )
        return len(days), first_iso

    min_ts, max_ts = start_utc.timestamp(), end_utc.timestamp()
    pmin_ts, pmax_ts = prev_start_utc.timestamp(), prev_end_utc.timestamp()
    cur_sd = dt_util.as_local(start_utc).date()
    cur_ed = dt_util.as_local(end_utc - timedelta(seconds=1)).date()
    prev_sd = dt_util.as_local(prev_start_utc).date()
    prev_ed = dt_util.as_local(prev_end_utc - timedelta(seconds=1)).date()

    energies_out: list[dict[str, Any]] = []
    elec_cur_usage = 0.0
    elec_cur_energy_cost = 0.0
    elec_cur_bf = 0.0
    for et in ENERGY_TYPES:
        meta = cat_meta[et]
        if not meta["sources"]:
            continue
        unit = "kWh" if et in ("electricity", "heat") else "m³"
        u_cur = max(0.0, _window_sum(meta["sources"], min_ts, max_ts, et))
        c_cur = max(0.0, _window_sum(meta["costs"], min_ts, max_ts, None))
        rec_bf_cur = max(0.0, _window_sum(meta["fees"], min_ts, max_ts, None))
        native_bf_cur_info = await async_resolve_native_fixed_cost(
            hass, ed_data, cur_sd, cur_ed, et
        )
        est_bf_cur = estimate_base_fee_for_type(cur_sd, cur_ed, et, fee_configs)
        bf_cur, bf_cur_source, bf_cur_mode, bf_cur_overlap = _select_base_fee(
            recorded_bf=rec_bf_cur,
            native_bf_info=native_bf_cur_info,
            estimated_bf=est_bf_cur,
        )
        tot_cur = c_cur + bf_cur

        u_prev = max(0.0, _window_sum(meta["sources"], pmin_ts, pmax_ts, et))
        c_prev = max(0.0, _window_sum(meta["costs"], pmin_ts, pmax_ts, None))
        rec_bf_prev = max(0.0, _window_sum(meta["fees"], pmin_ts, pmax_ts, None))
        native_bf_prev_info = await async_resolve_native_fixed_cost(
            hass, ed_data, prev_sd, prev_ed, et
        )
        est_bf_prev = estimate_base_fee_for_type(prev_sd, prev_ed, et, fee_configs)
        bf_prev, _bf_prev_source, _bf_prev_mode, _bf_prev_overlap = _select_base_fee(
            recorded_bf=rec_bf_prev,
            native_bf_info=native_bf_prev_info,
            estimated_bf=est_bf_prev,
        )
        tot_prev = c_prev + bf_prev

        cur_days, _ = _window_coverage(meta["sources"], min_ts, max_ts)
        prev_days, prev_first_iso = _window_coverage(meta["sources"], pmin_ts, pmax_ts)
        yoy_complete = prev_days > 0 and cur_days > 0 and prev_days >= int(cur_days * 0.9)
        yoy_incomplete = prev_days > 0 and not yoy_complete

        if et == "electricity":
            elec_cur_usage = u_cur
            elec_cur_energy_cost = c_cur
            elec_cur_bf = bf_cur

        usage_yoy = round(((u_cur - u_prev) / u_prev) * 100.0, 1) if (yoy_complete and u_prev > 0.01) else None
        cost_yoy = round(((tot_cur - tot_prev) / tot_prev) * 100.0, 1) if (yoy_complete and tot_prev > 0.01) else None
        energies_out.append(
            {
                "energy_type": et,
                "unit": unit,
                "usage": round(u_cur, 2),
                "energy_cost": round(c_cur, 2),
                "base_fee_cost": round(bf_cur, 2),
                "base_fee_source": bf_cur_source,
                "native_fixed_cost_mode": bf_cur_mode,
                "native_fixed_cost_overlap": bf_cur_overlap,
                "total_cost": round(tot_cur, 2),
                "prev_usage": round(u_prev, 2) if u_prev > 0.01 else None,
                "prev_total_cost": round(tot_prev, 2) if tot_prev > 0.01 else None,
                "cur_days": cur_days,
                "prev_days": prev_days,
                "prev_first_date": prev_first_iso,
                "yoy_incomplete": yoy_incomplete,
                "usage_yoy_pct": usage_yoy,
                "cost_yoy_pct": cost_yoy,
            }
        )

    # Top devices & areas (using average unit price of electricity grid)
    avg_price = (elec_cur_energy_cost / elec_cur_usage) if elec_cur_usage > 0 else 0.0
    dev_rows: list[dict[str, Any]] = []
    dev_total_kwh = 0.0
    for sid in device_ids:
        ser = series_map.get(sid)
        if not ser:
            continue
        all_deltas = _series_to_deltas(ser.points)
        deltas = {ts: val for ts, val in all_deltas.items() if min_ts <= ts < max_ts}
        if not deltas:
            continue
        kwh = max(0.0, unit_to_kwh(sum_net_deltas(deltas), ser.unit_of_measurement))
        if kwh <= 0.001:
            continue
        d_cur_days, _ = _window_coverage([sid], min_ts, max_ts)
        d_prev_days, _ = _window_coverage([sid], pmin_ts, pmax_ts)
        prev_deltas = {ts: val for ts, val in all_deltas.items() if pmin_ts <= ts < pmax_ts}
        prev_kwh = max(0.0, unit_to_kwh(sum_net_deltas(prev_deltas), ser.unit_of_measurement)) if prev_deltas else 0.0
        d_yoy_ok = d_prev_days > 0 and d_cur_days > 0 and d_prev_days >= int(d_cur_days * 0.9) and prev_kwh > 0.05
        trend_pct = round(((kwh - prev_kwh) / prev_kwh) * 100.0, 1) if d_yoy_ok else None
        dev_total_kwh += kwh
        st_obj = hass.states.get(sid)
        fname = str(st_obj.attributes.get("friendly_name") or sid) if st_obj else sid
        dev_rows.append(
            {
                "statistic_id": sid,
                "name": fname,
                "kwh": round(kwh, 2),
                "prev_kwh": round(prev_kwh, 2) if d_yoy_ok else None,
                "trend_pct": trend_pct,
                "cost": round(kwh * avg_price, 2),
            }
        )
    dev_rows.sort(key=lambda r: float(r["kwh"]), reverse=True)
    for dr_item in dev_rows:
        dr_item["share_pct"] = round((dr_item["kwh"] / dev_total_kwh) * 100.0, 1) if dev_total_kwh > 0 else 0.0

    # Resolve top areas
    areas_out: list[dict[str, Any]] = []
    try:
        from homeassistant.helpers import area_registry as ar, device_registry as dr, entity_registry as er

        ent_reg, dev_reg, area_reg = er.async_get(hass), dr.async_get(hass), ar.async_get(hass)
        area_buckets: dict[str, dict[str, Any]] = {}
        for d_row in dev_rows:
            ent = ent_reg.async_get(d_row["statistic_id"])
            aid = ent.area_id if ent else None
            if not aid and ent and ent.device_id:
                dev = dev_reg.async_get(ent.device_id)
                aid = dev.area_id if dev else None
            aname = None
            if aid:
                a_ent = area_reg.async_get_area(aid)
                aname = str(a_ent.name) if a_ent else None
            if not aname:
                continue
            b = area_buckets.setdefault(aid, {"name": aname, "kwh": 0.0, "prev_kwh": 0.0, "has_prev": True, "cost": 0.0, "device_count": 0})
            b["kwh"] += d_row["kwh"]
            if d_row.get("prev_kwh") is not None:
                b["prev_kwh"] += float(d_row["prev_kwh"])
            else:
                b["has_prev"] = False
            b["cost"] += d_row["cost"]
            b["device_count"] += 1
        for b in area_buckets.values():
            b["kwh"] = round(b["kwh"], 2)
            b["cost"] = round(b["cost"], 2)
            b["share_pct"] = round((b["kwh"] / dev_total_kwh) * 100.0, 1) if dev_total_kwh > 0 else 0.0
            if b["has_prev"] and b["prev_kwh"] > 0.1:
                b["trend_pct"] = round(((b["kwh"] - b["prev_kwh"]) / b["prev_kwh"]) * 100.0, 1)
                b["prev_kwh"] = round(b["prev_kwh"], 2)
            else:
                b["trend_pct"] = None
                b["prev_kwh"] = None
        areas_out = sorted(area_buckets.values(), key=lambda x: float(x["kwh"]), reverse=True)[:5]
    except Exception:  # pragma: no cover
        pass

    # Contracts summary from saved tariffs
    raw_tariffs = [t for t in (opts.get(CONF_SIM_TARIFFS) or []) if isinstance(t, dict)]
    current_contracts = [
        {
            "name": str(t.get("name") or ""),
            "energy_type": str(t.get("energy_type") or "electricity"),
            "alt_unit_price": float(t.get("alt_unit_price") or 0.0),
            "alt_base_fee_monthly": float(t.get("alt_base_fee_monthly") or 0.0),
            "valid_to": t.get("valid_to"),
        }
        for t in raw_tariffs
        if t.get("is_current")
    ]
    raw_bc = [b for b in (opts.get(CONF_BILL_CHECK_ENTRIES) or []) if isinstance(b, dict)]
    prepayments_out = [
        {
            "energy_type": str(b.get("energy_type") or "electricity"),
            "start": b.get("start"),
            "end": b.get("end"),
            "monthly_prepayment": float(b.get("monthly_prepayment") or 0.0),
        }
        for b in raw_bc
        if float(b.get("monthly_prepayment") or 0.0) > 0
    ]

    # Data quality summary
    b_dir = _backup_dir(hass)
    backups = await hass.async_add_executor_job(list_backups, b_dir)
    last_scan = await hass.async_add_executor_job(_load_last_scan, _last_scan_path(hass))
    over_scan = await hass.async_add_executor_job(_load_last_scan, _overtracking_path(hass))
    untracked_kwh = max(0.0, elec_cur_usage - dev_total_kwh) if dev_total_kwh > 0 else 0.0

    connection.send_result(
        msg["id"],
        {
            "range_key": range_key,
            "period_label": period_label,
            "start_date": cur_sd.isoformat(),
            "end_date": cur_ed.isoformat(),
            "currency": currency,
            "generated_at": dt_util.now().isoformat(),
            "ha_version": ha_version,
            "toolbox_version": VERSION,
            "energies": energies_out,
            "electricity_breakdown": {
                "grid_kwh": round(elec_cur_usage, 2),
                "grid_cost": round(elec_cur_energy_cost, 2),
                "base_fee_cost": round(elec_cur_bf, 2),
                "total_cost": round(elec_cur_energy_cost + elec_cur_bf, 2),
                "devices_total_kwh": round(dev_total_kwh, 2),
                "devices_total_cost": round(dev_total_kwh * avg_price, 2),
                "untracked_kwh": round(untracked_kwh, 2),
                "untracked_cost": round(untracked_kwh * avg_price, 2),
            },
            "top_devices": dev_rows[:10],
            "top_areas": areas_out,
            "contracts": current_contracts,
            "prepayments": prepayments_out,
            "quality": {
                "monitored_sensors": len({str(e["statistic_id"]) for e in entries}),
                "anomaly_count": len(last_scan["plan"]) if (last_scan and isinstance(last_scan.get("plan"), list)) else 0,
                "overtracking_count": len(over_scan.get("items") or []) if over_scan else 0,
                "backup_count": len(backups),
            },
        },
    )


def _local_date_hour_to_ts(hass: HomeAssistant, date_str: str, hour: int) -> float:
    """Convert a local YYYY-MM-DD date and hour (0-23) to a UTC Unix timestamp."""
    from homeassistant.util import dt as dt_util

    tz = dt_util.get_time_zone(hass.config.time_zone) or timezone.utc
    d = date.fromisoformat(date_str)
    local_dt = datetime(d.year, d.month, d.day, int(hour), 0, 0, tzinfo=tz)
    return local_dt.astimezone(timezone.utc).timestamp()


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/meter_reading_preview",
        vol.Required("statistic_id"): str,
        vol.Required("reading_value"): vol.Coerce(float),
        vol.Required("reading_date"): str,
        vol.Optional("reading_hour", default=12): vol.All(vol.Coerce(int), vol.Range(min=0, max=23)),
        vol.Optional("mode", default=MODE_SINGLE): vol.In(MODES),
        vol.Optional("spread_start_date"): vol.Any(str, None),
        vol.Optional("reference_mode", default=REF_STATE): vol.In(REFERENCES),
    }
)
@websocket_api.async_response
async def ws_meter_reading_preview(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Compute a dry-run reconciliation plan for a physical meter reading."""
    sid = str(msg["statistic_id"]).strip()
    try:
        reading_ts = _local_date_hour_to_ts(hass, str(msg["reading_date"]).strip(), int(msg["reading_hour"]))
        spread_start_ts: float | None = None
        raw_start = msg.get("spread_start_date")
        if raw_start and str(raw_start).strip():
            spread_start_ts = _local_date_hour_to_ts(hass, str(raw_start).strip(), 0)
    except ValueError:
        connection.send_error(msg["id"], "invalid_date", "Invalid date format (expected YYYY-MM-DD).")
        return

    series_map = await async_load_statistics_series(hass, [sid], start_time=None, table=TABLE_STATISTICS)
    if sid not in series_map:
        connection.send_error(msg["id"], "not_found", f"No long-term statistics found for '{sid}'.")
        return

    series = series_map[sid]
    try:
        plan = plan_meter_reading_correction(
            statistic_id=sid,
            unit=series.unit_of_measurement,
            points=series.points,
            reading_value=float(msg["reading_value"]),
            reading_ts=reading_ts,
            mode=str(msg["mode"]),
            spread_start_ts=spread_start_ts,
            reference_mode=str(msg["reference_mode"]),
        )
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_reconciliation", str(err))
        return

    connection.send_result(msg["id"], plan.summary_dict())


async def _compute_meter_drift_items(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Evaluate drift for all saved physical meter reference readings."""
    entry = _get_entry(hass)
    if entry is None:
        return []
    opts = dict(entry.options)
    raw_refs = [
        dict(item)
        for item in (opts.get(CONF_METER_REFERENCES) or [])
        if isinstance(item, dict) and item.get("statistic_id")
    ]
    if not raw_refs:
        return []
    threshold_pct = float(
        opts.get(CONF_METER_DRIFT_THRESHOLD_PCT, DEFAULT_METER_DRIFT_THRESHOLD_PCT)
    )
    stat_ids = sorted({str(r["statistic_id"]) for r in raw_refs})
    series_map = await async_load_statistics_series(
        hass, stat_ids, start_time=None, table=TABLE_STATISTICS
    )
    items: list[dict[str, Any]] = []
    for ref in raw_refs:
        sid = str(ref["statistic_id"])
        ref_date = str(ref.get("ref_date") or "").strip()
        ref_hour = int(ref.get("ref_hour", 12))
        ref_mode = str(ref.get("reference_mode") or REF_STATE)
        if ref_mode not in REFERENCES:
            ref_mode = REF_STATE
        try:
            ref_value = float(ref["ref_value"])
            ref_ts = _local_date_hour_to_ts(hass, ref_date, ref_hour)
        except (KeyError, TypeError, ValueError):
            continue
        series = series_map.get(sid)
        if not series:
            items.append(
                {
                    "statistic_id": sid,
                    "unit": None,
                    "ref_date": ref_date,
                    "ref_hour": ref_hour,
                    "ref_value": round(ref_value, 4),
                    "reference_mode": ref_mode,
                    "threshold_pct": threshold_pct,
                    "alert": False,
                    "status": "missing_data",
                    "drift_pct": None,
                    "baseline_diff": None,
                    "projected_meter_now": None,
                }
            )
            continue
        try:
            res = compute_meter_drift(
                statistic_id=sid,
                unit=series.unit_of_measurement,
                points=series.points,
                ref_value=ref_value,
                ref_ts=ref_ts,
                reference_mode=ref_mode,
                threshold_pct=threshold_pct,
            )
        except ValueError:
            continue
        res["ref_date"] = ref_date
        res["ref_hour"] = ref_hour
        items.append(res)
    items.sort(
        key=lambda x: (
            not bool(x.get("alert")),
            -abs(float(x.get("drift_pct") or 0.0)),
            str(x.get("statistic_id") or ""),
        )
    )
    return items


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/meter_ref_list",
    }
)
@websocket_api.async_response
async def ws_meter_ref_list(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """List saved meter reference readings with live drift metrics."""
    opts = _current_options(hass)
    items = await _compute_meter_drift_items(hass)
    connection.send_result(
        msg["id"],
        {
            "items": items,
            "threshold_pct": float(
                opts.get(CONF_METER_DRIFT_THRESHOLD_PCT, DEFAULT_METER_DRIFT_THRESHOLD_PCT)
            ),
        },
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/meter_ref_save",
        vol.Required("statistic_id"): str,
        vol.Required("ref_value"): vol.Coerce(float),
        vol.Required("ref_date"): str,
        vol.Optional("ref_hour", default=12): vol.All(vol.Coerce(int), vol.Range(min=0, max=23)),
        vol.Optional("reference_mode", default=REF_STATE): vol.In(REFERENCES),
    }
)
@websocket_api.async_response
async def ws_meter_ref_save(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Save or update a physical meter reference reading for ongoing drift checks."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Config entry not found")
        return
    sid = str(msg["statistic_id"]).strip()
    ref_date = str(msg["ref_date"]).strip()
    ref_hour = int(msg["ref_hour"])
    try:
        _local_date_hour_to_ts(hass, ref_date, ref_hour)
    except ValueError:
        connection.send_error(msg["id"], "invalid_date", "Invalid date format (expected YYYY-MM-DD).")
        return

    new_ref = {
        "statistic_id": sid,
        "ref_value": round(float(msg["ref_value"]), 4),
        "ref_date": ref_date,
        "ref_hour": ref_hour,
        "reference_mode": str(msg["reference_mode"]),
    }
    raw_refs = [
        dict(item)
        for item in (entry.options.get(CONF_METER_REFERENCES) or [])
        if isinstance(item, dict) and str(item.get("statistic_id") or "") != sid
    ]
    raw_refs.append(new_ref)
    new_opts = dict(entry.options)
    new_opts[CONF_METER_REFERENCES] = raw_refs
    hass.config_entries.async_update_entry(entry, options=new_opts)
    items = await _compute_meter_drift_items(hass)
    connection.send_result(msg["id"], {"saved": new_ref, "items": items})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/meter_ref_delete",
        vol.Required("statistic_id"): str,
    }
)
@websocket_api.async_response
async def ws_meter_ref_delete(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Remove a saved physical meter reference reading."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Config entry not found")
        return
    sid = str(msg["statistic_id"]).strip()
    raw_refs = [
        dict(item)
        for item in (entry.options.get(CONF_METER_REFERENCES) or [])
        if isinstance(item, dict) and str(item.get("statistic_id") or "") != sid
    ]
    new_opts = dict(entry.options)
    new_opts[CONF_METER_REFERENCES] = raw_refs
    hass.config_entries.async_update_entry(entry, options=new_opts)
    items = await _compute_meter_drift_items(hass)
    connection.send_result(msg["id"], {"deleted": sid, "items": items})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/orphaned_stats_scan",
        vol.Optional("include_external", default=False): bool,
    }
)
@websocket_api.async_response
async def ws_orphaned_stats_scan(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Scan Recorder metadata for orphaned statistics (read-only)."""
    result = await async_scan_orphaned_statistics(
        hass, include_external=bool(msg.get("include_external", False))
    )
    connection.send_result(msg["id"], result)


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/orphaned_stats_delete",
        vol.Required("statistic_ids"): [str],
        vol.Optional("confirm", default=False): bool,
        vol.Optional("allow_external", default=False): bool,
    }
)
@websocket_api.async_response
async def ws_orphaned_stats_delete(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Permanently clear confirmed orphaned Recorder statistics with protection guards."""
    if not bool(msg.get("confirm", False)):
        connection.send_error(
            msg["id"],
            "confirmation_required",
            "Explicit confirmation (confirm=true) is required to delete Recorder statistics.",
        )
        return
    result = await async_delete_orphaned_statistics(
        hass,
        [str(s) for s in msg["statistic_ids"]],
        allow_external=bool(msg.get("allow_external", False)),
    )
    connection.send_result(msg["id"], result)


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/meter_reading_apply",
        vol.Required("statistic_id"): str,
        vol.Required("reading_value"): vol.Coerce(float),
        vol.Required("reading_date"): str,
        vol.Optional("reading_hour", default=12): vol.All(vol.Coerce(int), vol.Range(min=0, max=23)),
        vol.Optional("mode", default=MODE_SINGLE): vol.In(MODES),
        vol.Optional("spread_start_date"): vol.Any(str, None),
        vol.Optional("reference_mode", default=REF_STATE): vol.In(REFERENCES),
    }
)
@websocket_api.async_response
async def ws_meter_reading_apply(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Apply a meter reading reconciliation adjustment to long-term statistics (with backup)."""
    sid = str(msg["statistic_id"]).strip()
    try:
        reading_ts = _local_date_hour_to_ts(hass, str(msg["reading_date"]).strip(), int(msg["reading_hour"]))
        spread_start_ts: float | None = None
        raw_start = msg.get("spread_start_date")
        if raw_start and str(raw_start).strip():
            spread_start_ts = _local_date_hour_to_ts(hass, str(raw_start).strip(), 0)
    except ValueError:
        connection.send_error(msg["id"], "invalid_date", "Invalid date format (expected YYYY-MM-DD).")
        return

    series_map = await async_load_statistics_series(hass, [sid], start_time=None, table=TABLE_STATISTICS)
    if sid not in series_map:
        connection.send_error(msg["id"], "not_found", f"No long-term statistics found for '{sid}'.")
        return

    series = series_map[sid]
    try:
        plan = plan_meter_reading_correction(
            statistic_id=sid,
            unit=series.unit_of_measurement,
            points=series.points,
            reading_value=float(msg["reading_value"]),
            reading_ts=reading_ts,
            mode=str(msg["mode"]),
            spread_start_ts=spread_start_ts,
            reference_mode=str(msg["reference_mode"]),
        )
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_reconciliation", str(err))
        return

    if not plan.adjustments:
        connection.send_result(
            msg["id"],
            {
                "backup_id": None,
                "adjusted_hours": 0,
                "diff": 0.0,
                "mode": plan.mode,
            },
        )
        return

    sum_by_ts = {p.start_ts: p.sum for p in series.points}
    backup_entries = [
        BackupEntry(
            statistic_id=sid,
            table=TABLE_STATISTICS,
            unit_of_measurement=series.unit_of_measurement,
            start_ts=ts,
            old_state=None,
            new_state=None,
            old_sum=float(sum_by_ts[ts]) if sum_by_ts.get(ts) is not None else None,
            applied_adjustment=delta,
            state_updated=False,
        )
        for ts, delta in plan.adjustments
    ]
    opts = _current_options(hass)
    backup_dir = _backup_dir(hass)
    try:
        record = await hass.async_add_executor_job(
            lambda: create_backup(
                backup_dir,
                module=MODULE_METER_READING,
                strategy=f"reconcile_{plan.mode}",
                update_state=False,
                entries=backup_entries,
                status=BACKUP_STATUS_PENDING,
            )
        )
    except OSError as err:
        connection.send_error(msg["id"], "backup_failed", f"Could not persist backup: {err}")
        return

    try:
        for ts, delta in plan.adjustments:
            apply_sum_adjustment(
                hass,
                statistic_id=sid,
                start_ts=ts,
                adjustment=delta,
                unit_of_measurement=series.unit_of_measurement,
            )
        await async_wait_recorder_done(hass)
    except Exception as err:
        err_msg = str(err)
        await hass.async_add_executor_job(
            lambda: update_backup_status(
                backup_dir, record.backup_id, BACKUP_STATUS_FAILED, error=err_msg
            )
        )
        connection.send_error(msg["id"], "reconcile_failed", str(err))
        return

    await hass.async_add_executor_job(
        lambda: update_backup_status(backup_dir, record.backup_id, BACKUP_STATUS_APPLIED)
    )

    await hass.async_add_executor_job(
        lambda: prune_backups(
            backup_dir,
            max_count=int(opts[CONF_BACKUP_RETENTION_COUNT]),
            max_age_days=int(opts[CONF_BACKUP_RETENTION_DAYS]),
        )
    )

    connection.send_result(
        msg["id"],
        {
            "backup_id": record.backup_id,
            "adjusted_hours": len(plan.adjustments),
            "diff": round(plan.diff, 4),
            "mode": plan.mode,
        },
    )


async def _build_payback_payload(hass: HomeAssistant) -> dict[str, Any]:
    ed_data = await async_get_energy_dashboard_data(hass)
    entries = extract_source_entries(ed_data)
    entry = _get_entry(hass)
    opts = dict(entry.options) if entry else {}
    currency = hass.config.currency or "EUR"

    grid_entries = [
        e for e in entries
        if e["category"] == "grid_from" and not _is_base_fee_source(e.get("statistic_id"), e.get("cost_statistic_id"))
    ]
    solar_ids = sorted({str(e["statistic_id"]) for e in entries if e["category"] == "solar"})
    grid_to_ids = sorted({str(e["statistic_id"]) for e in entries if e["category"] == "grid_to"})
    grid_from_ids = sorted({str(e["statistic_id"]) for e in grid_entries})
    battery_in_ids = sorted(
        {
            str(e["statistic_id"])
            for e in entries
            if e["category"] == "battery" and e.get("direction") == "charge"
        }
    )
    battery_out_ids = sorted(
        {
            str(e["statistic_id"])
            for e in entries
            if e["category"] == "battery" and e.get("direction") == "discharge"
        }
    )
    device_ids = sorted({str(e["statistic_id"]) for e in entries if e["category"] == "device_consumption"})
    cost_ids = sorted(
        {
            str(e.get("cost_statistic_id") or f"{e['statistic_id']}_cost")
            for e in grid_entries
            if e.get("cost_statistic_id") or e.get("entity_energy_price") or e.get("number_energy_price") is not None
        }
    )

    now_utc = dt_util.utcnow()
    year_ago = now_utc - timedelta(days=365)
    pv_cfg = dict(opts.get(CONF_PAYBACK_INVESTMENTS) or {})
    comm_str = str(pv_cfg.get("commission_date") or "").strip()
    pv_start_utc = year_ago
    if comm_str:
        try:
            cd = date.fromisoformat(comm_str)
            pv_start_utc = dt_util.as_utc(dt_util.start_of_local_day(datetime(cd.year, cd.month, cd.day)))
        except ValueError:
            pass

    fetch_start = min(year_ago, pv_start_utc) - timedelta(hours=1)
    all_ids = sorted(
        set(solar_ids) | set(grid_to_ids) | set(grid_from_ids) | set(battery_in_ids) | set(battery_out_ids) | set(device_ids) | set(cost_ids)
    )
    series_map = await async_load_statistics_series(
        hass, all_ids, start_time=fetch_start, end_time=now_utc, table=TABLE_STATISTICS
    )

    def _sum_kwh(sids: list[str], start_ts: float) -> float:
        tot = 0.0
        for sid in sids:
            ser = series_map.get(sid)
            if not ser:
                continue
            deltas = {ts: val for ts, val in _series_to_deltas(ser.points).items() if ts >= start_ts}
            if deltas:
                tot += max(0.0, unit_to_kwh(sum_net_deltas(deltas), ser.unit_of_measurement))
        return tot

    def _days_cov(sid: str, start_ts: float) -> int:
        ser = series_map.get(sid)
        if not ser:
            return 0
        days = {
            dt_util.as_local(datetime.fromtimestamp(p.start_ts, tz=timezone.utc)).date().isoformat()
            for p in ser.points
            if p.start_ts >= start_ts and (p.sum is not None or p.state is not None)
        }
        return len(days)

    # Resolve current electricity unit price (fallback order: avg recorded -> ED flat/entity -> 0.30)
    grid_kwh_1y = _sum_kwh(grid_from_ids, year_ago.timestamp())
    grid_cost_1y = 0.0
    for cid in cost_ids:
        ser = series_map.get(cid)
        if ser:
            deltas = {ts: val for ts, val in _series_to_deltas(ser.points).items() if ts >= year_ago.timestamp()}
            if deltas:
                grid_cost_1y += max(0.0, sum_net_deltas(deltas))
    unit_price = (grid_cost_1y / grid_kwh_1y) if grid_kwh_1y > 1.0 and grid_cost_1y > 0 else 0.0
    if unit_price <= 0:
        for ge in grid_entries:
            if ge.get("number_energy_price") is not None:
                try:
                    val = float(ge["number_energy_price"])
                    if val > 0:
                        unit_price = val
                        break
                except (TypeError, ValueError):
                    pass
            pe = ge.get("entity_energy_price")
            if pe and (st := hass.states.get(str(pe))) is not None:
                try:
                    val = float(st.state)
                    if val > 0:
                        unit_price = val
                        break
                except (TypeError, ValueError):
                    pass
    if unit_price <= 0:
        unit_price = 0.30

    devices_out: list[dict[str, Any]] = []
    dev_by_id: dict[str, dict[str, Any]] = {}
    for sid in device_ids:
        if sid not in series_map:
            continue
        kwh_raw = _sum_kwh([sid], year_ago.timestamp())
        days = _days_cov(sid, year_ago.timestamp())
        if kwh_raw <= 0.05 or days < 1:
            continue
        yearly_kwh = kwh_raw if days >= 330 else (kwh_raw * 365.0 / max(1, days))
        st_obj = hass.states.get(sid)
        fname = str(st_obj.attributes.get("friendly_name") or sid) if st_obj else sid
        row = {
            "statistic_id": sid,
            "name": fname,
            "yearly_kwh": round(yearly_kwh, 2),
            "yearly_cost": round(yearly_kwh * unit_price, 2),
            "days_covered": days,
        }
        devices_out.append(row)
        dev_by_id[sid] = row
    devices_out.sort(key=lambda r: float(r["yearly_kwh"]), reverse=True)

    # Saved device replacement scenarios
    raw_scenarios = [s for s in (opts.get(CONF_PAYBACK_SCENARIOS) or []) if isinstance(s, dict) and s.get("scenario_id")]
    scenarios_out: list[dict[str, Any]] = []
    for sc in raw_scenarios:
        sid = str(sc.get("statistic_id") or "")
        dev_info = dev_by_id.get(sid)
        cur_yearly_kwh = float(dev_info["yearly_kwh"]) if dev_info else float(sc.get("fallback_yearly_kwh") or 0.0)
        eff_price = float(sc.get("unit_price_override") or unit_price)
        res = compute_device_replacement_payback(
            current_yearly_kwh=cur_yearly_kwh,
            unit_price=eff_price,
            purchase_price=float(sc.get("purchase_price") or 0.0),
            new_yearly_kwh=float(sc.get("new_yearly_kwh") or 0.0),
        )
        scenarios_out.append(
            {
                "scenario_id": str(sc["scenario_id"]),
                "name": str(sc.get("name") or (dev_info["name"] if dev_info else sid)),
                "statistic_id": sid,
                "unit_price": round(eff_price, 4),
                "days_covered": dev_info["days_covered"] if dev_info else 0,
                **res,
            }
        )

    # PV & battery payback
    has_solar = bool(solar_ids)
    has_battery = bool(battery_in_ids or battery_out_ids)
    pv_result = None
    pv_data_start: str | None = None
    pv_data_end: str | None = None
    pv_data_days = 0
    if has_solar:
        sol_kwh = _sum_kwh(solar_ids, pv_start_utc.timestamp())
        exp_kwh = _sum_kwh(grid_to_ids, pv_start_utc.timestamp())
        imp_kwh = _sum_kwh(grid_from_ids, pv_start_utc.timestamp())
        b_in_kwh = _sum_kwh(battery_in_ids, pv_start_utc.timestamp())
        b_out_kwh = _sum_kwh(battery_out_ids, pv_start_utc.timestamp())
        pv_first_ts: float | None = None
        pv_last_ts: float | None = None
        for sid in solar_ids:
            ser = series_map.get(sid)
            if not ser:
                continue
            for pt in ser.points:
                if pt.start_ts < pv_start_utc.timestamp():
                    continue
                if pt.sum is None and pt.state is None:
                    continue
                if pv_first_ts is None or pt.start_ts < pv_first_ts:
                    pv_first_ts = pt.start_ts
                if pv_last_ts is None or pt.start_ts > pv_last_ts:
                    pv_last_ts = pt.start_ts
        if pv_first_ts is not None and pv_last_ts is not None:
            fd = dt_util.as_local(datetime.fromtimestamp(pv_first_ts, tz=timezone.utc)).date()
            ld = dt_util.as_local(datetime.fromtimestamp(pv_last_ts, tz=timezone.utc)).date()
            pv_data_start = fd.isoformat()
            pv_data_end = ld.isoformat()
            pv_data_days = max(1, (ld - fd).days + 1)
        months_cov = max(0.1, (now_utc - pv_start_utc).total_seconds() / (86400.0 * 30.4375))
        pv_result = compute_pv_battery_payback(
            solar_kwh=sol_kwh,
            grid_to_kwh=exp_kwh,
            grid_from_kwh=imp_kwh,
            battery_charge_kwh=b_in_kwh,
            battery_discharge_kwh=b_out_kwh,
            unit_price=unit_price,
            feed_in_tariff=float(pv_cfg.get("feed_in_tariff") or 0.08),
            investment_cost=float(pv_cfg.get("investment_cost") or 0.0),
            subsidy=float(pv_cfg.get("subsidy") or 0.0),
            months_covered=months_cov,
        )

    return {
        "currency": currency,
        "unit_price": round(unit_price, 4),
        "devices": devices_out,
        "scenarios": scenarios_out,
        "pv": {
            "has_solar": has_solar,
            "has_battery": has_battery,
            "has_grid_to": bool(grid_to_ids),
            "data_start_date": pv_data_start,
            "data_end_date": pv_data_end,
            "data_days": pv_data_days,
            "investment_cost": float(pv_cfg.get("investment_cost") or 0.0),
            "subsidy": float(pv_cfg.get("subsidy") or 0.0),
            "feed_in_tariff": float(pv_cfg.get("feed_in_tariff") or 0.08),
            "commission_date": comm_str or None,
            "result": pv_result,
        },
    }


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/payback_overview"})
@websocket_api.async_response
async def ws_payback_overview(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return device replacement scenarios, eligible devices, and PV/battery payback summary."""
    connection.send_result(msg["id"], await _build_payback_payload(hass))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/payback_save_pv",
        vol.Optional("investment_cost", default=0.0): vol.Coerce(float),
        vol.Optional("subsidy", default=0.0): vol.Coerce(float),
        vol.Optional("feed_in_tariff", default=0.08): vol.Coerce(float),
        vol.Optional("commission_date"): vol.Any(str, None),
    }
)
@websocket_api.async_response
async def ws_payback_save_pv(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Persist PV/battery investment settings."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Config entry not found.")
        return
    opts = dict(entry.options)
    opts[CONF_PAYBACK_INVESTMENTS] = {
        "investment_cost": max(0.0, float(msg.get("investment_cost") or 0.0)),
        "subsidy": max(0.0, float(msg.get("subsidy") or 0.0)),
        "feed_in_tariff": max(0.0, float(msg.get("feed_in_tariff") or 0.0)),
        "commission_date": str(msg["commission_date"]).strip() if msg.get("commission_date") else None,
    }
    hass.config_entries.async_update_entry(entry, options=opts)
    connection.send_result(msg["id"], await _build_payback_payload(hass))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/payback_save_scenario",
        vol.Optional("scenario_id"): vol.Any(str, None),
        vol.Required("name"): str,
        vol.Required("statistic_id"): str,
        vol.Required("purchase_price"): vol.Coerce(float),
        vol.Required("new_yearly_kwh"): vol.Coerce(float),
        vol.Optional("unit_price_override"): vol.Any(vol.Coerce(float), None),
    }
)
@websocket_api.async_response
async def ws_payback_save_scenario(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Create or update a saved device replacement payback scenario."""
    import uuid

    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Config entry not found.")
        return
    sc_id = str(msg.get("scenario_id") or "").strip() or f"pb_{uuid.uuid4().hex[:8]}"
    record = {
        "scenario_id": sc_id,
        "name": str(msg["name"]).strip() or "Replacement",
        "statistic_id": str(msg["statistic_id"]).strip(),
        "purchase_price": max(0.0, float(msg["purchase_price"])),
        "new_yearly_kwh": max(0.0, float(msg["new_yearly_kwh"])),
        "unit_price_override": float(msg["unit_price_override"]) if msg.get("unit_price_override") not in (None, "") else None,
    }
    opts = dict(entry.options)
    items = [dict(s) for s in (opts.get(CONF_PAYBACK_SCENARIOS) or []) if isinstance(s, dict) and s.get("scenario_id")]
    replaced = False
    for idx, cur in enumerate(items):
        if str(cur.get("scenario_id")) == sc_id:
            items[idx] = record
            replaced = True
            break
    if not replaced:
        items.append(record)
    opts[CONF_PAYBACK_SCENARIOS] = items
    hass.config_entries.async_update_entry(entry, options=opts)
    payload = await _build_payback_payload(hass)
    payload["scenario_id"] = sc_id
    connection.send_result(msg["id"], payload)


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/payback_delete_scenario",
        vol.Required("scenario_id"): str,
    }
)
@websocket_api.async_response
async def ws_payback_delete_scenario(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Delete a saved device replacement payback scenario."""
    entry = _get_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "Config entry not found.")
        return
    sc_id = str(msg["scenario_id"]).strip()
    opts = dict(entry.options)
    opts[CONF_PAYBACK_SCENARIOS] = [
        dict(s) for s in (opts.get(CONF_PAYBACK_SCENARIOS) or []) if isinstance(s, dict) and str(s.get("scenario_id")) != sc_id
    ]
    hass.config_entries.async_update_entry(entry, options=opts)
    connection.send_result(msg["id"], await _build_payback_payload(hass))


def _date_bounds_to_ts(hass: HomeAssistant, start_date: str | None, end_date: str | None) -> tuple[float | None, float | None]:
    s_ts = _local_date_hour_to_ts(hass, start_date, 0) if start_date else None
    e_ts = _local_date_hour_to_ts(hass, end_date, 23) if end_date else None
    return s_ts, e_ts


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/data_repair_gaps_scan",
        vol.Required("statistic_id"): str,
        vol.Optional("min_missing_hours", default=2): vol.All(vol.Coerce(int), vol.Range(min=1, max=720)),
        vol.Optional("start_date"): vol.Any(str, None),
        vol.Optional("end_date"): vol.Any(str, None),
    }
)
@websocket_api.async_response
async def ws_data_repair_gaps_scan(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Scan a statistic for missing-hour gaps followed by catch-up spikes."""
    sid = str(msg["statistic_id"]).strip()
    try:
        s_ts, e_ts = _date_bounds_to_ts(hass, msg.get("start_date"), msg.get("end_date"))
    except ValueError:
        connection.send_error(msg["id"], "invalid_date", "Invalid date format (expected YYYY-MM-DD).")
        return
    series_map = await async_load_statistics_series(hass, [sid], start_time=None, table=TABLE_STATISTICS)
    if sid not in series_map:
        connection.send_error(msg["id"], "not_found", f"No statistics found for '{sid}'.")
        return
    ser = series_map[sid]
    gaps = detect_and_plan_gaps(
        ser.points,
        min_missing_hours=int(msg["min_missing_hours"]),
        start_ts=s_ts,
        end_ts=e_ts,
    )
    connection.send_result(
        msg["id"],
        {
            "statistic_id": sid,
            "unit": ser.unit_of_measurement,
            "gaps": [g.to_dict() for g in gaps],
        },
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/data_repair_gaps_apply",
        vol.Required("statistic_id"): str,
        vol.Required("catchup_timestamps"): [vol.Coerce(float)],
        vol.Optional("min_missing_hours", default=2): vol.All(vol.Coerce(int), vol.Range(min=1, max=720)),
    }
)
@websocket_api.async_response
async def ws_data_repair_gaps_apply(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Fill selected missing-hour gaps losslessly by inserting interpolated hourly sums."""
    from functools import partial

    from homeassistant.components.recorder import get_instance
    from homeassistant.components.recorder.models import StatisticData
    from homeassistant.components.recorder.statistics import (
        async_add_external_statistics,
        async_import_statistics,
        get_metadata,
    )
    from homeassistant.exceptions import HomeAssistantError

    sid = str(msg["statistic_id"]).strip()
    selected = {round(float(x), 1) for x in msg["catchup_timestamps"]}
    series_map = await async_load_statistics_series(hass, [sid], start_time=None, table=TABLE_STATISTICS)
    if sid not in series_map:
        connection.send_error(msg["id"], "not_found", f"No statistics found for '{sid}'.")
        return
    ser = series_map[sid]
    gaps = [
        g
        for g in detect_and_plan_gaps(ser.points, min_missing_hours=int(msg["min_missing_hours"]))
        if round(g.catchup_ts, 1) in selected
    ]
    if not gaps:
        connection.send_result(msg["id"], {"backup_id": None, "filled_gaps": 0, "inserted_hours": 0})
        return

    instance = get_instance(hass)
    meta_map = await instance.async_add_executor_job(partial(get_metadata, hass, statistic_ids={sid}))
    raw_meta = dict(meta_map[sid][1]) if sid in meta_map else {}
    is_external = ":" in sid
    metadata = build_statistic_metadata(
        statistic_id=sid,
        unit_of_measurement=ser.unit_of_measurement,
        existing_meta=raw_meta,
        has_sum=True,
    )

    stat_rows: list[StatisticData] = []
    write_timestamps: list[float] = []
    for g in gaps:
        for ts, s_val in g.inserted_rows:
            stat_rows.append(
                StatisticData(start=datetime.fromtimestamp(ts, tz=timezone.utc), sum=s_val)
            )
            write_timestamps.append(ts)

    existing_before_write = await async_load_statistic_rows_map(
        hass,
        statistic_id=sid,
        start_timestamps=write_timestamps,
        table=TABLE_STATISTICS,
    )

    backup_entries: list[BackupEntry] = []
    for g in gaps:
        for ts, s_val in g.inserted_rows:
            if ts in existing_before_write:
                old_state, old_sum = existing_before_write[ts]
                backup_entries.append(
                    BackupEntry(
                        statistic_id=sid,
                        table=TABLE_STATISTICS,
                        unit_of_measurement=ser.unit_of_measurement,
                        start_ts=ts,
                        old_state=old_state,
                        new_state=old_state,
                        old_sum=old_sum,
                        applied_adjustment=0.0,
                        state_updated=False,
                        action="overwrite",
                        new_sum=s_val,
                    )
                )
            else:
                backup_entries.append(
                    BackupEntry(
                        statistic_id=sid,
                        table=TABLE_STATISTICS,
                        unit_of_measurement=ser.unit_of_measurement,
                        start_ts=ts,
                        old_state=None,
                        new_state=None,
                        old_sum=None,
                        applied_adjustment=0.0,
                        state_updated=False,
                        action="insert",
                        new_sum=s_val,
                        sum_recorded=True,
                        state_recorded=True,
                    )
                )

    # Persist write-ahead `pending` backup BEFORE any Recorder write!
    backup_dir = _backup_dir(hass)
    try:
        record = await hass.async_add_executor_job(
            lambda: create_backup(
                backup_dir,
                module=MODULE_DATA_REPAIR,
                strategy="gap_smooth",
                update_state=False,
                entries=backup_entries,
                status=BACKUP_STATUS_PENDING,
            )
        )
    except OSError as err:
        connection.send_error(msg["id"], "backup_failed", f"Could not persist backup: {err}")
        return

    expected_gap_rows = [
        (e.start_ts, e.new_state, e.new_sum) for e in backup_entries
    ]
    import_dispatched = False
    try:
        if is_external:
            async_add_external_statistics(hass, metadata, stat_rows)
        else:
            async_import_statistics(hass, metadata, stat_rows)
        import_dispatched = True
        ok, mismatches, _matched = await async_verify_statistic_rows(
            hass,
            statistic_id=sid,
            expected_rows=expected_gap_rows,
            table=TABLE_STATISTICS,
            check_state=False,
        )
        if not ok:
            raise HomeAssistantError(
                f"Recorder verification failed: {len(mismatches)} mismatch(es) in {sid}."
            )
    except (HomeAssistantError, ValueError, TypeError) as err:
        err_msg = str(err)
        final_status = BACKUP_STATUS_FAILED
        if import_dispatched:
            _ok2, _mm2, matched2 = await async_verify_statistic_rows(
                hass,
                statistic_id=sid,
                expected_rows=expected_gap_rows,
                table=TABLE_STATISTICS,
                timeout=1.0,
                check_state=False,
            )
            if matched2 > 0:
                final_status = BACKUP_STATUS_APPLIED
        await hass.async_add_executor_job(
            lambda: update_backup_status(
                backup_dir, record.backup_id, final_status, error=err_msg
            )
        )
        connection.send_error(msg["id"], "gap_smooth_failed", str(err))
        return

    await hass.async_add_executor_job(
        lambda: update_backup_status(backup_dir, record.backup_id, BACKUP_STATUS_APPLIED)
    )

    opts = _current_options(hass)
    await hass.async_add_executor_job(
        lambda: prune_backups(
            backup_dir,
            max_count=int(opts[CONF_BACKUP_RETENTION_COUNT]),
            max_age_days=int(opts[CONF_BACKUP_RETENTION_DAYS]),
        )
    )
    connection.send_result(
        msg["id"],
        {
            "backup_id": record.backup_id,
            "filled_gaps": len(gaps),
            "inserted_hours": len(stat_rows),
        },
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/data_repair_scale_preview",
        vol.Required("statistic_id"): str,
        vol.Required("start_date"): str,
        vol.Required("end_date"): str,
        vol.Required("factor"): vol.Coerce(float),
    }
)
@websocket_api.async_response
async def ws_data_repair_scale_preview(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Preview scaling hourly deltas by a factor across a date range."""
    sid = str(msg["statistic_id"]).strip()
    try:
        s_ts, e_ts = _date_bounds_to_ts(hass, str(msg["start_date"]).strip(), str(msg["end_date"]).strip())
        assert s_ts is not None and e_ts is not None
    except ValueError:
        connection.send_error(msg["id"], "invalid_date", "Invalid date format (expected YYYY-MM-DD).")
        return
    series_map = await async_load_statistics_series(hass, [sid], start_time=None, table=TABLE_STATISTICS)
    if sid not in series_map:
        connection.send_error(msg["id"], "not_found", f"No statistics found for '{sid}'.")
        return
    ser = series_map[sid]
    try:
        plan = plan_factor_scale(ser.points, start_ts=s_ts, end_ts=e_ts, factor=float(msg["factor"]))
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_scale", str(err))
        return
    plan.pop("adjustments", None)
    connection.send_result(msg["id"], {"statistic_id": sid, "unit": ser.unit_of_measurement, **plan})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/data_repair_scale_apply",
        vol.Required("statistic_id"): str,
        vol.Required("start_date"): str,
        vol.Required("end_date"): str,
        vol.Required("factor"): vol.Coerce(float),
    }
)
@websocket_api.async_response
async def ws_data_repair_scale_apply(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Apply factor scaling adjustments with full Undo backup."""
    sid = str(msg["statistic_id"]).strip()
    try:
        s_ts, e_ts = _date_bounds_to_ts(hass, str(msg["start_date"]).strip(), str(msg["end_date"]).strip())
        assert s_ts is not None and e_ts is not None
    except ValueError:
        connection.send_error(msg["id"], "invalid_date", "Invalid date format (expected YYYY-MM-DD).")
        return
    series_map = await async_load_statistics_series(hass, [sid], start_time=None, table=TABLE_STATISTICS)
    if sid not in series_map:
        connection.send_error(msg["id"], "not_found", f"No statistics found for '{sid}'.")
        return
    ser = series_map[sid]
    try:
        plan = plan_factor_scale(ser.points, start_ts=s_ts, end_ts=e_ts, factor=float(msg["factor"]))
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_scale", str(err))
        return
    adjs: list[tuple[float, float]] = plan["adjustments"]
    if not adjs:
        connection.send_result(msg["id"], {"backup_id": None, "hours_count": 0, "total_adjustment": 0.0})
        return
    sum_by_ts = {p.start_ts: p.sum for p in ser.points}
    backup_entries = [
        BackupEntry(
            statistic_id=sid,
            table=TABLE_STATISTICS,
            unit_of_measurement=ser.unit_of_measurement,
            start_ts=ts,
            old_state=None,
            new_state=None,
            old_sum=float(sum_by_ts[ts]) if sum_by_ts.get(ts) is not None else None,
            applied_adjustment=delta,
            state_updated=False,
        )
        for ts, delta in adjs
    ]
    backup_dir = _backup_dir(hass)
    try:
        record = await hass.async_add_executor_job(
            lambda: create_backup(
                backup_dir,
                module=MODULE_DATA_REPAIR,
                strategy=f"factor_scale_{msg['factor']}",
                update_state=False,
                entries=backup_entries,
                status=BACKUP_STATUS_PENDING,
            )
        )
    except OSError as err:
        connection.send_error(msg["id"], "backup_failed", f"Could not persist backup: {err}")
        return
    try:
        for ts, delta in adjs:
            apply_sum_adjustment(hass, statistic_id=sid, start_ts=ts, adjustment=delta, unit_of_measurement=ser.unit_of_measurement)
        await async_wait_recorder_done(hass)
    except Exception as err:
        err_msg = str(err)
        await hass.async_add_executor_job(
            lambda: update_backup_status(
                backup_dir, record.backup_id, BACKUP_STATUS_FAILED, error=err_msg
            )
        )
        connection.send_error(msg["id"], "scale_failed", str(err))
        return
    await hass.async_add_executor_job(
        lambda: update_backup_status(backup_dir, record.backup_id, BACKUP_STATUS_APPLIED)
    )
    opts = _current_options(hass)
    await hass.async_add_executor_job(
        lambda: prune_backups(
            backup_dir,
            max_count=int(opts[CONF_BACKUP_RETENTION_COUNT]),
            max_age_days=int(opts[CONF_BACKUP_RETENTION_DAYS]),
        )
    )
    connection.send_result(
        msg["id"],
        {
            "backup_id": record.backup_id,
            "hours_count": len(adjs),
            "total_adjustment": plan["total_adjustment"],
        },
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/data_repair_shift_preview",
        vol.Required("statistic_id"): str,
        vol.Required("start_date"): str,
        vol.Required("end_date"): str,
        vol.Required("shift_hours"): vol.All(vol.Coerce(int), vol.Range(min=-24, max=24)),
    }
)
@websocket_api.async_response
async def ws_data_repair_shift_preview(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Preview shifting hourly deltas by ±shift_hours."""
    sid = str(msg["statistic_id"]).strip()
    try:
        s_ts, e_ts = _date_bounds_to_ts(hass, str(msg["start_date"]).strip(), str(msg["end_date"]).strip())
        assert s_ts is not None and e_ts is not None
    except ValueError:
        connection.send_error(msg["id"], "invalid_date", "Invalid date format (expected YYYY-MM-DD).")
        return
    series_map = await async_load_statistics_series(hass, [sid], start_time=None, table=TABLE_STATISTICS)
    if sid not in series_map:
        connection.send_error(msg["id"], "not_found", f"No statistics found for '{sid}'.")
        return
    ser = series_map[sid]
    try:
        plan = plan_time_shift(ser.points, start_ts=s_ts, end_ts=e_ts, shift_hours=int(msg["shift_hours"]))
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_shift", str(err))
        return
    plan.pop("adjustments", None)
    connection.send_result(msg["id"], {"statistic_id": sid, "unit": ser.unit_of_measurement, **plan})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/data_repair_shift_apply",
        vol.Required("statistic_id"): str,
        vol.Required("start_date"): str,
        vol.Required("end_date"): str,
        vol.Required("shift_hours"): vol.All(vol.Coerce(int), vol.Range(min=-24, max=24)),
    }
)
@websocket_api.async_response
async def ws_data_repair_shift_apply(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Apply lossless hourly time shift adjustments with full Undo backup."""
    sid = str(msg["statistic_id"]).strip()
    try:
        s_ts, e_ts = _date_bounds_to_ts(hass, str(msg["start_date"]).strip(), str(msg["end_date"]).strip())
        assert s_ts is not None and e_ts is not None
    except ValueError:
        connection.send_error(msg["id"], "invalid_date", "Invalid date format (expected YYYY-MM-DD).")
        return
    series_map = await async_load_statistics_series(hass, [sid], start_time=None, table=TABLE_STATISTICS)
    if sid not in series_map:
        connection.send_error(msg["id"], "not_found", f"No statistics found for '{sid}'.")
        return
    ser = series_map[sid]
    try:
        plan = plan_time_shift(ser.points, start_ts=s_ts, end_ts=e_ts, shift_hours=int(msg["shift_hours"]))
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_shift", str(err))
        return
    adjs: list[tuple[float, float]] = plan["adjustments"]
    if not adjs:
        connection.send_result(msg["id"], {"backup_id": None, "hours_count": 0, "net_adjustment": 0.0})
        return
    sum_by_ts = {p.start_ts: p.sum for p in ser.points}
    backup_entries = [
        BackupEntry(
            statistic_id=sid,
            table=TABLE_STATISTICS,
            unit_of_measurement=ser.unit_of_measurement,
            start_ts=ts,
            old_state=None,
            new_state=None,
            old_sum=float(sum_by_ts[ts]) if sum_by_ts.get(ts) is not None else None,
            applied_adjustment=delta,
            state_updated=False,
        )
        for ts, delta in adjs
    ]
    backup_dir = _backup_dir(hass)
    try:
        record = await hass.async_add_executor_job(
            lambda: create_backup(
                backup_dir,
                module=MODULE_DATA_REPAIR,
                strategy=f"time_shift_{msg['shift_hours']:+d}h",
                update_state=False,
                entries=backup_entries,
                status=BACKUP_STATUS_PENDING,
            )
        )
    except OSError as err:
        connection.send_error(msg["id"], "backup_failed", f"Could not persist backup: {err}")
        return
    try:
        for ts, delta in adjs:
            apply_sum_adjustment(hass, statistic_id=sid, start_ts=ts, adjustment=delta, unit_of_measurement=ser.unit_of_measurement)
        await async_wait_recorder_done(hass)
    except Exception as err:
        err_msg = str(err)
        await hass.async_add_executor_job(
            lambda: update_backup_status(
                backup_dir, record.backup_id, BACKUP_STATUS_FAILED, error=err_msg
            )
        )
        connection.send_error(msg["id"], "shift_failed", str(err))
        return
    await hass.async_add_executor_job(
        lambda: update_backup_status(backup_dir, record.backup_id, BACKUP_STATUS_APPLIED)
    )
    opts = _current_options(hass)
    await hass.async_add_executor_job(
        lambda: prune_backups(
            backup_dir,
            max_count=int(opts[CONF_BACKUP_RETENTION_COUNT]),
            max_age_days=int(opts[CONF_BACKUP_RETENTION_DAYS]),
        )
    )
    connection.send_result(
        msg["id"],
        {
            "backup_id": record.backup_id,
            "hours_count": len(adjs),
            "net_adjustment": plan["net_adjustment"],
        },
    )
