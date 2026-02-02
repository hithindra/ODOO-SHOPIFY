"""Minimal Celery app and worker task for processing Shopify webhooks.

This is intentionally lightweight for the demo: it creates a global
Celery app (broker configured via `CELERY_BROKER_URL`) and exposes a
task `process_shopify_webhook` which invokes the existing orchestrator
logic. In production you'd provide more robust lifecycle and resource
management.
"""
import os
import logging
from celery import Celery

from shopify_integration import ShopifyWebhookPayload
from e2e_orchestrator import E2EOrchestrator

BROKER = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
celery = Celery("erp_demo", broker=BROKER)
celery.conf.update(task_serializer="json", result_serializer="json", accept_content=["json"]) 

# Create an orchestrator per worker process (keeps demo state in-process)
orchestrator = E2EOrchestrator()


@celery.task(name="erp_demo.process_shopify_webhook", bind=False)
def process_shopify_webhook(event_type: str, inner_payload: dict) -> dict:
    """Process a Shopify webhook payload through the orchestrator.

    Raises exceptions to allow Celery retries according to its config.
    """
    try:
        webhook = ShopifyWebhookPayload(event_type=event_type, payload=inner_payload)
        return orchestrator.process_shopify_webhook_to_odoo(webhook)
    except Exception as exc:  # pragma: no cover - demo error path
        logging.exception("Worker failed to process webhook: %s", exc)
        raise
