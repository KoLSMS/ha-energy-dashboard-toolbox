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
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import (
    DOMAIN,
    PANEL_ICON,
    PANEL_TITLE,
    PANEL_URL_PATH,
    STATIC_URL_PATH,
    VERSION,
)
from .websocket_api import async_register_websocket_commands

_LOGGER = logging.getLogger(__name__)

PLATFORMS: tuple[Platform, ...] = (Platform.SENSOR,)

DATA_STATIC_REGISTERED = f"{DOMAIN}_static_registered"
DATA_WS_REGISTERED = f"{DOMAIN}_ws_registered"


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
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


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
