"""Regression tests using a real SQLite Home Assistant recorder schema."""

from __future__ import annotations

import asyncio
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from custom_components.energy_dashboard_toolbox import websocket_api as ws
from custom_components.energy_dashboard_toolbox.const import (
    CONF_BACKUP_RETENTION_COUNT,
    CONF_BACKUP_RETENTION_DAYS,
    DOMAIN,
    TABLE_STATISTICS,
)
from custom_components.energy_dashboard_toolbox.core.backup import (
    create_backup,
    list_backups,
    load_backup,
)
from custom_components.energy_dashboard_toolbox.core.models import (
    BACKUP_STATUS_APPLIED,
    BACKUP_STATUS_FAILED,
    BACKUP_STATUS_PENDING,
    BACKUP_STATUS_REVERTED,
)
from custom_components.energy_dashboard_toolbox.core.recorder_io import (
    build_statistic_metadata,
)
from custom_components.energy_dashboard_toolbox.modules.base_fee.fee_calculator import (
    FeePeriod,
    _build_cost_metadata,
    async_backfill_base_fee,
)
from custom_components.energy_dashboard_toolbox.modules.cost_backfill.calculator import (
    async_backfill_historic_costs,
)
from custom_components.energy_dashboard_toolbox.modules.cost_backfill.periods import (
    PricePeriod,
)


class _FakeRecorder:
    """Minimal real-SQLite Recorder harness matching HA's executor/queue surface."""

    def __init__(self, db_path: Path) -> None:
        from homeassistant.components.recorder.db_schema import Base

        self.engine = create_engine(f"sqlite:///{db_path}", future=True)
        Base.metadata.create_all(self.engine)
        self.get_session = sessionmaker(bind=self.engine, expire_on_commit=False)
        self.queue: list[Any] = []
        self._error_on_import: Exception | None = None

    def dispose(self) -> None:
        self.engine.dispose()

    def _run_sync(self, func, *args):
        return func(*args)

    async def async_add_executor_job(self, func, *args):
        return func(*args)

    def block_till_done(self) -> None:
        return None

    async def async_block_till_done(self) -> None:
        return None

    def async_adjust_statistics(
        self,
        statistic_id: str,
        start_time: datetime,
        sum_adjustment: float,
        adjustment_unit: str | None,
    ) -> None:
        from homeassistant.components.recorder.db_schema import (
            Statistics,
            StatisticsMeta,
        )

        start_ts = start_time.astimezone(timezone.utc).timestamp()
        with self.get_session() as session:
            meta = (
                session.query(StatisticsMeta)
                .filter(StatisticsMeta.statistic_id == statistic_id)
                .one()
            )
            rows = (
                session.query(Statistics)
                .filter(
                    Statistics.metadata_id == meta.id,
                    Statistics.start_ts >= start_ts,
                )
                .all()
            )
            for row in rows:
                if row.sum is not None:
                    row.sum = round(float(row.sum) + float(sum_adjustment), 6)
            session.commit()


class _FakeConfig:
    currency = "EUR"
    time_zone = "UTC"

    def __init__(self, root: Path) -> None:
        self._root = root

    def path(self, *parts: str) -> str:
        return str(self._root.joinpath(*parts))


class _FakeStates:
    def __init__(self) -> None:
        self._states: dict[str, Any] = {}

    def get(self, entity_id: str):
        return self._states.get(entity_id)


class _FakeHass:
    def __init__(self, root: Path, recorder: _FakeRecorder) -> None:
        self.config = _FakeConfig(root)
        self.states = _FakeStates()
        self.data: dict[str, Any] = {
            DOMAIN: {},
            "recorder_instance": recorder,
        }
        self._recorder = recorder

    async def async_add_executor_job(self, func, *args):
        return func(*args)


class _FakeConn:
    def __init__(self) -> None:
        self.result: Any = None
        self.error: tuple[str, str] | None = None

    def send_result(self, _msg_id: int, payload: Any) -> None:
        self.result = payload

    def send_error(self, _msg_id: int, code: str, message: str) -> None:
        self.error = (code, message)


def _seed_stat(
    recorder: _FakeRecorder,
    *,
    statistic_id: str,
    unit: str | None,
    unit_class: str | None,
    mean_type: int = 0,
    source: str = "recorder",
    rows: list[tuple[datetime, float | None, float | None]],
    short_term_rows: list[tuple[datetime, float | None, float | None]] | None = None,
) -> None:
    from homeassistant.components.recorder.db_schema import (
        Statistics,
        StatisticsMeta,
        StatisticsShortTerm,
    )
    from homeassistant.components.recorder.models import StatisticMeanType

    with recorder.get_session() as session:
        meta = session.query(StatisticsMeta).filter(StatisticsMeta.statistic_id == statistic_id).one_or_none()
        if meta is None:
            meta = StatisticsMeta(
                statistic_id=statistic_id,
                source=source,
                unit_of_measurement=unit,
                unit_class=unit_class,
                has_sum=True,
                mean_type=StatisticMeanType(mean_type),
                name=None,
            )
            session.add(meta)
            session.flush()
        for start_dt, state_val, sum_val in rows:
            ts = start_dt.astimezone(timezone.utc).timestamp()
            session.add(
                Statistics(
                    metadata_id=meta.id,
                    start_ts=ts,
                    created_ts=ts,
                    state=state_val,
                    sum=sum_val,
                )
            )
        for start_dt, state_val, sum_val in (short_term_rows or []):
            ts = start_dt.astimezone(timezone.utc).timestamp()
            session.add(
                StatisticsShortTerm(
                    metadata_id=meta.id,
                    start_ts=ts,
                    created_ts=ts,
                    state=state_val,
                    sum=sum_val,
                )
            )
        session.commit()


def _snapshot_stat(
    recorder: _FakeRecorder,
    statistic_id: str,
    *,
    short_term: bool = False,
) -> list[tuple[float, float | None, float | None]]:
    from homeassistant.components.recorder.db_schema import (
        Statistics,
        StatisticsMeta,
        StatisticsShortTerm,
    )

    model = StatisticsShortTerm if short_term else Statistics
    with recorder.get_session() as session:
        meta = (
            session.query(StatisticsMeta)
            .filter(StatisticsMeta.statistic_id == statistic_id)
            .one_or_none()
        )
        if meta is None:
            return []
        rows = (
            session.query(model.start_ts, model.state, model.sum)
            .filter(model.metadata_id == meta.id)
            .order_by(model.start_ts.asc())
            .all()
        )
        return [
            (
                float(ts),
                round(float(st), 6) if st is not None else None,
                round(float(sm), 6) if sm is not None else None,
            )
            for ts, st, sm in rows
        ]


def _make_recorder_patches(recorder: _FakeRecorder):
    from homeassistant.components.recorder.db_schema import Statistics, StatisticsMeta
    from homeassistant.components.recorder.models import StatisticMeanType
    from homeassistant.components.recorder import statistics as ha_stats
    from contextlib import contextmanager

    @contextmanager
    def _fake_session_scope(*, hass=None, read_only: bool = False, **_kwargs):
        session = recorder.get_session()
        try:
            yield session
            if not read_only:
                session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def _validate_and_write(hass, metadata, stat_rows):
        if recorder._error_on_import is not None:
            raise recorder._error_on_import
        # Invoke HA's real metadata validation (checks mean_type & unit_class on 2027.1+!)
        if hasattr(ha_stats, "_validate_metadata_keys"):
            import inspect

            sig = inspect.signature(ha_stats._validate_metadata_keys)
            if "called_from_ws_api" in sig.parameters:
                ha_stats._validate_metadata_keys(metadata, called_from_ws_api=False)
            else:
                ha_stats._validate_metadata_keys(metadata)
        else:
            for key in ("mean_type", "unit_class"):
                if key not in metadata:
                    raise RuntimeError(f"Statistics metadata must specify {key}")
        with recorder.get_session() as session:
            meta = (
                session.query(StatisticsMeta)
                .filter(StatisticsMeta.statistic_id == metadata["statistic_id"])
                .one_or_none()
            )
            if meta is None:
                meta = StatisticsMeta(
                    statistic_id=metadata["statistic_id"],
                    source=metadata["source"],
                    unit_of_measurement=metadata["unit_of_measurement"],
                    unit_class=metadata["unit_class"],
                    has_sum=bool(metadata["has_sum"]),
                    mean_type=StatisticMeanType(metadata["mean_type"]),
                    name=metadata.get("name"),
                )
                session.add(meta)
                session.flush()
            for row in stat_rows:
                start_dt = row["start"]
                ts = start_dt.astimezone(timezone.utc).timestamp()
                existing = (
                    session.query(Statistics)
                    .filter(Statistics.metadata_id == meta.id, Statistics.start_ts == ts)
                    .one_or_none()
                )
                if existing is None:
                    session.add(
                        Statistics(
                            metadata_id=meta.id,
                            start_ts=ts,
                            created_ts=ts,
                            state=row.get("state"),
                            sum=row.get("sum"),
                        )
                    )
                else:
                    if "state" in row:
                        existing.state = row.get("state")
                    if "sum" in row:
                        existing.sum = row.get("sum")
            session.commit()

    def _fake_get_metadata(hass, *, statistic_ids=None):
        with recorder.get_session() as session:
            q = session.query(StatisticsMeta)
            if statistic_ids is not None:
                q = q.filter(StatisticsMeta.statistic_id.in_(list(statistic_ids)))
            out: dict[str, tuple[int, dict[str, Any]]] = {}
            for m in q.all():
                out[m.statistic_id] = (
                    int(m.id),
                    {
                        "statistic_id": m.statistic_id,
                        "source": m.source,
                        "unit_of_measurement": m.unit_of_measurement,
                        "unit_class": m.unit_class,
                        "has_sum": bool(m.has_sum),
                        "mean_type": int(m.mean_type) if hasattr(m, "mean_type") else 0,
                        "has_mean": False,
                        "name": m.name,
                    },
                )
            return out

    def _fake_stats_during_period(hass, start_time, end_time, statistic_ids, period, units, types):
        s_ts = start_time.astimezone(timezone.utc).timestamp()
        e_ts = end_time.astimezone(timezone.utc).timestamp() if end_time else float("inf")
        with recorder.get_session() as session:
            out: dict[str, list[dict[str, Any]]] = {}
            for sid in statistic_ids:
                meta = (
                    session.query(StatisticsMeta)
                    .filter(StatisticsMeta.statistic_id == sid)
                    .one_or_none()
                )
                if meta is None:
                    continue
                rows = (
                    session.query(Statistics.start_ts, Statistics.state, Statistics.sum)
                    .filter(
                        Statistics.metadata_id == meta.id,
                        Statistics.start_ts >= s_ts,
                        Statistics.start_ts < e_ts,
                    )
                    .order_by(Statistics.start_ts.asc())
                    .all()
                )
                if rows:
                    out[sid] = [
                        {
                            "start": datetime.fromtimestamp(ts, tz=timezone.utc),
                            "state": st,
                            "sum": sm,
                        }
                        for ts, st, sm in rows
                    ]
            return out

    return (
        patch("homeassistant.components.recorder.get_instance", return_value=recorder),
        patch(
            "custom_components.energy_dashboard_toolbox.core.recorder_io.get_instance",
            return_value=recorder,
        ),
        patch(
            "custom_components.energy_dashboard_toolbox.core.recorder_io.session_scope",
            _fake_session_scope,
        ),
        patch(
            "homeassistant.components.recorder.statistics.async_import_statistics",
            _validate_and_write,
        ),
        patch(
            "homeassistant.components.recorder.statistics.async_add_external_statistics",
            _validate_and_write,
        ),
        patch(
            "homeassistant.components.recorder.statistics.get_metadata",
            _fake_get_metadata,
        ),
        patch(
            "homeassistant.components.recorder.statistics.statistics_during_period",
            _fake_stats_during_period,
        ),
        patch.object(
            ws,
            "_current_options",
            return_value={
                CONF_BACKUP_RETENTION_COUNT: 50,
                CONF_BACKUP_RETENTION_DAYS: 365,
            },
        ),
    )


