"""Helpers to inspect sources configured in the Home Assistant Energy Dashboard."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)


async def async_get_energy_dashboard_data(hass: HomeAssistant) -> dict[str, Any]:
    """Return raw Energy Dashboard preferences dict, or empty dict if unavailable."""
    try:
        from homeassistant.components.energy.data import async_get_manager

        manager = await async_get_manager(hass)
        return dict(manager.data or {})
    except Exception as err:  # pragma: no cover - defensive for stripped HA envs
        _LOGGER.debug("Could not read Energy Dashboard preferences: %s", err)
        return {}


def extract_source_entries(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Return structured list of energy/cost entries from Energy Dashboard config."""
    entries: list[dict[str, Any]] = []
    for source in data.get("energy_sources") or []:
        if not isinstance(source, dict):
            continue
        source_type = str(source.get("type", "unknown"))
        if source_type == "grid":
            for flow in source.get("flow_from") or []:
                if isinstance(flow, dict) and (stat := flow.get("stat_energy_from")):
                    entries.append(
                        {
                            "category": "grid_from",
                            "statistic_id": str(stat),
                            "cost_statistic_id": flow.get("stat_cost") or None,
                            "entity_energy_price": flow.get("entity_energy_price") or None,
                            "number_energy_price": flow.get("number_energy_price"),
                        }
                    )
            for flow in source.get("flow_to") or []:
                if isinstance(flow, dict) and (stat := flow.get("stat_energy_to")):
                    entries.append(
                        {
                            "category": "grid_to",
                            "statistic_id": str(stat),
                            "cost_statistic_id": flow.get("stat_compensation") or None,
                            "entity_energy_price": flow.get("entity_energy_price") or None,
                            "number_energy_price": flow.get("number_energy_price"),
                        }
                    )
            # Legacy grid schema support
            for key, cost_key, cat in (
                ("stat_energy_from", "stat_cost", "grid_from"),
                ("stat_energy_to", "stat_compensation", "grid_to"),
            ):
                if stat := source.get(key):
                    entries.append(
                        {
                            "category": cat,
                            "statistic_id": str(stat),
                            "cost_statistic_id": source.get(cost_key) or None,
                            "entity_energy_price": source.get("entity_energy_price") or None,
                            "number_energy_price": source.get("number_energy_price"),
                        }
                    )
        else:
            if stat := source.get("stat_energy_from"):
                entries.append(
                    {
                        "category": source_type,
                        "statistic_id": str(stat),
                        "cost_statistic_id": source.get("stat_cost") or None,
                        "entity_energy_price": source.get("entity_energy_price") or None,
                        "number_energy_price": source.get("number_energy_price"),
                    }
                )
            if stat := source.get("stat_energy_to"):
                entries.append(
                    {
                        "category": f"{source_type}_to",
                        "statistic_id": str(stat),
                        "cost_statistic_id": source.get("stat_compensation") or None,
                        "entity_energy_price": source.get("entity_energy_price") or None,
                        "number_energy_price": source.get("number_energy_price"),
                    }
                )

    for device in data.get("device_consumption") or []:
        if isinstance(device, dict) and (stat := device.get("stat_consumption")):
            entries.append(
                {
                    "category": "device_consumption",
                    "statistic_id": str(stat),
                    "name": device.get("name") or None,
                    "cost_statistic_id": None,
                    "entity_energy_price": None,
                    "number_energy_price": None,
                }
            )

    for device in data.get("device_consumption_water") or []:
        if isinstance(device, dict) and (stat := device.get("stat_consumption")):
            entries.append(
                {
                    "category": "device_consumption_water",
                    "statistic_id": str(stat),
                    "name": device.get("name") or None,
                    "cost_statistic_id": None,
                    "entity_energy_price": None,
                    "number_energy_price": None,
                }
            )

    return entries


async def async_get_energy_dashboard_statistic_ids(hass: HomeAssistant) -> list[str]:
    """Return sorted unique statistic_ids configured in the Energy Dashboard."""
    data = await async_get_energy_dashboard_data(hass)
    found: set[str] = {entry["statistic_id"] for entry in extract_source_entries(data)}

    for device in data.get("device_consumption") or []:
        if isinstance(device, dict) and (val := device.get("stat_consumption")):
            found.add(str(val))

    for device in data.get("device_consumption_water") or []:
        if isinstance(device, dict) and (val := device.get("stat_consumption")):
            found.add(str(val))

    return sorted(found)
