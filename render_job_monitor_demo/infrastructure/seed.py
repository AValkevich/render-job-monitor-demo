from __future__ import annotations

from datetime import timedelta

from render_job_monitor_demo.domain.models import EventKind, JobStatus, RenderJob, RenderProvider, ago, utcnow
from render_job_monitor_demo.infrastructure.memory import InMemoryJobRepository


def seed_repository() -> InMemoryJobRepository:
    repository = InMemoryJobRepository()
    provider = RenderProvider(name="mock-render", timeout_minutes=45, stale_after_minutes=10, max_retries=2)

    completed = RenderJob(title="Catalog preview batch", provider=provider, priority=70)
    completed.start()
    completed.complete()
    repository.save(completed)

    healthy = RenderJob(title="Landing page animation frames", provider=provider, priority=90)
    healthy.start()
    healthy.last_heartbeat_at = utcnow() - timedelta(minutes=3)
    repository.save(healthy)

    stale = RenderJob(title="Product image variations", provider=provider, priority=80)
    stale.status = JobStatus.RUNNING
    stale.started_at = ago(minutes=20)
    stale.last_heartbeat_at = ago(minutes=16)
    stale.record(EventKind.STARTED, "Mock worker accepted job.")
    repository.save(stale)

    failed = RenderJob(title="Social media export pack", provider=provider, priority=60)
    failed.fail("Mock provider returned a transient rendering error.")
    repository.save(failed)

    timeout = RenderJob(title="Large batch render", provider=provider, priority=95)
    timeout.status = JobStatus.RUNNING
    timeout.started_at = ago(minutes=70)
    timeout.last_heartbeat_at = ago(minutes=8)
    timeout.record(EventKind.STARTED, "Mock worker accepted long-running job.")
    repository.save(timeout)

    return repository
