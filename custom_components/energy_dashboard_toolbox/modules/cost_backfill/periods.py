"""Pure price-period helpers (incl. HT/NT off-peak windows) for historic cost calculation."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

from ...const import (
    CONF_PERIOD_END,
    CONF_PERIOD_OFF_PEAK_END,
    CONF_PERIOD_OFF_PEAK_PRICE,
    CONF_PERIOD_OFF_PEAK_START,
    CONF_PERIOD_PRICE,
    CONF_PERIOD_START,
)


def _parse_hour_minute(value: str) -> int:
    """Return the hour [0..23] from 'HH:MM' or 'HH:MM:SS'."""
    return int(value.split(":", maxsplit=1)[0])


@dataclass(frozen=True, slots=True)
class PricePeriod:
    """A price valid between two local dates (inclusive), with optional HT/NT."""

    start: date
    end: date | None
    price: float
    off_peak_price: float | None = None
    off_peak_start: str | None = None
    off_peak_end: str | None = None

    def covers(self, day: date) -> bool:
        """Return True if the period covers the given local day."""
        return self.start <= day and (self.end is None or day <= self.end)

    def is_off_peak(self, local_hour: int) -> bool:
        """Return True if local_hour falls into the configured off-peak (NT) window."""
        if (
            self.off_peak_price is None
            or not self.off_peak_start
            or not self.off_peak_end
        ):
            return False
        start_h = _parse_hour_minute(self.off_peak_start)
        end_h = _parse_hour_minute(self.off_peak_end)
        if start_h == end_h:
            return False
        if start_h < end_h:
            return start_h <= local_hour < end_h
        return local_hour >= start_h or local_hour < end_h

    def price_for_hour(self, local_dt: datetime) -> tuple[float, bool]:
        """Return (effective_price, is_off_peak) for a local datetime."""
        if self.is_off_peak(local_dt.hour):
            assert self.off_peak_price is not None
            return self.off_peak_price, True
        return self.price, False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PricePeriod:
        """Create from stored config dict."""
        end = data.get(CONF_PERIOD_END)
        off_peak_price = data.get(CONF_PERIOD_OFF_PEAK_PRICE)
        return cls(
            start=date.fromisoformat(data[CONF_PERIOD_START]),
            end=date.fromisoformat(end) if end else None,
            price=float(data[CONF_PERIOD_PRICE]),
            off_peak_price=float(off_peak_price) if off_peak_price is not None else None,
            off_peak_start=data.get(CONF_PERIOD_OFF_PEAK_START),
            off_peak_end=data.get(CONF_PERIOD_OFF_PEAK_END),
        )
