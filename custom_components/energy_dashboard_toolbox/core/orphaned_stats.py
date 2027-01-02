"""Scan and safely clear orphaned Home Assistant Recorder statistics."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from sqlalchemy import func

from homeassistant.core import HomeAssistant

from .energy_sources import (
    async_get_energy_dashboard_data,
    extract_source_entries,
    get_native_fixed_cost_sensors,
)

_LOGGER = logging.getLogger(__name__)


async def _collect_protected_ids(hass: HomeAssistant) -> tuple[set[str], set[str], set[str]]:
    """Return ``(energy_dashboard_ids, live_state_ids, registry_ids)``."""
    ed_ids: set[str] = set()
    ed_data = await async_get_energy_dashboard_data(hass)
    for entry in extract_source_entries(ed_data):
        if sid := entry.get("statistic_id"):
            ed_ids.add(str(sid))
        if cid := entry.get("cost_statistic_id"):
            ed_ids.add(str(cid))
    for entity_id in get_native_fixed_cost_sensors(hass).values():
        if entity_id:
            ed_ids.add(str(entity_id))

    live_ids: set[str] = set()
    states = getattr(hass, "states", None)
    if states is not None and hasattr(states, "async_entity_ids"):
        try:
            live_ids = {str(eid) for eid in states.async_entity_ids()}
        except Exception:  # pragma: no cover - defensive for stripped test stubs
            live_ids = set()

    registry_ids: set[str] = set()
    try:
        from homeassistant.helpers import entity_registry as er

        ent_reg = er.async_get(hass)
        if ent_reg is not None and hasattr(ent_reg, "entities"):
            registry_ids = {str(eid) for eid in ent_reg.entities.keys()}
    except Exception:  # pragma: no cover - defensive for stripped test stubs
        registry_ids = set()

    return ed_ids, live_ids, registry_ids


def _query_all_statistics_meta(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Read all statistics_meta entries with row counts and timestamp bounds."""
    from homeassistant.components.recorder.db_schema import (
        Statistics,
        StatisticsMeta,
        StatisticsShortTerm,
    )
    from homeassistant.components.recorder.util import session_scope

    with session_scope(hass=hass, read_only=True) as session:
        metas = session.query(StatisticsMeta).all()
        lt_counts = dict(
            session.query(Statistics.metadata_id, func.count(Statistics.id))
            .group_by(Statistics.metadata_id)
            .all()
        )
        st_counts = dict(
            session.query(StatisticsShortTerm.metadata_id, func.count(StatisticsShortTerm.id))
            .group_by(StatisticsShortTerm.metadata_id)
            .all()
        )
        lt_bounds = {
            mid: (oldest, newest)
            for mid, oldest, newest in session.query(
                Statistics.metadata_id,
                func.min(Statistics.start_ts),
                func.max(Statistics.start_ts),
            )
            .group_by(Statistics.metadata_id)
            .all()
        }
        st_bounds = {
            mid: (oldest, newest)
            for mid, oldest, newest in session.query(
                StatisticsShortTerm.metadata_id,
                func.min(StatisticsShortTerm.start_ts),
                func.max(StatisticsShortTerm.start_ts),
            )
            .group_by(StatisticsShortTerm.metadata_id)
            .all()
        }

        out: list[dict[str, Any]] = []
        for meta in metas:
            mid = meta.id
            lt_rows = int(lt_counts.get(mid, 0))
            st_rows = int(st_counts.get(mid, 0))
            lt_min, lt_max = lt_bounds.get(mid, (None, None))
            st_min, st_max = st_bounds.get(mid, (None, None))
            mins = [float(v) for v in (lt_min, st_min) if v is not None]
            maxs = [float(v) for v in (lt_max, st_max) if v is not None]
            out.append(
                {
                    "statistic_id": str(meta.statistic_id),
                    "source": str(meta.source or ""),
                    "unit_of_measurement": meta.unit_of_measurement,
                    "unit_class": meta.unit_class,
                    "name": meta.name,
                    "has_sum": bool(getattr(meta, "has_sum", False)),
                    "lt_rows": lt_rows,
                    "st_rows": st_rows,
                    "total_rows": lt_rows + st_rows,
                    "oldest_ts": min(mins) if mins else None,
                    "newest_ts": max(maxs) if maxs else None,
                }
            )
        return out