def _unwrap(fn):
    while hasattr(fn, "__wrapped__"):
        fn = fn.__wrapped__
    return fn


def _enter_patches(patches):
    for p in patches:
        p.start()


def _exit_patches(patches):
    for p in reversed(patches):
        p.stop()


def test_build_statistic_metadata_has_unit_class_and_mean_type() -> None:
    from homeassistant.components.recorder.models import StatisticMeanType

    new_meta = build_statistic_metadata(
        statistic_id="sensor.test_cost",
        unit_of_measurement="EUR",
        existing_meta=None,
    )
    assert new_meta["unit_class"] is None
    assert new_meta["mean_type"] == StatisticMeanType.NONE
    assert new_meta["unit_of_measurement"] == "EUR"

    existing_energy = build_statistic_metadata(
        statistic_id="sensor.grid_new",
        unit_of_measurement="kWh",
        existing_meta={
            "source": "recorder",
            "unit_class": "energy",
            "mean_type": 0,
            "name": "Grid New",
        },
    )
    assert existing_energy["unit_class"] == "energy"
    assert existing_energy["mean_type"] == StatisticMeanType.NONE
    assert existing_energy["name"] == "Grid New"

    bf_meta = _build_cost_metadata("sensor.base_fee_cost", "EUR")
    assert bf_meta["unit_class"] is None
    assert bf_meta["mean_type"] == StatisticMeanType.NONE


def test_meter_replace_undo_and_failed_write_sqlite(tmp_path: Path) -> None:
    recorder = _FakeRecorder(tmp_path / "ha.db")
    hass = _FakeHass(tmp_path, recorder)
    patches = _make_recorder_patches(recorder)
    _enter_patches(patches)
    try:
        t0 = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)
        _seed_stat(
            recorder,
            statistic_id="sensor.old_grid",
            unit="kWh",
            unit_class="energy",
            rows=[
                (t0, 0.0, 0.0),
                (t0 + timedelta(hours=1), 5.0, 5.0),
                (t0 + timedelta(hours=2), 12.0, 12.0),
            ],
        )
        _seed_stat(
            recorder,
            statistic_id="sensor.new_grid",
            unit="kWh",
            unit_class="energy",
            rows=[
                (t0 + timedelta(hours=3), 0.0, 0.0),
                (t0 + timedelta(hours=4), 1.0, 1.0),
                (t0 + timedelta(hours=5), 2.0, 2.0),
            ],
        )
        before_new = _snapshot_stat(recorder, "sensor.new_grid")
        assert [row[2] for row in before_new] == [0.0, 1.0, 2.0]

        # 1. Failed import marks write-ahead backup as `failed`, blocks Undo, leaves sums at 0/1/2
        from homeassistant.exceptions import HomeAssistantError

        recorder._error_on_import = HomeAssistantError("simulated metadata failure")
        fail_conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_meter_replace_execute)(
                hass,
                fail_conn,
                {
                    "id": 1,
                    "old_statistic_id": "sensor.old_grid",
                    "new_statistic_id": "sensor.new_grid",
                },
            )
        )
        assert fail_conn.error is not None
        failed_backups = list_backups(ws._backup_dir(hass))
        assert len(failed_backups) == 1
        assert failed_backups[0].status == BACKUP_STATUS_FAILED
        assert _snapshot_stat(recorder, "sensor.new_grid") == before_new

        # Undo MUST refuse `failed` backups without touching SQLite
        refuse_conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass,
                refuse_conn,
                {"id": 10, "backup_id": failed_backups[0].backup_id, "dry_run": False},
            )
        )
        assert refuse_conn.error is not None
        assert refuse_conn.error[0] == "invalid_status"
        assert _snapshot_stat(recorder, "sensor.new_grid") == before_new

        # 2. Successful merge writes copied rows + shifts new rows, marks backup `applied`, and Undo restores exact 0/1/2
        recorder._error_on_import = None
        ok_conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_meter_replace_execute)(
                hass,
                ok_conn,
                {
                    "id": 2,
                    "old_statistic_id": "sensor.old_grid",
                    "new_statistic_id": "sensor.new_grid",
                },
            )
        )
        assert ok_conn.error is None
        merged = _snapshot_stat(recorder, "sensor.new_grid")
        assert len(merged) == 6
        assert [row[2] for row in merged] == [0.0, 5.0, 12.0, 12.0, 13.0, 14.0]

        backup_id = ok_conn.result["backup_id"]
        assert load_backup(ws._backup_dir(hass), backup_id).status == BACKUP_STATUS_APPLIED
        undo_conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass,
                undo_conn,
                {"id": 3, "backup_id": backup_id, "dry_run": False},
            )
        )
        assert undo_conn.error is None
        assert undo_conn.result["deleted_rows"] == 3
        assert undo_conn.result["restored_rows"] == 3
        assert load_backup(ws._backup_dir(hass), backup_id).status == BACKUP_STATUS_REVERTED
        assert _snapshot_stat(recorder, "sensor.new_grid") == before_new
    finally:
        _exit_patches(patches)
        recorder.dispose()


def test_gap_smooth_undo_and_conflict_detection_sqlite(tmp_path: Path) -> None:
    recorder = _FakeRecorder(tmp_path / "ha.db")
    hass = _FakeHass(tmp_path, recorder)
    patches = _make_recorder_patches(recorder)
    _enter_patches(patches)
    try:
        t0 = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)
        catchup_dt = t0 + timedelta(hours=4)
        _seed_stat(
            recorder,
            statistic_id="sensor.plug_gap",
            unit="kWh",
            unit_class="energy",
            rows=[
                (t0, 0.0, 0.0),
                (catchup_dt, 4.0, 4.0),  # 3 missing hours: 1, 2, 3
                (t0 + timedelta(hours=5), 5.0, 5.0),
            ],
        )
        before = _snapshot_stat(recorder, "sensor.plug_gap")

        # 1. OSError in create_backup MUST abort BEFORE writing ANY row to Recorder!
        os_err_conn = _FakeConn()
        with patch.object(ws, "create_backup", side_effect=OSError("disk full")):
            asyncio.run(
                _unwrap(ws.ws_data_repair_gaps_apply)(
                    hass,
                    os_err_conn,
                    {
                        "id": 98,
                        "statistic_id": "sensor.plug_gap",
                        "catchup_timestamps": [catchup_dt.timestamp()],
                        "min_missing_hours": 2,
                    },
                )
            )
        assert os_err_conn.error is not None
        assert os_err_conn.error[0] == "backup_failed"
        assert _snapshot_stat(recorder, "sensor.plug_gap") == before

        # 2. Failed gap fill marks write-ahead backup as `failed` and leaves rows untouched
        from homeassistant.exceptions import HomeAssistantError

        recorder._error_on_import = HomeAssistantError("simulated gap metadata error")
        fail_conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_data_repair_gaps_apply)(
                hass,
                fail_conn,
                {
                    "id": 99,
                    "statistic_id": "sensor.plug_gap",
                    "catchup_timestamps": [catchup_dt.timestamp()],
                    "min_missing_hours": 2,
                },
            )
        )
        assert fail_conn.error is not None
        failed_list = list_backups(ws._backup_dir(hass))
        assert len(failed_list) == 1
        assert failed_list[0].status == BACKUP_STATUS_FAILED
        assert _snapshot_stat(recorder, "sensor.plug_gap") == before

        recorder._error_on_import = None
        conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_data_repair_gaps_apply)(
                hass,
                conn,
                {
                    "id": 1,
                    "statistic_id": "sensor.plug_gap",
                    "catchup_timestamps": [catchup_dt.timestamp()],
                    "min_missing_hours": 2,
                },
            )
        )
        assert conn.error is None
        after_fill = _snapshot_stat(recorder, "sensor.plug_gap")
        assert len(after_fill) == 6

        # Mutate one inserted row: Undo MUST abort without deleting ANY row unless force=True!
        from homeassistant.components.recorder.db_schema import Statistics

        with recorder.get_session() as session:
            row = (
                session.query(Statistics)
                .filter(Statistics.start_ts == (t0 + timedelta(hours=2)).timestamp())
                .one()
            )
            row.sum = 99.0
            session.commit()
        after_mutation = _snapshot_stat(recorder, "sensor.plug_gap")

        # dry_run reports conflict_details
        preview_conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass,
                preview_conn,
                {"id": 20, "backup_id": conn.result["backup_id"], "dry_run": True},
            )
        )
        assert preview_conn.result["conflicts"] == 1
        assert len(preview_conn.result["conflict_details"]) == 1

        # Undo without force MUST abort and leave DB & backup untouched
        abort_conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass,
                abort_conn,
                {"id": 21, "backup_id": conn.result["backup_id"], "dry_run": False},
            )
        )
        assert abort_conn.error is not None
        assert abort_conn.error[0] == "conflict"
        assert _snapshot_stat(recorder, "sensor.plug_gap") == after_mutation
        assert load_backup(ws._backup_dir(hass), conn.result["backup_id"]).status == BACKUP_STATUS_APPLIED

        # Explicit force=True performs the undo and restores exact pre-fill state
        undo_conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass,
                undo_conn,
                {
                    "id": 2,
                    "backup_id": conn.result["backup_id"],
                    "dry_run": False,
                    "force": True,
                },
            )
        )
        assert undo_conn.error is None
        assert undo_conn.result["deleted_rows"] == 3
        assert undo_conn.result["conflicts"] == 1
        assert undo_conn.result["forced"] is True
        assert _snapshot_stat(recorder, "sensor.plug_gap") == before
    finally:
        _exit_patches(patches)
        recorder.dispose()


