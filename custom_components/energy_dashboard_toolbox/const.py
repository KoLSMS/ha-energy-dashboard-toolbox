"""Constants for the Energy Dashboard Toolbox integration."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "energy_dashboard_toolbox"
NAME: Final = "Energy Dashboard Toolbox"
VERSION: Final = "0.1.0-alpha.11"

PANEL_URL_PATH: Final = "energy-toolbox"
PANEL_TITLE: Final = "Energy Toolbox"
PANEL_ICON: Final = "mdi:lightning-bolt-circle"
STATIC_URL_PATH: Final = "/energy_dashboard_toolbox_static"

STORAGE_SUBDIR: Final = "energy_dashboard_toolbox/backups"
BACKUP_SCHEMA_VERSION: Final = 1

# Table names in Home Assistant recorder database
TABLE_STATISTICS: Final = "statistics"
TABLE_SHORT_TERM: Final = "statistics_short_term"

# Modules
MODULE_SPIKE_CLEANER: Final = "spike_cleaner"
MODULE_COST_BACKFILL: Final = "cost_backfill"
MODULE_BASE_FEE: Final = "base_fee"

ALL_MODULES: Final[tuple[str, ...]] = (
    MODULE_SPIKE_CLEANER,
    MODULE_COST_BACKFILL,
    MODULE_BASE_FEE,
)

# Config / options keys
CONF_ENABLED_MODULES: Final = "enabled_modules"
CONF_BACKUP_RETENTION_COUNT: Final = "backup_retention_count"
CONF_BACKUP_RETENTION_DAYS: Final = "backup_retention_days"
CONF_DEFAULT_LOOKBACK_DAYS: Final = "lookback_days"
CONF_DEFAULT_STRATEGY: Final = "default_strategy"
CONF_UPDATE_STATE: Final = "update_state"

# Defaults
DEFAULT_ENABLED_MODULES: Final[list[str]] = list(ALL_MODULES)
DEFAULT_BACKUP_RETENTION_COUNT: Final = 25
DEFAULT_BACKUP_RETENTION_DAYS: Final = 90
DEFAULT_LOOKBACK_DAYS: Final = 0  # 0 = scan entire available history
DEFAULT_UPDATE_STATE: Final = False

# Spike cleaner constants
ANOMALY_NEGATIVE_JUMP: Final = "negative_jump"
ANOMALY_ZERO_DROP: Final = "zero_drop"
ANOMALY_THRESHOLD: Final = "threshold_exceeded"
ANOMALY_OUTLIER: Final = "outlier"

STRATEGY_REMOVE_SPIKE: Final = "remove_spike"
STRATEGY_INTERPOLATE: Final = "interpolate"
STRATEGY_ACCEPT_RESET: Final = "accept_reset"

REPAIR_STRATEGIES: Final[tuple[str, ...]] = (
    STRATEGY_REMOVE_SPIKE,
    STRATEGY_INTERPOLATE,
    STRATEGY_ACCEPT_RESET,
)
DEFAULT_STRATEGY: Final = STRATEGY_REMOVE_SPIKE

# Cost backfill period keys
CONF_PERIOD_START: Final = "start"
CONF_PERIOD_END: Final = "end"
CONF_PERIOD_PRICE: Final = "price"
CONF_PERIOD_OFF_PEAK_PRICE: Final = "off_peak_price"
CONF_PERIOD_OFF_PEAK_START: Final = "off_peak_start"
CONF_PERIOD_OFF_PEAK_END: Final = "off_peak_end"

# Base fee constants
CONF_PERIOD_FEE: Final = "fee"
CONF_PERIOD_CYCLE: Final = "billing_cycle"
BILLING_CYCLE_DAILY: Final = "daily"
BILLING_CYCLE_MONTHLY: Final = "monthly"
BILLING_CYCLE_YEARLY: Final = "yearly"
BOOKING_MODE_PRO_RATA: Final = "pro_rata"
BOOKING_MODE_LUMP_SUM: Final = "lump_sum"
