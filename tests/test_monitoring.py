from __future__ import annotations

import unittest

from render_job_monitor_demo.application.service import JobMonitorService
from render_job_monitor_demo.domain.models import JobStatus
from render_job_monitor_demo.infrastructure.seed import seed_repository


class MonitoringTests(unittest.TestCase):
    def setUp(self) -> None:
        self.service = JobMonitorService(seed_repository())

    def test_tick_marks_stale_and_timed_out_jobs(self) -> None:
        updated = self.service.tick()
        statuses = {job.title: job.status for job in updated}

        self.assertEqual(statuses["Product image variations"], JobStatus.STALE)
        self.assertEqual(statuses["Large batch render"], JobStatus.TIMED_OUT)

    def test_retry_plan_returns_unhealthy_retryable_jobs(self) -> None:
        self.service.tick()
        plan = self.service.retry_plan()
        titles = [job.title for job in plan]

        self.assertIn("Large batch render", titles)
        self.assertIn("Product image variations", titles)
        self.assertIn("Social media export pack", titles)

    def test_health_snapshot_reports_critical_when_timeout_exists(self) -> None:
        self.service.tick()
        snapshot = self.service.health()

        self.assertEqual(snapshot.level, "critical")
        self.assertEqual(snapshot.timed_out, 1)
        self.assertGreaterEqual(snapshot.retryable, 3)


if __name__ == "__main__":
    unittest.main()
