"""Energy Dashboard Toolbox integration setup."""

from __future__ import annotations

import logging
from pathlib import Path

from homeassistant.components.frontend import (
    async_register_built_in_panel,
    async_remove_panel,
)
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED, Platform
from homeassistant.core import Event, HomeAssistant
from homeassistant.helpers import device_registry as dr

from .const import (
    CONF_BASE_FEES,
    CONF_STARTUP_REMINDER_ENABLED,
    DEFAULT_STARTUP_REMINDER_ENABLED,
    DOMAIN,
    PANEL_ICON,
    PANEL_TITLE,
    PANEL_URL_PATH,
    STATIC_URL_PATH,
    VERSION,
)
from .core.energy_sources import async_get_energy_dashboard_data, extract_source_entries
from .websocket_api import async_register_websocket_commands

_LOGGER = logging.getLogger(__name__)

PLATFORMS: tuple[Platform, ...] = (Platform.SENSOR,)
DATA_STATIC_REGISTERED = f"{DOMAIN}_static_registered"
DATA_WS_REGISTERED = f"{DOMAIN}_ws_registered"
REMINDER_NOTIFICATION_ID = f"{DOMAIN}_base_fee_unlinked"


async def _async_notify_unlinked_base_fees(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Create a persistent notification on startup if any base fee is not linked yet."""
    if not bool(entry.options.get(CONF_STARTUP_REMINDER_ENABLED, DEFAULT_STARTUP_REMINDER_ENABLED)):
        return
    raw_list = [
        item for item in (entry.options.get(CONF_BASE_FEES) or []) if isinstance(item, dict)
    ]
    if not raw_list:
        return

    entity_map = hass.data.get(DOMAIN, {}).get("base_fee_entity_map", {})
    ed_data = await async_get_energy_dashboard_data(hass)
    ed_sources = extract_source_entries(ed_data)
    ed_stat_ids = {s["statistic_id"] for s in ed_sources}
    ed_cost_ids = {s.get("cost_statistic_id") for s in ed_sources if s.get("cost_statistic_id")}

    missing: list[tuple[str, str | None, str | None]] = []
    for cfg in raw_list:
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
        if not linked:
            missing.append((str(cfg.get("name") or fee_id), energy_eid, cost_eid))

    if not missing:
        return

    is_de = str(hass.config.language or "en").lower().startswith("de")
    if is_de:
        title = "Energy Dashboard Toolbox: Grundgebühr noch nicht verknüpft"
        lines = [
            "Folgende Grundgebühren sind noch nicht im Energiedashboard verknüpft:",
            "",
        ]
        for name, e_id, c_id in missing:
            lines.append(f"- **{name}**: `{e_id or '—'}` + `{c_id or '—'}`")
        lines.extend(
            [
                "",
                "Öffne [Einstellungen → Dashboards → Energie](/config/energy) und füge die beiden Sensoren als separate Kostenquelle hinzu.",
            ]
        )
    else:
        title = "Energy Dashboard Toolbox: Base fee not linked yet"
        lines = [
            "The following base fees are not yet linked in your Energy Dashboard:",
            "",
        ]
        for name, e_id, c_id in missing:
            lines.append(f"- **{name}**: `{e_id or '—'}` + `{c_id or '—'}`")
        lines.extend(
            [
                "",
                "Open [Settings → Dashboards → Energy](/config/energy) and add both sensors as a separate cost source.",
            ]
        )

    await hass.services.async_call(
        "persistent_notification",
        "create",
        {
            "notification_id": REMINDER_NOTIFICATION_ID,
            "title": title,
            "message": "\n".join(lines),
        },
        blocking=False,
    )


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Energy Dashboard Toolbox from a config entry."""
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN]["entry_id"] = entry.entry_id

    if not hass.data.get(DATA_WS_REGISTERED):
        async_register_websocket_commands(hass)
        hass.data[DATA_WS_REGISTERED] = True

    frontend_dir = Path(__file__).parent / "frontend"
    if not hass.data.get(DATA_STATIC_REGISTERED):
        await hass.http.async_register_static_paths(
            [
                StaticPathConfig(
                    STATIC_URL_PATH,
                    str(frontend_dir),
                    cache_headers=False,
                )
            ]
        )
        hass.data[DATA_STATIC_REGISTERED] = True

    try:
        async_register_built_in_panel(
            hass,
            component_name="custom",
            sidebar_title=PANEL_TITLE,
            sidebar_icon=PANEL_ICON,
            frontend_url_path=PANEL_URL_PATH,
            require_admin=True,
            config={
                "_panel_custom": {
                    "name": "energy-dashboard-toolbox-panel",
                    "module_url": f"{STATIC_URL_PATH}/panel.js?v={VERSION}",
                    "trust_external": False,
                }
            },
        )
    except ValueError:
        _LOGGER.debug("Panel %s already registered", PANEL_URL_PATH)

    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    _cleanup_orphaned_base_fee_devices(hass, entry)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    async def _on_started(_event: Event) -> None:
        await _async_notify_unlinked_base_fees(hass, entry)

    if hass.is_running:
        hass.async_create_task(_async_notify_unlinked_base_fees(hass, entry))
    else:
        entry.async_on_unload(
            hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, _on_started)
        )

    return True


def _cleanup_orphaned_base_fee_devices(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Remove leftover base_fee devices whose config no longer exists."""
    valid_ids = {
        str(item.get("id") or "")
        for item in (entry.options.get(CONF_BASE_FEES) or [])
        if isinstance(item, dict) and item.get("id")
    }
    dev_reg = dr.async_get(hass)
    prefix = "base_fee_"
    for device in list(dr.async_entries_for_config_entry(dev_reg, entry.entry_id)):
        for domain, ident in device.identifiers:
            if domain == DOMAIN and ident.startswith(prefix):
                fee_id = ident[len(prefix):]
                if fee_id not in valid_ids:
                    dev_reg.async_remove_device(device.id)
                break


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle options update and register any newly added base fee entities."""
    add_fn = hass.data.get(DOMAIN, {}).get("add_base_fee_entities")
    if callable(add_fn):
        add_fn()
    _LOGGER.debug("Energy Dashboard Toolbox options updated: %s", entry.options)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        async_remove_panel(hass, PANEL_URL_PATH)
        hass.data.get(DOMAIN, {}).pop("entry_id", None)
    return unload_ok