def test_base_fee_and_cost_backfill_sqlite_with_undo(tmp_path: Path) -> None:
    from custom_components.energy_dashboard_toolbox.core.backup import create_backup

    recorder = _FakeRecorder(tmp_path / "ha.db")
    hass = _FakeHass(tmp_path, recorder)
    patches = _make_recorder_patches(recorder)
    _enter_patches(patches)
    try:
        t0 = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)
        cutoff = t0 + timedelta(hours=3)
        _seed_stat(
            recorder,
            statistic_id="sensor.grid_energy",
            unit="kWh",
            unit_class="energy",
            rows=[
                (t0 - timedelta(hours=1), 0.0, 0.0),
                (t0, 1.0, 1.0),
                (t0 + timedelta(hours=1), 3.0, 3.0),
                (t0 + timedelta(hours=2), 6.0, 6.0),
            ],
        )

        # 1. New historic cost statistic (unit_class=None, mean_type=0) + Undo leaves 0 rows
        cb_res = asyncio.run(
            async_backfill_historic_costs(
                hass,
                source_statistic="sensor.grid_energy",
                cost_statistic="sensor.grid_cost_new",
                periods=[PricePeriod(start=date(2026, 12, 1), end=None, price=0.30)],
                cutoff=cutoff,
                start_bound=t0,
                dry_run=False,
            )
        )
        assert len(cb_res.backup_entries) == 3
        assert len(_snapshot_stat(recorder, "sensor.grid_cost_new")) == 3
        rec_cb = create_backup(
            ws._backup_dir(hass),
            module="cost_backfill",
            strategy="cost_backfill",
            update_state=True,
            entries=cb_res.backup_entries,
        )
        u_cb = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, u_cb, {"id": 1, "backup_id": rec_cb.backup_id, "dry_run": False}
            )
        )
        assert u_cb.result["deleted_rows"] == 3
        assert _snapshot_stat(recorder, "sensor.grid_cost_new") == []

        # 2. Existing cost statistic with post-cutoff row + Undo restores exact state/sum
        _seed_stat(
            recorder,
            statistic_id="sensor.grid_cost_existing",
            unit="EUR",
            unit_class=None,
            rows=[
                (t0 + timedelta(hours=3), 10.0, 10.0),
                (t0 + timedelta(hours=4), 12.0, 12.0),
            ],
        )
        before_existing = _snapshot_stat(recorder, "sensor.grid_cost_existing")
        cb_res2 = asyncio.run(
            async_backfill_historic_costs(
                hass,
                source_statistic="sensor.grid_energy",
                cost_statistic="sensor.grid_cost_existing",
                periods=[PricePeriod(start=date(2026, 12, 1), end=None, price=0.30)],
                cutoff=cutoff,
                start_bound=t0,
                dry_run=False,
            )
        )
        after_existing = _snapshot_stat(recorder, "sensor.grid_cost_existing")
        assert len(after_existing) == 5
        rec_cb2 = create_backup(
            ws._backup_dir(hass),
            module="cost_backfill",
            strategy="cost_backfill",
            update_state=True,
            entries=cb_res2.backup_entries,
        )
        u_cb2 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, u_cb2, {"id": 2, "backup_id": rec_cb2.backup_id, "dry_run": False}
            )
        )
        assert _snapshot_stat(recorder, "sensor.grid_cost_existing") == before_existing

        # 3. New base fee statistic (unit_class=None, mean_type=0) + Undo leaves 0 rows
        bf_res = asyncio.run(
            async_backfill_base_fee(
                hass,
                cost_statistic="sensor.base_fee_new_cost",
                start=t0,
                cutoff=cutoff,
                periods=[FeePeriod(start=date(2026, 12, 1), end=None, monthly_fee=15.0)],
                dry_run=False,
            )
        )
        assert len(bf_res.backup_entries) == 3
        assert len(_snapshot_stat(recorder, "sensor.base_fee_new_cost")) == 3
        rec_bf = create_backup(
            ws._backup_dir(hass),
            module="base_fee",
            strategy="base_fee_backfill",
            update_state=True,
            entries=bf_res.backup_entries,
        )
        u_bf = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, u_bf, {"id": 3, "backup_id": rec_bf.backup_id, "dry_run": False}
            )
        )
        assert u_bf.result["deleted_rows"] == 3
        assert _snapshot_stat(recorder, "sensor.base_fee_new_cost") == []
    finally:
        _exit_patches(patches)
        recorder.dispose()


def test_native_fixed_costs_sqlite_recorded_partial_estimated(tmp_path: Path) -> None:
    recorder = _FakeRecorder(tmp_path / "ha.db")
    hass = _FakeHass(tmp_path, recorder)
    hass.data["energy"] = {
        "fixed_cost_sensors": {
            "fc-1": "sensor.strom_grundgebuehr_fixed_cost",
        }
    }
    ed_data = {
        "fixed_costs": [
            {
                "id": "fc-1",
                "resource": "electricity",
                "name": "Strom Grundgebühr",
                "number_amount": 15.0,
                "entity_amount": None,
                "period": "month",
            }
        ]
    }
    patches = _make_recorder_patches(recorder)
    _enter_patches(patches)
    try:
        # Recorded charge on 2027-01-01 (12 EUR actual vs 15 EUR currently configured!)
        _seed_stat(
            recorder,
            statistic_id="sensor.strom_grundgebuehr_fixed_cost",
            unit="EUR",
            unit_class=None,
            rows=[
                (datetime(2026, 12, 31, 23, 0, tzinfo=timezone.utc), 0.0, 0.0),
                (datetime(2027, 1, 1, 0, 0, tzinfo=timezone.utc), 12.0, 12.0),
            ],
        )

        # Full recorded window: uses actual 12.00 EUR from SQLite
        rec = asyncio.run(
            ws.async_resolve_native_fixed_cost(
                hass, ed_data, date(2027, 1, 1), date(2027, 1, 31), "electricity"
            )
        )
        assert rec == {
            "amount": 12.0,
            "mode": "recorded",
            "recorded_amount": 12.0,
            "estimated_amount": 0.0,
        }

        # Hybrid window crossing HA 2027.1 upgrade (2026-12-01..2027-01-31)
        part = asyncio.run(
            ws.async_resolve_native_fixed_cost(
                hass, ed_data, date(2026, 12, 1), date(2027, 1, 31), "electricity"
            )
        )
        assert part == {
            "amount": 27.0,  # 15 EUR estimated Dec + 12 EUR recorded Jan
            "mode": "partial",
            "recorded_amount": 12.0,
            "estimated_amount": 15.0,
        }

        # Ongoing bill_check year (2027-01-01..2027-12-31, today=2027-01-15)
        bc = asyncio.run(
            ws.async_resolve_native_fixed_cost(
                hass,
                ed_data,
                date(2027, 1, 1),
                date(2027, 12, 31),
                "electricity",
                project_remaining=True,
                today=date(2027, 1, 15),
            )
        )
        assert bc == {
            "amount": 177.0,  # 12 EUR recorded Jan + 11 * 15 EUR projected
            "mode": "partial",
            "recorded_amount": 12.0,
            "estimated_amount": 165.0,
        }

        # Pure estimated fallback when no sensor mapping exists (e.g. HA <= 2026.12)
        hass.data["energy"] = {}
        est = asyncio.run(
            ws.async_resolve_native_fixed_cost(
                hass, ed_data, date(2027, 1, 1), date(2027, 1, 31), "electricity"
            )
        )
        assert est == {
            "amount": 15.0,
            "mode": "estimated",
            "recorded_amount": 0.0,
            "estimated_amount": 15.0,
        }

        # Fully covered window with ZERO charges (0.00 EUR) MUST report `recorded`, NOT `estimated`!
        hass.data["energy"] = {
            "fixed_cost_sensors": {
                "fc-zero": "sensor.strom_zero_fixed_cost",
            }
        }
        ed_zero = {
            "fixed_costs": [
                {
                    "id": "fc-zero",
                    "resource": "electricity",
                    "name": "Zero Fee",
                    "number_amount": 15.0,
                    "entity_amount": None,
                    "period": "month",
                }
            ]
        }
        _seed_stat(
            recorder,
            statistic_id="sensor.strom_zero_fixed_cost",
            unit="EUR",
            unit_class=None,
            rows=[
                (datetime(2026, 12, 31, 23, 0, tzinfo=timezone.utc), 0.0, 0.0),
                (datetime(2027, 1, 1, 0, 0, tzinfo=timezone.utc), 0.0, 0.0),
            ],
        )
        zero_res = asyncio.run(
            ws.async_resolve_native_fixed_cost(
                hass, ed_zero, date(2027, 1, 1), date(2027, 1, 31), "electricity"
            )
        )
        assert zero_res == {
            "amount": 0.0,
            "mode": "recorded",
            "recorded_amount": 0.0,
            "estimated_amount": 0.0,
        }

        # Double-counting precedence check
        assert ws._select_base_fee(
            recorded_bf=10.0, native_bf_info=rec, estimated_bf=14.0
        ) == (10.0, "recorded_sensor", None, True)
        assert ws._select_base_fee(
            recorded_bf=0.0, native_bf_info=rec, estimated_bf=14.0
        ) == (12.0, "ha_native", "recorded", True)
        assert ws._select_base_fee(
            recorded_bf=0.0, native_bf_info={"amount": 0.0, "mode": "none"}, estimated_bf=14.0
        ) == (14.0, "toolbox_config", None, False)
    finally:
        _exit_patches(patches)
        recorder.dispose()


