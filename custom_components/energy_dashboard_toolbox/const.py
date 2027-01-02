"""Constants for the Energy Dashboard Toolbox integration."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "energy_dashboard_toolbox"
NAME: Final = "Energy Dashboard Toolbox"
VERSION: Final = "2.0.0-beta.2"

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
MODULE_OVERTRACKING: Final = "overtracking"
MODULE_METER_REPLACE: Final = "meter_replace"
MODULE_METER_READING: Final = "meter_reading"
MODULE_DATA_REPAIR: Final = "data_repair"

ALL_MODULES: Final[tuple[str, ...]] = (
    MODULE_SPIKE_CLEANER,
    MODULE_COST_BACKFILL,
    MODULE_BASE_FEE,
    MODULE_OVERTRACKING,
    MODULE_METER_REPLACE,
    MODULE_METER_READING,
    MODULE_DATA_REPAIR,
)

# Config / options keys
CONF_BACKUP_RETENTION_COUNT: Final = "backup_retention_count"
CONF_BACKUP_RETENTION_DAYS: Final = "backup_retention_days"
CONF_DEFAULT_LOOKBACK_DAYS: Final = "lookback_days"
CONF_DEFAULT_STRATEGY: Final = "default_strategy"
CONF_UPDATE_STATE: Final = "update_state"
CONF_STALE_SCAN_DAYS: Final = "stale_scan_days"
CONF_STALE_SENSOR_HOURS: Final = "stale_sensor_hours"
CONF_DETECT_NEGATIVE_JUMPS: Final = "detect_negative_jumps"
CONF_DETECT_ZERO_DROPS: Final = "detect_zero_drops"
CONF_OUTLIER_ENABLED: Final = "outlier_enabled"
CONF_OUTLIER_MIN_ABS_DELTA: Final = "outlier_min_abs_delta"
CONF_EXCLUDED_STATISTICS: Final = "excluded_statistics"
CONF_OVERTRACKING_MIN_KWH: Final = "overtracking_min_kwh"
CONF_STARTUP_REMINDER_ENABLED: Final = "startup_reminder_enabled"
CONF_MOOD_RED_THRESHOLD: Final = "mood_red_threshold"
CONF_SHOW_SENSOR_IDS: Final = "show_sensor_ids"

# Defaults
DEFAULT_BACKUP_RETENTION_COUNT: Final = 25
DEFAULT_BACKUP_RETENTION_DAYS: Final = 90
DEFAULT_LOOKBACK_DAYS: Final = 0  # 0 = scan entire available history
DEFAULT_UPDATE_STATE: Final = False
DEFAULT_STALE_SCAN_DAYS: Final = 7
DEFAULT_STALE_SENSOR_HOURS: Final = 48
DEFAULT_DETECT_NEGATIVE_JUMPS: Final = True
DEFAULT_DETECT_ZERO_DROPS: Final = True
DEFAULT_OUTLIER_ENABLED: Final = True
DEFAULT_OUTLIER_MIN_ABS_DELTA: Final = 1.0
DEFAULT_OVERTRACKING_MIN_KWH: Final = 0.0
DEFAULT_METER_DRIFT_THRESHOLD_PCT: Final = 2.0
DEFAULT_STARTUP_REMINDER_ENABLED: Final = True
DEFAULT_MOOD_RED_THRESHOLD: Final = 11
DEFAULT_SHOW_SENSOR_IDS: Final = False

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
CONF_COST_PROFILES: Final = "cost_backfill_profiles"
CONF_PERIOD_START: Final = "start"
CONF_PERIOD_END: Final = "end"
CONF_PERIOD_PRICE: Final = "price"
CONF_PERIOD_OFF_PEAK_PRICE: Final = "off_peak_price"
CONF_PERIOD_OFF_PEAK_START: Final = "off_peak_start"
CONF_PERIOD_OFF_PEAK_END: Final = "off_peak_end"

# Base fee constants
CONF_BASE_FEES: Final = "base_fees"
CONF_BILL_CHECKS: Final = "bill_checks"
CONF_BILL_CHECK_ENTRIES: Final = "bill_check_entries"
CONF_METER_REFERENCES: Final = "meter_references"
CONF_METER_DRIFT_THRESHOLD_PCT: Final = "meter_drift_threshold_pct"
CONF_SIM_TARIFFS: Final = "sim_tariffs"
CONF_PAYBACK_INVESTMENTS: Final = "payback_investments"
CONF_PAYBACK_SCENARIOS: Final = "payback_scenarios"
CONF_WHATS_NEW_SEEN_ID: Final = "whats_new_seen_id"
CONF_UI_STATE: Final = "ui_state"
CONF_PERIOD_FEE: Final = "fee"
CONF_PERIOD_CYCLE: Final = "billing_cycle"
BILLING_CYCLE_DAILY: Final = "daily"
BILLING_CYCLE_MONTHLY: Final = "monthly"
BILLING_CYCLE_YEARLY: Final = "yearly"
BILLING_CYCLES: Final[tuple[str, ...]] = (
    BILLING_CYCLE_DAILY,
    BILLING_CYCLE_MONTHLY,
    BILLING_CYCLE_YEARLY,
)
BOOKING_MODE_PRO_RATA: Final = "pro_rata"
BOOKING_MODE_LUMP_SUM: Final = "lump_sum"
BOOKING_MODES: Final[tuple[str, ...]] = (
    BOOKING_MODE_PRO_RATA,
    BOOKING_MODE_LUMP_SUM,
)
ENERGY_TYPE_ELECTRICITY: Final = "electricity"
ENERGY_TYPE_GAS: Final = "gas"
ENERGY_TYPE_WATER: Final = "water"
ENERGY_TYPE_HEAT: Final = "heat"
ENERGY_TYPES: Final[tuple[str, ...]] = (
    ENERGY_TYPE_ELECTRICITY,
    ENERGY_TYPE_GAS,
    ENERGY_TYPE_WATER,
    ENERGY_TYPE_HEAT,
)
CONF_GAS_UNIT: Final = "gas_unit"
GAS_UNIT_M3: Final = "m³"
GAS_UNIT_KWH: Final = "kWh"
GAS_UNITS: Final[tuple[str, ...]] = (GAS_UNIT_M3, GAS_UNIT_KWH)


def signal_base_fee_sync(fee_id: str) -> str:
    """Return dispatcher signal emitted when a base fee cost sensor must sync."""
    return f"{DOMAIN}_base_fee_sync_{fee_id}"
