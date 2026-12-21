"""Config flow for Energy Dashboard Toolbox."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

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
    MODULE_BASE_FEE,
    MODULE_COST_BACKFILL,
    MODULE_SPIKE_CLEANER,
    NAME,
    REPAIR_STRATEGIES,
)


def _module_selector() -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=[
                SelectOptionDict(value=MODULE_SPIKE_CLEANER, label="Spike & Anomaly Cleaner"),
                SelectOptionDict(value=MODULE_COST_BACKFILL, label="Cost Backfill & Fix"),
                SelectOptionDict(value=MODULE_BASE_FEE, label="Energy Base Fee"),
            ],
            multiple=True,
            mode=SelectSelectorMode.LIST,
        )
    )


class EnergyDashboardToolboxConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Energy Dashboard Toolbox."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        if user_input is not None:
            return self.async_create_entry(
                title=NAME,
                data={},
                options={
                    CONF_ENABLED_MODULES: user_input.get(
                        CONF_ENABLED_MODULES, list(ALL_MODULES)
                    ),
                    CONF_DEFAULT_LOOKBACK_DAYS: int(
                        user_input.get(CONF_DEFAULT_LOOKBACK_DAYS, DEFAULT_LOOKBACK_DAYS)
                    ),
                    CONF_DEFAULT_STRATEGY: user_input.get(
                        CONF_DEFAULT_STRATEGY, DEFAULT_STRATEGY
                    ),
                    CONF_BACKUP_RETENTION_COUNT: int(
                        user_input.get(
                            CONF_BACKUP_RETENTION_COUNT, DEFAULT_BACKUP_RETENTION_COUNT
                        )
                    ),
                    CONF_BACKUP_RETENTION_DAYS: int(
                        user_input.get(
                            CONF_BACKUP_RETENTION_DAYS, DEFAULT_BACKUP_RETENTION_DAYS
                        )
                    ),
                },
            )

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_ENABLED_MODULES, default=DEFAULT_ENABLED_MODULES
                ): _module_selector(),
                vol.Optional(
                    CONF_DEFAULT_LOOKBACK_DAYS, default=DEFAULT_LOOKBACK_DAYS
                ): NumberSelector(
                    NumberSelectorConfig(min=7, max=3650, step=1, mode=NumberSelectorMode.BOX)
                ),
                vol.Optional(
                    CONF_DEFAULT_STRATEGY, default=DEFAULT_STRATEGY
                ): SelectSelector(
                    SelectSelectorConfig(
                        options=list(REPAIR_STRATEGIES),
                        mode=SelectSelectorMode.DROPDOWN,
                    )
                ),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options flow handler."""
        return EnergyDashboardToolboxOptionsFlow()


class EnergyDashboardToolboxOptionsFlow(OptionsFlow):
    """Handle options flow for Energy Dashboard Toolbox."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage global toolbox options."""
        if user_input is not None:
            return self.async_create_entry(
                title="",
                data={
                    **self.config_entry.options,
                    CONF_ENABLED_MODULES: user_input.get(
                        CONF_ENABLED_MODULES, list(ALL_MODULES)
                    ),
                    CONF_DEFAULT_LOOKBACK_DAYS: int(
                        user_input.get(CONF_DEFAULT_LOOKBACK_DAYS, DEFAULT_LOOKBACK_DAYS)
                    ),
                    CONF_DEFAULT_STRATEGY: user_input.get(
                        CONF_DEFAULT_STRATEGY, DEFAULT_STRATEGY
                    ),
                    CONF_BACKUP_RETENTION_COUNT: int(
                        user_input.get(
                            CONF_BACKUP_RETENTION_COUNT, DEFAULT_BACKUP_RETENTION_COUNT
                        )
                    ),
                    CONF_BACKUP_RETENTION_DAYS: int(
                        user_input.get(
                            CONF_BACKUP_RETENTION_DAYS, DEFAULT_BACKUP_RETENTION_DAYS
                        )
                    ),
                },
            )

        opts = self.config_entry.options
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_ENABLED_MODULES,
                    default=opts.get(CONF_ENABLED_MODULES, DEFAULT_ENABLED_MODULES),
                ): _module_selector(),
                vol.Optional(
                    CONF_DEFAULT_LOOKBACK_DAYS,
                    default=opts.get(CONF_DEFAULT_LOOKBACK_DAYS, DEFAULT_LOOKBACK_DAYS),
                ): NumberSelector(
                    NumberSelectorConfig(min=7, max=3650, step=1, mode=NumberSelectorMode.BOX)
                ),
                vol.Optional(
                    CONF_DEFAULT_STRATEGY,
                    default=opts.get(CONF_DEFAULT_STRATEGY, DEFAULT_STRATEGY),
                ): SelectSelector(
                    SelectSelectorConfig(
                        options=list(REPAIR_STRATEGIES),
                        mode=SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Optional(
                    CONF_BACKUP_RETENTION_COUNT,
                    default=opts.get(CONF_BACKUP_RETENTION_COUNT, DEFAULT_BACKUP_RETENTION_COUNT),
                ): NumberSelector(
                    NumberSelectorConfig(min=1, max=200, step=1, mode=NumberSelectorMode.BOX)
                ),
                vol.Optional(
                    CONF_BACKUP_RETENTION_DAYS,
                    default=opts.get(CONF_BACKUP_RETENTION_DAYS, DEFAULT_BACKUP_RETENTION_DAYS),
                ): NumberSelector(
                    NumberSelectorConfig(min=1, max=3650, step=1, mode=NumberSelectorMode.BOX)
                ),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
