"""Helpers to inspect sources configured in the Home Assistant Energy Dashboard.

Supports both the legacy Energy storage schema (HA <= 2026.12: `energy_sources`,
`device_consumption*`, `grid`/`solar`/`battery`) and storage version 2
(HA >= 2027.1: `sources`, `devices` with `resource`, `meter`/`production`/`storage`,
flat grid import/export fields with `*_export` price keys, directional battery stats,
and native `fixed_costs`).

Heat (`resource: "heat"`) is intentionally ignored until validated on a live
HA 2027.1 setup.
"""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

_SUPPORTED_METER_RESOURCES = frozenset({"gas", "water"})
_DEVICE_RESOURCE_TO_CATEGORY = {
    "electricity": "device_consumption",
    "water": "device_consumption_water",
    "gas": "device_consumption_gas",
}
# From Home Assistant's battery perspective:
# - `stat_energy_to` = energy flowing INTO the battery (charge)
# - `stat_energy_from` = energy flowing OUT of the battery (discharge)
# - Directional v2 keys: `from_grid`/`from_solar` = charge, `to_home`/`to_grid` = discharge
_BATTERY_CHARGE_KEYS = ("stat_energy_to", "stat_energy_from_grid", "stat_energy_from_solar")
_BATTERY_DISCHARGE_KEYS = ("stat_energy_from", "stat_energy_to_home", "stat_energy_to_grid")


async def async_get_energy_dashboard_data(hass: HomeAssistant) -> dict[str, Any]:
    """Return raw Energy Dashboard preferences dict, or empty dict if unavailable."""
    try:
        from homeassistant.components.energy.data import async_get_manager

        manager = await async_get_manager(hass)
        return dict(manager.data or {})
    except Exception as err:  # pragma: no cover - defensive for stripped HA envs
        _LOGGER.debug("Could not read Energy Dashboard preferences: %s", err)
        return {}


def _append_unique(
    entries: list[dict[str, Any]],
    seen: set[tuple[str, str, str]],
    entry: dict[str, Any],
) -> None:
    key = (str(entry["category"]), str(entry["statistic_id"]), str(entry.get("direction") or ""))
    if key in seen:
        return
    seen.add(key)
    entries.append(entry)


def _extract_v2_source(
    source: dict[str, Any],
    entries: list[dict[str, Any]],
    seen: set[tuple[str, str, str]],
) -> None:
    """Extract normalized entries from a storage v2 (HA >= 2027.1) source object."""
    resource = str(source.get("resource") or "")
    source_type = str(source.get("type") or "")

    # Heat is intentionally ignored for v1.6.0-beta.1 until live-tested
    if resource == "heat":
        return

    if resource == "electricity":
        if source_type == "meter":
            if stat := source.get("stat_energy_from"):
                _append_unique(
                    entries,
                    seen,
                    {
                        "category": "grid_from",
                        "statistic_id": str(stat),
                        "cost_statistic_id": source.get("stat_cost") or None,
                        "entity_energy_price": source.get("entity_energy_price") or None,
                        "number_energy_price": source.get("number_energy_price"),
                    },
                )
            if stat := source.get("stat_energy_to"):
                # HA 2027.1 uses *_export price keys for grid export; fall back to legacy keys if present
                exp_entity = (
                    source.get("entity_energy_price_export")
                    if "entity_energy_price_export" in source
                    else source.get("entity_energy_price")
                )
                exp_number = (
                    source.get("number_energy_price_export")
                    if "number_energy_price_export" in source
                    else source.get("number_energy_price")
                )
                _append_unique(
                    entries,
                    seen,
                    {
                        "category": "grid_to",
                        "statistic_id": str(stat),
                        "cost_statistic_id": source.get("stat_compensation") or None,
                        "entity_energy_price": exp_entity or None,
                        "number_energy_price": exp_number,
                    },
                )
        elif source_type == "production":
            if stat := source.get("stat_energy_from"):
                _append_unique(
                    entries,
                    seen,
                    {
                        "category": "solar",
                        "statistic_id": str(stat),
                        "cost_statistic_id": source.get("stat_cost") or None,
                        "entity_energy_price": source.get("entity_energy_price") or None,
                        "number_energy_price": source.get("number_energy_price"),
                    },
                )
        elif source_type == "storage":
            for key in _BATTERY_CHARGE_KEYS:
                if stat := source.get(key):
                    _append_unique(
                        entries,
                        seen,
                        {
                            "category": "battery",
                            "direction": "charge",
                            "statistic_id": str(stat),
                            "cost_statistic_id": None,
                            "entity_energy_price": None,
                            "number_energy_price": None,
                        },
                    )
            for key in _BATTERY_DISCHARGE_KEYS:
                if stat := source.get(key):
                    _append_unique(
                        entries,
                        seen,
                        {
                            "category": "battery",
                            "direction": "discharge",
                            "statistic_id": str(stat),
                            "cost_statistic_id": None,
                            "entity_energy_price": None,
                            "number_energy_price": None,
                        },
                    )
        # Note: `type: "home"` (whole-home panel meter) is deliberately skipped
        # so it is never mixed into grid import or individual device consumption.
    elif resource in _SUPPORTED_METER_RESOURCES and source_type == "meter":
        if stat := source.get("stat_energy_from"):
            _append_unique(
                entries,
                seen,
                {
                    "category": resource,
                    "statistic_id": str(stat),
                    "cost_statistic_id": source.get("stat_cost") or None,
                    "entity_energy_price": source.get("entity_energy_price") or None,
                    "number_energy_price": source.get("number_energy_price"),
                },
            )