def test_short_term_shift_state_preservation_and_backup_pending_guard(tmp_path: Path) -> None:
    recorder = _FakeRecorder(tmp_path / "ha.db")
    hass = _FakeHass(tmp_path, recorder)
    patches = _make_recorder_patches(recorder)
    _enter_patches(patches)
    try:
        t0 = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)
        cutoff = t0 + timedelta(hours=3)
        _seed_stat(
            recorder,
            statistic_id="sensor.grid_st_src",
            unit="kWh",
            unit_class="energy",
            rows=[
                (t0 - timedelta(hours=1), 0.0, 0.0),
                (t0, 1.0, 1.0),
                (t0 + timedelta(hours=1), 2.0, 2.0),
                (t0 + timedelta(hours=2), 4.0, 4.0),  # 4 kWh * 0.30 EUR = 1.20 EUR
            ],
        )
        # Cost sensor has NO hourly rows after cutoff — ONLY short-term rows (0.10 / 0.20 EUR)
        # with distinct `state` values (7.00 / 8.00) that MUST be preserved!
        _seed_stat(
            recorder,
            statistic_id="sensor.grid_st_cost",
            unit="EUR",
            unit_class=None,
            rows=[],
            short_term_rows=[
                (cutoff + timedelta(minutes=5), 7.0, 0.10),
                (cutoff + timedelta(minutes=10), 8.0, 0.20),
            ],
        )
        before_st = _snapshot_stat(recorder, "sensor.grid_st_cost", short_term=True)

        # 1. `before_write` raising OSError MUST leave BOTH tables completely untouched!
        async def _fail_backup(_entries):
            raise OSError("disk full")

        with pytest.raises(OSError, match="disk full"):
            asyncio.run(
                async_backfill_historic_costs(
                    hass,
                    source_statistic="sensor.grid_st_src",
                    cost_statistic="sensor.grid_st_cost",
                    periods=[PricePeriod(start=date(2026, 12, 1), end=None, price=0.30)],
                    cutoff=cutoff,
                    start_bound=t0,
                    dry_run=False,
                    before_write=_fail_backup,
                )
            )
        assert _snapshot_stat(recorder, "sensor.grid_st_cost", short_term=False) == []
        assert _snapshot_stat(recorder, "sensor.grid_st_cost", short_term=True) == before_st

        # 2. Successful backfill shifts short-term sums by +1.20 EUR while preserving `state` (7.0 / 8.0)
        cb_res = asyncio.run(
            async_backfill_historic_costs(
                hass,
                source_statistic="sensor.grid_st_src",
                cost_statistic="sensor.grid_st_cost",
                periods=[PricePeriod(start=date(2026, 12, 1), end=None, price=0.30)],
                cutoff=cutoff,
                start_bound=t0,
                dry_run=False,
            )
        )
        after_lt = _snapshot_stat(recorder, "sensor.grid_st_cost", short_term=False)
        after_st = _snapshot_stat(recorder, "sensor.grid_st_cost", short_term=True)
        assert len(after_lt) == 3
        assert [(r[1], r[2]) for r in after_st] == [(7.0, 1.30), (8.0, 1.40)]

        # 3. `pending` backup MUST be refused by Undo without changing DB
        pending_rec = create_backup(
            ws._backup_dir(hass),
            module="cost_backfill",
            strategy="cost_backfill",
            update_state=True,
            entries=cb_res.backup_entries,
            status=BACKUP_STATUS_PENDING,
        )
        refuse_conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass,
                refuse_conn,
                {"id": 1, "backup_id": pending_rec.backup_id, "dry_run": False},
            )
        )
        assert refuse_conn.error is not None
        assert refuse_conn.error[0] == "invalid_status"
        assert _snapshot_stat(recorder, "sensor.grid_st_cost", short_term=True) == after_st

        # 4. `applied` backup Undo restores BOTH `statistics` (0 rows) and `statistics_short_term` (0.10 / 0.20, state 7 / 8)
        applied_rec = create_backup(
            ws._backup_dir(hass),
            module="cost_backfill",
            strategy="cost_backfill",
            update_state=True,
            entries=cb_res.backup_entries,
            status=BACKUP_STATUS_APPLIED,
        )
        undo_conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass,
                undo_conn,
                {"id": 2, "backup_id": applied_rec.backup_id, "dry_run": False},
            )
        )
        assert undo_conn.error is None
        assert _snapshot_stat(recorder, "sensor.grid_st_cost", short_term=False) == []
        assert _snapshot_stat(recorder, "sensor.grid_st_cost", short_term=True) == before_st

        # 5. Same check for `base_fee_backfill` with short-term rows only after cutoff
        _seed_stat(
            recorder,
            statistic_id="sensor.bf_st_cost",
            unit="EUR",
            unit_class=None,
            rows=[],
            short_term_rows=[
                (cutoff + timedelta(minutes=5), 9.0, 0.10),
                (cutoff + timedelta(minutes=10), 10.0, 0.20),
            ],
        )
        before_bf_st = _snapshot_stat(recorder, "sensor.bf_st_cost", short_term=True)
        bf_res = asyncio.run(
            async_backfill_base_fee(
                hass,
                cost_statistic="sensor.bf_st_cost",
                start=t0,
                cutoff=cutoff,
                periods=[FeePeriod(start=date(2026, 12, 1), end=None, monthly_fee=15.0)],
                dry_run=False,
            )
        )
        after_bf_st = _snapshot_stat(recorder, "sensor.bf_st_cost", short_term=True)
        assert after_bf_st[0][1] == 9.0
        assert after_bf_st[1][1] == 10.0
        assert after_bf_st[0][2] > 0.10
        assert after_bf_st[1][2] > 0.20

        bf_rec = create_backup(
            ws._backup_dir(hass),
            module="base_fee",
            strategy="base_fee_backfill",
            update_state=True,
            entries=bf_res.backup_entries,
            status=BACKUP_STATUS_APPLIED,
        )
        u_bf = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass,
                u_bf,
                {"id": 3, "backup_id": bf_rec.backup_id, "dry_run": False},
            )
        )
        assert u_bf.error is None
        assert _snapshot_stat(recorder, "sensor.bf_st_cost", short_term=False) == []
        assert _snapshot_stat(recorder, "sensor.bf_st_cost", short_term=True) == before_bf_st
    finally:
        _exit_patches(patches)
        recorder.dispose()


def test_null_missing_conflicts_reinsert_recovery_and_zero_native_fixed_cost(tmp_path: Path) -> None:
    from custom_components.energy_dashboard_toolbox.core.backup import update_backup_status
    from custom_components.energy_dashboard_toolbox.core.recorder_io import (
        async_shift_sums_only,
    )
    from custom_components.energy_dashboard_toolbox.modules.device_costs.calculator import (
        compute_device_costs,
    )
    from homeassistant.components.recorder.db_schema import Statistics

    recorder = _FakeRecorder(tmp_path / "ha.db")
    hass = _FakeHass(tmp_path, recorder)
    patches = _make_recorder_patches(recorder)
    _enter_patches(patches)
    try:
        t0 = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)
        catchup_dt = t0 + timedelta(hours=3)
        _seed_stat(
            recorder,
            statistic_id="sensor.gap_null",
            unit="kWh",
            unit_class="energy",
            rows=[
                (t0, 0.0, 0.0),
                (catchup_dt, 10.0, 10.0),  # 2 missing hours -> 4.0? no, ~3.33 / 6.67 kWh
            ],
        )
        before_gap = _snapshot_stat(recorder, "sensor.gap_null")
        gap_conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_data_repair_gaps_apply)(
                hass,
                gap_conn,
                {
                    "id": 1,
                    "statistic_id": "sensor.gap_null",
                    "catchup_timestamps": [catchup_dt.timestamp()],
                    "min_missing_hours": 2,
                },
            )
        )
        assert gap_conn.error is None
        gap_bid = gap_conn.result["backup_id"]

        # 1. Change first inserted row to NULL -> MUST be detected as conflict!
        with recorder.get_session() as session:
            row1 = (
                session.query(Statistics)
                .filter(Statistics.start_ts == (t0 + timedelta(hours=1)).timestamp())
                .one()
            )
            row1.sum = None
            session.commit()
        after_null = _snapshot_stat(recorder, "sensor.gap_null")

        dry_conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, dry_conn, {"id": 2, "backup_id": gap_bid, "dry_run": True}
            )
        )
        assert dry_conn.result["conflicts"] == 1
        assert dry_conn.result["conflict_details"][0]["reason"] == "sum_mismatch"
        assert dry_conn.result["conflict_details"][0]["actual_sum"] is None

        abort_conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, abort_conn, {"id": 3, "backup_id": gap_bid, "dry_run": False}
            )
        )
        assert abort_conn.error is not None
        assert abort_conn.error[0] == "conflict"
        assert _snapshot_stat(recorder, "sensor.gap_null") == after_null

        # 2. Force undo deletes both inserted rows cleanly
        force_conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, force_conn, {"id": 4, "backup_id": gap_bid, "dry_run": False, "force": True}
            )
        )
        assert force_conn.error is None
        assert _snapshot_stat(recorder, "sensor.gap_null") == before_gap

        # 3. Missing overwritten row MUST be detected as missing_row conflict & re-inserted on force=True
        _seed_stat(
            recorder,
            statistic_id="sensor.old_rec",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 0.0, 0.0), (t0 + timedelta(hours=1), 5.0, 5.0)],
        )
        _seed_stat(
            recorder,
            statistic_id="sensor.new_rec",
            unit="kWh",
            unit_class="energy",
            rows=[
                (t0 + timedelta(hours=2), 0.0, 0.0),
                (t0 + timedelta(hours=3), 1.0, 1.0),
                (t0 + timedelta(hours=4), 2.0, 2.0),
            ],
        )
        before_new_rec = _snapshot_stat(recorder, "sensor.new_rec")
        mr_conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_meter_replace_execute)(
                hass,
                mr_conn,
                {"id": 5, "old_statistic_id": "sensor.old_rec", "new_statistic_id": "sensor.new_rec"},
            )
        )
        assert mr_conn.error is None
        mr_bid = mr_conn.result["backup_id"]

        # Simulate stale `failed` flag on a genuinely committed merge + delete one overwritten row
        update_backup_status(ws._backup_dir(hass), mr_bid, BACKUP_STATUS_FAILED, error="stale race")
        with recorder.get_session() as session:
            session.query(Statistics).filter(
                Statistics.start_ts == (t0 + timedelta(hours=3)).timestamp()
            ).delete(synchronize_session=False)
            session.commit()

        # Missing overwritten row under `failed` recovery MUST abort as `ambiguous_recovery`
        # (could have been deleted independently) without modifying the DB.
        after_delete = _snapshot_stat(recorder, "sensor.new_rec")
        mr_failed = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, mr_failed, {"id": 60, "backup_id": mr_bid, "dry_run": False, "force": True}
            )
        )
        assert mr_failed.error is not None and mr_failed.error[0] == "ambiguous_recovery"
        assert _snapshot_stat(recorder, "sensor.new_rec") == after_delete

        # Once marked `applied`, explicit `force=True` cleanly re-inserts the missing overwritten row.
        update_backup_status(ws._backup_dir(hass), mr_bid, BACKUP_STATUS_APPLIED)
        mr_dry = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, mr_dry, {"id": 6, "backup_id": mr_bid, "dry_run": False, "force": True}
            )
        )
        assert mr_dry.error is None
        assert _snapshot_stat(recorder, "sensor.new_rec") == before_new_rec

        # 4. Concurrent unbacked row is NOT shifted when explicit target_timestamps are passed
        _seed_stat(
            recorder,
            statistic_id="sensor.shift_guard",
            unit="EUR",
            unit_class=None,
            rows=[
                (t0, 1.0, 1.0),
                (t0 + timedelta(hours=1), 2.0, 2.0),  # simulating unbacked concurrent row
            ],
        )
        asyncio.run(
            async_shift_sums_only(
                hass,
                statistic_id="sensor.shift_guard",
                adjustment=5.0,
                target_timestamps=[t0.timestamp()],
                table=TABLE_STATISTICS,
            )
        )
        sg = _snapshot_stat(recorder, "sensor.shift_guard")
        assert [(r[1], r[2]) for r in sg] == [(1.0, 6.0), (2.0, 2.0)]

        # 5. Explicit 0.00 EUR `recorded` native fixed_cost MUST NOT be replaced by toolbox_config!
        zero_info = {"amount": 0.0, "mode": "recorded", "recorded_amount": 0.0, "estimated_amount": 0.0}
        assert ws._select_base_fee(
            recorded_bf=0.0, native_bf_info=zero_info, estimated_bf=14.0
        ) == (0.0, "ha_native", "recorded", True)

        dc_zero = compute_device_costs(
            grid_deltas_kwh={t0.timestamp(): 10.0},
            device_deltas_kwh={},
            price_periods=[],
            flat_price=0.30,
            base_fee_configs=[
                {
                    "energy_type": "electricity",
                    "periods": [{"start": "2026-01-01", "end": None, "fee": 14.0, "billing_cycle": "monthly"}],
                }
            ],
            to_local=lambda dt: dt,
            native_fixed_cost_amount=0.0,
            native_fixed_cost_mode="recorded",
        )
        assert dc_zero["base_fee_source"] == "ha_native"
        assert dc_zero["native_fixed_cost_mode"] == "recorded"
        assert dc_zero["base_fee_cost"] == 0.0
        assert dc_zero["native_fixed_cost_overlap"] is True
    finally:
        _exit_patches(patches)
        recorder.dispose()


