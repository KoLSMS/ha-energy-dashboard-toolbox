"""WebSocket API for the Energy Dashboard Toolbox sidebar panel."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.util import dt as dt_util

from .const import (
    ALL_MODULES,
    CONF_BACKUP_RETENTION_COUNT,
    CONF_BACKUP_RETENTION_DAYS,
    CONF_DEFAULT_LOOKBACK_DAYS,
    CONF_DEFAULT_STRATEGY,
    CONF_ENABLED_MODULES,
    DEFAULT_BACKUP_RETENTION_COUNT,
    DEFAULT_BACKUP_RETENTION_DAYS,
    DEFAULT_ENABLED_MODULES,
    DEFAULT_LOOKBACK_DAYS,
    DEFAULT_STRATEGY,
    DOMAIN,
    MODULE_SPIKE_CLEANER,
    REPAIR_STRATEGIES,
    STORAGE_SUBDIR,
    TABLE_STATISTICS,
    VERSION,
)
from .core.backup import (
    create_backup,
    delete_backup,
    find_newer_overlapping_backups,
    list_backups,
    load_backup,
    mark_backup_reverted,
    prune_backups,
)
from .core.energy_sources import async_get_energy_dashboard_statistic_ids
from .core.health import async_run_health_check
from .core.models import BackupEntry, DetectionConfig
from .core.recorder_io import (
    apply_sum_adjustment,
    async_load_statistics_series,
    async_update_statistic_state,
)
from .modules.spike_cleaner.detector import detect_anomalies
from .modules.spike_cleaner.planner import build_fix_plan


def _backup_dir(hass: HomeAssistant) -> Path:
    return Path(hass.config.path(".storage", STORAGE_SUBDIR))


def _get_entry(hass: HomeAssistant) -> ConfigEntry | None:
    entry_id = hass.data.get(DOMAIN, {}).get("entry_id")
    if entry_id:
        return hass.config_entries.async_get_entry(entry_id)
    entries = hass.config_entries.async_entries(DOMAIN)
    return entries[0] if entries else None


def _current_options(hass: HomeAssistant) -> dict[str, Any]:
    entry = _get_entry(hass)
    opts = dict(entry.options) if entry else {}
    return {
        CONF_ENABLED_MODULES: list(opts.get(CONF_ENABLED_MODULES, DEFAULT_ENABLED_MODULES)),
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
    }


def _format_local_time(ts: float) -> str:
    return dt_util.as_local(datetime.fromtimestamp(ts, tz=timezone.utc)).strftime(
        "%Y-%m-%d %H:%M"
    )


@callback
def async_register_websocket_commands(hass: HomeAssistant) -> None:
    """Register all toolbox WebSocket commands."""
    websocket_api.async_register_command(hass, ws_overview)
    websocket_api.async_register_command(hass, ws_spike_scan)
    websocket_api.async_register_command(hass, ws_spike_fix)
    websocket_api.async_register_command(hass, ws_backups_list)
    websocket_api.async_register_command(hass, ws_backup_details)
    websocket_api.async_register_command(hass, ws_backup_create)
    websocket_api.async_register_command(hass, ws_backup_delete)
    websocket_api.async_register_command(hass, ws_backup_undo)
    websocket_api.async_register_command(hass, ws_settings_update)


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
    backups = await hass.async_add_executor_job(list_backups, _backup_dir(hass))
    options = _current_options(hass)
    connection.send_result(
        msg["id"],
        {
            "version": VERSION,
            "options": options,
            "health": health,
            "backup_count": len(backups),
            "latest_backup": backups[0].to_summary_dict() if backups else None,
        },
    )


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
    stat_ids = msg.get("statistic_ids") or await async_get_energy_dashboard_statistic_ids(hass)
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
    cfg = DetectionConfig()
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
    serialized_plan = []
    for item in plan:
        row = item.to_dict()
        row["local_time"] = _format_local_time(item.start_ts)
        serialized_plan.append(row)

    connection.send_result(
        msg["id"],
        {
            "scanned_statistics": len(series_map),
            "lookback_days": lookback,
            "strategy": strategy,
            "anomaly_count": len(all_anomalies),
            "plan": serialized_plan,
        },
    )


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
    cfg = DetectionConfig()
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
    record = await hass.async_add_executor_job(
        lambda: create_backup(
            backup_dir,
            module=MODULE_SPIKE_CLEANER,
            strategy=strategy,
            update_state=update_state,
            entries=entries,
        )
    )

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

    await hass.async_add_executor_job(
        lambda: prune_backups(
            backup_dir,
            max_count=opts[CONF_BACKUP_RETENTION_COUNT],
            max_age_days=opts[CONF_BACKUP_RETENTION_DAYS],
        )
    )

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
    }
)
@websocket_api.async_response
async def ws_backup_undo(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Preview or apply undo for a stored backup snapshot."""
    backup_dir = _backup_dir(hass)
    backup_id = str(msg["backup_id"])
    dry_run = bool(msg["dry_run"])

    try:
        record = await hass.async_add_executor_job(load_backup, backup_dir, backup_id)
    except (FileNotFoundError, ValueError) as err:
        connection.send_error(msg["id"], "not_found", str(err))
        return

    overlapping = await hass.async_add_executor_job(
        find_newer_overlapping_backups, backup_dir, record
    )

    if dry_run or record.is_reverted:
        connection.send_result(
            msg["id"],
            {
                "dry_run": True,
                "backup_id": record.backup_id,
                "already_reverted": record.is_reverted,
                "entry_count": len(record.entries),
                "total_adjustment": record.total_adjustment,
                "overlapping_backups": overlapping,
            },
        )
        return

    for entry in record.entries:
        if abs(entry.applied_adjustment) > 0:
            apply_sum_adjustment(
                hass,
                statistic_id=entry.statistic_id,
                start_ts=entry.start_ts,
                adjustment=-entry.applied_adjustment,
                unit_of_measurement=entry.unit_of_measurement,
            )
        if entry.state_updated and entry.old_state is not None:
            await async_update_statistic_state(
                hass,
                statistic_id=entry.statistic_id,
                start_ts=entry.start_ts,
                new_state=entry.old_state,
                table=entry.table,
            )

    await hass.async_add_executor_job(mark_backup_reverted, backup_dir, backup_id)
    connection.send_result(
        msg["id"],
        {
            "dry_run": False,
            "backup_id": backup_id,
            "reverted": len(record.entries),
            "overlapping_backups": overlapping,
        },
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/settings_update",
        vol.Optional(CONF_ENABLED_MODULES): [vol.In(ALL_MODULES)],
        vol.Optional(CONF_DEFAULT_LOOKBACK_DAYS): vol.All(int, vol.Range(min=0, max=3650)),
        vol.Optional(CONF_DEFAULT_STRATEGY): vol.In(REPAIR_STRATEGIES),
        vol.Optional(CONF_BACKUP_RETENTION_COUNT): vol.All(int, vol.Range(min=1, max=200)),
        vol.Optional(CONF_BACKUP_RETENTION_DAYS): vol.All(int, vol.Range(min=1, max=3650)),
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
        CONF_ENABLED_MODULES,
        CONF_DEFAULT_LOOKBACK_DAYS,
        CONF_DEFAULT_STRATEGY,
        CONF_BACKUP_RETENTION_COUNT,
        CONF_BACKUP_RETENTION_DAYS,
    ):
        if key in msg:
            new_opts[key] = msg[key]

    hass.config_entries.async_update_entry(entry, options=new_opts)
    connection.send_result(msg["id"], {"options": _current_options(hass)})
