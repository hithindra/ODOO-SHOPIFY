# Darwin Energy — Odoo Integration Architecture (Phase 1)

## Purpose
Provide a clear architecture for a production Odoo Enterprise deployment that integrates with Shopify as the B2B storefront. This document captures components, data ownership, environment choices, and the high-level module map for the first build iteration.

## Components
- Shopify (B2B storefront): UI only. Reads data from Odoo via APIs/webhooks (pricing, availability, ETA).
- Odoo Enterprise: System-of-record for products, stock/batches, pricing, manufacturing, CRM, accounting, intercompany flows.
- Integration Layer: Lightweight API gateway + webhook handlers (sample Flask app in `api_server.py`) for validation, auth, caching, and mapping.
- Logistics adapters: event-driven tracking connectors (pilot for sea/courier).
- Supplier Portal: Odoo portal module for suppliers to update QC, upload serials, and mark batches.
- CI/CD: GitHub Actions or GitLab CI for module linting, unit tests, artifact build, and deployment.

## Hosting & Environments (recommended)
- Odoo: Kubernetes (stateful) or managed Odoo SaaS (if licensing permits). Recommended: k8s with Postgres RDS and object storage for attachments.
- Environments: dev (branch), stage (pre-prod), prod. Each with isolated DB and credentials.
- Secrets & keys: store in Vault or cloud secrets manager.

## Data Ownership
- Odoo: product master, attributes, stock, batches, ETAs, pricing tiers, taxes, BOMs, MOs, CRM leads, installer database, warranty/device registry.
- Shopify: presentation only; cart/checkout flow; order notifications and read-only storefront data from Odoo.

## Integration Patterns
- Shopify → Odoo: Webhook (orders/paid) → API gateway (idempotent) → Orchestrator (domain rules) → Odoo create/confirm SO / MO / PO.
- Odoo → Shopify: Push updates (availability metafield, order status, shipment) or Shopify GraphQL mutations via authenticated Admin API.
- Auth: HMAC for webhooks; OAuth2 or API keys for service-to-service calls.
- Caching: Availability endpoints cached at CDN level for 30s–5m; near-real-time invalidation when batches change.

## Module Map (initial)
- darwin_core: base models (company mapping, partner lookups, helpers)
- darwin_products: product import, attribute sets, attachments
- darwin_eta: Batch model, ETA workflow, availability endpoints
- darwin_shopify: integration layer (incoming webhooks + outgoing notifications)
- darwin_pricing: tiered price lists, pricing API
- darwin_mrp: MTO automation, MO triggers
- darwin_supplier_portal: portal templates, QC forms
- darwin_crm: pipelines, booking integration points
- darwin_leads: B2C lead intake + routing
- darwin_warranty: device registry, warranty activation stubs

## Observability
- Logs: structured JSON logs for all integration events
- Metrics: API latency, webhook processing times, order throughput
- Alerts: failed webhook retries, PO/MO failures, intercompany mismatches

## Next steps (deliverable for M1)
1. Confirm Odoo version and hosting approach.  
2. Produce API contract (endpoints, payloads, auth, rate limits).  
3. Produce prioritized sprint backlog and acceptance criteria.  


---
Generated: Phase 1 scaffold
