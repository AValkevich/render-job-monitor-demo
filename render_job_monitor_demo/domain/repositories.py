from __future__ import annotations

from typing import Protocol

from render_job_monitor_demo.domain.models import RenderJob


class JobRepository(Protocol):
    def save(self, job: RenderJob) -> RenderJob: ...

    def get(self, job_id: str) -> RenderJob | None: ...

    def list(self) -> list[RenderJob]: ...
