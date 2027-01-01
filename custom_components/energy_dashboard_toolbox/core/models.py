"""Shared data models for Energy Dashboard Toolbox."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


def utc_iso(ts: float) -> str:
    """Format a UTC Unix timestamp as ISO-8601 string."""
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()


@dataclass(frozen=True)
class StatPoint:
    """Single row from statistics or statistics_short_term."""

    start_ts: float
    state: float | None
    sum: float | None


@dataclass(frozen=True)
class DetectionConfig:
    """Unit-agnostic configuration for anomaly detection."""

    detect_negative_jumps: bool = True
    detect_zero_drops: bool = True
    max_delta_per_hour: float = 0.0
    outlier_enabled: bool = True
    outlier_factor: float = 10.0
    outlier_min_samples: int = 24
    outlier_min_abs_delta: float = 1.0
    scale_for_gaps: bool = True
    expected_step_seconds: float = 3600.0
    epsilon: float = 0.001
    zero_drop_min_prev_state: float = 0.1


@dataclass(frozen=True)
class Anomaly:
    """Detected anomaly in a cumulative statistic series."""

    statistic_id: str
    table: str
    unit_of_measurement: str | None
    start_ts: float
    anomaly_type: str
    prev_state: float | None
    state: float | None
    next_state: float | None
    prev_sum: float | None
    sum: float | None
    delta_sum: float
    delta_state: float | None
    gap_hours: float
    confidence: str
    reason: str
    local_time: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize anomaly for API responses."""
        data = asdict(self)
        data["utc_time"] = utc_iso(self.start_ts)
        return data


