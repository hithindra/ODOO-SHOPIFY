# Phase 2 — 16‑Week Plan (Grouped)

Summary
- Goal: Deliver a production-ready Shopify ↔ Odoo integration MVP across 16 weeks (optional +2 weeks hardening).

Group A — Foundation (Weeks 1–4)
- Week 1: Kickoff, SOW & Access
  - Actions: sign NDA, approve SOW, kickoff call, collect Odoo & Shopify sandbox creds, sample product CSV, chart of accounts.
  - Deliverable: signed SOW, access matrix, kickoff notes.

- Week 2: Infra & Demo Environment
  - Actions: provision Postgres, Redis, Docker Compose, deploy demo Odoo instance and API server.
  - Deliverable: `docker-compose.yml`, infra scripts, dev README.

- Week 3: Odoo Multi-Company & Security Baseline
  - Actions: configure companies, currencies, fiscal positions, warehouses, roles and intercompany rules.
  - Deliverable: configuration checklist, test user accounts.

- Week 4: Product Master Template & Taxonomy
  - Actions: define product CSV template (attributes, BOM placeholders), image hosting approach, sample import.
  - Deliverable: product CSV template, taxonomy doc, sample imported SKU.

Group B — Product & Inventory (Weeks 5–8)
- Week 5: Product & BOM Imports (seed)
  - Actions: implement importers, run seed import, triage exceptions.
  - Deliverable: import scripts, import logs, cleaned dataset.

- Week 6: Pricing & Price Lists
  - Actions: configure price lists, customer-tier mapping, discount rules.
  - Deliverable: price-list configs, mapping CSV, pricing contract tests.

- Week 7: Warehouse Processes & Routing
  - Actions: define pick/pack/ship workflows, routing matrices, default lead-times.
  - Deliverable: routing matrix, lead-time table, allocation tests.

- Week 8: Batch & ETA Engine Design
  - Actions: design `Batch` model (arrival_eta, supplier_eta, qty), ETA algorithm (safety stock, lead-times).
  - Deliverable: model spec, sample batch records, ETA algorithm doc.

Group C — Integration & Ingestion (Weeks 9–12)
- Week 9: Availability API & Caching
  - Actions: implement `/api/availability` with Redis TTL cache and cache invalidation on inventory changes.
  - Deliverable: OpenAPI snippet, cache config, example responses.

- Week 10: Shopify Webhooks Receiver & Idempotency
  - Actions: webhook receiver (HMAC), Redis idempotency keys, DLQ and audit logs.
  - Deliverable: receiver code, registration README, admin audit endpoint.

- Week 11: Pricing API for Shopify & Integration Tests
  - Actions: implement `/api/pricing` (customer tiers, currency conversion), add simulated Shopify integration tests.
  - Deliverable: `OPENAPI.yaml` snippet, test harness.

- Week 12: Order Ingestion & Idempotent SO Creation
  - Actions: map Shopify orders → Odoo SOs with `external_id`, billing/shipping, reservation, MTO flagging.
  - Deliverable: SO ingestion module, idempotency tests, ingestion logs.

Group D — Supplier, CRM & Go‑Live (Weeks 13–16)
- Week 13: Fulfillment, Backorder & MTO Automation
  - Actions: implement backorder handling, auto-MO creation for MTO SKUs, supplier routing logic.
  - Deliverable: MO generation module, workflow docs.

- Week 14: Supplier Portal MVP & ETA Updates
  - Actions: simple supplier portal/API for ETA and status posts; authentication for suppliers.
  - Deliverable: portal stub, API docs, test accounts.

- Week 15: CRM & Lead Routing
  - Actions: lead capture, installer registry import, routing rules by geography/capacity, SLA notifications.
  - Deliverable: lead-routing rules, sample routed leads.

- Week 16: Intercompany Accounting, UAT & Cutover
  - Actions: intercompany journals, auto-invoicing rules, UAT runs, load/regression tests, rollback plan.
  - Deliverable: cutover checklist, reconciliation scripts, UAT sign-off.

Optional Weeks 17–18 — Hardening & Post-Go Support
- Monitoring & logging (Prometheus/ELK), security review, CI/CD promotion, 30/60/90 support plan.

Cross-cutting tasks (ongoing)
- CI/CD & Automated Tests: GitHub Actions for unit/integration/E2E tests.
- Docs & Runbooks: `OPENAPI.yaml`, `RUNBOOK.md`, training slides.
- Security & Compliance: PII mapping, retention policy, pen-test checklist.

Key Access & Data Junctions (paste into stakeholder mail)
- Odoo admin URL + test credentials
- Shopify dev store + API key + webhook secret
- Cloud/VM / container host credentials
- Product master CSV (SKU, title, description, weights, dimensions, image URLs, BOM lines)
- Price tiers & customer segmentation CSV
- Warehouse list, default lead-times by SKU, carrier preferences
- Supplier list with lead-times, contacts and supplier SKUs
- Installer registry (capacity, service areas), lead rules
- Chart of accounts and tax rules by region

Acceptance Criteria (per milestone)
- Demo environment reachable and authenticated.
- Shopify paid orders ingested idempotently into Odoo as SOs.
- Pricing & availability APIs return expected results for test customers.
- MTO SKUs trigger MO creation and supplier routing operates in demo.
- UAT sign-off completed before production cutover.

Next steps
- Provide sandbox credentials and a sample product CSV to start Week 2 infra provisioning.