def _extract_v1_source(
    source: dict[str, Any],
    entries: list[dict[str, Any]],
    seen: set[tuple[str, str, str]],
) -> None:
    """Extract normalized entries from a legacy storage v1 (HA <= 2026.12) source object."""
    source_type = str(source.get("type", "unknown"))
    if source_type == "heat":
        return

    if source_type == "grid":
        for flow in source.get("flow_from") or []:
            if isinstance(flow, dict) and (stat := flow.get("stat_energy_from")):
                _append_unique(
                    entries,
                    seen,
                    {
                        "category": "grid_from",
                        "statistic_id": str(stat),
                        "cost_statistic_id": flow.get("stat_cost") or None,
                        "entity_energy_price": flow.get("entity_energy_price") or None,
                        "number_energy_price": flow.get("number_energy_price"),
                    },
                )
        for flow in source.get("flow_to") or []:
            if isinstance(flow, dict) and (stat := flow.get("stat_energy_to")):
                _append_unique(
                    entries,
                    seen,
                    {
                        "category": "grid_to",
                        "statistic_id": str(stat),
                        "cost_statistic_id": flow.get("stat_compensation") or None,
                        "entity_energy_price": flow.get("entity_energy_price") or None,
                        "number_energy_price": flow.get("number_energy_price"),
                    },
                )
        # Legacy flat grid schema support (never leak import price onto grid_to)
        has_import = bool(source.get("stat_energy_from"))
        for key, cost_key, cat in (
            ("stat_energy_from", "stat_cost", "grid_from"),
            ("stat_energy_to", "stat_compensation", "grid_to"),
        ):
            if stat := source.get(key):
                if cat == "grid_to":
                    if "entity_energy_price_export" in source:
                        ent_price = source.get("entity_energy_price_export") or None
                    elif not has_import:
                        ent_price = source.get("entity_energy_price") or None
                    else:
                        ent_price = None
                    if "number_energy_price_export" in source:
                        num_price = source.get("number_energy_price_export")
                    elif not has_import:
                        num_price = source.get("number_energy_price")
                    else:
                        num_price = None
                else:
                    ent_price = source.get("entity_energy_price") or None
                    num_price = source.get("number_energy_price")
                _append_unique(
                    entries,
                    seen,
                    {
                        "category": cat,
                        "statistic_id": str(stat),
                        "cost_statistic_id": source.get(cost_key) or None,
                        "entity_energy_price": ent_price,
                        "number_energy_price": num_price,
                    },
                )
    elif source_type == "battery":
        for key in _BATTERY_CHARGE_KEYS:
            if stat := source.get(key):
                _append_unique(
                    entries,
                    seen,
                    {
                        "category": "battery",
                        "direction": "charge",
                        "statistic_id": str(stat),
                        "cost_statistic_id": None,
                        "entity_energy_price": None,
                        "number_energy_price": None,
                    },
                )
        for key in _BATTERY_DISCHARGE_KEYS:
            if stat := source.get(key):
                _append_unique(
                    entries,
                    seen,
                    {
                        "category": "battery",
                        "direction": "discharge",
                        "statistic_id": str(stat),
                        "cost_statistic_id": None,
                        "entity_energy_price": None,
                        "number_energy_price": None,
                    },
                )
    else:
        if stat := source.get("stat_energy_from"):
            _append_unique(
                entries,
                seen,
                {
                    "category": source_type,
                    "statistic_id": str(stat),
                    "cost_statistic_id": source.get("stat_cost") or None,
                    "entity_energy_price": source.get("entity_energy_price") or None,
                    "number_energy_price": source.get("number_energy_price"),
                },
            )
        if stat := source.get("stat_energy_to"):
            _append_unique(
                entries,
                seen,
                {
                    "category": f"{source_type}_to",
                    "statistic_id": str(stat),
                    "cost_statistic_id": source.get("stat_compensation") or None,
                    "entity_energy_price": source.get("entity_energy_price") or None,
                    "number_energy_price": source.get("number_energy_price"),
                },
            )


