"""Pure base-fee calculation helpers (daily/monthly/yearly, pro-rata & lump sum)."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone, tzinfo
from functools import lru_cache
from typing import Any

from ...const import (
    BILLING_CYCLE_DAILY,
    BILLING_CYCLE_MONTHLY,
    BILLING_CYCLE_YEARLY,
    BOOKING_MODE_LUMP_SUM,
    BOOKING_MODE_PRO_RATA,
    CONF_PERIOD_CYCLE,
    CONF_PERIOD_END,
    CONF_PERIOD_FEE,
    CONF_PERIOD_START,
)


@dataclass(frozen=True, slots=True)
class FeePeriod:
    """A base fee valid between two local dates (both inclusive)."""

    start: date
    end: date | None
    monthly_fee: float
    billing_cycle: str = BILLING_CYCLE_MONTHLY

    def covers(self, day: date) -> bool:
        """Return True if the period covers the given local day."""
        return self.start <= day and (self.end is None or day <= self.end)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> FeePeriod:
        """Create from stored config entry data."""
        end = data.get(CONF_PERIOD_END)
        return cls(
            start=date.fromisoformat(data[CONF_PERIOD_START]),
            end=date.fromisoformat(end) if end else None,
            monthly_fee=float(data[CONF_PERIOD_FEE]),
            billing_cycle=str(data.get(CONF_PERIOD_CYCLE, BILLING_CYCLE_MONTHLY)),
        )

    def overlaps(self, other: FeePeriod) -> bool:
        """Return True if both periods share at least one day."""
        self_end = self.end or date.max
        other_end = other.end or date.max
        return self.start <= other_end and other.start <= self_end


@lru_cache(maxsize=256)
def hours_in_local_day(day: date, tz_key: str, tz: tzinfo) -> int:
    """Return the exact number of hours in the given local calendar day (DST-aware)."""
    day_start = datetime(day.year, day.month, day.day, tzinfo=tz)
    next_day = day + timedelta(days=1)
    day_end = datetime(next_day.year, next_day.month, next_day.day, tzinfo=tz)
    diff = day_end.astimezone(timezone.utc) - day_start.astimezone(timezone.utc)
    return max(1, round(diff.total_seconds() / 3600))


@lru_cache(maxsize=256)
def hours_in_local_month(year: int, month: int, tz_key: str, tz: tzinfo) -> int:
    """Return the exact number of hours in the given local calendar month (DST-aware)."""
    month_start = datetime(year, month, 1, tzinfo=tz)
    next_year = year + (month // 12)
    next_month = (month % 12) + 1
    month_end = datetime(next_year, next_month, 1, tzinfo=tz)
    diff = month_end.astimezone(timezone.utc) - month_start.astimezone(timezone.utc)
    return max(1, round(diff.total_seconds() / 3600))


@lru_cache(maxsize=64)
def hours_in_local_year(year: int, tz_key: str, tz: tzinfo) -> int:
    """Return the exact number of hours in the given local calendar year (leap/DST-aware)."""
    year_start = datetime(year, 1, 1, tzinfo=tz)
    year_end = datetime(year + 1, 1, 1, tzinfo=tz)
    diff = year_end.astimezone(timezone.utc) - year_start.astimezone(timezone.utc)
    return max(1, round(diff.total_seconds() / 3600))


def period_for_day(day: date, periods: Iterable[FeePeriod]) -> FeePeriod | None:
    """Return the FeePeriod valid on the given local date, or None."""
    for period in periods:
        if period.covers(day):
            return period
    return None


def hourly_fee_for(
    hour_utc: datetime,
    periods: Iterable[FeePeriod],
    tz: tzinfo,
    booking_mode: str = BOOKING_MODE_PRO_RATA,
) -> float | None:
    """Return the fee to book for the given UTC hour, or None if uncovered."""
    local_dt = hour_utc.astimezone(tz)
    period = period_for_day(local_dt.date(), periods)
    if period is None:
        return None

    if booking_mode == BOOKING_MODE_LUMP_SUM:
        if period.billing_cycle == BILLING_CYCLE_DAILY:
            return period.monthly_fee if local_dt.hour == 0 else 0.0
        if period.billing_cycle == BILLING_CYCLE_YEARLY:
            return (
                period.monthly_fee
                if (local_dt.month == 1 and local_dt.day == 1 and local_dt.hour == 0)
                else 0.0
            )
        return (
            period.monthly_fee
            if (local_dt.day == 1 and local_dt.hour == 0)
            else 0.0
        )

    if period.billing_cycle == BILLING_CYCLE_DAILY:
        hours = hours_in_local_day(local_dt.date(), str(tz), tz)
    elif period.billing_cycle == BILLING_CYCLE_YEARLY:
        hours = hours_in_local_year(local_dt.year, str(tz), tz)
    else:
        hours = hours_in_local_month(local_dt.year, local_dt.month, str(tz), tz)
    return period.monthly_fee / hours
