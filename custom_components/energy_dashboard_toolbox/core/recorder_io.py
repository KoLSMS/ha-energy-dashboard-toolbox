"""Safe recorder database access for Long-Term Statistics."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import logging
from typing import Any

from homeassistant.components.recorder import get_instance
from homeassistant.components.recorder.db_schema import (
    Statistics,
    StatisticsMeta,
    StatisticsShortTerm,
)
from homeassistant.components.recorder.util import session_scope
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from ..const import TABLE_SHORT_TERM, TABLE_STATISTICS
from .models import StatPoint

_LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class StatisticSeries:
    """Loaded statistic metadata and ordered points."""

    statistic_id: str
    unit_of_measurement: str | None
    has_sum: bool
    points: list[StatPoint]


def _model_for_table(table: str):
    return StatisticsShortTerm if table == TABLE_SHORT_TERM else Statistics


async def async_list_sum_statistics(hass: HomeAssistant) -> dict[str, str | None]:
    """Return mapping {statistic_id: unit_of_measurement} for all has_sum statistics."""
    instance = get_instance(hass)

    def _query() -> dict[str, str | None]:
        with session_scope(hass=hass, read_only=True) as session:
            rows = (
                session.query(
                    StatisticsMeta.statistic_id,
                    StatisticsMeta.unit_of_measurement,
                )
                .filter(StatisticsMeta.has_sum.is_(True))
                .all()
            )
            return {str(row[0]): row[1] for row in rows}

    return await instance.async_add_executor_job(_query)


async def async_load_statistics_series(
    hass: HomeAssistant,
    statistic_ids: list[str],
    *,
    start_time: datetime | None = None,
    end_time: datetime | None = None,
    table: str = TABLE_STATISTICS,
) -> dict[str, StatisticSeries]:
    """Load ordered StatPoint series for the requested statistic_ids."""
    if not statistic_ids:
        return {}

    instance = get_instance(hass)
    stat_model = _model_for_table(table)
    start_ts = dt_util.as_utc(start_time).timestamp() if start_time is not None else None
    end_ts = dt_util.as_utc(end_time).timestamp() if end_time is not None else None

    def _query() -> dict[str, StatisticSeries]:
        result: dict[str, StatisticSeries] = {}
        with session_scope(hass=hass, read_only=True) as session:
            meta_rows = (
                session.query(
                    StatisticsMeta.id,
                    StatisticsMeta.statistic_id,
                    StatisticsMeta.unit_of_measurement,
                    StatisticsMeta.has_sum,
                )
                .filter(StatisticsMeta.statistic_id.in_(statistic_ids))
                .all()
            )
            if not meta_rows:
                return result

            meta_by_id = {
                int(row[0]): (str(row[1]), row[2], bool(row[3])) for row in meta_rows
            }
            query = session.query(
                stat_model.metadata_id,
                stat_model.start_ts,
                stat_model.state,
                stat_model.sum,
            ).filter(stat_model.metadata_id.in_(list(meta_by_id.keys())))

            if start_ts is not None:
                query = query.filter(stat_model.start_ts >= start_ts)
            if end_ts is not None:
                query = query.filter(stat_model.start_ts <= end_ts)

            query = query.order_by(stat_model.metadata_id.asc(), stat_model.start_ts.asc())

            points_by_stat: dict[str, list[StatPoint]] = {
                info[0]: [] for info in meta_by_id.values()
            }
            for metadata_id, row_ts, state, total_sum in query.all():
                stat_id = meta_by_id[int(metadata_id)][0]
                points_by_stat[stat_id].append(
                    StatPoint(
                        start_ts=float(row_ts),
                        state=float(state) if state is not None else None,
                        sum=float(total_sum) if total_sum is not None else None,
                    )
                )

            for stat_id, unit, has_sum in meta_by_id.values():
                result[stat_id] = StatisticSeries(
                    statistic_id=stat_id,
                    unit_of_measurement=unit,
                    has_sum=has_sum,
                    points=points_by_stat.get(stat_id, []),
                )
        return result

    return await instance.async_add_executor_job(_query)


def apply_sum_adjustment(
    hass: HomeAssistant,
    *,
    statistic_id: str,
    start_ts: float,
    adjustment: float,
    unit_of_measurement: str | None,
) -> None:
    """Propagate a cumulative sum adjustment via Home Assistant's recorder API."""
    start_dt = datetime.fromtimestamp(start_ts, tz=timezone.utc)
    get_instance(hass).async_adjust_statistics(
        statistic_id=statistic_id,
        start_time=start_dt,
        sum_adjustment=adjustment,
        adjustment_unit=unit_of_measurement,
    )


