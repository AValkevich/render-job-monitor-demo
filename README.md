# Render Job Monitor Demo

Portfolio-safe demo of a monitoring layer for long-running render or batch jobs.

This repository is a sanitized portfolio fork of an internal monitoring idea.
It keeps the product shape and engineering patterns, but replaces all real
providers, project data, credentials, callbacks, infrastructure details, and
external APIs with deterministic mocks and local demo data.

## What it demonstrates

- tracking long-running jobs through a small lifecycle;
- detecting failed, timed-out, and stale jobs;
- retry planning with bounded retry limits;
- health snapshot suitable for a SaaS dashboard or alerting integration;
- event history for operator diagnostics;
- FastAPI adapter for integration demos;
- CLI for local inspection;
- deterministic tests with no external services.

## What is intentionally mocked

- No real render provider.
- No worker fleet or queue backend.
- No webhooks, credentials, project names, or customer data.
- No production database.
- No external network calls.

## Quick start

Run tests:

```bash
python3 -m unittest discover -s tests
```

Try the CLI:

```bash
python3 -m render_job_monitor_demo.cli list
python3 -m render_job_monitor_demo.cli health
python3 -m render_job_monitor_demo.cli tick
python3 -m render_job_monitor_demo.cli retry-plan
```

Run the API locally:

```bash
python3 -m pip install -e ".[api]"
uvicorn render_job_monitor_demo.api:app --reload
```

Useful endpoints:

```text
GET /jobs
GET /health
POST /monitor/tick
GET /retry-plan
```

## Architecture

```text
render_job_monitor_demo/
  domain/
    models.py          Job, status, provider, events
    policies.py        timeout, stale, retry, health rules
    repositories.py    repository contract

  application/
    service.py         monitoring use cases
    snapshots.py       dashboard/health read models

  infrastructure/
    memory.py          in-memory repository
    seed.py            deterministic demo jobs

  api.py               FastAPI adapter
  cli.py               local demo entrypoint
```

## Example

The demo seed creates:

- one successful completed job;
- one running job that is still healthy;
- one stale running job;
- one failed retryable job;
- one timed-out job.

`tick` evaluates the current state and writes diagnostic events. `retry-plan`
returns only jobs that are eligible for another attempt.
