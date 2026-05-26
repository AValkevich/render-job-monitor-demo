from __future__ import annotations

import argparse
import json
from dataclasses import asdict

from render_job_monitor_demo.application.service import JobMonitorService
from render_job_monitor_demo.infrastructure.seed import seed_repository


def build_service() -> JobMonitorService:
    return JobMonitorService(seed_repository())


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("list")
    subparsers.add_parser("health")
    subparsers.add_parser("tick")
    subparsers.add_parser("retry-plan")
    retry = subparsers.add_parser("retry")
    retry.add_argument("job_id")
    args = parser.parse_args()

    service = build_service()

    if args.command == "list":
        payload = [asdict(job) for job in service.list_jobs()]
    elif args.command == "health":
        payload = service.health().as_dict()
    elif args.command == "tick":
        payload = [asdict(job) for job in service.tick()]
    elif args.command == "retry-plan":
        service.tick()
        payload = [asdict(job) for job in service.retry_plan()]
    else:
        payload = asdict(service.plan_retry(job_id=args.job_id))

    print(json.dumps(payload, default=str, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
