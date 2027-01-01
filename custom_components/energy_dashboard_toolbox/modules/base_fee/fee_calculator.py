"""Base-fee calculation and recorder backfill helpers (DST- and leap-year-aware)."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone, tzinfo
from functools import lru_cache, partial
import logging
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
    TABLE_SHORT_TERM,
    TABLE_STATISTICS,
)
from ...core.models import BackupEntry
from ...core.recorder_io import (
    async_load_rows_from_ts,
    async_load_statistic_rows_map,
    async_shift_sums_only,
    async_verify_statistic_rows,
    async_wait_recorder_done,
    build_statistic_metadata,
)

_LOGGER = logging.getLogger(__name__)

EPOCH = datetime(2000, 1, 1, tzinfo=timezone.utc)
ROUND_DIGITS = 6


class BaseFeeError(Exception):
    """Raised when a base fee calculation or backfill cannot be performed."""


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
        """Create from stored config dict."""
        end = data.get(CONF_PERIOD_END)
        return cls(
            start=date.fromisoformat(str(data[CONF_PERIOD_START])),
            end=date.fromisoformat(str(end)) if end else None,
            monthly_fee=float(data[CONF_PERIOD_FEE]),
            billing_cycle=str(data.get(CONF_PERIOD_CYCLE, BILLING_CYCLE_MONTHLY)),
        )

    def overlaps(self, other: FeePeriod) -> bool:
        """Return True if both periods share at least one day."""
        self_end = self.end or date.max
        other_end = other.end or date.max
        return self.start <= other_end and other.start <= self_end


@dataclass(slots=True)
class BaseFeeResult:
    """Result of a dry-run or applied base fee backfill run."""

    dry_run: bool
    cost_statistic: str
    start: datetime
    cutoff: datetime
    executed_at: datetime
    unit: str | None = None
    hours: int = 0
    hours_without_fee: int = 0
    cost: float = 0.0
    previous_sum_before_cutoff: float = 0.0
    adjustment: float = 0.0
    rows_after_cutoff: bool = False
    new_total: float = 0.0
    backup_entries: list[BackupEntry] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable summary."""
        return {
            "dry_run": self.dry_run,
            "cost_statistic": self.cost_statistic,
            "start": self.start.isoformat(),
            "cutoff": self.cutoff.isoformat(),
            "executed_at": self.executed_at.isoformat(),
            "unit": self.unit,
            "hours": self.hours,
            "hours_without_fee": self.hours_without_fee,
            "cost": round(self.cost, 2),
            "previous_sum_before_cutoff": round(self.previous_sum_before_cutoff, 2),
            "adjustment": round(self.adjustment, 2),
            "rows_after_cutoff": self.rows_after_cutoff,
            "new_total": round(self.new_total, ROUND_DIGITS),
        }


def floor_to_hour(dt: datetime) -> datetime:
    """Normalize a datetime to UTC on the full hour."""
    return dt.astimezone(timezone.utc).replace(minute=0, second=0, microsecond=0)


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


def validate_periods(periods: list[FeePeriod]) -> str | None:
    """Return an error string if periods are empty, inverted, or overlapping."""
    if not periods:
        return "At least one fee period is required."
    for idx, p in enumerate(periods):
        if p.monthly_fee < 0:
            return "Fee amount must not be negative."
        if p.end is not None and p.end < p.start:
            return f"Period end ({p.end}) must not be before start ({p.start})."
        for other in periods[idx + 1 :]:
            if p.overlaps(other):
                return (
                    f"Overlapping fee periods: {p.start}..{p.end or 'open'} "
                    f"and {other.start}..{other.end or 'open'}."
                )
    return None


def _build_cost_metadata(
    statistic_id: str,
    unit: str,
    existing_meta: dict[str, Any] | None = None,
):
    """Build HA-version-compatible StatisticMetaData for a recorder cost sensor."""
    return build_statistic_metadata(
        statistic_id=statistic_id,
        unit_of_measurement=unit,
        existing_meta=existing_meta,
        has_sum=True,
    )


async def _async_sums(
    hass,
    statistic_id: str,
    start: datetime,
    end: datetime,
) -> list[tuple[datetime, float]]:
    """Return sorted (hour_start_utc, sum) tuples from recorder statistics."""
    from homeassistant.components.recorder import get_instance
    from homeassistant.components.recorder.statistics import statistics_during_period
    from homeassistant.util import dt as dt_util

    instance = get_instance(hass)
    stats = await instance.async_add_executor_job(
        statistics_during_period,
        hass,
        start,
        end,
        {statistic_id},
        "hour",
        None,
        {"sum"},
    )
    rows = stats.get(statistic_id, [])
    result: list[tuple[datetime, float]] = []
    for row in rows:
        raw_start = row["start"]
        row_dt = (
            dt_util.utc_from_timestamp(raw_start)
            if isinstance(raw_start, (int, float))
            else dt_util.as_utc(raw_start)
        )
        value = row.get("sum")
        if value is not None:
            result.append((row_dt, float(value)))
    result.sort(key=lambda item: item[0])
    return result


