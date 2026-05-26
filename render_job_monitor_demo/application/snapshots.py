from __future__ import annotations

from dataclasses import dataclass

from render_job_monitor_demo.domain.models import JobStatus, RenderJob
from render_job_monitor_demo.domain.policies import health_level, is_retryable


@dataclass(frozen=True, slots=True)
class HealthSnapshot:
    level: str
    total: int
    running: int
    failed: int
    stale: int
    timed_out: int
    retryable: int

    def as_dict(self) -> dict:
        return {
            "level": self.level,
            "total": self.total,
            "running": self.running,
            "failed": self.failed,
            "stale": self.stale,
            "timed_out": self.timed_out,
            "retryable": self.retryable,
        }


def build_health_snapshot(jobs: list[RenderJob]) -> HealthSnapshot:
    return HealthSnapshot(
        level=health_level(jobs),
        total=len(jobs),
        running=sum(1 for job in jobs if job.status == JobStatus.RUNNING),
        failed=sum(1 for job in jobs if job.status == JobStatus.FAILED),
        stale=sum(1 for job in jobs if job.status == JobStatus.STALE),
        timed_out=sum(1 for job in jobs if job.status == JobStatus.TIMED_OUT),
        retryable=sum(1 for job in jobs if is_retryable(job)),
    )
