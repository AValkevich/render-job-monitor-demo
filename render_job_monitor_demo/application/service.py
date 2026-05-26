from __future__ import annotations

from datetime import datetime

from render_job_monitor_demo.application.snapshots import HealthSnapshot, build_health_snapshot
from render_job_monitor_demo.domain.models import EventKind, JobStatus, RenderJob, utcnow
from render_job_monitor_demo.domain.policies import evaluate_runtime_state, is_retryable
from render_job_monitor_demo.domain.repositories import JobRepository


class JobMonitorService:
    def __init__(self, repository: JobRepository) -> None:
        self.repository = repository

    def list_jobs(self) -> list[RenderJob]:
        return sorted(self.repository.list(), key=lambda job: (-job.priority, job.created_at, job.id))

    def health(self) -> HealthSnapshot:
        return build_health_snapshot(self.repository.list())

    def tick(self, *, now: datetime | None = None) -> list[RenderJob]:
        current_time = now or utcnow()
        updated: list[RenderJob] = []
        for job in self.repository.list():
            previous_status = job.status
            evaluated = evaluate_runtime_state(job, now=current_time)
            if evaluated.status != previous_status:
                updated.append(self.repository.save(evaluated))
        return updated

    def retry_plan(self) -> list[RenderJob]:
        retryable = [job for job in self.repository.list() if is_retryable(job)]
        return sorted(retryable, key=lambda job: (-job.priority, job.retry_count, job.created_at, job.id))

    def plan_retry(self, *, job_id: str) -> RenderJob:
        job = self.repository.get(job_id)
        if job is None:
            raise KeyError(f"job not found: {job_id}")
        if not is_retryable(job):
            raise ValueError(f"job is not retryable: {job_id}")

        job.retry_count += 1
        job.status = JobStatus.QUEUED
        job.started_at = None
        job.last_heartbeat_at = None
        job.finished_at = None
        job.record(EventKind.RETRY_PLANNED, f"Retry {job.retry_count} planned.")
        return self.repository.save(job)