def test_idempotent_legacy_undo_partial_recovery_and_ended_fixed_cost(tmp_path: Path) -> None:
    from custom_components.energy_dashboard_toolbox.core.models import BackupEntry

    recorder = _FakeRecorder(tmp_path / "ha.db")
    hass = _FakeHass(tmp_path, recorder)
    patches = _make_recorder_patches(recorder)
    _enter_patches(patches)
    try:
        t0 = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)

        # 1. Legacy Undo with 2 offset entries: crash after entry 1 -> retry MUST NOT double-invert entry 1!
        _seed_stat(
            recorder,
            statistic_id="sensor.legacy_adj",
            unit="kWh",
            unit_class="energy",
            rows=[
                (t0, 10.0, 12.0),  # +2.0 applied previously
                (t0 + timedelta(hours=1), 20.0, 25.0),  # +2.0 + +3.0 = +5.0 applied previously
            ],
        )
        legacy_rec = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="legacy_adjust",
            update_state=False,
            status=BACKUP_STATUS_APPLIED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.legacy_adj",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=None,
                    new_state=None,
                    old_sum=10.0,
                    applied_adjustment=2.0,
                    state_updated=False,
                    action="adjust",
                ),
                BackupEntry(
                    statistic_id="sensor.legacy_adj",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=(t0 + timedelta(hours=1)).timestamp(),
                    old_state=None,
                    new_state=None,
                    old_sum=22.0,
                    applied_adjustment=3.0,
                    state_updated=False,
                    action="adjust",
                ),
            ],
        )
        calls = {"n": 0}
        orig_adjust = recorder.async_adjust_statistics

        def _fail_second_adjust(statistic_id, start_time, sum_adjustment, adjustment_unit):
            calls["n"] += 1
            if calls["n"] == 2:
                raise RuntimeError("simulated crash on second offset")
            return orig_adjust(statistic_id, start_time, sum_adjustment, adjustment_unit)

        with patch.object(recorder, "async_adjust_statistics", side_effect=_fail_second_adjust):
            with pytest.raises(RuntimeError, match="simulated crash"):
                asyncio.run(
                    _unwrap(ws.ws_backup_undo)(
                        hass, _FakeConn(), {"id": 1, "backup_id": legacy_rec.backup_id, "dry_run": False}
                    )
                )

        mid_rec = load_backup(ws._backup_dir(hass), legacy_rec.backup_id)
        assert mid_rec.entries[0].undone is True
        assert mid_rec.entries[1].undone is False
        assert [r[2] for r in _snapshot_stat(recorder, "sensor.legacy_adj")] == [10.0, 23.0]

        # Retry Undo MUST skip entry 0 and only invert entry 1 (-3.0) -> exact [10.0, 20.0]!
        retry_conn = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, retry_conn, {"id": 2, "backup_id": legacy_rec.backup_id, "dry_run": False}
            )
        )
        assert retry_conn.error is None
        assert [r[2] for r in _snapshot_stat(recorder, "sensor.legacy_adj")] == [10.0, 20.0]

        # 2. Partial `pending` recovery: only committed entry is undone; unapplied row stays untouched!
        _seed_stat(
            recorder,
            statistic_id="sensor.part_rec",
            unit="kWh",
            unit_class="energy",
            rows=[
                (t0, 5.0, 5.0),  # committed insert
                (t0 + timedelta(hours=1), 10.0, 10.0),  # untouched overwrite (still old_sum=10)
            ],
        )
        pend_rec = create_backup(
            ws._backup_dir(hass),
            module="data_repair",
            strategy="partial_crash",
            update_state=False,
            status=BACKUP_STATUS_PENDING,
            entries=[
                BackupEntry(
                    statistic_id="sensor.part_rec",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=None,
                    new_state=5.0,
                    old_sum=None,
                    applied_adjustment=0.0,
                    state_updated=False,
                    action="insert",
                    new_sum=5.0,
                ),
                BackupEntry(
                    statistic_id="sensor.part_rec",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=(t0 + timedelta(hours=1)).timestamp(),
                    old_state=10.0,
                    new_state=20.0,
                    old_sum=10.0,
                    applied_adjustment=0.0,
                    state_updated=False,
                    action="overwrite",
                    new_sum=20.0,
                ),
            ],
        )
        p_refuse = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, p_refuse, {"id": 3, "backup_id": pend_rec.backup_id, "dry_run": False}
            )
        )
        assert p_refuse.error is not None and p_refuse.error[0] == "invalid_status"

        p_force = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, p_force, {"id": 4, "backup_id": pend_rec.backup_id, "dry_run": False, "force": True}
            )
        )
        assert p_force.error is None
        assert p_force.result["deleted_rows"] == 1
        assert p_force.result["restored_rows"] == 0
        # Row at t0 deleted, untouched row at t0+1h stayed at exact (10.0, 10.0)!
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.part_rec")] == [(10.0, 10.0)]

        # 3. Native fixed_cost sensor whose history ENDED BEFORE query window MUST be `estimated`, NOT `recorded` 0 EUR!
        hass.data["energy"] = {
            "fixed_cost_sensors": {
                "fc-dead": "sensor.strom_dead_fixed_cost",
            }
        }
        ed_dead = {
            "fixed_costs": [
                {
                    "id": "fc-dead",
                    "resource": "electricity",
                    "name": "Stopped Fee",
                    "number_amount": 15.0,
                    "entity_amount": None,
                    "period": "month",
                }
            ]
        }
        _seed_stat(
            recorder,
            statistic_id="sensor.strom_dead_fixed_cost",
            unit="EUR",
            unit_class=None,
            rows=[
                (datetime(2026, 10, 1, 0, 0, tzinfo=timezone.utc), 0.0, 0.0),
                (datetime(2026, 11, 15, 0, 0, tzinfo=timezone.utc), 15.0, 15.0),
            ],
        )
        dead_res = asyncio.run(
            ws.async_resolve_native_fixed_cost(
                hass, ed_dead, date(2027, 1, 1), date(2027, 1, 31), "electricity"
            )
        )
        assert dead_res == {
            "amount": 15.0,
            "mode": "estimated",
            "recorded_amount": 0.0,
            "estimated_amount": 15.0,
        }
    finally:
        _exit_patches(patches)
        recorder.dispose()


def test_recovery_ambiguity_unproven_adjust_and_crash_before_undone_persist(tmp_path: Path) -> None:
    from custom_components.energy_dashboard_toolbox.core.models import BackupEntry

    recorder = _FakeRecorder(tmp_path / "ha.db")
    hass = _FakeHass(tmp_path, recorder)
    patches = _make_recorder_patches(recorder)
    _enter_patches(patches)
    try:
        t0 = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)

        # 1. `pending`/`failed` + `force=True` MUST NOT invert an unproven `adjust` (old_sum=None)
        _seed_stat(
            recorder,
            statistic_id="sensor.unproven_adj",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 10.0, 10.0)],
        )
        before_unproven = _snapshot_stat(recorder, "sensor.unproven_adj")
        unproven_rec = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="unproven",
            update_state=False,
            status=BACKUP_STATUS_FAILED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.unproven_adj",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=None,
                    new_state=None,
                    old_sum=None,
                    applied_adjustment=5.0,
                    state_updated=False,
                    action="adjust",
                )
            ],
        )
        c1 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c1, {"id": 1, "backup_id": unproven_rec.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c1.error is not None and c1.error[0] == "ambiguous_recovery"
        assert _snapshot_stat(recorder, "sensor.unproven_adj") == before_unproven

        # 2. `failed` + `force=True` with proven NOT-executed `adjust` (cur == old_sum) skips safely!
        not_exec_rec = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="not_exec",
            update_state=False,
            status=BACKUP_STATUS_FAILED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.unproven_adj",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=None,
                    new_state=None,
                    old_sum=10.0,
                    applied_adjustment=5.0,
                    state_updated=False,
                    action="adjust",
                )
            ],
        )
        c2 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c2, {"id": 2, "backup_id": not_exec_rec.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c2.error is not None and c2.error[0] == "invalid_status"
        assert _snapshot_stat(recorder, "sensor.unproven_adj") == before_unproven

        # 3. `pending` `insert` where a foreign/changed row exists MUST abort as `ambiguous_recovery`!
        _seed_stat(
            recorder,
            statistic_id="sensor.ambig_ins",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 99.0, 99.0)],
        )
        before_ins = _snapshot_stat(recorder, "sensor.ambig_ins")
        ambig_ins_rec = create_backup(
            ws._backup_dir(hass),
            module="data_repair",
            strategy="ambig_ins",
            update_state=False,
            status=BACKUP_STATUS_PENDING,
            entries=[
                BackupEntry(
                    statistic_id="sensor.ambig_ins",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=None,
                    new_state=None,
                    old_sum=None,
                    applied_adjustment=0.0,
                    state_updated=False,
                    action="insert",
                    new_sum=4.0,
                    sum_recorded=True,
                    state_recorded=True,
                )
            ],
        )
        c3 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c3, {"id": 3, "backup_id": ambig_ins_rec.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c3.error is not None and c3.error[0] == "ambiguous_recovery"
        assert _snapshot_stat(recorder, "sensor.ambig_ins") == before_ins

        # 4. `pending` `overwrite` matching neither old nor new MUST abort as `ambiguous_recovery`!
        _seed_stat(
            recorder,
            statistic_id="sensor.ambig_ow",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 50.0, 50.0)],
        )
        before_ow = _snapshot_stat(recorder, "sensor.ambig_ow")
        ambig_ow_rec = create_backup(
            ws._backup_dir(hass),
            module="meter_replace",
            strategy="ambig_ow",
            update_state=False,
            status=BACKUP_STATUS_PENDING,
            entries=[
                BackupEntry(
                    statistic_id="sensor.ambig_ow",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=1.0,
                    new_state=10.0,
                    old_sum=1.0,
                    applied_adjustment=9.0,
                    state_updated=True,
                    action="overwrite",
                    new_sum=10.0,
                )
            ],
        )
        c4 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c4, {"id": 4, "backup_id": ambig_ow_rec.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c4.error is not None and c4.error[0] == "ambiguous_recovery"
        assert _snapshot_stat(recorder, "sensor.ambig_ow") == before_ow

        # 5. Crash AFTER Recorder applied undo offset, BEFORE `undone=True` persisted:
        # Retry MUST see `undo_state="in_progress"` + `cur_sum == target_undo_sum` and NOT double-invert!
        _seed_stat(
            recorder,
            statistic_id="sensor.crash_win",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 10.0, 10.0)],  # already reverted from 15.0 -> 10.0 before crash!
        )
        crash_rec = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="crash_window",
            update_state=False,
            status=BACKUP_STATUS_APPLIED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.crash_win",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=None,
                    new_state=None,
                    old_sum=10.0,
                    applied_adjustment=5.0,
                    state_updated=False,
                    action="adjust",
                    undone=False,
                    undo_state="in_progress",
                    pre_undo_sum=15.0,
                    target_undo_sum=10.0,
                )
            ],
        )
        c5 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c5, {"id": 5, "backup_id": crash_rec.backup_id, "dry_run": False}
            )
        )
        assert c5.error is None
        # Sum MUST stay at 10.0 (NOT drop to 5.0 by double-inversion!)
        assert [r[2] for r in _snapshot_stat(recorder, "sensor.crash_win")] == [10.0]
        assert load_backup(ws._backup_dir(hass), crash_rec.backup_id).entries[0].undone is True
        assert load_backup(ws._backup_dir(hass), crash_rec.backup_id).status == BACKUP_STATUS_REVERTED

        # 6. `in_progress` crash window where DB is at an UNKNOWN sum (neither pre nor target) -> MUST abort!
        _seed_stat(
            recorder,
            statistic_id="sensor.crash_ambig",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 77.0, 77.0)],
        )
        crash_ambig_rec = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="crash_ambig",
            update_state=False,
            status=BACKUP_STATUS_APPLIED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.crash_ambig",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=None,
                    new_state=None,
                    old_sum=10.0,
                    applied_adjustment=5.0,
                    state_updated=False,
                    action="adjust",
                    undone=False,
                    undo_state="in_progress",
                    pre_undo_sum=15.0,
                    target_undo_sum=10.0,
                )
            ],
        )
        c6 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c6, {"id": 6, "backup_id": crash_ambig_rec.backup_id, "dry_run": False}
            )
        )
        assert c6.error is not None and c6.error[0] == "ambiguous_undo"
        assert [r[2] for r in _snapshot_stat(recorder, "sensor.crash_ambig")] == [77.0]
    finally:
        _exit_patches(patches)
        recorder.dispose()


