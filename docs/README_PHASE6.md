Phase 6 demo — Shopify ↔ Odoo integration

This folder contains a small demo harness to exercise Phase 1..6 integration points.

Prerequisites
- Python venv set up (see repo root `.venv` activated by configure step)
- Dependencies installed:

```bash
/Users/hithindra/Downloads/Oddo+Shopyfy/.venv/bin/python -m pip install -r requirements.txt
```

Run the Flask API server (uses port 5001 by default):

```bash
/Users/hithindra/Downloads/Oddo+Shopyfy/.venv/bin/python api_server.py
```

Seed demo data (optional — API server also seeds via orchestrator):

```bash
curl -X POST http://127.0.0.1:5001/setup-demo
```

API endpoints
- `POST /webhooks/shopify` — receive Shopify webhook and process via E2E orchestrator
- `GET /api/pricing?sku=&customer_id=&qty=` — get pricing
- `GET /api/availability?sku=&region=` — get availability and batches
- `POST /api/orders/ack` — simulate pushing order status to Shopify

Auto-run Phase-6 test (no HTTP required):

```bash
/Users/hithindra/Downloads/Oddo+Shopyfy/.venv/bin/python scripts/import_products.py
/Users/hithindra/Downloads/Oddo+Shopyfy/.venv/bin/python demo_showcase.py
```

OpenAPI
- See `OPENAPI.yaml` for a minimal spec covering the integration endpoints.

Next steps to formalize Phase-6
- Add authentication and API key checks to endpoints
- Add caching layer (Redis) for availability responses
- Add logging and persistence for processed webhook ids (Redis/Postgres)
- Add automated tests using `pytest` for idempotency and failure scenarios
