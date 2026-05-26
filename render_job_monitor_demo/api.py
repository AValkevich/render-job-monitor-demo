from __future__ import annotations

from dataclasses import asdict

from render_job_monitor_demo.application.service import JobMonitorService
from render_job_monitor_demo.infrastructure.seed import seed_repository

try:
    from fastapi import FastAPI, HTTPException
except ImportError as exc:  # pragma: no cover
    raise RuntimeError('Install API dependencies with: pip install -e ".[api]"') from exc


service = JobMonitorService(seed_repository())
app = FastAPI(title="Render Job Monitor Demo")


@app.get("/jobs")
def list_jobs() -> list[dict]:
    return [asdict(job) for job in service.list_jobs()]


@app.get("/health")
def health() -> dict:
    return service.health().as_dict()


@app.post("/monitor/tick")
def tick() -> list[dict]:
    return [asdict(job) for job in service.tick()]


@app.get("/retry-plan")
def retry_plan() -> list[dict]:
    return [asdict(job) for job in service.retry_plan()]


@app.post("/jobs/{job_id}/retry")
def retry(job_id: str) -> dict:
    try:
        return asdict(service.plan_retry(job_id=job_id))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