def test_interrupted_sum_state_undo_state_only_null_and_missing_anchor(tmp_path: Path) -> None:
    from custom_components.energy_dashboard_toolbox.core.models import BackupEntry

    recorder = _FakeRecorder(tmp_path / "ha.db")
    hass = _FakeHass(tmp_path, recorder)
    patches = _make_recorder_patches(recorder)
    _enter_patches(patches)
    try:
        t0 = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)

        # 1. Interrupted Undo: sum ALREADY reverted (10 -> 110), state STILL 10 (expected 110)!
        # Retry MUST skip sum (no double-inversion to 210!) and restore state to 110.
        _seed_stat(
            recorder,
            statistic_id="sensor.sum_done_state_pending",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 10.0, 110.0)],
        )
        interrupted_rec = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="zero_drop",
            update_state=True,
            status=BACKUP_STATUS_APPLIED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.sum_done_state_pending",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=110.0,
                    new_state=10.0,
                    old_sum=110.0,
                    applied_adjustment=-100.0,
                    state_updated=True,
                    action="adjust",
                    undone=False,
                    undo_state="in_progress",
                    pre_undo_sum=10.0,
                    target_undo_sum=110.0,
                )
            ],
        )
        c1 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c1, {"id": 1, "backup_id": interrupted_rec.backup_id, "dry_run": False}
            )
        )
        assert c1.error is None
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.sum_done_state_pending")] == [
            (110.0, 110.0)
        ]
        assert load_backup(ws._backup_dir(hass), interrupted_rec.backup_id).status == BACKUP_STATUS_REVERTED

        # Repeated Undo is a clean no-op
        c1_repeat = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c1_repeat, {"id": 11, "backup_id": interrupted_rec.backup_id, "dry_run": False}
            )
        )
        assert c1_repeat.result["already_reverted"] is True
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.sum_done_state_pending")] == [
            (110.0, 110.0)
        ]

        # 2. State-only Undo restoring NULL (old_state=None, applied_adjustment=0.0)
        _seed_stat(
            recorder,
            statistic_id="sensor.state_only_null",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 42.0, 100.0)],
        )
        so_rec = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="state_only",
            update_state=True,
            status=BACKUP_STATUS_APPLIED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.state_only_null",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=None,
                    new_state=42.0,
                    old_sum=100.0,
                    applied_adjustment=0.0,
                    state_updated=True,
                    action="adjust",
                )
            ],
        )
        c2 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c2, {"id": 2, "backup_id": so_rec.backup_id, "dry_run": False}
            )
        )
        assert c2.error is None
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.state_only_null")] == [
            (None, 100.0)
        ]

        # 3. Missing anchor row on regular `adjust` Undo MUST abort BEFORE shifting subsequent sums!
        _seed_stat(
            recorder,
            statistic_id="sensor.missing_anchor",
            unit="kWh",
            unit_class="energy",
            rows=[(t0 + timedelta(hours=1), 10.0, 10.0)],  # anchor at t0 is missing!
        )
        before_ma = _snapshot_stat(recorder, "sensor.missing_anchor")
        ma_rec = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="missing_anchor",
            update_state=False,
            status=BACKUP_STATUS_APPLIED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.missing_anchor",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=None,
                    new_state=None,
                    old_sum=110.0,
                    applied_adjustment=-100.0,
                    state_updated=False,
                    action="adjust",
                )
            ],
        )
        c3 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c3, {"id": 3, "backup_id": ma_rec.backup_id, "dry_run": False}
            )
        )
        assert c3.error is not None and c3.error[0] == "ambiguous_undo"
        assert _snapshot_stat(recorder, "sensor.missing_anchor") == before_ma
        assert load_backup(ws._backup_dir(hass), ma_rec.backup_id).status == BACKUP_STATUS_APPLIED

        # 4. Anchor row with NULL sum on regular `adjust` Undo MUST abort BEFORE writing!
        _seed_stat(
            recorder,
            statistic_id="sensor.null_anchor",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 10.0, None), (t0 + timedelta(hours=1), 20.0, 20.0)],
        )
        before_na = _snapshot_stat(recorder, "sensor.null_anchor")
        na_rec = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="null_anchor",
            update_state=False,
            status=BACKUP_STATUS_APPLIED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.null_anchor",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=None,
                    new_state=None,
                    old_sum=110.0,
                    applied_adjustment=-100.0,
                    state_updated=False,
                    action="adjust",
                )
            ],
        )
        c4 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c4, {"id": 4, "backup_id": na_rec.backup_id, "dry_run": False}
            )
        )
        assert c4.error is not None and c4.error[0] == "ambiguous_undo"
        assert _snapshot_stat(recorder, "sensor.null_anchor") == before_na
    finally:
        _exit_patches(patches)
        recorder.dispose()


