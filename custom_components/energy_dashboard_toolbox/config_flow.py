"""Config flow for Energy Dashboard Toolbox."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import (
    CONF_BACKUP_RETENTION_COUNT,
    CONF_BACKUP_RETENTION_DAYS,
    CONF_DEFAULT_LOOKBACK_DAYS,
    CONF_DEFAULT_STRATEGY,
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
                CONF_DEFAULT_LOOKBACK_DAYS: DEFAULT_LOOKBACK_DAYS,
                CONF_DEFAULT_STRATEGY: DEFAULT_STRATEGY,
                CONF_BACKUP_RETENTION_COUNT: DEFAULT_BACKUP_RETENTION_COUNT,
                CONF_BACKUP_RETENTION_DAYS: DEFAULT_BACKUP_RETENTION_DAYS,
            },
        )