async def async_backfill_base_fee(
    hass,
    *,
    cost_statistic: str,
    start: datetime,
    cutoff: datetime,
    periods: list[FeePeriod],
    dry_run: bool,
    booking_mode: str = BOOKING_MODE_PRO_RATA,
    before_write: Any = None,
) -> BaseFeeResult:
    """Calculate and (unless dry_run) write historic hourly base fee statistics."""
    from homeassistant.components.recorder import get_instance
    from homeassistant.components.recorder.statistics import (
        async_import_statistics,
        get_metadata,
    )
    from homeassistant.util import dt as dt_util

    start_bound = floor_to_hour(start)
    cutoff_bound = floor_to_hour(cutoff)
    if cutoff_bound > dt_util.utcnow():
        raise BaseFeeError("End time must not be in the future.")
    if start_bound >= cutoff_bound:
        raise BaseFeeError("Start date must be before the cutoff.")

    tz = dt_util.get_default_time_zone()
    unit = hass.config.currency or "EUR"
    instance = get_instance(hass)
    meta_map = await instance.async_add_executor_job(
        partial(get_metadata, hass, statistic_ids={cost_statistic})
    )
    existing_meta = dict(meta_map[cost_statistic][1]) if cost_statistic in meta_map else None
    resolved_unit = (existing_meta.get("unit_of_measurement") if existing_meta else None) or unit
    cost_meta = _build_cost_metadata(cost_statistic, resolved_unit, existing_meta=existing_meta)

    result = BaseFeeResult(
        dry_run=dry_run,
        cost_statistic=cost_statistic,
        start=start_bound,
        cutoff=cutoff_bound,
        executed_at=dt_util.utcnow(),
        unit=resolved_unit,
    )

    initial_sum = 0.0
    pre_cost = await _async_sums(hass, cost_statistic, EPOCH, start_bound)
    if pre_cost:
        initial_sum = pre_cost[-1][1]

    cumulative = initial_sum
    new_sums: dict[datetime, float] = {}
    cursor = start_bound
    while cursor < cutoff_bound:
        fee = hourly_fee_for(cursor, periods, tz, booking_mode)
        if fee is None:
            result.hours_without_fee += 1
        else:
            cumulative += fee
        result.hours += 1
        new_sums[cursor] = round(cumulative, ROUND_DIGITS)
        cursor += timedelta(hours=1)

    result.cost = cumulative - initial_sum
    result.new_total = round(cumulative, ROUND_DIGITS)

    existing_in_window = await _async_sums(hass, cost_statistic, start_bound, cutoff_bound)
    result.previous_sum_before_cutoff = (
        existing_in_window[-1][1] if existing_in_window else initial_sum
    )

    after = await _async_sums(
        hass, cost_statistic, cutoff_bound, dt_util.utcnow() + timedelta(hours=1)
    )
    result.rows_after_cutoff = bool(after)
    result.adjustment = round(cumulative - result.previous_sum_before_cutoff, ROUND_DIGITS)

    if dry_run:
        return result

    if result.hours_without_fee > 0:
        raise BaseFeeError(
            f"{result.hours_without_fee} hours before {cutoff_bound.isoformat()} have no "
            "base fee period configured."
        )

    # Snapshot pre-write rows across BOTH `statistics` (pre- & post-cutoff)
    # and `statistics_short_term` (post-cutoff, even when no hourly row exists yet).
    pre_rows: list[tuple[datetime, float]] = sorted(new_sums.items())
    pre_timestamps = [dt.timestamp() for dt, _ in pre_rows]
    existing_pre = await async_load_statistic_rows_map(
        hass,
        statistic_id=cost_statistic,
        start_timestamps=pre_timestamps,
        table=TABLE_STATISTICS,
    )
    post_lt_rows = (
        await async_load_rows_from_ts(
            hass,
            statistic_id=cost_statistic,
            start_ts=cutoff_bound.timestamp(),
            table=TABLE_STATISTICS,
        )
        if abs(result.adjustment) > 1e-9
        else []
    )
    post_st_rows = (
        await async_load_rows_from_ts(
            hass,
            statistic_id=cost_statistic,
            start_ts=cutoff_bound.timestamp(),
            table=TABLE_SHORT_TERM,
        )
        if abs(result.adjustment) > 1e-9
        else []
    )
    result.rows_after_cutoff = bool(post_lt_rows or post_st_rows)

    # Preserve existing `state` values on overwritten pre-cutoff rows.
    statistics: list[dict[str, Any]] = []
    backup_entries: list[BackupEntry] = []
    for row_start, value in pre_rows:
        ts = row_start.timestamp()
        if ts in existing_pre:
            old_state, old_sum = existing_pre[ts]
            keep_state = old_state if old_state is not None else value
            statistics.append({"start": row_start, "sum": value, "state": keep_state})
            backup_entries.append(
                BackupEntry(
                    statistic_id=cost_statistic,
                    table=TABLE_STATISTICS,
                    unit_of_measurement=resolved_unit,
                    start_ts=ts,
                    old_state=old_state,
                    new_state=keep_state,
                    old_sum=old_sum,
                    applied_adjustment=0.0,
                    state_updated=False,
                    action="overwrite",
                    new_sum=value,
                )
            )
        else:
            statistics.append({"start": row_start, "sum": value, "state": value})
            backup_entries.append(
                BackupEntry(
                    statistic_id=cost_statistic,
                    table=TABLE_STATISTICS,
                    unit_of_measurement=resolved_unit,
                    start_ts=ts,
                    old_state=None,
                    new_state=value,
                    old_sum=None,
                    applied_adjustment=0.0,
                    state_updated=False,
                    action="insert",
                    new_sum=value,
                )
            )

    adj_recorded = False
    for table_name, rows_list in (
        (TABLE_STATISTICS, post_lt_rows),
        (TABLE_SHORT_TERM, post_st_rows),
    ):
        for ts, old_state, old_sum in rows_list:
            if old_sum is None:
                continue
            new_sum = round(old_sum + result.adjustment, ROUND_DIGITS)
            apply_adj = 0.0
            if not adj_recorded:
                apply_adj = result.adjustment
                adj_recorded = True
            backup_entries.append(
                BackupEntry(
                    statistic_id=cost_statistic,
                    table=table_name,
                    unit_of_measurement=resolved_unit,
                    start_ts=ts,
                    old_state=old_state,
                    new_state=old_state,
                    old_sum=old_sum,
                    applied_adjustment=apply_adj,
                    state_updated=False,
                    action="overwrite",
                    new_sum=new_sum,
                )
            )

    # Persist write-ahead `pending` backup BEFORE any Recorder write!
    if before_write is not None and backup_entries:
        await before_write(backup_entries)

    async_import_statistics(hass, cost_meta, statistics)
    await async_wait_recorder_done(hass)

    # Shift ONLY `sum` on the EXACT backed-up post-cutoff timestamps in BOTH tables
    # (preserving `state`, never shifting concurrently added unbacked rows).
    post_lt_expected = [
        (ts, old_state, round(old_sum + result.adjustment, ROUND_DIGITS))
        for ts, old_state, old_sum in post_lt_rows
        if old_sum is not None
    ]
    post_st_expected = [
        (ts, old_state, round(old_sum + result.adjustment, ROUND_DIGITS))
        for ts, old_state, old_sum in post_st_rows
        if old_sum is not None
    ]
    if abs(result.adjustment) > 1e-9:
        if post_lt_expected:
            await async_shift_sums_only(
                hass,
                statistic_id=cost_statistic,
                adjustment=result.adjustment,
                target_timestamps=[ts for ts, _, _ in post_lt_expected],
                table=TABLE_STATISTICS,
            )
        if post_st_expected:
            await async_shift_sums_only(
                hass,
                statistic_id=cost_statistic,
                adjustment=result.adjustment,
                target_timestamps=[ts for ts, _, _ in post_st_expected],
                table=TABLE_SHORT_TERM,
            )

    # Verify committed (state, sum) values in SQLite via polling readback.
    pre_expected = [
        (e.start_ts, e.new_state, e.new_sum)
        for e in backup_entries
        if e.table == TABLE_STATISTICS and e.start_ts < cutoff_bound.timestamp()
    ]
    if pre_expected:
        ok, mismatches, _ = await async_verify_statistic_rows(
            hass,
            statistic_id=cost_statistic,
            expected_rows=pre_expected,
            table=TABLE_STATISTICS,
        )
        if not ok:
            raise BaseFeeError(
                f"Recorder verification failed for {cost_statistic}: {len(mismatches)} mismatch(es)."
            )
    if post_lt_expected:
        ok, mismatches, _ = await async_verify_statistic_rows(
            hass,
            statistic_id=cost_statistic,
            expected_rows=post_lt_expected,
            table=TABLE_STATISTICS,
        )
        if not ok:
            raise BaseFeeError(
                f"Recorder post-cutoff verification failed for {cost_statistic}: {len(mismatches)} mismatch(es)."
            )
    if post_st_expected:
        ok, mismatches, _ = await async_verify_statistic_rows(
            hass,
            statistic_id=cost_statistic,
            expected_rows=post_st_expected,
            table=TABLE_SHORT_TERM,
        )
        if not ok:
            raise BaseFeeError(
                f"Recorder short-term verification failed for {cost_statistic}: {len(mismatches)} mismatch(es)."
            )

    result.backup_entries = backup_entries

    _LOGGER.info(
        "Base fee backfill wrote %s hours (%.2f %s) into %s (adjustment %.2f, short_term=%s)",
        len(statistics),
        result.cost,
        resolved_unit,
        cost_statistic,
        result.adjustment,
        len(post_st_rows),
    )
    return result