async def async_update_statistic_state(
    hass: HomeAssistant,
    *,
    statistic_id: str,
    start_ts: float,
    new_state: float | None,
    table: str = TABLE_STATISTICS,
) -> int:
    """Update the `state` column of a single statistic row by statistic_id and start_ts."""
    instance = get_instance(hass)
    stat_model = _model_for_table(table)

    def _update() -> int:
        with session_scope(hass=hass) as session:
            meta = (
                session.query(StatisticsMeta.id)
                .filter(StatisticsMeta.statistic_id == statistic_id)
                .one_or_none()
            )
            if meta is None:
                _LOGGER.warning("Statistic metadata not found for %s", statistic_id)
                return 0
            metadata_id = int(meta[0])
            updated = (
                session.query(stat_model)
                .filter(
                    stat_model.metadata_id == metadata_id,
                    stat_model.start_ts == start_ts,
                )
                .update({stat_model.state: new_state}, synchronize_session=False)
            )
            return int(updated or 0)

    return await instance.async_add_executor_job(_update)


def build_statistic_metadata(
    *,
    statistic_id: str,
    unit_of_measurement: str | None,
    existing_meta: dict[str, Any] | None = None,
    name: str | None = None,
    source: str | None = None,
    has_sum: bool = True,
) -> Any:
    """Build HA-version-compatible StatisticMetaData including unit_class & mean_type."""
    from homeassistant.components.recorder.models import StatisticMetaData

    is_external = ":" in statistic_id
    existing = dict(existing_meta or {})
    resolved_source = str(
        source
        or existing.get("source")
        or (statistic_id.split(":", 1)[0] if is_external else "recorder")
    )
    resolved_name = name if name is not None else existing.get("name")
    unit_class = existing.get("unit_class", None)

    kwargs: dict[str, Any] = {
        "has_sum": has_sum,
        "name": resolved_name,
        "source": resolved_source,
        "statistic_id": statistic_id,
        "unit_class": unit_class,
        "unit_of_measurement": unit_of_measurement,
    }
    try:
        from homeassistant.components.recorder.models import StatisticMeanType

        raw_mean_type = existing.get("mean_type")
        if raw_mean_type is not None:
            kwargs["mean_type"] = StatisticMeanType(raw_mean_type)
        else:
            kwargs["mean_type"] = StatisticMeanType.NONE
    except (ImportError, ValueError):
        # Fallback only for very old HA versions lacking StatisticMeanType.
        kwargs["has_mean"] = bool(existing.get("has_mean", False))

    return StatisticMetaData(**kwargs)


async def async_wait_recorder_done(hass: HomeAssistant, *, timeout: float = 10.0) -> None:
    """Wait until queued recorder writes complete (bounded so readback loops cannot hang)."""
    import asyncio

    instance = get_instance(hass)
    try:
        if hasattr(instance, "async_block_till_done"):
            await asyncio.wait_for(instance.async_block_till_done(), timeout=timeout)
        elif hasattr(instance, "block_till_done"):  # pragma: no cover
            await asyncio.wait_for(
                hass.async_add_executor_job(instance.block_till_done),
                timeout=timeout,
            )
    except TimeoutError:
        _LOGGER.debug("Timed out waiting %.1fs for recorder barrier; continuing with readback", timeout)


