"""Dynamic sensor platform for Energy Dashboard Toolbox (Base Fees)."""

from __future__ import annotations

from datetime import datetime
import logging
from typing import Any

from homeassistant.components.sensor import (
    RestoreSensor,
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfEnergy, UnitOfVolume
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import dt as dt_util

from .const import (
    CONF_BASE_FEES,
    CONF_GAS_UNIT,
    CONF_PERIOD_CYCLE,
    CONF_PERIOD_END,
    CONF_PERIOD_FEE,
    CONF_PERIOD_START,
    DOMAIN,
    ENERGY_TYPE_ELECTRICITY,
    ENERGY_TYPE_GAS,
    ENERGY_TYPE_HEAT,
    ENERGY_TYPE_WATER,
    GAS_UNIT_KWH,
    GAS_UNIT_M3,
    NAME,
    signal_base_fee_sync,
)
from .modules.base_fee.fee_calculator import (
    ROUND_DIGITS,
    FeePeriod,
    floor_to_hour,
    hourly_fee_for,
)

_LOGGER = logging.getLogger(__name__)


def _fee_device_info(fee_id: str, fee_name: str) -> DeviceInfo:
    return DeviceInfo(
        identifiers={(DOMAIN, f"base_fee_{fee_id}")},
        name=fee_name,
        manufacturer=NAME,
        model="Base Fee",
    )


def _parse_periods(raw_periods: list[dict[str, Any]]) -> list[FeePeriod]:
    parsed: list[FeePeriod] = []
    for item in raw_periods:
        try:
            parsed.append(
                FeePeriod.from_dict(
                    {
                        CONF_PERIOD_START: item["start"],
                        CONF_PERIOD_END: item.get("end") or None,
                        CONF_PERIOD_FEE: item["fee"],
                        CONF_PERIOD_CYCLE: item.get("billing_cycle", "monthly"),
                    }
                )
            )
        except (KeyError, ValueError, TypeError):
            continue
    return parsed


def _get_fee_cfg(hass: HomeAssistant, entry_id: str, fee_id: str) -> dict[str, Any] | None:
    entry = hass.config_entries.async_get_entry(entry_id)
    if entry is None:
        return None
    for item in entry.options.get(CONF_BASE_FEES) or []:
        if isinstance(item, dict) and item.get("id") == fee_id:
            return item
    return None


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up dynamic base fee sensors and register callback for live additions."""
    hass.data.setdefault(DOMAIN, {})
    created_ids: set[str] = set()
    energy_entities: dict[str, BaseFeeEnergySensor] = {}
    hass.data[DOMAIN]["base_fee_entities_ids"] = created_ids
    hass.data[DOMAIN]["base_fee_energy_entities"] = energy_entities

    @callback
    def _async_add_missing_entities() -> None:
        new_entities: list[SensorEntity] = []
        for cfg in entry.options.get(CONF_BASE_FEES) or []:
            if not isinstance(cfg, dict):
                continue
            fee_id = str(cfg.get("id") or "")
            if not fee_id:
                continue
            if fee_id in created_ids:
                existing = energy_entities.get(fee_id)
                if existing is not None:
                    existing.apply_unit_config(
                        str(cfg.get("energy_type") or ENERGY_TYPE_ELECTRICITY),
                        str(cfg.get(CONF_GAS_UNIT) or GAS_UNIT_M3),
                    )
                continue
            created_ids.add(fee_id)
            e_sensor = BaseFeeEnergySensor(hass, entry.entry_id, fee_id, cfg)
            energy_entities[fee_id] = e_sensor
            new_entities.append(e_sensor)
            new_entities.append(BaseFeeCostSensor(hass, entry.entry_id, fee_id, cfg))
        if new_entities:
            async_add_entities(new_entities)

    hass.data[DOMAIN]["add_base_fee_entities"] = _async_add_missing_entities
    _async_add_missing_entities()


class BaseFeeEnergySensor(SensorEntity):
    """Virtual 0-consumption energy/gas/water/heat sensor for the Energy Dashboard."""

    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_suggested_display_precision = 2

    def __init__(
        self,
        hass: HomeAssistant,
        entry_id: str,
        fee_id: str,
        cfg: dict[str, Any],
    ) -> None:
        self._hass = hass
        self._entry_id = entry_id
        self._fee_id = fee_id
        name = str(cfg.get("name") or fee_id)
        energy_type = str(cfg.get("energy_type") or ENERGY_TYPE_ELECTRICITY)
        gas_unit = str(cfg.get(CONF_GAS_UNIT) or GAS_UNIT_M3)

        self._attr_unique_id = f"{DOMAIN}_base_fee_{fee_id}_energy"
        self._attr_name = f"{name} Energy (0-consumption)"
        self._attr_device_info = _fee_device_info(fee_id, name)
        self._attr_native_value = 0.0
        self.apply_unit_config(energy_type, gas_unit, write_state=False)

    @callback
    def apply_unit_config(
        self,
        energy_type: str,
        gas_unit: str = GAS_UNIT_M3,
        *,
        write_state: bool = True,
    ) -> None:
        """Apply device_class, unit, and icon (gas+kWh uses device_class=energy to avoid HA warnings)."""
        prev = (
            getattr(self, "_attr_device_class", None),
            getattr(self, "_attr_native_unit_of_measurement", None),
            getattr(self, "_attr_icon", None),
        )
        if energy_type == ENERGY_TYPE_GAS:
            if gas_unit == GAS_UNIT_KWH:
                self._attr_device_class = SensorDeviceClass.ENERGY
                self._attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
            else:
                self._attr_device_class = SensorDeviceClass.GAS
                self._attr_native_unit_of_measurement = UnitOfVolume.CUBIC_METERS
            self._attr_icon = "mdi:fire"
        elif energy_type == ENERGY_TYPE_WATER:
            self._attr_device_class = SensorDeviceClass.WATER
            self._attr_native_unit_of_measurement = UnitOfVolume.CUBIC_METERS
            self._attr_icon = "mdi:water"
        elif energy_type == ENERGY_TYPE_HEAT:
            self._attr_device_class = SensorDeviceClass.ENERGY
            self._attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
            self._attr_icon = "mdi:radiator"
        else:
            self._attr_device_class = SensorDeviceClass.ENERGY
            self._attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
            self._attr_icon = "mdi:lightning-bolt-outline"
        cur = (
            self._attr_device_class,
            self._attr_native_unit_of_measurement,
            self._attr_icon,
        )
        if write_state and cur != prev and getattr(self, "hass", None) is not None:
            self.async_write_ha_state()

    async def async_added_to_hass(self) -> None:
        """Register entity_id in runtime map for panel linkage checks."""
        self._hass.data.setdefault(DOMAIN, {}).setdefault("base_fee_entity_map", {}).setdefault(
            self._fee_id, {}
        )["energy_entity_id"] = self.entity_id


class BaseFeeCostSensor(RestoreSensor):
    """Cumulative monetary base fee sensor updated hourly at :00:05."""

    _attr_device_class = SensorDeviceClass.MONETARY
    _attr_state_class = SensorStateClass.TOTAL
    _attr_suggested_display_precision = 2
    _attr_icon = "mdi:cash-multiple"

    def __init__(
        self,
        hass: HomeAssistant,
        entry_id: str,
        fee_id: str,
        cfg: dict[str, Any],
    ) -> None:
        self._hass = hass
        self._entry_id = entry_id
        self._fee_id = fee_id
        name = str(cfg.get("name") or fee_id)
        self._attr_unique_id = f"{DOMAIN}_base_fee_{fee_id}_cost"
        self._attr_name = f"{name} Base fee costs"
        self._attr_device_info = _fee_device_info(fee_id, name)
        self._attr_native_unit_of_measurement = hass.config.currency or "EUR"
        self._attr_native_value = 0.0

    async def async_added_to_hass(self) -> None:
        """Restore last total, register entity_id, and schedule hourly updates."""
        await super().async_added_to_hass()
        self._hass.data.setdefault(DOMAIN, {}).setdefault("base_fee_entity_map", {}).setdefault(
            self._fee_id, {}
        )["cost_entity_id"] = self.entity_id

        last = await self.async_get_last_sensor_data()
        if last is not None and last.native_value is not None:
            try:
                self._attr_native_value = round(float(last.native_value), ROUND_DIGITS)
            except (TypeError, ValueError):
                pass

        self.async_on_remove(
            async_track_time_change(
                self.hass,
                self._async_hourly_tick,
                minute=0,
                second=5,
            )
        )
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass,
                signal_base_fee_sync(self._fee_id),
                self._handle_sync,
            )
        )

    @callback
    def _handle_sync(self, new_total: float) -> None:
        """Sync live sensor value after a historic backfill run."""
        self._attr_native_value = round(float(new_total), ROUND_DIGITS)
        self.async_write_ha_state()

    async def _async_hourly_tick(self, now: datetime) -> None:
        """Book the hourly base fee share for the just-elapsed full hour."""
        cfg = _get_fee_cfg(self._hass, self._entry_id, self._fee_id)
        if cfg is None:
            return
        periods = _parse_periods(cfg.get("periods") or [])
        if not periods:
            return
        booking_mode = str(cfg.get("booking_mode") or "pro_rata")
        tz = dt_util.get_default_time_zone()
        hour_utc = floor_to_hour(now)
        fee = hourly_fee_for(hour_utc, periods, tz, booking_mode)
        if fee is None or fee == 0.0:
            return
        current = float(self._attr_native_value or 0.0)
        self._attr_native_value = round(current + fee, ROUND_DIGITS)
        self.async_write_ha_state()
