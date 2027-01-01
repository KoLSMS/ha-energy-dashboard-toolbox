"""Historic cost backfill calculator (pure math + Home Assistant recorder I/O)."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from functools import partial
from typing import Any

from ...const import TABLE_SHORT_TERM, TABLE_STATISTICS
from ...core.models import BackupEntry
from ...core.recorder_io import (
    async_load_rows_from_ts,
    async_load_statistic_rows_map,
    async_shift_sums_only,
    async_verify_statistic_rows,
    async_wait_recorder_done,
    build_statistic_metadata,
)
from .periods import PricePeriod

ROUND_DIGITS = 6


class CostBackfillError(Exception):
    """Raised when a historic cost backfill cannot be validated or executed."""


@dataclass(slots=True)
class MonthlyBreakdownRow:
    """Preview/result metrics for a single YYYY-MM calendar month."""

    month: str
    hours: int = 0
    hours_without_price: int = 0
    energy: float = 0.0
    old_cost: float = 0.0
    new_cost: float = 0.0

    @property
    def diff(self) -> float:
        return self.new_cost - self.old_cost

    def as_dict(self) -> dict[str, Any]:
        return {
            "month": self.month,
            "hours": self.hours,
            "hours_without_price": self.hours_without_price,
            "energy": round(self.energy, 3),
            "old_cost": round(self.old_cost, 2),
            "new_cost": round(self.new_cost, 2),
            "diff": round(self.diff, 2),
        }


@dataclass(slots=True)
class CostBackfillResult:
    """Result of a simulated or applied historic cost calculation."""

    dry_run: bool
    source_statistic: str
    cost_statistic: str
    cutoff: datetime
    executed_at: datetime
    start: datetime | None = None
    unit: str | None = None
    currency: str | None = None
    hours: int = 0
    hours_without_price: int = 0
    energy: float = 0.0
    old_cost: float = 0.0
    new_cost: float = 0.0
    previous_sum_before_cutoff: float = 0.0
    adjustment: float = 0.0
    rows_to_write: list[tuple[datetime, float]] = field(default_factory=list)
    monthly: list[MonthlyBreakdownRow] = field(default_factory=list)
    selected_months: list[str] | None = None
    backup_entries: list[BackupEntry] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "dry_run": self.dry_run,
            "source_statistic": self.source_statistic,
            "cost_statistic": self.cost_statistic,
            "start": self.start.isoformat() if self.start else None,
            "cutoff": self.cutoff.isoformat(),
            "executed_at": self.executed_at.isoformat(),
            "unit": self.unit,
            "currency": self.currency,
            "hours": self.hours,
            "hours_without_price": self.hours_without_price,
            "energy": round(self.energy, 3),
            "old_cost": round(self.old_cost, 2),
            "new_cost": round(self.new_cost, 2),
            "previous_sum_before_cutoff": round(self.previous_sum_before_cutoff, 2),
            "adjustment": round(self.adjustment, 2),
            "selected_months": self.selected_months,
            "monthly": [m.as_dict() for m in self.monthly],
        }


def find_uncovered_ranges(
    first_date: date, last_date: date, periods: list[PricePeriod]
) -> list[tuple[date, date]]:
    """Return sorted (start, end) date gaps between first_date and last_date."""
    if first_date > last_date:
        return []
    gaps: list[tuple[date, date]] = []
    cursor = first_date
    for period in sorted(periods, key=lambda p: p.start):
        p_end = period.end or date.max
        if p_end < cursor:
            continue
        if period.start > last_date:
            break
        if period.start > cursor:
            gaps.append((cursor, min(period.start - timedelta(days=1), last_date)))
        if p_end >= last_date:
            cursor = last_date + timedelta(days=1)
            break
        cursor = p_end + timedelta(days=1)
    if cursor <= last_date:
        gaps.append((cursor, last_date))
    return gaps


def validate_price_periods(periods: list[PricePeriod]) -> None:
    """Validate sorted/unsorted price periods for overlaps and invalid values."""
    if not periods:
        raise CostBackfillError("At least one price period is required.")
    ordered = sorted(periods, key=lambda p: p.start)
    for idx, p in enumerate(ordered):
        if p.end is not None and p.end < p.start:
            raise CostBackfillError(
                f"Period end ({p.end.isoformat()}) cannot be before start ({p.start.isoformat()})."
            )
        if p.price < 0:
            raise CostBackfillError("Price cannot be negative.")
        if p.off_peak_price is not None and p.off_peak_price < 0:
            raise CostBackfillError("Off-peak price cannot be negative.")
        if idx > 0:
            prev = ordered[idx - 1]
            prev_end = prev.end or date.max
            if p.start <= prev_end:
                raise CostBackfillError(
                    f"Overlapping price periods: {prev.start.isoformat()} and {p.start.isoformat()}."
                )


def _price_for_local_dt(
    local_dt: datetime, periods: Iterable[PricePeriod]
) -> tuple[float | None, bool]:
    day = local_dt.date()
    for p in periods:
        if p.covers(day):
            return p.price_for_hour(local_dt)
    return None, False


def compute_cost_backfill(
    *,
    source_statistic: str,
    cost_statistic: str,
    energy_sums: list[tuple[datetime, float]],
    existing_cost_sums: list[tuple[datetime, float]],
    periods: list[PricePeriod],
    cutoff: datetime,
    to_local: Any,
    dry_run: bool = True,
    start_bound: datetime | None = None,
    selected_months: set[str] | None = None,
    unit: str | None = None,
    currency: str | None = None,
    executed_at: datetime | None = None,
) -> CostBackfillResult:
    """Compute hourly historic cost sums and monthly breakdown purely in memory."""
    validate_price_periods(periods)
    now_dt = executed_at or cutoff
    ordered_energy = sorted(energy_sums, key=lambda r: r[0])
    ordered_cost = sorted(existing_cost_sums, key=lambda r: r[0])

    # Build map of existing cost delta per UTC hour
    cost_deltas: dict[datetime, float] = {}
    prev_cost_sum: float | None = None
    last_cost_before_cutoff = 0.0
    for ts, val in ordered_cost:
        if prev_cost_sum is not None:
            cost_deltas[ts] = val - prev_cost_sum
        prev_cost_sum = val
        if ts < cutoff:
            last_cost_before_cutoff = val

    monthly_map: dict[str, MonthlyBreakdownRow] = defaultdict(lambda: MonthlyBreakdownRow(month=""))
    running_sum = 0.0
    total_hours = 0
    missing_hours = 0
    total_energy = 0.0
    total_old_cost = 0.0
    total_new_cost = 0.0
    first_hour: datetime | None = None
    rows_to_write: list[tuple[datetime, float]] = []

    prev_energy_sum: float | None = None
    for ts, sum_val in ordered_energy:
        if prev_energy_sum is None:
            prev_energy_sum = sum_val
            continue
        delta = sum_val - prev_energy_sum
        prev_energy_sum = sum_val
        if ts >= cutoff:
            continue
        # Ignore negative energy deltas from uncleaned meter resets
        if delta < 0:
            delta = 0.0

        local_dt = to_local(ts)
        month_key = f"{local_dt.year:04d}-{local_dt.month:02d}"
        old_delta = cost_deltas.get(ts, 0.0)
        in_range = start_bound is None or ts >= start_bound
        is_selected = in_range and (selected_months is None or month_key in selected_months)

        price, _is_off_peak = _price_for_local_dt(local_dt, periods)
        row = monthly_map[month_key]
        if not row.month:
            row.month = month_key

        if is_selected and price is None:
            row.hours_without_price += 1
            missing_hours += 1
            effective_delta = old_delta
        elif is_selected and price is not None:
            effective_delta = delta * price
            row.hours += 1
            row.energy += delta
            row.old_cost += old_delta
            row.new_cost += effective_delta
            total_hours += 1
            total_energy += delta
            total_old_cost += old_delta
            total_new_cost += effective_delta
            if first_hour is None:
                first_hour = ts
        else:
            # Month not selected: keep existing cost delta unchanged
            effective_delta = old_delta

        running_sum = round(running_sum + effective_delta, ROUND_DIGITS)
        rows_to_write.append((ts, running_sum))

    adjustment = running_sum - last_cost_before_cutoff
    monthly_rows = sorted(monthly_map.values(), key=lambda r: r.month)

    return CostBackfillResult(
        dry_run=dry_run,
        source_statistic=source_statistic,
        cost_statistic=cost_statistic,
        start=first_hour,
        cutoff=cutoff,
        executed_at=now_dt,
        unit=unit,
        currency=currency,
        hours=total_hours,
        hours_without_price=missing_hours,
        energy=total_energy,
        old_cost=total_old_cost,
        new_cost=total_new_cost,
        previous_sum_before_cutoff=last_cost_before_cutoff,
        adjustment=adjustment,
        rows_to_write=rows_to_write,
        monthly=monthly_rows,
        selected_months=sorted(selected_months) if selected_months is not None else None,
    )


async def async_detect_statistic_range(
    hass: Any,
    source_statistic: str,
    cost_statistic: str,
) -> dict[str, Any]:
    """Detect earliest consumption and cost hours to guide backfill vs. fix mode."""
    from homeassistant.components.recorder import get_instance
    from homeassistant.components.recorder.statistics import statistics_during_period
    from homeassistant.util import dt as dt_util

    epoch = datetime(2000, 1, 1, tzinfo=dt_util.UTC)
    now = dt_util.utcnow()

    def _to_dt(value: float | datetime) -> datetime:
        if isinstance(value, datetime):
            return dt_util.as_utc(value)
        return dt_util.utc_from_timestamp(value)

    async def _find_first(stat_id: str) -> datetime | None:
        if not stat_id:
            return None
        monthly = await get_instance(hass).async_add_executor_job(
            statistics_during_period,
            hass,
            epoch,
            now,
            {stat_id},
            "month",
            None,
            {"sum"},
        )
        m_rows = [r for r in monthly.get(stat_id, []) if r.get("sum") is not None]
        if not m_rows:
            return None
        m_start = _to_dt(m_rows[0]["start"])
        hourly = await get_instance(hass).async_add_executor_job(
            statistics_during_period,
            hass,
            m_start - timedelta(days=1),
            m_start + timedelta(days=33),
            {stat_id},
            "hour",
            None,
            {"sum"},
        )
        h_rows = [r for r in hourly.get(stat_id, []) if r.get("sum") is not None]
        return _to_dt(h_rows[0]["start"]) if h_rows else m_start

    first_source = await _find_first(source_statistic)
    first_cost = await _find_first(cost_statistic)
    if first_source is not None and first_cost is not None and first_source >= first_cost:
        recommended = "fix"
    else:
        recommended = "backfill"

    return {
        "first_source": first_source.isoformat() if first_source else None,
        "first_cost": first_cost.isoformat() if first_cost else None,
        "recommended_mode": recommended,
    }


async def async_backfill_historic_costs(
    hass: Any,
    *,
    source_statistic: str,
    cost_statistic: str,
    periods: list[PricePeriod],
    cutoff: datetime,
    start_bound: datetime | None = None,
    dry_run: bool = True,
    selected_months: set[str] | None = None,
    before_write: Any = None,
) -> CostBackfillResult:
    """Load HA recorder statistics, compute historic costs, and optionally write them."""
    from homeassistant.components.recorder import get_instance
    from homeassistant.components.recorder.models import StatisticData
    from homeassistant.components.recorder.statistics import (
        async_add_external_statistics,
        async_import_statistics,
        get_metadata,
        statistics_during_period,
    )
    from homeassistant.util import dt as dt_util

    validate_price_periods(periods)
    earliest = min(p.start for p in periods)
    start_dt = (
        dt_util.as_utc(start_bound)
        if start_bound is not None
        else dt_util.start_of_local_day(datetime(earliest.year, earliest.month, earliest.day))
    )
    # Fetch one extra hour before start_dt so the very first hour inside range has a delta
    fetch_start = dt_util.as_utc(start_dt) - timedelta(hours=1)
    cutoff_utc = dt_util.as_utc(cutoff).replace(minute=0, second=0, microsecond=0)
    start_utc = dt_util.as_utc(start_bound).replace(minute=0, second=0, microsecond=0) if start_bound else None
    now_utc = dt_util.utcnow()

    def _to_dt(value: float | datetime) -> datetime:
        if isinstance(value, datetime):
            return dt_util.as_utc(value)
        return dt_util.utc_from_timestamp(value)

    async def _fetch_sums(stat_id: str, end_dt: datetime) -> list[tuple[datetime, float]]:
        stats = await get_instance(hass).async_add_executor_job(
            statistics_during_period,
            hass,
            fetch_start,
            end_dt,
            {stat_id},
            "hour",
            None,
            {"sum"},
        )
        out: list[tuple[datetime, float]] = []
        for row in stats.get(stat_id, []):
            if (val := row.get("sum")) is not None:
                out.append((_to_dt(row["start"]), float(val)))
        return out

    energy_sums = await _fetch_sums(source_statistic, cutoff_utc)
    if not energy_sums:
        raise CostBackfillError(f"No hourly statistics found for '{source_statistic}'.")

    # Fetch cost sums past cutoff so existing rows can be shifted continuously
    existing_all_cost = await _fetch_sums(cost_statistic, now_utc + timedelta(hours=2))
    existing_before = [(ts, s) for ts, s in existing_all_cost if ts < cutoff_utc]
    existing_after = [(ts, s) for ts, s in existing_all_cost if ts >= cutoff_utc]

    meta_map = await get_instance(hass).async_add_executor_job(
        partial(get_metadata, hass, statistic_ids={source_statistic, cost_statistic})
    )
    src_unit = meta_map[source_statistic][1].get("unit_of_measurement") if source_statistic in meta_map else None
    cost_meta = dict(meta_map[cost_statistic][1]) if cost_statistic in meta_map else None
    currency = (
        (cost_meta.get("unit_of_measurement") if cost_meta else None)
        or hass.config.currency
        or "EUR"
    )

    result = compute_cost_backfill(
        source_statistic=source_statistic,
        cost_statistic=cost_statistic,
        energy_sums=energy_sums,
        existing_cost_sums=existing_before,
        periods=periods,
        cutoff=cutoff_utc,
        to_local=dt_util.as_local,
        dry_run=dry_run,
        start_bound=start_utc,
        selected_months=selected_months,
        unit=src_unit,
        currency=currency,
        executed_at=now_utc,
    )

    if dry_run:
        return result
    if result.hours_without_price > 0:
        raise CostBackfillError(
            f"{result.hours_without_price} hour(s) are not covered by any price period."
        )

    if not result.rows_to_write and abs(result.adjustment) <= 1e-9:
        return result

    is_external = ":" in cost_statistic
    metadata = build_statistic_metadata(
        statistic_id=cost_statistic,
        unit_of_measurement=currency,
        existing_meta=cost_meta,
        has_sum=True,
    )

    pre_timestamps = [ts.timestamp() for ts, _ in result.rows_to_write]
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
            start_ts=cutoff_utc.timestamp(),
            table=TABLE_STATISTICS,
        )
        if abs(result.adjustment) > 1e-9
        else []
    )
    post_st_rows = (
        await async_load_rows_from_ts(
            hass,
            statistic_id=cost_statistic,
            start_ts=cutoff_utc.timestamp(),
            table=TABLE_SHORT_TERM,
        )
        if abs(result.adjustment) > 1e-9
        else []
    )

    stat_rows: list[StatisticData] = []
    backup_entries: list[BackupEntry] = []
    for row_start, new_val in result.rows_to_write:
        ts = row_start.timestamp()
        if ts in existing_pre:
            old_state, old_sum = existing_pre[ts]
            keep_state = old_state if old_state is not None else new_val
            stat_rows.append(StatisticData(start=row_start, sum=new_val, state=keep_state))
            backup_entries.append(
                BackupEntry(
                    statistic_id=cost_statistic,
                    table=TABLE_STATISTICS,
                    unit_of_measurement=currency,
                    start_ts=ts,
                    old_state=old_state,
                    new_state=keep_state,
                    old_sum=old_sum,
                    applied_adjustment=0.0,
                    state_updated=False,
                    action="overwrite",
                    new_sum=new_val,
                )
            )
        else:
            stat_rows.append(StatisticData(start=row_start, sum=new_val, state=new_val))
            backup_entries.append(
                BackupEntry(
                    statistic_id=cost_statistic,
                    table=TABLE_STATISTICS,
                    unit_of_measurement=currency,
                    start_ts=ts,
                    old_state=None,
                    new_state=new_val,
                    old_sum=None,
                    applied_adjustment=0.0,
                    state_updated=False,
                    action="insert",
                    new_sum=new_val,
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
                    unit_of_measurement=currency,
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

    if not backup_entries:
        return result

    # Persist write-ahead `pending` backup BEFORE any Recorder write!
    if before_write is not None:
        await before_write(backup_entries)

    if stat_rows:
        if is_external:
            async_add_external_statistics(hass, metadata, stat_rows)
        else:
            async_import_statistics(hass, metadata, stat_rows)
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
        if e.table == TABLE_STATISTICS and e.start_ts < cutoff_utc.timestamp()
    ]
    if pre_expected:
        ok, mismatches, _ = await async_verify_statistic_rows(
            hass,
            statistic_id=cost_statistic,
            expected_rows=pre_expected,
            table=TABLE_STATISTICS,
        )
        if not ok:
            raise CostBackfillError(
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
            raise CostBackfillError(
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
            raise CostBackfillError(
                f"Recorder short-term verification failed for {cost_statistic}: {len(mismatches)} mismatch(es)."
            )

    result.backup_entries = backup_entries
    return result