def test_failed_and_pending_recovery_sum_state_separation_and_state_only(tmp_path: Path) -> None:
    from custom_components.energy_dashboard_toolbox.core.models import BackupEntry

    recorder = _FakeRecorder(tmp_path / "ha.db")
    hass = _FakeHass(tmp_path, recorder)
    patches = _make_recorder_patches(recorder)
    _enter_patches(patches)
    try:
        t0 = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)

        # 1. Exact repro: status=failed, undo_state=in_progress, pre=10, target=110,
        # DB currently has sum=110 (already reverted) and state=10 (still needs restore to 110)!
        _seed_stat(
            recorder,
            statistic_id="sensor.failed_ip",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 10.0, 110.0)],
        )
        fip_rec = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="zero_drop",
            update_state=True,
            status=BACKUP_STATUS_FAILED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.failed_ip",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=110.0,
                    new_state=10.0,
                    old_sum=110.0,
                    applied_adjustment=-100.0,
                    state_updated=True,
                    action="adjust",
                    undo_state="in_progress",
                    pre_undo_sum=10.0,
                    target_undo_sum=110.0,
                )
            ],
        )
        c1 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c1, {"id": 1, "backup_id": fip_rec.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c1.error is None
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.failed_ip")] == [(110.0, 110.0)]
        assert load_backup(ws._backup_dir(hass), fip_rec.backup_id).status == BACKUP_STATUS_REVERTED

        # Repeat Undo is a clean no-op
        c1_rep = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c1_rep, {"id": 11, "backup_id": fip_rec.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c1_rep.result["already_reverted"] is True
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.failed_ip")] == [(110.0, 110.0)]

        # 2. Same scenario with `status=pending` and an EXTERNAL state edit (99.0) -> MUST abort as `ambiguous_recovery`!
        _seed_stat(
            recorder,
            statistic_id="sensor.pending_ext_state",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 99.0, 110.0)],
        )
        before_ext = _snapshot_stat(recorder, "sensor.pending_ext_state")
        p_ext = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="zero_drop",
            update_state=True,
            status=BACKUP_STATUS_PENDING,
            entries=[
                BackupEntry(
                    statistic_id="sensor.pending_ext_state",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=110.0,
                    new_state=10.0,
                    old_sum=110.0,
                    applied_adjustment=-100.0,
                    state_updated=True,
                    action="adjust",
                    undo_state="in_progress",
                    pre_undo_sum=10.0,
                    target_undo_sum=110.0,
                )
            ],
        )
        c2 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c2, {"id": 2, "backup_id": p_ext.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c2.error is not None and c2.error[0] == "ambiguous_recovery"
        assert _snapshot_stat(recorder, "sensor.pending_ext_state") == before_ext

        # 3. State-only recovery (`applied_adjustment=0.0`): unchanged sum MUST NOT prove execution!
        _seed_stat(
            recorder,
            statistic_id="sensor.so_not_exec",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 110.0, 100.0)],  # state is STILL old_state=110.0 -> NOT executed!
        )
        so_ne = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="state_only",
            update_state=True,
            status=BACKUP_STATUS_FAILED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.so_not_exec",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=110.0,
                    new_state=10.0,
                    old_sum=100.0,
                    applied_adjustment=0.0,
                    state_updated=True,
                    action="adjust",
                )
            ],
        )
        c3 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c3, {"id": 3, "backup_id": so_ne.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c3.error is not None and c3.error[0] == "invalid_status"
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.so_not_exec")] == [(110.0, 100.0)]

        # 4. State-only recovery restoring NULL (old_state=None, new_state=42.0, cur_state=42.0)
        _seed_stat(
            recorder,
            statistic_id="sensor.so_exec_null",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 42.0, 100.0)],
        )
        so_ex = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="state_only",
            update_state=True,
            status=BACKUP_STATUS_PENDING,
            entries=[
                BackupEntry(
                    statistic_id="sensor.so_exec_null",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=None,
                    new_state=42.0,
                    old_sum=100.0,
                    applied_adjustment=0.0,
                    state_updated=True,
                    action="adjust",
                )
            ],
        )
        c4 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c4, {"id": 4, "backup_id": so_ex.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c4.error is None
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.so_exec_null")] == [(None, 100.0)]
    finally:
        _exit_patches(patches)
        recorder.dispose()


def test_partial_adjust_recovery_sum_state_combos_null_and_retry(tmp_path: Path) -> None:
    from custom_components.energy_dashboard_toolbox.core.models import BackupEntry

    recorder = _FakeRecorder(tmp_path / "ha.db")
    hass = _FakeHass(tmp_path, recorder)
    patches = _make_recorder_patches(recorder)
    _enter_patches(patches)
    try:
        t0 = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)

        # 1. Exact repro: failed adjust planned state 10->12 AND sum +2 (10->12),
        # DB only applied state: (12.0, 10.0). Force undo MUST restore (10.0, 10.0), NOT (10.0, 8.0)!
        _seed_stat(
            recorder,
            statistic_id="sensor.part_state_only",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 12.0, 10.0)],
        )
        r1 = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="partial_state_only",
            update_state=True,
            status=BACKUP_STATUS_FAILED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.part_state_only",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=10.0,
                    new_state=12.0,
                    old_sum=10.0,
                    applied_adjustment=2.0,
                    state_updated=True,
                    action="adjust",
                )
            ],
        )
        # dry_run=True MUST NOT mutate DB or persist narrowed flags
        c1_dry = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c1_dry, {"id": 10, "backup_id": r1.backup_id, "dry_run": True, "force": True}
            )
        )
        assert c1_dry.error is None
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.part_state_only")] == [(12.0, 10.0)]
        dry_loaded = load_backup(ws._backup_dir(hass), r1.backup_id)
        assert dry_loaded.entries[0].sum_executed is None
        assert dry_loaded.entries[0].state_executed is None

        c1 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c1, {"id": 1, "backup_id": r1.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c1.error is None
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.part_state_only")] == [(10.0, 10.0)]
        r1_after = load_backup(ws._backup_dir(hass), r1.backup_id)
        assert r1_after.status == BACKUP_STATUS_REVERTED
        assert r1_after.entries[0].sum_executed is False
        assert r1_after.entries[0].state_executed is True
        assert r1_after.entries[0].applied_adjustment == 2.0  # audit preserved

        # Repeat undo is a clean no-op
        c1_rep = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c1_rep, {"id": 11, "backup_id": r1.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c1_rep.result["already_reverted"] is True
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.part_state_only")] == [(10.0, 10.0)]

        # 2. Sum-only executed: DB has (10.0, 12.0) -> restores (10.0, 10.0) without touching state
        _seed_stat(
            recorder,
            statistic_id="sensor.part_sum_only",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 10.0, 12.0)],
        )
        r2 = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="partial_sum_only",
            update_state=True,
            status=BACKUP_STATUS_FAILED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.part_sum_only",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=10.0,
                    new_state=12.0,
                    old_sum=10.0,
                    applied_adjustment=2.0,
                    state_updated=True,
                    action="adjust",
                )
            ],
        )
        c2 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c2, {"id": 2, "backup_id": r2.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c2.error is None
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.part_sum_only")] == [(10.0, 10.0)]
        r2_after = load_backup(ws._backup_dir(hass), r2.backup_id)
        assert r2_after.entries[0].sum_executed is True
        assert r2_after.entries[0].state_executed is False

        # 3. Both executed: DB has (12.0, 12.0) -> restores (10.0, 10.0)
        _seed_stat(
            recorder,
            statistic_id="sensor.part_both",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 12.0, 12.0)],
        )
        r3 = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="partial_both",
            update_state=True,
            status=BACKUP_STATUS_FAILED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.part_both",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=10.0,
                    new_state=12.0,
                    old_sum=10.0,
                    applied_adjustment=2.0,
                    state_updated=True,
                    action="adjust",
                )
            ],
        )
        c3 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c3, {"id": 3, "backup_id": r3.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c3.error is None
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.part_both")] == [(10.0, 10.0)]
        r3_after = load_backup(ws._backup_dir(hass), r3.backup_id)
        assert r3_after.entries[0].sum_executed is True
        assert r3_after.entries[0].state_executed is True

        # 4. Neither executed: DB has (10.0, 10.0) -> refuses invalid_status, DB untouched
        _seed_stat(
            recorder,
            statistic_id="sensor.part_neither",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 10.0, 10.0)],
        )
        r4 = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="partial_neither",
            update_state=True,
            status=BACKUP_STATUS_FAILED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.part_neither",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=10.0,
                    new_state=12.0,
                    old_sum=10.0,
                    applied_adjustment=2.0,
                    state_updated=True,
                    action="adjust",
                )
            ],
        )
        c4 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c4, {"id": 4, "backup_id": r4.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c4.error is not None and c4.error[0] == "invalid_status"
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.part_neither")] == [(10.0, 10.0)]

        # 5. NULL->number state-only executed (sum +2 NOT executed): (12.0, 10.0) -> (None, 10.0)
        _seed_stat(
            recorder,
            statistic_id="sensor.part_null_to_num",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 12.0, 10.0)],
        )
        r5 = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="partial_null_to_num",
            update_state=True,
            status=BACKUP_STATUS_FAILED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.part_null_to_num",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=None,
                    new_state=12.0,
                    old_sum=10.0,
                    applied_adjustment=2.0,
                    state_updated=True,
                    action="adjust",
                )
            ],
        )
        c5 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c5, {"id": 5, "backup_id": r5.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c5.error is None
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.part_null_to_num")] == [(None, 10.0)]
        r5_after = load_backup(ws._backup_dir(hass), r5.backup_id)
        assert r5_after.entries[0].sum_executed is False
        assert r5_after.entries[0].state_executed is True

        # 6. number->NULL state-only executed (sum +2 NOT executed): (None, 10.0) -> (12.0, 10.0)
        _seed_stat(
            recorder,
            statistic_id="sensor.part_num_to_null",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, None, 10.0)],
        )
        r6 = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="partial_num_to_null",
            update_state=True,
            status=BACKUP_STATUS_FAILED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.part_num_to_null",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=12.0,
                    new_state=None,
                    old_sum=10.0,
                    applied_adjustment=2.0,
                    state_updated=True,
                    state_recorded=True,
                    action="adjust",
                )
            ],
        )
        c6 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c6, {"id": 6, "backup_id": r6.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c6.error is None
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.part_num_to_null")] == [(12.0, 10.0)]
        r6_after = load_backup(ws._backup_dir(hass), r6.backup_id)
        assert r6_after.entries[0].sum_executed is False
        assert r6_after.entries[0].state_executed is True

        # 7. Retry after partial-failure crash with persisted `in_progress` + `sum_executed=False, state_executed=True`
        _seed_stat(
            recorder,
            statistic_id="sensor.part_retry",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 12.0, 10.0)],
        )
        r7 = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="partial_retry",
            update_state=True,
            status=BACKUP_STATUS_FAILED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.part_retry",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=10.0,
                    new_state=12.0,
                    old_sum=10.0,
                    applied_adjustment=2.0,
                    state_updated=True,
                    action="adjust",
                    undo_state="in_progress",
                    pre_undo_sum=10.0,
                    target_undo_sum=10.0,
                    sum_executed=False,
                    state_executed=True,
                )
            ],
        )
        c7 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c7, {"id": 7, "backup_id": r7.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c7.error is None
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.part_retry")] == [(10.0, 10.0)]
        assert load_backup(ws._backup_dir(hass), r7.backup_id).status == BACKUP_STATUS_REVERTED

        # 8. No-op state (old_state == new_state == 10.0) with unexecuted sum MUST NOT trigger recovery
        _seed_stat(
            recorder,
            statistic_id="sensor.part_noop_state",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 10.0, 10.0)],
        )
        r8 = create_backup(
            ws._backup_dir(hass),
            module="spike_cleaner",
            strategy="partial_noop_state",
            update_state=True,
            status=BACKUP_STATUS_FAILED,
            entries=[
                BackupEntry(
                    statistic_id="sensor.part_noop_state",
                    table=TABLE_STATISTICS,
                    unit_of_measurement="kWh",
                    start_ts=t0.timestamp(),
                    old_state=10.0,
                    new_state=10.0,
                    old_sum=10.0,
                    applied_adjustment=2.0,
                    state_updated=True,
                    action="adjust",
                )
            ],
        )
        c8 = _FakeConn()
        asyncio.run(
            _unwrap(ws.ws_backup_undo)(
                hass, c8, {"id": 8, "backup_id": r8.backup_id, "dry_run": False, "force": True}
            )
        )
        assert c8.error is not None and c8.error[0] == "invalid_status"
        assert [(r[1], r[2]) for r in _snapshot_stat(recorder, "sensor.part_noop_state")] == [(10.0, 10.0)]
    finally:
        _exit_patches(patches)
        recorder.dispose()


