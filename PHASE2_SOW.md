Project Statement of Work (One Page)

Project: Darwin Energy — Shopify ⇄ Odoo Integration (Phase 2)
Author: Hithindra
Date: 2026-02-01

Objective
- Deliver a production-ready integration between Shopify (B2B webshop) and Odoo Enterprise as the system-of-record. Provide multi-company configuration, product master, ETA/availability engine, pricing APIs, idempotent order ingestion, basic CRM/lead routing, and a supplier portal MVP.

Scope (MVP)
- Multi-company Odoo foundation, user roles, fiscal positions.
- Product master import (SKU, attributes, BOM placeholders, images).
- Batch & ETA model with availability API and Redis TTL caching.
- Pricing API with customer-tier logic and currency support.
- Signed Shopify webhook receiver with Redis idempotency and DLQ.
- Idempotent order ingestion into Odoo (SO creation, reservation, MTO trigger).
- Supplier portal MVP for ETA updates and a simple CRM lead routing feature.
- Automated E2E tests, Docker-based demo environment, runbook and UAT.

Deliverables & Milestones
- Week 1: Kickoff, SOW, sandbox credentials collected.
- Weeks 2–4: Infra, multi-company config, product master templates, seed import.
- Weeks 5–8: Pricing, warehouses, batch/ETA model and availability API.
- Weeks 9–12: Webhook receiver, pricing API, idempotent order ingestion, SO/MO flows.
- Weeks 13–16: Supplier portal, CRM routing, intercompany accounting, UAT & cutover.
- Optional Weeks 17–18: Hardening, monitoring, security review and SLA handover.

Acceptance Criteria
- Sandbox Odoo and API demo environment accessible.
- Shopify paid orders ingested idempotently into Odoo as SOs.
- Pricing and availability endpoints return correct results for test customers.
- MTO SKUs trigger MO creation and supplier routing works in demo.
- UAT sign-off obtained and cutover playbook validated in dry run.

Assumptions
- Odoo Enterprise license and a test instance will be provided.
- Product data will be provided in CSV/Excel or will be cleaned in a dedicated data sprint.
- Shopify dev store and API credentials will be provided early (Week 1).

Key Risks & Mitigations
- Risk: Poor product data quality. Mitigation: Data-cleaning sprint (Weeks 4–5) and validation scripts.
- Risk: Complex Shopify theme customizations. Mitigation: limit initial storefront changes; use server-side pricing/availability.
- Risk: Regional tax complexity. Mitigation: involve accounting specialist for final rules and testing.

Required Access & Data (to provide at kickoff)
- Odoo admin URL + admin/test user credentials.
- Shopify dev store API key & webhook secret.
- Product master CSV (SKUs, descriptions, BOMs, images) and price tiers CSV.
- Chart of accounts, tax rules by region, warehouse list and supplier list.

Next Steps
- Confirm SOW and sign NDA. Provide sandbox credentials and a sample product CSV. After confirm, I will prepare the kickoff agenda and access matrix, then start Week 2 infra provisioning.