@dataclass(frozen=True)
class PlannedChange:
    """Single planned adjustment for one statistic timestamp."""

    statistic_id: str
    table: str
    unit_of_measurement: str | None
    start_ts: float
    anomaly_type: str
    strategy: str
    old_state: float | None
    new_state: float | None
    old_sum: float | None
    delta_sum: float
    suggested_delta: float
    adjustment: float
    reason: str
    local_time: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize planned change for API responses."""
        data = asdict(self)
        data["utc_time"] = utc_iso(self.start_ts)
        return data


@dataclass(frozen=True)
class BackupEntry:
    """Snapshot of a single applied change for safe undo.

    ``action`` values:
    - ``"adjust"`` (default / legacy): undo subtracts ``applied_adjustment`` and optionally restores ``old_state``.
    - ``"insert"``: row did not exist before the write; undo deletes it from Recorder.
    - ``"overwrite"``: row existed before the write; undo restores exact ``old_state`` and ``old_sum``.
    """

    statistic_id: str
    table: str
    unit_of_measurement: str | None
    start_ts: float
    old_state: float | None
    new_state: float | None
    old_sum: float | None
    applied_adjustment: float
    state_updated: bool
    action: str = "adjust"
    new_sum: float | None = None
    undone: bool = False
    sum_recorded: bool = False
    state_recorded: bool = False
    undo_state: str = "idle"  # "idle" | "in_progress" | "done"
    pre_undo_sum: float | None = None
    target_undo_sum: float | None = None
    sum_executed: bool | None = None
    state_executed: bool | None = None

    def __post_init__(self) -> None:
        if self.action in ("insert", "overwrite"):
            if not self.sum_recorded and self.new_sum is not None:
                object.__setattr__(self, "sum_recorded", True)
            if not self.state_recorded and self.new_state is not None:
                object.__setattr__(self, "state_recorded", True)
        if self.undone and self.undo_state != "done":
            object.__setattr__(self, "undo_state", "done")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BackupEntry:
        action = str(data.get("action") or "adjust")
        if action not in ("adjust", "insert", "overwrite"):
            action = "adjust"
        is_row_action = action in ("insert", "overwrite")
        sum_recorded = bool(
            data["sum_recorded"]
            if "sum_recorded" in data
            else (is_row_action and "new_sum" in data)
        )
        state_recorded = bool(
            data["state_recorded"]
            if "state_recorded" in data
            else (is_row_action and "new_state" in data)
        )
        undone = bool(data.get("undone", False))
        raw_undo_state = str(data.get("undo_state") or ("done" if undone else "idle"))
        if raw_undo_state not in ("idle", "in_progress", "done"):
            raw_undo_state = "done" if undone else "idle"
        return cls(
            statistic_id=str(data["statistic_id"]),
            table=str(data["table"]),
            unit_of_measurement=data.get("unit_of_measurement"),
            start_ts=float(data["start_ts"]),
            old_state=float(data["old_state"]) if data.get("old_state") is not None else None,
            new_state=float(data["new_state"]) if data.get("new_state") is not None else None,
            old_sum=float(data["old_sum"]) if data.get("old_sum") is not None else None,
            applied_adjustment=float(data["applied_adjustment"]),
            state_updated=bool(data.get("state_updated", False)),
            action=action,
            new_sum=float(data["new_sum"]) if data.get("new_sum") is not None else None,
            undone=undone,
            sum_recorded=sum_recorded,
            state_recorded=state_recorded,
            undo_state=raw_undo_state,
            pre_undo_sum=float(data["pre_undo_sum"]) if data.get("pre_undo_sum") is not None else None,
            target_undo_sum=float(data["target_undo_sum"]) if data.get("target_undo_sum") is not None else None,
            sum_executed=(
                bool(data["sum_executed"])
                if data.get("sum_executed") is not None
                else None
            ),
            state_executed=(
                bool(data["state_executed"])
                if data.get("state_executed") is not None
                else None
            ),
        )


BACKUP_STATUS_PENDING = "pending"
BACKUP_STATUS_APPLIED = "applied"
BACKUP_STATUS_FAILED = "failed"
BACKUP_STATUS_REVERTED = "reverted"
VALID_BACKUP_STATUSES = frozenset(
    {
        BACKUP_STATUS_PENDING,
        BACKUP_STATUS_APPLIED,
        BACKUP_STATUS_FAILED,
        BACKUP_STATUS_REVERTED,
    }
)


@dataclass(frozen=True)
class BackupRecord:
    """Complete atomic backup record with write-ahead status lifecycle."""

    schema_version: int
    backup_id: str
    created_at: str
    strategy: str
    update_state: bool
    entries: list[BackupEntry] = field(default_factory=list)
    reverted_at: str | None = None
    module: str = "spike_cleaner"
    status: str = BACKUP_STATUS_APPLIED
    error: str | None = None

    @property
    def statistic_ids(self) -> list[str]:
        return sorted({entry.statistic_id for entry in self.entries})

    @property
    def total_adjustment(self) -> float:
        return round(sum(entry.applied_adjustment for entry in self.entries), 6)

    @property
    def is_reverted(self) -> bool:
        return self.status == BACKUP_STATUS_REVERTED or self.reverted_at is not None

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "backup_id": self.backup_id,
            "created_at": self.created_at,
            "module": self.module,
            "strategy": self.strategy,
            "update_state": self.update_state,
            "status": self.status,
            "error": self.error,
            "reverted_at": self.reverted_at,
            "entries": [entry.to_dict() for entry in self.entries],
        }

    def to_summary_dict(self) -> dict[str, Any]:
        return {
            "backup_id": self.backup_id,
            "created_at": self.created_at,
            "module": self.module,
            "strategy": self.strategy,
            "update_state": self.update_state,
            "status": self.status,
            "error": self.error,
            "entry_count": len(self.entries),
            "statistic_ids": self.statistic_ids,
            "total_adjustment": self.total_adjustment,
            "reverted_at": self.reverted_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BackupRecord:
        reverted_at = data.get("reverted_at")
        raw_status = data.get("status")
        if raw_status in VALID_BACKUP_STATUSES:
            status = str(raw_status)
        else:
            status = BACKUP_STATUS_REVERTED if reverted_at else BACKUP_STATUS_APPLIED
        return cls(
            schema_version=int(data.get("schema_version", 1)),
            backup_id=str(data["backup_id"]),
            created_at=str(data["created_at"]),
            module=str(data.get("module", "spike_cleaner")),
            strategy=str(data["strategy"]),
            update_state=bool(data.get("update_state", False)),
            entries=[BackupEntry.from_dict(item) for item in data.get("entries", [])],
            reverted_at=reverted_at,
            status=status,
            error=str(data["error"]) if data.get("error") is not None else None,
        )