def extract_source_entries(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Return normalized list of energy/cost entries from v1 or v2 Energy Dashboard config."""
    entries: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str]] = set()

    # Prefer v2 `sources` when present; fall back to v1 `energy_sources`
    raw_sources = data.get("sources") if "sources" in data else data.get("energy_sources")
    for source in raw_sources or []:
        if not isinstance(source, dict):
            continue
        if "resource" in source:
            _extract_v2_source(source, entries, seen)
        else:
            _extract_v1_source(source, entries, seen)

    # Devices: prefer v2 `devices` (with `resource`) when present; fall back to v1 keys
    if "devices" in data:
        for device in data.get("devices") or []:
            if not isinstance(device, dict):
                continue
            stat = device.get("stat_consumption")
            if not stat:
                continue
            resource = str(device.get("resource") or "electricity")
            if resource == "heat":
                continue
            cat = _DEVICE_RESOURCE_TO_CATEGORY.get(resource)
            if not cat:
                continue
            _append_unique(
                entries,
                seen,
                {
                    "category": cat,
                    "statistic_id": str(stat),
                    "name": device.get("name") or None,
                    "cost_statistic_id": None,
                    "entity_energy_price": None,
                    "number_energy_price": None,
                },
            )
    else:
        for key, cat in (
            ("device_consumption", "device_consumption"),
            ("device_consumption_water", "device_consumption_water"),
            ("device_consumption_gas", "device_consumption_gas"),
        ):
            for device in data.get(key) or []:
                if isinstance(device, dict) and (stat := device.get("stat_consumption")):
                    _append_unique(
                        entries,
                        seen,
                        {
                            "category": cat,
                            "statistic_id": str(stat),
                            "name": device.get("name") or None,
                            "cost_statistic_id": None,
                            "entity_energy_price": None,
                            "number_energy_price": None,
                        },
                    )

    return entries


def extract_native_fixed_costs(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Return native HA 2027.1+ fixed cost entries (excluding `heat`)."""
    out: list[dict[str, Any]] = []
    for item in data.get("fixed_costs") or []:
        if not isinstance(item, dict):
            continue
        resource = str(item.get("resource") or "")
        if resource == "heat" or resource not in ("electricity", "gas", "water"):
            continue
        period = str(item.get("period") or "month")
        if period not in ("day", "month", "year"):
            period = "month"
        out.append(
            {
                "id": str(item.get("id") or ""),
                "resource": resource,
                "name": str(item.get("name") or ""),
                "number_amount": item.get("number_amount"),
                "entity_amount": item.get("entity_amount") or None,
                "period": period,
            }
        )
    return out


def get_native_fixed_cost_sensors(hass: HomeAssistant) -> dict[str, str]:
    """Return HA 2027.1+ mapping of native fixed_cost id -> sensor entity_id.

    Mirrors the ``fixed_cost_sensors`` dict returned by WebSocket ``energy/info``.
    Returns an empty dict gracefully on HA <= 2026.12.
    """
    energy_data = hass.data.get("energy")
    if not isinstance(energy_data, dict):
        return {}
    raw = energy_data.get("fixed_cost_sensors")
    if not isinstance(raw, dict):
        return {}
    return {
        str(fc_id): str(entity_id)
        for fc_id, entity_id in raw.items()
        if fc_id and entity_id
    }


async def async_get_energy_dashboard_statistic_ids(hass: HomeAssistant) -> list[str]:
    """Return sorted unique statistic_ids configured in the Energy Dashboard."""
    data = await async_get_energy_dashboard_data(hass)
    return sorted({entry["statistic_id"] for entry in extract_source_entries(data)})
