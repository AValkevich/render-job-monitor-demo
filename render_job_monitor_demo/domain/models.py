from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from enum import StrEnum
from uuid import uuid4


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def ago(**kwargs) -> datetime:
    return utcnow() - timedelta(**kwargs)


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:12]}"


class JobStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMED_OUT = "timed_out"
    STALE = "stale"
    CANCELED = "canceled"


class EventKind(StrEnum):
    CREATED = "created"
    STARTED = "started"
    HEARTBEAT = "heartbeat"
    COMPLETED = "completed"
    FAILED = "failed"
    MARKED_STALE = "marked_stale"
    MARKED_TIMED_OUT = "marked_timed_out"
    RETRY_PLANNED = "retry_planned"


@dataclass(slots=True)
class RenderProvider:
    name: str
    timeout_minutes: int
    stale_after_minutes: int
    max_retries: int


@dataclass(slots=True)
class JobEvent:
    kind: EventKind
    message: str
    observed_at: datetime = field(default_factory=utcnow)


@dataclass(slots=True)
class RenderJob:
    title: str
    provider: RenderProvider
    status: JobStatus = JobStatus.QUEUED
    id: str = field(default_factory=lambda: new_id("job"))
    priority: int = 50
    retry_count: int = 0
    created_at: datetime = field(default_factory=utcnow)
    started_at: datetime | None = None
    last_heartbeat_at: datetime | None = None
    finished_at: datetime | None = None
    events: list[JobEvent] = field(default_factory=list)

    def record(self, kind: EventKind, message: str) -> None:
        self.events.append(JobEvent(kind=kind, message=message))

    def start(self) -> None:
        now = utcnow()
        self.status = JobStatus.RUNNING
        self.started_at = now
        self.last_heartbeat_at = now
        self.record(EventKind.STARTED, "Job started by mock worker.")

    def heartbeat(self) -> None:
        self.last_heartbeat_at = utcnow()
        self.record(EventKind.HEARTBEAT, "Heartbeat received.")

    def complete(self) -> None:
        self.status = JobStatus.COMPLETED
        self.finished_at = utcnow()
        self.record(EventKind.COMPLETED, "Job completed.")

    def fail(self, message: str) -> None:
        self.status = JobStatus.FAILED
        self.finished_at = utcnow()
        self.record(EventKind.FAILED, message)
