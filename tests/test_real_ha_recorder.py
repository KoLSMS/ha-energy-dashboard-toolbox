"""End-to-end tests against a real Home Assistant Recorder thread & SQLite DB."""

from __future__ import annotations

import asyncio
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from unittest.mock import patch

from custom_components.energy_dashboard_toolbox import websocket_api as ws
from custom_components.energy_dashboard_toolbox.const import (
    CONF_BACKUP_RETENTION_COUNT,
    CONF_BACKUP_RETENTION_DAYS,
    DOMAIN,
    TABLE_STATISTICS,
)
from custom_components.energy_dashboard_toolbox.core.backup import (
    create_backup,
    load_backup,
)
from custom_components.energy_dashboard_toolbox.core.models import (
    BACKUP_STATUS_APPLIED,
    BACKUP_STATUS_REVERTED,
)
from custom_components.energy_dashboard_toolbox.core.recorder_io import (
    async_load_statistics_series,
    async_verify_statistic_rows,
    build_statistic_metadata,
)
from custom_components.energy_dashboard_toolbox.modules.base_fee.fee_calculator import (
    FeePeriod,
    async_backfill_base_fee,
)
from custom_components.energy_dashboard_toolbox.modules.cost_backfill.calculator import (
    async_backfill_historic_costs,
)
from custom_components.energy_dashboard_toolbox.modules.cost_backfill.periods import (
    PricePeriod,
)


class _Conn:
    def __init__(self) -> None:
        self.result: Any = None
        self.error: tuple[str, str] | None = None

    def send_result(self, _msg_id: int, payload: Any) -> None:
        self.result = payload

    def send_error(self, _msg_id: int, code: str, message: str) -> None:
        self.error = (code, message)


def _unwrap(fn):
    while hasattr(fn, "__wrapped__"):
        fn = fn.__wrapped__
    return fn


def _run_with_real_recorder(tmp_path: Path, body):
    from homeassistant import loader
    from homeassistant.components.recorder import get_instance
    from homeassistant.config_entries import ConfigEntries
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.recorder import async_initialize_recorder
    from homeassistant.setup import async_setup_component
    from homeassistant.util import dt as dt_util

    async def _runner():
        hass = HomeAssistant(str(tmp_path))
        hass.config.currency = "EUR"
        await hass.config.async_set_time_zone("UTC")
        hass.data[DOMAIN] = {}
        hass.config_entries = ConfigEntries(hass, {})
        loader.async_setup(hass)
        async_initialize_recorder(hass)
        db_url = f"sqlite:///{tmp_path / 'home-assistant_v2.db'}"
        ok = await async_setup_component(
            hass,
            "recorder",
            {
                "recorder": {
                    "db_url": db_url,
                    "commit_interval": 1,
                    "auto_purge": False,
                    "auto_repack": False,
                }
            },
        )
        assert ok is True
        await hass.async_start()
        recorder = get_instance(hass)
        try:
            await asyncio.wait_for(body(hass, recorder, dt_util), timeout=45.0)
        finally:
            await asyncio.wait_for(hass.async_stop(), timeout=15.0)

    asyncio.run(_runner())