def _values_match(actual: float | None, expected: float | None, tol: float = 1e-4) -> bool:
    """Compare nullable floats strictly (NULL != number)."""
    if expected is None and actual is None:
        return True
    if expected is None or actual is None:
        return False
    return abs(float(actual) - float(expected)) <= tol


async def async_verify_statistic_rows(
    hass: HomeAssistant,
    *,
    statistic_id: str,
    expected_rows: list[tuple[float, float | None, float | None]],
    table: str = TABLE_STATISTICS,
    timeout: float = 15.0,
    check_state: bool = True,
    check_sum: bool = True,
) -> tuple[bool, list[dict[str, Any]], int]:
    """Wait and poll SQLite until all expected ``(start_ts, state, sum)`` values commit.

    Returns ``(all_ok, mismatches, matched_count)``.
    """
    import asyncio
    import time

    if not expected_rows:
        return True, [], 0

    timestamps = [float(ts) for ts, _, _ in expected_rows]
    deadline = time.monotonic() + max(0.2, float(timeout))
    delay = 0.05
    mismatches: list[dict[str, Any]] = []
    matched = 0

    while True:
        remaining_budget = max(0.2, deadline - time.monotonic())
        await async_wait_recorder_done(hass, timeout=min(3.0, remaining_budget))
        cur_map = await async_load_statistic_rows_map(
            hass,
            statistic_id=statistic_id,
            start_timestamps=timestamps,
            table=table,
        )
        mismatches = []
        matched = 0
        for ts, exp_state, exp_sum in expected_rows:
            fts = float(ts)
            if fts not in cur_map:
                mismatches.append(
                    {
                        "start_ts": fts,
                        "reason": "missing_row",
                        "expected_state": exp_state,
                        "actual_state": None,
                        "expected_sum": exp_sum,
                        "actual_sum": None,
                    }
                )
                continue
            cur_state, cur_sum = cur_map[fts]
            sum_ok = (not check_sum) or _values_match(cur_sum, exp_sum)
            state_ok = (not check_state) or _values_match(cur_state, exp_state)
            if sum_ok and state_ok:
                matched += 1
            else:
                mismatches.append(
                    {
                        "start_ts": fts,
                        "reason": "value_mismatch",
                        "expected_state": exp_state,
                        "actual_state": cur_state,
                        "expected_sum": exp_sum,
                        "actual_sum": cur_sum,
                    }
                )

        if not mismatches:
            return True, [], matched
        if time.monotonic() >= deadline:
            return False, mismatches, matched
        await asyncio.sleep(delay)
        delay = min(0.5, delay * 2.0)


async def async_verify_rows_deleted(
    hass: HomeAssistant,
    *,
    statistic_id: str,
    start_timestamps: list[float],
    table: str = TABLE_STATISTICS,
    timeout: float = 5.0,
) -> tuple[bool, list[float]]:
    """Confirm deleted timestamps are no longer present in SQLite."""
    import asyncio
    import time

    if not start_timestamps:
        return True, []
    deadline = time.monotonic() + max(0.1, float(timeout))
    delay = 0.05
    remaining: list[float] = []
    while True:
        cur_map = await async_load_statistic_rows_map(
            hass,
            statistic_id=statistic_id,
            start_timestamps=start_timestamps,
            table=table,
        )
        remaining = sorted(cur_map.keys())
        if not remaining:
            return True, []
        if time.monotonic() >= deadline:
            return False, remaining
        await asyncio.sleep(delay)
        delay = min(0.5, delay * 2.0)