def _classify_orphan(
    row: dict[str, Any],
    ed_ids: set[str],
    live_ids: set[str],
    registry_ids: set[str],
) -> str:
    """Return ``'protected'``, ``'orphaned_recorder'``, or ``'orphaned_external'``."""
    sid = row["statistic_id"]
    if sid in ed_ids:
        return "protected"
    if row["source"] == "recorder":
        if sid in live_ids or sid in registry_ids:
            return "protected"
        return "orphaned_recorder"
    return "orphaned_external"


async def async_scan_orphaned_statistics(
    hass: HomeAssistant,
    *,
    include_external: bool = False,
) -> dict[str, Any]:
    """Scan Recorder metadata and return orphaned statistics sorted by row count."""
    from homeassistant.components.recorder import get_instance

    ed_ids, live_ids, registry_ids = await _collect_protected_ids(hass)
    recorder = get_instance(hass)
    rows = await recorder.async_add_executor_job(_query_all_statistics_meta, hass)

    items: list[dict[str, Any]] = []
    protected_count = 0
    external_count = 0
    for row in rows:
        kind = _classify_orphan(row, ed_ids, live_ids, registry_ids)
        if kind == "protected":
            protected_count += 1
            continue
        if kind == "orphaned_external":
            external_count += 1
            if not include_external:
                continue
        items.append({**row, "orphan_kind": kind})

    items.sort(key=lambda x: (-int(x["total_rows"]), str(x["statistic_id"])))
    return {
        "items": items,
        "total_count": len(items),
        "total_lt_rows": sum(int(i["lt_rows"]) for i in items),
        "total_st_rows": sum(int(i["st_rows"]) for i in items),
        "protected_count": protected_count,
        "external_count": external_count,
        "include_external": include_external,
    }


def _remaining_meta_ids(hass: HomeAssistant, statistic_ids: list[str]) -> list[str]:
    from homeassistant.components.recorder.db_schema import StatisticsMeta
    from homeassistant.components.recorder.util import session_scope

    if not statistic_ids:
        return []
    with session_scope(hass=hass, read_only=True) as session:
        rows = (
            session.query(StatisticsMeta.statistic_id)
            .filter(StatisticsMeta.statistic_id.in_(statistic_ids))
            .all()
        )
        return sorted(str(r[0]) for r in rows)


async def async_delete_orphaned_statistics(
    hass: HomeAssistant,
    statistic_ids: list[str],
    *,
    allow_external: bool = False,
    verify_timeout: float = 10.0,
) -> dict[str, Any]:
    """Safely clear orphaned statistics after server-side re-validation."""
    from homeassistant.components.recorder import get_instance

    requested = sorted({str(sid).strip() for sid in statistic_ids if str(sid).strip()})
    if not requested:
        return {
            "deleted": [],
            "skipped_protected": [],
            "not_found": [],
            "remaining": [],
            "verified": True,
        }

    ed_ids, live_ids, registry_ids = await _collect_protected_ids(hass)
    recorder = get_instance(hass)
    all_rows = await recorder.async_add_executor_job(_query_all_statistics_meta, hass)
    by_id = {r["statistic_id"]: r for r in all_rows}

    to_delete: list[str] = []
    skipped_protected: list[str] = []
    not_found: list[str] = []
    for sid in requested:
        row = by_id.get(sid)
        if row is None:
            not_found.append(sid)
            continue
        kind = _classify_orphan(row, ed_ids, live_ids, registry_ids)
        if kind == "protected" or (kind == "orphaned_external" and not allow_external):
            skipped_protected.append(sid)
            continue
        to_delete.append(sid)

    if to_delete:
        recorder.async_clear_statistics(to_delete)
        # Poll SQLite readback until HA Recorder commits the deletion.
        loop = asyncio.get_running_loop()
        deadline = loop.time() + max(0.5, float(verify_timeout))
        remaining = to_delete
        while True:
            remaining = await recorder.async_add_executor_job(
                _remaining_meta_ids, hass, to_delete
            )
            if not remaining or loop.time() >= deadline:
                break
            await asyncio.sleep(0.15)
    else:
        remaining = []

    deleted = [sid for sid in to_delete if sid not in set(remaining)]
    return {
        "deleted": deleted,
        "skipped_protected": skipped_protected,
        "not_found": not_found,
        "remaining": remaining,
        "verified": not remaining,
    }
