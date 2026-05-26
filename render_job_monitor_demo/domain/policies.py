from __future__ import annotations

from datetime import datetime

from render_job_monitor_demo.domain.models import EventKind, JobStatus, RenderJob


TERMINAL_STATUSES = {JobStatus.COMPLETED, JobStatus.CANCELED}
UNHEALTHY_STATUSES = {JobStatus.FAILED, JobStatus.TIMED_OUT, JobStatus.STALE}


def job_age_minutes(job: RenderJob, *, now: datetime) -> float:
    start = job.started_at or job.created_at
    return (now - start).total_seconds() / 60


def heartbeat_age_minutes(job: RenderJob, *, now: datetime) -> float:
    heartbeat = job.last_heartbeat_at or job.started_at or job.created_at
    return (now - heartbeat).total_seconds() / 60


def evaluate_runtime_state(job: RenderJob, *, now: datetime) -> RenderJob:
    if job.status != JobStatus.RUNNING:
        return job

    if job_age_minutes(job, now=now) > job.provider.timeout_minutes:
        job.status = JobStatus.TIMED_OUT
        job.finished_at = now
        job.record(EventKind.MARKED_TIMED_OUT, "Runtime exceeded provider timeout.")
        return job

    if heartbeat_age_minutes(job, now=now) > job.provider.stale_after_minutes:
        job.status = JobStatus.STALE
        job.record(EventKind.MARKED_STALE, "No heartbeat inside stale threshold.")

    return job


def is_retryable(job: RenderJob) -> bool:
    return job.status in UNHEALTHY_STATUSES and job.retry_count < job.provider.max_retries


def health_level(jobs: list[RenderJob]) -> str:
    if any(job.status == JobStatus.TIMED_OUT for job in jobs):
        return "critical"
    if any(job.status in {JobStatus.FAILED, JobStatus.STALE} for job in jobs):
        return "degraded"
    if any(job.status == JobStatus.RUNNING for job in jobs):
        return "active"
    return "healthy"