async def async_load_statistic_rows_map(
    hass: HomeAssistant,
    *,
    statistic_id: str,
    start_timestamps: list[float],
    table: str = TABLE_STATISTICS,
) -> dict[float, tuple[float | None, float | None]]:
    """Snapshot existing ``(state, sum)`` values for specific timestamps."""
    if not start_timestamps:
        return {}
    instance = get_instance(hass)
    stat_model = _model_for_table(table)
    ts_set = [float(ts) for ts in start_timestamps]

    def _query() -> dict[float, tuple[float | None, float | None]]:
        with session_scope(hass=hass, read_only=True) as session:
            meta = (
                session.query(StatisticsMeta.id)
                .filter(StatisticsMeta.statistic_id == statistic_id)
                .one_or_none()
            )
            if meta is None:
                return {}
            metadata_id = int(meta[0])
            out: dict[float, tuple[float | None, float | None]] = {}
            chunk_size = 500
            for idx in range(0, len(ts_set), chunk_size):
                chunk = ts_set[idx : idx + chunk_size]
                rows = (
                    session.query(stat_model.start_ts, stat_model.state, stat_model.sum)
                    .filter(
                        stat_model.metadata_id == metadata_id,
                        stat_model.start_ts.in_(chunk),
                    )
                    .all()
                )
                for row_ts, state_val, sum_val in rows:
                    out[float(row_ts)] = (
                        float(state_val) if state_val is not None else None,
                        float(sum_val) if sum_val is not None else None,
                    )
            return out

    return await instance.async_add_executor_job(_query)


async def async_delete_statistic_rows(
    hass: HomeAssistant,
    *,
    statistic_id: str,
    start_timestamps: list[float],
    table: str = TABLE_STATISTICS,
) -> int:
    """Delete exact statistic rows identified by ``(statistic_id, start_ts)``."""
    if not start_timestamps:
        return 0
    instance = get_instance(hass)
    stat_model = _model_for_table(table)
    ts_set = [float(ts) for ts in start_timestamps]

    def _delete() -> int:
        with session_scope(hass=hass) as session:
            meta = (
                session.query(StatisticsMeta.id)
                .filter(StatisticsMeta.statistic_id == statistic_id)
                .one_or_none()
            )
            if meta is None:
                return 0
            metadata_id = int(meta[0])
            deleted = 0
            chunk_size = 500
            for idx in range(0, len(ts_set), chunk_size):
                chunk = ts_set[idx : idx + chunk_size]
                deleted += int(
                    session.query(stat_model)
                    .filter(
                        stat_model.metadata_id == metadata_id,
                        stat_model.start_ts.in_(chunk),
                    )
                    .delete(synchronize_session=False)
                    or 0
                )
            return deleted

    return await instance.async_add_executor_job(_delete)


async def async_restore_statistic_rows(
    hass: HomeAssistant,
    *,
    statistic_id: str,
    rows: list[tuple[float, float | None, float | None]],
    table: str = TABLE_STATISTICS,
) -> int:
    """Restore exact ``(state, sum)`` values for rows (re-inserting if missing)."""
    if not rows:
        return 0
    instance = get_instance(hass)
    stat_model = _model_for_table(table)

    def _restore() -> int:
        with session_scope(hass=hass) as session:
            meta = (
                session.query(StatisticsMeta.id)
                .filter(StatisticsMeta.statistic_id == statistic_id)
                .one_or_none()
            )
            if meta is None:
                return 0
            metadata_id = int(meta[0])
            restored = 0
            for row_ts, old_state, old_sum in rows:
                fts = float(row_ts)
                updated = (
                    session.query(stat_model)
                    .filter(
                        stat_model.metadata_id == metadata_id,
                        stat_model.start_ts == fts,
                    )
                    .update(
                        {
                            stat_model.state: old_state,
                            stat_model.sum: old_sum,
                        },
                        synchronize_session=False,
                    )
                )
                if updated:
                    restored += int(updated)
                else:
                    # Re-insert overwritten row that was deleted externally so Undo restores exactly.
                    session.add(
                        stat_model(
                            metadata_id=metadata_id,
                            start_ts=fts,
                            created_ts=fts,
                            state=old_state,
                            sum=old_sum,
                        )
                    )
                    restored += 1
            return restored

    return await instance.async_add_executor_job(_restore)


async def async_load_earliest_statistic_ts(
    hass: HomeAssistant,
    *,
    statistic_id: str,
    table: str = TABLE_STATISTICS,
) -> float | None:
    """Return the earliest ``start_ts`` present for ``statistic_id``, or ``None``."""
    earliest, _latest = await async_load_statistic_ts_bounds(
        hass, statistic_id=statistic_id, table=table
    )
    return earliest


