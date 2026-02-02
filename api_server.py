#!/usr/bin/env python3
"""Simple Flask API server for demoing Shopify → Agent → Odoo flow.
Endpoints:
- GET /                : health check
- POST /setup-demo     : seed demo data into the orchestrator
- POST /webhooks/shopify : accept Shopify webhook JSON and run E2E flow.

This server uses the existing `E2EOrchestrator` from the repo and the
Shopify/Odoo helper modules already present in the workspace.
"""

import base64
import hashlib
import hmac
import logging
import os
import time
from datetime import datetime
from typing import Any, cast, Union

from flask import Flask, jsonify, request, Response

from e2e_orchestrator import E2EOrchestrator
from scripts.webhook_store import WebhookStore
from shopify_integration import ShopifyWebhookPayload
from typing import Any as _Any, cast as _cast
try:
    import tasks as worker_tasks  # type: ignore
except Exception:  # pragma: no cover - optional dependency in dev
    worker_tasks = None  # type: ignore


def validate_shopify_payload(
    body: object,
) -> tuple[
    bool, str, str, dict[str, object] | None
]:
    """Lightweight validation of incoming webhook.

    Returns (ok, reason, event_type, inner_payload).
    """
    if not isinstance(body, dict):
        return False, "payload must be a JSON object", "", None
    body_dict = _cast(dict[str, _Any], body)
    if "event_type" not in body_dict:
        return False, "missing event_type", "", None
    if "payload" not in body_dict:
        return False, "missing payload", "", None

    event_type = str(body_dict.get("event_type", ""))
    inner_raw = body_dict.get("payload")
    if not isinstance(inner_raw, dict):
        return False, "payload must contain an object 'payload'", "", None
    inner = _cast(dict[str, _Any], inner_raw)
    if "id" not in inner:
        return False, "inner payload missing 'id'", "", None
    line_items = inner.get("line_items")
    if not isinstance(line_items, list):
        return False, "inner payload missing 'line_items' list", "", None

    return True, "ok", event_type, _cast(dict[str, object], inner)


def process_webhook_payload(
    event_type: str,
    inner_payload: dict[str, object],
) -> tuple[dict[str, object], int]:
    """Persist, process and handle failures for a validated webhook payload.

    Returns a (jsonable, status_code) tuple suitable for `jsonify`.
    """
    event_id = str(inner_payload.get("id"))

    try:
        if store.webhook_exists(event_type, event_id):
            return (
                {
                    "status": "duplicate",
                    "webhook_id": f"{event_type}-{event_id}",
                    "message": "Already processed",
                },
                200,
            )

        store.save_webhook(
            event_type=event_type, event_id=event_id, payload=inner_payload
        )
    except Exception:
        logging.exception("Failed to persist incoming webhook; continuing processing")

    # If a Celery broker is configured and the tasks module is importable,
    # enqueue processing and return early with 202.
    use_celery = bool(os.getenv("CELERY_BROKER_URL") or os.getenv("USE_CELERY"))
    if worker_tasks and use_celery:
        try:
            worker_tasks.process_shopify_webhook.delay(event_type, inner_payload)  # type: ignore[arg-type]
            return (
                {"status": "queued", "message": "Processing enqueued"},
                202,
            )
        except Exception:
            logging.exception("Failed to enqueue webhook processing; falling back to sync path")

    # Fallback: synchronous processing (existing behavior)
    webhook = ShopifyWebhookPayload(
        event_type=event_type,
        payload=inner_payload,
        received_at=datetime.now(),
    )

    try:
        result = orchestrator.process_shopify_webhook_to_odoo(webhook)
        return (result, 200)
    except Exception as exc:
        logging.exception("Processing webhook failed, saving to DLQ: %s", exc)
        try:
            store.save_failed_webhook(
                event_type=event_type,
                event_id=event_id,
                payload=inner_payload,
                reason=str(exc),
            )
        except Exception:
            logging.exception("Failed to save failed webhook to DLQ")

        return (
            {
                "status": "queued",
                "message": (
                    "Processing failed; webhook saved for retry"
                ),
            },
            202,
        )

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# Initialize orchestrator once (keeps in-memory demo data)
orchestrator = E2EOrchestrator()
store = WebhookStore(db_path=os.getenv("WEBHOOK_DB", "webhooks.db"))


@app.route("/admin/webhooks", methods=["GET"])
def admin_webhooks() -> Union[Response, tuple[Response, int]]:
    """Return list of processed webhook ids (in-memory demo only)."""
    handler = orchestrator.shopify_handler
    # Merge in persisted webhooks
    persisted = store.list_webhooks()
    # processable types for JSON
    processed = list(map(str, getattr(handler, "processed_webhooks", [])))
    return jsonify({"processed_webhooks": processed, "persisted": persisted})

@app.route("/", methods=["GET"])
def health() -> Union[Response, tuple[Response, int]]:
    return jsonify({"status": "ok", "service": "erp-demo-api"})

@app.route("/setup-demo", methods=["POST"])
def setup_demo() -> Union[Response, tuple[Response, int]]:
    orchestrator.setup_demo_data()
    return jsonify({"status": "ok", "message": "Demo data loaded"})

