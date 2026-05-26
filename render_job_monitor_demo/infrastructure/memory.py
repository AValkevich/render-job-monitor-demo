from __future__ import annotations

from render_job_monitor_demo.domain.models import RenderJob


class InMemoryJobRepository:
    def __init__(self) -> None:
        self.jobs: dict[str, RenderJob] = {}

    def save(self, job: RenderJob) -> RenderJob:
        self.jobs[job.id] = job
        return job

    def get(self, job_id: str) -> RenderJob | None:
        return self.jobs.get(job_id)

    def list(self) -> list[RenderJob]:
        return list(self.jobs.values())