def test_heat_resource_health_backfill_bill_check_tariff_sim_and_fixed_costs(tmp_path: Path) -> None:
    from custom_components.energy_dashboard_toolbox.core.health import async_run_health_check

    recorder = _FakeRecorder(tmp_path / "ha.db")
    hass = _FakeHass(tmp_path, recorder)
    patches = _make_recorder_patches(recorder)
    _enter_patches(patches)
    try:
        t0 = datetime(2027, 1, 2, 0, 0, tzinfo=timezone.utc)
        # Seed a district heating sensor in GJ (3.6 GJ delta == 1000.0 kWh)
        _seed_stat(
            recorder,
            statistic_id="sensor.district_heat",
            unit="GJ",
            unit_class="energy",
            rows=[
                (t0, 10.0, 10.0),
                (t0 + timedelta(hours=1), 13.6, 13.6),
            ],
        )
        # Another heat sensor with unit_class=None to ensure GJ unit filter blocks it from cost targets
        _seed_stat(
            recorder,
            statistic_id="sensor.heat_aux_gj",
            unit="GJ",
            unit_class=None,
            rows=[(t0, 1.0, 1.0)],
        )
        _seed_stat(
            recorder,
            statistic_id="sensor.district_heat_cost",
            unit="EUR",
            unit_class=None,
            rows=[
                (t0, 0.0, 0.0),
                (t0 + timedelta(hours=1), 120.0, 120.0),
            ],
        )
        _seed_stat(
            recorder,
            statistic_id="sensor.heat_fixed_cost",
            unit="EUR",
            unit_class=None,
            rows=[
                (datetime(2026, 12, 31, 23, 0, tzinfo=timezone.utc), 0.0, 0.0),
                (datetime(2027, 1, 1, 0, 0, tzinfo=timezone.utc), 40.0, 40.0),
            ],
        )

        ed_data = {
            "sources": [
                {
                    "resource": "heat",
                    "type": "meter",
                    "stat_energy_from": "sensor.district_heat",
                    "stat_cost": "sensor.district_heat_cost",
                },
                {
                    "resource": "heat",
                    "type": "meter",
                    "stat_energy_from": "sensor.heat_no_cost",
                    "stat_cost": None,
                },
            ],
            "devices": [
                {"resource": "heat", "stat_consumption": "sensor.radiator_living", "name": "Living Radiator"},
            ],
            "fixed_costs": [
                {
                    "id": "fc-heat",
                    "resource": "heat",
                    "name": "District heat fee",
                    "number_amount": 40.0,
                    "entity_amount": None,
                    "period": "month",
                }
            ],
        }
        hass.data["energy"] = {"fixed_cost_sensors": {"fc-heat": "sensor.heat_fixed_cost"}}
        _seed_stat(
            recorder,
            statistic_id="sensor.heat_no_cost",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 0.0, 0.0)],
        )

        from homeassistant.components.recorder.db_schema import StatisticsMeta

        async def _fake_list_stat_ids(_hass, statistic_type="sum", **_kwargs):
            with recorder.get_session() as session:
                rows = session.query(StatisticsMeta).all()
                return [
                    {
                        "statistic_id": m.statistic_id,
                        "statistics_unit_of_measurement": m.unit_of_measurement,
                        "unit_class": m.unit_class,
                    }
                    for m in rows
                ]

        with patch(
            "custom_components.energy_dashboard_toolbox.core.health.async_get_energy_dashboard_data",
            return_value=ed_data,
        ), patch.object(
            ws, "async_get_energy_dashboard_data", return_value=ed_data
        ), patch.object(
            ws, "_get_entry", return_value=None
        ), patch(
            "homeassistant.components.recorder.statistics.async_list_statistic_ids",
            side_effect=_fake_list_stat_ids,
        ):
            # 1. Health check flags missing cost on `heat` and marks supports_cost=True
            health = asyncio.run(async_run_health_check(hass))
            by_sid = {s["statistic_id"]: s for s in health["sources"]}
            assert by_sid["sensor.district_heat"]["supports_cost"] is True
            assert by_sid["sensor.heat_no_cost"]["status"] == "info"
            assert any(
                i["statistic_id"] == "sensor.heat_no_cost" and i["code"] == "missing_cost"
                for i in health["issues"]
            )

            # 2. Cost backfill list keeps GJ unit and excludes GJ sensors from cost targets
            cb_conn = _FakeConn()
            asyncio.run(_unwrap(ws.ws_cost_backfill_list)(hass, cb_conn, {"id": 1}))
            assert cb_conn.error is None
            all_src = {s["statistic_id"]: s for s in cb_conn.result["all_energy_sources"]}
            assert all_src["sensor.district_heat"]["unit"] == "GJ"
            assert "sensor.district_heat" not in cb_conn.result["all_cost_statistics"]
            assert "sensor.heat_aux_gj" not in cb_conn.result["all_cost_statistics"]
            assert "sensor.district_heat_cost" in cb_conn.result["all_cost_statistics"]

            # 3. Native fixed_costs resolves recorded heat fee (40.00 EUR)
            fc = asyncio.run(
                ws.async_resolve_native_fixed_cost(
                    hass, ed_data, date(2027, 1, 1), date(2027, 1, 31), "heat"
                )
            )
            assert fc == {
                "amount": 40.0,
                "mode": "recorded",
                "recorded_amount": 40.0,
                "estimated_amount": 0.0,
            }

            # 4. Bill check converts 3.6 GJ -> 1000.0 kWh and exposes heat in available_types
            bc = asyncio.run(
                ws._compute_bill_check_payload(
                    hass,
                    "heat",
                    overrides={
                        "start": "2027-01-01",
                        "end": "2027-01-31",
                        "monthly_prepayment": 200.0,
                    },
                )
            )
            assert bc["unit"] == "kWh"
            assert bc["available_types"]["heat"] is True
            assert abs(bc["ha_usage"] - 1000.0) < 1e-4
            assert abs(bc["ha_energy_cost"] - 120.0) < 1e-4
            assert abs(bc["ha_base_fee_cost"] - 40.0) < 1e-4
            assert bc["base_fee_source"] == "ha_native"

            # 5. Tariff simulator converts 3.6 GJ -> 1000.0 kWh and calculates alternative heat cost
            ts = asyncio.run(
                ws._compute_single_tariff_sim(
                    hass,
                    {
                        "tariff_id": "heat_alt",
                        "name": "Alt Heat",
                        "energy_type": "heat",
                        "alt_unit_price": 0.10,
                        "alt_base_fee_monthly": 30.0,
                    },
                    "last_30_days",
                )
            )
            assert ts["has_sources"] is True
            assert ts["unit"] == "kWh"
            assert abs(ts["total_usage"] - 1000.0) < 1e-4
            assert abs(ts["alt_energy_cost"] - 100.0) < 1e-4
            assert ts["base_fee_source"] == "ha_native"
    finally:
        _exit_patches(patches)
        recorder.dispose()


def test_orphaned_statistics_scan_guards_and_delete(tmp_path: Path) -> None:
    from types import SimpleNamespace

    from homeassistant.components.recorder.db_schema import (
        Statistics,
        StatisticsMeta,
        StatisticsShortTerm,
    )

    recorder = _FakeRecorder(tmp_path / "ha.db")
    hass = _FakeHass(tmp_path, recorder)
    # Mark one sensor as a live state and one as only present in entity registry
    hass.states = SimpleNamespace(async_entity_ids=lambda: ["sensor.live_entity"])
    fake_reg = SimpleNamespace(entities={"sensor.disabled_in_reg": object()})

    def _clear_stats(stat_ids: list[str]) -> None:
        with recorder.get_session() as session:
            metas = (
                session.query(StatisticsMeta)
                .filter(StatisticsMeta.statistic_id.in_(stat_ids))
                .all()
            )
            mids = [m.id for m in metas]
            if mids:
                session.query(Statistics).filter(Statistics.metadata_id.in_(mids)).delete(
                    synchronize_session=False
                )
                session.query(StatisticsShortTerm).filter(
                    StatisticsShortTerm.metadata_id.in_(mids)
                ).delete(synchronize_session=False)
                session.query(StatisticsMeta).filter(StatisticsMeta.id.in_(mids)).delete(
                    synchronize_session=False
                )
            session.commit()

    recorder.async_clear_statistics = _clear_stats
    patches = _make_recorder_patches(recorder)
    _enter_patches(patches)
    try:
        t0 = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)
        # 1. Protected: configured in Energy Dashboard
        _seed_stat(recorder, statistic_id="sensor.ed_protected", unit="kWh", unit_class="energy", rows=[(t0, 1.0, 1.0)])
        # 2. Protected: live entity in hass.states
        _seed_stat(recorder, statistic_id="sensor.live_entity", unit="kWh", unit_class="energy", rows=[(t0, 2.0, 2.0)])
        # 3. Protected: disabled entity still in entity registry
        _seed_stat(recorder, statistic_id="sensor.disabled_in_reg", unit="kWh", unit_class="energy", rows=[(t0, 3.0, 3.0)])
        # 4. Orphaned recorder statistic (3 LT + 2 ST rows)
        _seed_stat(
            recorder,
            statistic_id="sensor.deleted_plug",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 1.0, 1.0), (t0 + timedelta(hours=1), 2.0, 2.0), (t0 + timedelta(hours=2), 3.0, 3.0)],
            short_term_rows=[(t0 + timedelta(minutes=5), 1.1, 1.1), (t0 + timedelta(minutes=10), 1.2, 1.2)],
        )
        # 5. Orphaned external statistic (source != "recorder")
        _seed_stat(
            recorder,
            statistic_id="external:old_import",
            source="external",
            unit="kWh",
            unit_class="energy",
            rows=[(t0, 5.0, 5.0)],
        )

        ed_data = {
            "sources": [
                {"resource": "electricity", "type": "meter", "stat_energy_from": "sensor.ed_protected", "stat_cost": None}
            ]
        }
        with patch(
            "custom_components.energy_dashboard_toolbox.core.orphaned_stats.async_get_energy_dashboard_data",
            return_value=ed_data,
        ), patch(
            "homeassistant.helpers.entity_registry.async_get",
            return_value=fake_reg,
        ):
            # Default scan excludes external & protected
            c_scan = _FakeConn()
            asyncio.run(
                _unwrap(ws.ws_orphaned_stats_scan)(hass, c_scan, {"id": 1, "include_external": False})
            )
            assert c_scan.error is None
            assert [i["statistic_id"] for i in c_scan.result["items"]] == ["sensor.deleted_plug"]
            assert c_scan.result["total_lt_rows"] == 3
            assert c_scan.result["total_st_rows"] == 2
            assert c_scan.result["protected_count"] == 3
            assert c_scan.result["external_count"] == 1

            # With include_external=True both appear sorted by row count desc
            c_ext = _FakeConn()
            asyncio.run(
                _unwrap(ws.ws_orphaned_stats_scan)(hass, c_ext, {"id": 2, "include_external": True})
            )
            assert [i["statistic_id"] for i in c_ext.result["items"]] == [
                "sensor.deleted_plug",
                "external:old_import",
            ]

            # Deleting without confirm=True MUST abort
            c_noconf = _FakeConn()
            asyncio.run(
                _unwrap(ws.ws_orphaned_stats_delete)(
                    hass,
                    c_noconf,
                    {"id": 3, "statistic_ids": ["sensor.deleted_plug"], "confirm": False},
                )
            )
            assert c_noconf.error is not None and c_noconf.error[0] == "confirmation_required"
            assert len(_snapshot_stat(recorder, "sensor.deleted_plug")) == 3

            # Server-side guard refuses protected & non-allowed external IDs, deletes only safe orphan
            c_del = _FakeConn()
            asyncio.run(
                _unwrap(ws.ws_orphaned_stats_delete)(
                    hass,
                    c_del,
                    {
                        "id": 4,
                        "statistic_ids": [
                            "sensor.ed_protected",
                            "sensor.live_entity",
                            "sensor.disabled_in_reg",
                            "external:old_import",
                            "sensor.deleted_plug",
                        ],
                        "confirm": True,
                        "allow_external": False,
                    },
                )
            )
            assert c_del.error is None
            assert c_del.result["deleted"] == ["sensor.deleted_plug"]
            assert c_del.result["verified"] is True
            assert sorted(c_del.result["skipped_protected"]) == [
                "external:old_import",
                "sensor.disabled_in_reg",
                "sensor.ed_protected",
                "sensor.live_entity",
            ]
            # Deleted row counts are 0 in both tables; protected ones untouched
            assert _snapshot_stat(recorder, "sensor.deleted_plug", short_term=False) == []
            assert _snapshot_stat(recorder, "sensor.deleted_plug", short_term=True) == []
            assert len(_snapshot_stat(recorder, "sensor.ed_protected")) == 1
            assert len(_snapshot_stat(recorder, "sensor.live_entity")) == 1
            assert len(_snapshot_stat(recorder, "sensor.disabled_in_reg")) == 1
            assert len(_snapshot_stat(recorder, "external:old_import")) == 1

            # Explicit allow_external=True clears external statistic
            c_del_ext = _FakeConn()
            asyncio.run(
                _unwrap(ws.ws_orphaned_stats_delete)(
                    hass,
                    c_del_ext,
                    {
                        "id": 5,
                        "statistic_ids": ["external:old_import"],
                        "confirm": True,
                        "allow_external": True,
                    },
                )
            )
            assert c_del_ext.error is None
            assert c_del_ext.result["deleted"] == ["external:old_import"]
            assert _snapshot_stat(recorder, "external:old_import") == []
    finally:
        _exit_patches(patches)
        recorder.dispose()