@app.route("/webhooks/shopify", methods=["POST"])
def handle_shopify_webhook() -> Union[Response, tuple[Response, int]]:
    # Raw body for optional HMAC verification
    raw_body = request.get_data()

    # If SHOPIFY_SECRET is set, verify HMAC signature header
    secret = os.getenv("SHOPIFY_SECRET")
    if secret:
        sig_header = request.headers.get("X-Shopify-Hmac-Sha256")
        if not sig_header:
            return (
                jsonify({"status": "error", "message": "Missing HMAC header"}),
                403,
            )

        # compute HMAC in smaller steps to keep lines short
        mac = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256)
        computed_hmac = base64.b64encode(mac.digest()).decode()
        # Use hmac.compare_digest for timing-safe comparison
        if not hmac.compare_digest(computed_hmac, sig_header):
            return (
                jsonify({"status": "error", "message": "Invalid HMAC signature"}),
                403,
            )

    try:
        payload_raw = request.get_json(force=True)
    except Exception:
        return jsonify({"status": "error", "message": "Invalid JSON payload"}), 400

    # Validate and process
    ok, reason, event_type, inner_payload = validate_shopify_payload(payload_raw)
    if not ok or inner_payload is None:
        return (
            jsonify(
                {"status": "error", "message": f"Invalid webhook: {reason}"}
            ),
            400,
        )

    response_json, status = process_webhook_payload(event_type, inner_payload)
    return jsonify(response_json), status


@app.route("/api/pricing", methods=["GET"])
def api_pricing() -> Union[Response, tuple[Response, int]]:
    """Return pricing for sku/customer/qty using the agent pricing service."""
    sku = request.args.get("sku")
    customer_id = request.args.get("customer_id")
    qty = int(request.args.get("qty", "1"))

    if not sku or not customer_id:
        return jsonify({"error": "sku and customer_id required"}), 400

    # API key auth for API endpoints
    api_key = os.getenv("API_KEY")
    if api_key:
        req_key = request.headers.get("X-API-Key")
        if not req_key or req_key != api_key:
            return jsonify({"error": "unauthorized"}), 401

    price = orchestrator.erp_agent.pricing.get_price(sku, customer_id, qty)
    if price is None:
        return (
            jsonify(
                {
                    "sku": sku,
                    "customer_id": customer_id,
                    "unit_price": None,
                    "total_price": None,
                }
            ),
            200,
        )

    unit = price / qty if qty else None
    return jsonify(
        {
            "sku": sku,
            "customer_id": customer_id,
            "unit_price": unit,
            "total_price": price,
            "currency": "EUR",
        }
    )


@app.route("/api/availability", methods=["GET"])
def api_availability() -> Union[Response, tuple[Response, int]]:  # noqa: C901
    """Return availability + future batches for a SKU and region."""
    sku = request.args.get("sku")
    region = request.args.get("region", "EU")

    if not sku:
        return jsonify({"error": "sku required"}), 400

    # API key auth
    api_key = os.getenv("API_KEY")
    if api_key:
        req_key = request.headers.get("X-API-Key")
        if not req_key or req_key != api_key:
            return jsonify({"error": "unauthorized"}), 401

    # simple TTL cache — keep availability for 15s using app.config
    cache_key = f"avail:{sku}:{region}"
    # Use a typed reference to app.config so the editor knows it's a mapping
    config: dict[str, Any] = cast(dict[str, Any], app.config)
    cache_obj = config.get("CACHE")
    if cache_obj is None or not isinstance(cache_obj, dict):
        # initialize an empty cache dict
        config["CACHE"] = {}
        cache_obj = config["CACHE"]

    cache: dict[str, Any] = cast(dict[str, Any], cache_obj)
    entry = cache.get(cache_key)
    if entry and entry.get("expires_at", 0) > time.time():
        return jsonify(entry["value"])

    product = orchestrator.erp_agent.inventory.get_product(sku)
    if not product:
        return (
            jsonify(
                {
                    "sku": sku,
                    "in_stock": False,
                    "quantity_available": 0,
                    "future_batches": [],
                }
            ),
            200,
        )

    batches = orchestrator.erp_agent.inventory.get_future_batches(sku) or []
    # Filter batches by region_visibility if present
    visible: list[dict[str, Any]] = []
    for b in batches:
        region_vis = getattr(b, "region_visibility", None)
        if region_vis is None:
            matches = True
        elif isinstance(region_vis, (list, tuple, set)):
            matches = region in region_vis
        elif isinstance(region_vis, str):
            matches = region in region_vis
        else:
            logging.debug(
                "Skipping malformed batch entry (region_visibility): %r",
                region_vis,
            )
            continue

        if matches:
            visible.append(
                {
                    "expected_date": b.expected_date.isoformat(),
                    "quantity": b.quantity,
                    "status": b.status.value,
                }
            )

    result: dict[str, Any] = {
        "sku": sku,
        "in_stock": getattr(product, "available", 0) > 0,
        "quantity_available": getattr(product, "available", 0),
        "future_batches": visible,
    }
    cache[cache_key] = {"value": result, "expires_at": time.time() + 15}
    return jsonify(result)


@app.route("/api/orders/ack", methods=["POST"])
def api_orders_ack() -> Union[Response, tuple[Response, int]]:
    """
    Stub endpoint to accept order acknowledgements from Odoo to push to
    Shopify (simulated).
    """
    data = request.get_json(force=True)
    # In production: translate and send to Shopify Admin API
    logging.info("Order ack received: %s", data)
    # persist ack as webhook-like event for auditing
    store.save_webhook(
        event_type="order_ack",
        event_id=data.get("order_id", str(time.time())),
        payload=data,
    )
    return (
        jsonify({"status": "queued", "detail": "acknowledgement received (simulated)"}),
        202,
    )

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5001"))
    logging.info(f"Starting API server on http://127.0.0.1:{port}")
    app.run(host="127.0.0.1", port=port)
