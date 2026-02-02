"""Simple entrypoint to run a Celery worker for the demo.

Usage (from repo root):
  CELERY_BROKER_URL=redis://localhost:6379/0 celery -A tasks worker --loglevel=info

Or use this script to run the worker programmatically (demo only):
  python run_worker.py
"""
import os
import sys

if __name__ == "__main__":
    # Prefer invoking celery CLI; fall back to worker_main for quick local runs
    broker = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
    try:
        from tasks import celery as celery_app  # type: ignore
    except Exception as exc:
        print("Failed to import Celery app from tasks:", exc, file=sys.stderr)
        sys.exit(2)

    # Run worker via Celery's programmatic entry if available
    try:
        celery_app.worker_main(argv=["worker", "--loglevel=info"])  # type: ignore
    except Exception as exc:  # pragma: no cover - runtime helper
        print("Worker failed:", exc, file=sys.stderr)
        sys.exit(1)