async def async_load_statistic_ts_bounds(
    hass: HomeAssistant,
    *,
    statistic_id: str,
    table: str = TABLE_STATISTICS,
) -> tuple[float | None, float | None]:
    """Return ``(earliest_ts, latest_ts)`` present for ``statistic_id``."""
    instance = get_instance(hass)
    stat_model = _model_for_table(table)

    def _query() -> tuple[float | None, float | None]:
        with session_scope(hass=hass, read_only=True) as session:
            meta = (
                session.query(StatisticsMeta.id)
                .filter(StatisticsMeta.statistic_id == statistic_id)
                .one_or_none()
            )
            if meta is None:
                return None, None
            meta_id = int(meta[0])
            first_row = (
                session.query(stat_model.start_ts)
                .filter(stat_model.metadata_id == meta_id)
                .order_by(stat_model.start_ts.asc())
                .limit(1)
                .one_or_none()
            )
            last_row = (
                session.query(stat_model.start_ts)
                .filter(stat_model.metadata_id == meta_id)
                .order_by(stat_model.start_ts.desc())
                .limit(1)
                .one_or_none()
            )
            return (
                float(first_row[0]) if first_row is not None else None,
                float(last_row[0]) if last_row is not None else None,
            )

    return await instance.async_add_executor_job(_query)


async def async_load_rows_from_ts(
    hass: HomeAssistant,
    *,
    statistic_id: str,
    start_ts: float,
    table: str = TABLE_STATISTICS,
) -> list[tuple[float, float | None, float | None]]:
    """Return ordered ``(start_ts, state, sum)`` rows with ``row.start_ts >= start_ts``."""
    instance = get_instance(hass)
    stat_model = _model_for_table(table)

    def _query() -> list[tuple[float, float | None, float | None]]:
        with session_scope(hass=hass, read_only=True) as session:
            meta = (
                session.query(StatisticsMeta.id)
                .filter(StatisticsMeta.statistic_id == statistic_id)
                .one_or_none()
            )
            if meta is None:
                return []
            rows = (
                session.query(stat_model.start_ts, stat_model.state, stat_model.sum)
                .filter(
                    stat_model.metadata_id == int(meta[0]),
                    stat_model.start_ts >= float(start_ts),
                )
                .order_by(stat_model.start_ts.asc())
                .all()
            )
            return [
                (
                    float(row_ts),
                    float(state_val) if state_val is not None else None,
                    float(sum_val) if sum_val is not None else None,
                )
                for row_ts, state_val, sum_val in rows
            ]

    return await instance.async_add_executor_job(_query)


async def async_shift_sums_only(
    hass: HomeAssistant,
    *,
    statistic_id: str,
    adjustment: float,
    target_timestamps: list[float],
    table: str = TABLE_STATISTICS,
) -> int:
    """Shift only ``sum`` on the exact backed-up ``target_timestamps`` (preserving ``state``)."""
    if abs(adjustment) <= 1e-9 or not target_timestamps:
        return 0
    instance = get_instance(hass)
    stat_model = _model_for_table(table)
    ts_list = [float(ts) for ts in target_timestamps]

    def _update() -> int:
        with session_scope(hass=hass) as session:
            meta = (
                session.query(StatisticsMeta.id)
                .filter(StatisticsMeta.statistic_id == statistic_id)
                .one_or_none()
            )
            if meta is None:
                return 0
            metadata_id = int(meta[0])
            updated = 0
            chunk_size = 500
            for idx in range(0, len(ts_list), chunk_size):
                chunk = ts_list[idx : idx + chunk_size]
                rows = (
                    session.query(stat_model)
                    .filter(
                        stat_model.metadata_id == metadata_id,
                        stat_model.start_ts.in_(chunk),
                    )
                    .all()
                )
                for row in rows:
                    if row.sum is not None:
                        row.sum = round(float(row.sum) + float(adjustment), 6)
                        updated += 1
            return updated

    return await instance.async_add_executor_job(_update)
