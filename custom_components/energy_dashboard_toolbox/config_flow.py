"""Config flow for Energy Dashboard Toolbox."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback

from .const import (
    ALL_MODULES,
    CONF_BACKUP_RETENTION_COUNT,
    CONF_BACKUP_RETENTION_DAYS,
    CONF_DEFAULT_LOOKBACK_DAYS,
    CONF_DEFAULT_STRATEGY,
    CONF_ENABLED_MODULES,
    DEFAULT_BACKUP_RETENTION_COUNT,
    DEFAULT_BACKUP_RETENTION_DAYS,
    DEFAULT_LOOKBACK_DAYS,
    DEFAULT_STRATEGY,
    DOMAIN,
    NAME,
)


class EnergyDashboardToolboxConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle instant single-instance setup for Energy Dashboard Toolbox."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Create the single toolbox entry immediately without an extra form."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        return self.async_create_entry(
            title=NAME,
            data={},
            options={
                CONF_ENABLED_MODULES: list(ALL_MODULES),
                CONF_DEFAULT_LOOKBACK_DAYS: DEFAULT_LOOKBACK_DAYS,
                CONF_DEFAULT_STRATEGY: DEFAULT_STRATEGY,
                CONF_BACKUP_RETENTION_COUNT: DEFAULT_BACKUP_RETENTION_COUNT,
                CONF_BACKUP_RETENTION_DAYS: DEFAULT_BACKUP_RETENTION_DAYS,
            },
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options flow handler."""
        return EnergyDashboardToolboxOptionsFlow()


class EnergyDashboardToolboxOptionsFlow(OptionsFlow):
    """Minimal options flow — all configuration lives in the Energy Toolbox panel."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Close cleanly; settings live in the Energy Toolbox sidebar panel."""
        if user_input is not None:
            return self.async_create_entry(title="", data=dict(self.config_entry.options))
        return self.async_show_form(step_id="init", data_schema=vol.Schema({}))
