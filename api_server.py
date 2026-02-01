#!/usr/bin/env python3
"""
Simple Flask API server for demoing Shopify → Agent → Odoo flow.
Endpoints:
- GET /                : health check
- POST /setup-demo     : seed demo data into the orchestrator
- POST /webhooks/shopify : accept Shopify webhook JSON and run E2E flow

This server uses the existing `E2EOrchestrator` from the repo and the
Shopify/Odoo helper modules already present in the workspace.
"""

from datetime import datetime
from flask import Flask, request, jsonify
import logging
import os
import hmac
import hashlib
import base64
from typing import Any, Dict, cast
import time

from scripts.webhook_store import WebhookStore

from e2e_orchestrator import E2EOrchestrator
from shopify_integration import ShopifyWebhookPayload

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# Initialize orchestrator once (keeps in-memory demo data)
orchestrator = E2EOrchestrator()
store = WebhookStore(db_path=os.getenv('WEBHOOK_DB', 'webhooks.db'))


@app.route("/admin/webhooks", methods=["GET"])
def admin_webhooks():
    """Return list of processed webhook ids (in-memory demo only)."""
    handler = orchestrator.shopify_handler
    # Merge in persisted webhooks
    persisted = store.list_webhooks()
    # processable types for JSON
    processed = list(map(str, getattr(handler, 'processed_webhooks', [])))
    return jsonify({"processed_webhooks": processed, "persisted": persisted})

@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "erp-demo-api"})

@app.route("/setup-demo", methods=["POST"])
def setup_demo():
    orchestrator.setup_demo_data()
    return jsonify({"status": "ok", "message": "Demo data loaded"})

@app.route("/webhooks/shopify", methods=["POST"])
def handle_shopify_webhook():
    # Raw body for optional HMAC verification
    raw_body = request.get_data()

    # If SHOPIFY_SECRET is set, verify HMAC signature header
    secret = os.getenv("SHOPIFY_SECRET")
    if secret:
        sig_header = request.headers.get("X-Shopify-Hmac-Sha256")
        if not sig_header:
            return jsonify({"status": "error", "message": "Missing HMAC header"}), 403

        computed_hmac = base64.b64encode(hmac.new(secret.encode('utf-8'), raw_body, hashlib.sha256).digest()).decode()
        # Use hmac.compare_digest for timing-safe comparison
        if not hmac.compare_digest(computed_hmac, sig_header):
            return jsonify({"status": "error", "message": "Invalid HMAC signature"}), 403

    try:
        payload = request.get_json(force=True)
    except Exception:
        return jsonify({"status": "error", "message": "Invalid JSON payload"}), 400

    # Build ShopifyWebhookPayload - set received_at to now
    webhook = ShopifyWebhookPayload(
        event_type=payload.get("event_type", "orders/paid"),
        payload=payload.get("payload", payload),
        received_at=datetime.now()
    )

    result = orchestrator.process_shopify_webhook_to_odoo(webhook)
    return jsonify(result)


@app.route('/api/pricing', methods=['GET'])
def api_pricing():
    """Return pricing for sku/customer/qty using the agent pricing service."""
    sku = request.args.get('sku')
    customer_id = request.args.get('customer_id')
    qty = int(request.args.get('qty', '1'))

    if not sku or not customer_id:
        return jsonify({'error': 'sku and customer_id required'}), 400

    # API key auth for API endpoints
    api_key = os.getenv('API_KEY')
    if api_key:
        req_key = request.headers.get('X-API-Key')
        if not req_key or req_key != api_key:
            return jsonify({'error': 'unauthorized'}), 401

    price = orchestrator.erp_agent.pricing.get_price(sku, customer_id, qty)
    if price is None:
        return jsonify({'sku': sku, 'customer_id': customer_id, 'unit_price': None, 'total_price': None}), 200

    unit = price / qty if qty else None
    return jsonify({'sku': sku, 'customer_id': customer_id, 'unit_price': unit, 'total_price': price, 'currency': 'EUR'})


@app.route('/api/availability', methods=['GET'])
def api_availability():
    """Return availability + future batches for a SKU and region."""
    sku = request.args.get('sku')
    region = request.args.get('region', 'EU')

    if not sku:
        return jsonify({'error': 'sku required'}), 400

    # API key auth
    api_key = os.getenv('API_KEY')
    if api_key:
        req_key = request.headers.get('X-API-Key')
        if not req_key or req_key != api_key:
            return jsonify({'error': 'unauthorized'}), 401

    # simple TTL cache — keep availability for 15s using app.config
    cache_key = f"avail:{sku}:{region}"
    # ensure cache object exists on app.config
    existing = app.config.get('CACHE')
    if existing is None:
        app.config['CACHE'] = {}
        existing = app.config['CACHE']
    cache = cast(Dict[str, Any], existing)
    entry = cache.get(cache_key)
    if entry and entry.get('expires_at', 0) > time.time():
        return jsonify(entry['value'])

    product = orchestrator.erp_agent.inventory.get_product(sku)
    if not product:
        return jsonify({'sku': sku, 'in_stock': False, 'quantity_available': 0, 'future_batches': []}), 200

    batches = orchestrator.erp_agent.inventory.get_future_batches(sku) or []
    # Filter batches by region_visibility if present
    from typing import List
    visible: List[Dict[str, Any]] = []
    for b in batches:
        try:
            if not getattr(b, 'region_visibility', None) or region in getattr(b, 'region_visibility', []):
                visible.append({'expected_date': b.expected_date.isoformat(), 'quantity': b.quantity, 'status': b.status.value})
        except Exception:
            # defensive: skip malformed batch entries
            continue

    result: Dict[str, Any] = {'sku': sku, 'in_stock': getattr(product, 'available', 0) > 0, 'quantity_available': getattr(product, 'available', 0), 'future_batches': visible}
    cache[cache_key] = {'value': result, 'expires_at': time.time() + 15}
    return jsonify(result)


@app.route('/api/orders/ack', methods=['POST'])
def api_orders_ack():
    """Stub endpoint to accept order acknowledgements from Odoo to push to Shopify (simulated)."""
    data = request.get_json(force=True)
    # In production: translate and send to Shopify Admin API
    logging.info('Order ack received: %s', data)
    # persist ack as webhook-like event for auditing
    store.save_webhook(event_type='order_ack', event_id=data.get('order_id', str(time.time())), payload=data)
    return jsonify({'status': 'queued', 'detail': 'acknowledgement received (simulated)'}), 202

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5001"))
    logging.info(f"Starting API server on http://127.0.0.1:{port}")
    app.run(host="127.0.0.1", port=port)