def test_real_ha_recorder_backfills_merge_gap_and_undo(tmp_path: Path) -> None:
    from homeassistant.components.recorder.models import StatisticData
    from homeassistant.components.recorder.statistics import async_import_statistics

    async def _body(hass, recorder, _dt_util):
        with patch.object(
            ws,
            "_current_options",
            return_value={
                CONF_BACKUP_RETENTION_COUNT: 50,
                CONF_BACKUP_RETENTION_DAYS: 365,
            },
        ):
            t0 = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)

            # Seed real energy source (4 hours) via HA's real Recorder queue
            src_meta = build_statistic_metadata(
                statistic_id="sensor.real_grid",
                unit_of_measurement="kWh",
                existing_meta={"source": "recorder", "unit_class": "energy", "mean_type": 0},
            )
            async_import_statistics(
                hass,
                src_meta,
                [
                    StatisticData(start=t0 + timedelta(hours=i), state=float(v), sum=float(v))
                    for i, v in enumerate([0, 1, 3, 6, 10])
                ],
            )
            ok, mm, _ = await async_verify_statistic_rows(
                hass,
                statistic_id="sensor.real_grid",
                expected_rows=[
                    ((t0 + timedelta(hours=i)).timestamp(), float(v), float(v))
                    for i, v in enumerate([0, 1, 3, 6, 10])
                ],
            )
            assert ok, mm

            # 1. Real 24h base fee backfill + readback verification + exact Undo
            bf_res = await async_backfill_base_fee(
                hass,
                cost_statistic="sensor.real_base_fee_cost",
                start=t0,
                cutoff=t0 + timedelta(hours=24),
                periods=[FeePeriod(start=date(2026, 12, 1), end=None, monthly_fee=15.0)],
                dry_run=False,
            )
            assert len(bf_res.backup_entries) == 24
            bf_rec = create_backup(
                ws._backup_dir(hass),
                module="base_fee",
                strategy="base_fee_backfill",
                update_state=True,
                entries=bf_res.backup_entries,
                status=BACKUP_STATUS_APPLIED,
            )
            u_bf = _Conn()
            await _unwrap(ws.ws_backup_undo)(
                hass, u_bf, {"id": 1, "backup_id": bf_rec.backup_id, "dry_run": False}
            )
            assert u_bf.error is None
            assert u_bf.result["deleted_rows"] == 24
            assert load_backup(ws._backup_dir(hass), bf_rec.backup_id).status == BACKUP_STATUS_REVERTED

            # 2. Real 4h historic cost backfill + readback verification + exact Undo
            cb_res = await async_backfill_historic_costs(
                hass,
                source_statistic="sensor.real_grid",
                cost_statistic="sensor.real_grid_cost",
                periods=[PricePeriod(start=date(2026, 12, 1), end=None, price=0.30)],
                cutoff=t0 + timedelta(hours=5),
                start_bound=t0 + timedelta(hours=1),
                dry_run=False,
            )
            assert len(cb_res.backup_entries) == 4
            cb_rec = create_backup(
                ws._backup_dir(hass),
                module="cost_backfill",
                strategy="cost_backfill",
                update_state=True,
                entries=cb_res.backup_entries,
                status=BACKUP_STATUS_APPLIED,
            )
            u_cb = _Conn()
            await _unwrap(ws.ws_backup_undo)(
                hass, u_cb, {"id": 2, "backup_id": cb_rec.backup_id, "dry_run": False}
            )
            assert u_cb.error is None
            assert u_cb.result["deleted_rows"] == 4

            # 3. Real meter replacement (3 copied + 3 shifted = 6 rows) + exact Undo back to 0/1/2
            old_meta = build_statistic_metadata(
                statistic_id="sensor.real_old",
                unit_of_measurement="kWh",
                existing_meta={"source": "recorder", "unit_class": "energy", "mean_type": 0},
            )
            new_meta = build_statistic_metadata(
                statistic_id="sensor.real_new",
                unit_of_measurement="kWh",
                existing_meta={"source": "recorder", "unit_class": "energy", "mean_type": 0},
            )
            async_import_statistics(
                hass,
                old_meta,
                [
                    StatisticData(start=t0 + timedelta(hours=i), state=float(v), sum=float(v))
                    for i, v in enumerate([0, 5, 12])
                ],
            )
            async_import_statistics(
                hass,
                new_meta,
                [
                    StatisticData(start=t0 + timedelta(hours=3 + i), state=float(v), sum=float(v))
                    for i, v in enumerate([0, 1, 2])
                ],
            )
            assert (
                await async_verify_statistic_rows(
                    hass,
                    statistic_id="sensor.real_new",
                    expected_rows=[
                        ((t0 + timedelta(hours=3 + i)).timestamp(), float(v), float(v))
                        for i, v in enumerate([0, 1, 2])
                    ],
                )
            )[0]
            assert (
                await async_verify_statistic_rows(
                    hass,
                    statistic_id="sensor.real_old",
                    expected_rows=[
                        ((t0 + timedelta(hours=i)).timestamp(), float(v), float(v))
                        for i, v in enumerate([0, 5, 12])
                    ],
                )
            )[0]

            mr_conn = _Conn()
            await _unwrap(ws.ws_meter_replace_execute)(
                hass,
                mr_conn,
                {"id": 3, "old_statistic_id": "sensor.real_old", "new_statistic_id": "sensor.real_new"},
            )
            assert mr_conn.error is None, mr_conn.error
            merged = await async_load_statistics_series(
                hass, ["sensor.real_new"], start_time=None, table=TABLE_STATISTICS
            )
            assert [p.sum for p in merged["sensor.real_new"].points] == [0.0, 5.0, 12.0, 12.0, 13.0, 14.0]

            u_mr = _Conn()
            await _unwrap(ws.ws_backup_undo)(
                hass, u_mr, {"id": 4, "backup_id": mr_conn.result["backup_id"], "dry_run": False}
            )
            assert u_mr.error is None
            reverted = await async_load_statistics_series(
                hass, ["sensor.real_new"], start_time=None, table=TABLE_STATISTICS
            )
            assert [p.sum for p in reverted["sensor.real_new"].points] == [0.0, 1.0, 2.0]

            # 4. Real Gap-Fill (4 and 7 kWh, state=NULL) -> mutate state of row 1 to 99 -> NULL->99 conflict!
            gap_meta = build_statistic_metadata(
                statistic_id="sensor.real_gap",
                unit_of_measurement="kWh",
                existing_meta={"source": "recorder", "unit_class": "energy", "mean_type": 0},
            )
            async_import_statistics(
                hass,
                gap_meta,
                [
                    StatisticData(start=t0, state=1.0, sum=1.0),
                    StatisticData(start=t0 + timedelta(hours=3), state=10.0, sum=10.0),
                ],
            )
            assert (
                await async_verify_statistic_rows(
                    hass,
                    statistic_id="sensor.real_gap",
                    expected_rows=[
                        (t0.timestamp(), 1.0, 1.0),
                        ((t0 + timedelta(hours=3)).timestamp(), 10.0, 10.0),
                    ],
                )
            )[0]

            gf_conn = _Conn()
            await _unwrap(ws.ws_data_repair_gaps_apply)(
                hass,
                gf_conn,
                {
                    "id": 5,
                    "statistic_id": "sensor.real_gap",
                    "catchup_timestamps": [(t0 + timedelta(hours=3)).timestamp()],
                    "min_missing_hours": 2,
                },
            )
            assert gf_conn.error is None, gf_conn.error
            gap_bid = gf_conn.result["backup_id"]
            gf_series = await async_load_statistics_series(
                hass, ["sensor.real_gap"], start_time=None, table=TABLE_STATISTICS
            )
            assert [(p.state, p.sum) for p in gf_series["sensor.real_gap"].points] == [
                (1.0, 1.0),
                (None, 4.0),
                (None, 7.0),
                (10.0, 10.0),
            ]

            # Mutate first inserted row's state from NULL to 99
            from homeassistant.components.recorder.db_schema import Statistics, StatisticsMeta
            from homeassistant.components.recorder.util import session_scope

            def _mutate_state() -> None:
                with session_scope(hass=hass) as session:
                    meta = (
                        session.query(StatisticsMeta)
                        .filter(StatisticsMeta.statistic_id == "sensor.real_gap")
                        .one()
                    )
                    row = (
                        session.query(Statistics)
                        .filter(
                            Statistics.metadata_id == meta.id,
                            Statistics.start_ts == (t0 + timedelta(hours=1)).timestamp(),
                        )
                        .one()
                    )
                    row.state = 99.0

            await recorder.async_add_executor_job(_mutate_state)

            g_dry = _Conn()
            await _unwrap(ws.ws_backup_undo)(
                hass, g_dry, {"id": 6, "backup_id": gap_bid, "dry_run": True}
            )
            assert g_dry.result["conflicts"] == 1
            assert g_dry.result["conflict_details"][0]["reason"] == "state_mismatch"
            assert g_dry.result["conflict_details"][0]["expected_state"] is None
            assert g_dry.result["conflict_details"][0]["actual_state"] == 99.0

            g_abort = _Conn()
            await _unwrap(ws.ws_backup_undo)(
                hass, g_abort, {"id": 7, "backup_id": gap_bid, "dry_run": False}
            )
            assert g_abort.error is not None and g_abort.error[0] == "conflict"
            after_abort = await async_load_statistics_series(
                hass, ["sensor.real_gap"], start_time=None, table=TABLE_STATISTICS
            )
            assert [(p.state, p.sum) for p in after_abort["sensor.real_gap"].points] == [
                (1.0, 1.0),
                (99.0, 4.0),
                (None, 7.0),
                (10.0, 10.0),
            ]

            g_force = _Conn()
            await _unwrap(ws.ws_backup_undo)(
                hass, g_force, {"id": 8, "backup_id": gap_bid, "dry_run": False, "force": True}
            )
            assert g_force.error is None
            after_force = await async_load_statistics_series(
                hass, ["sensor.real_gap"], start_time=None, table=TABLE_STATISTICS
            )
            assert [(p.state, p.sum) for p in after_force["sensor.real_gap"].points] == [
                (1.0, 1.0),
                (10.0, 10.0),
            ]

    _run_with_real_recorder(tmp_path, _body)
