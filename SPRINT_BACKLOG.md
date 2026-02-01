# Sprint Backlog (Initial Prioritized Tasks)

Assumptions: 2-week sprints, 3 developers (1 Odoo dev, 1 backend/integration, 1 QA/DevOps).

Sprint 0 (Discovery & setup, 2 weeks)
- Confirm Odoo version + hosting (1d)
- Create architecture doc + API contract (3d)
- Define data model for products, batches, pricing (3d)
- Create dev/stage/prod environment plan & CI/CD outline (3d)
- Acceptance criteria & UAT plan (2d)

Sprint 1 (Core foundation, 2 weeks)
- Configure multi-company baseline + sample companies (2d)
- Configure currencies & tax templates (3d)
- Setup warehouses & locations (2d)
- Create `darwin_core` and `darwin_products` addon skeletons (3d)

Sprint 2 (Product master + import tooling, 2 weeks)
- Implement product import template & validator (4d)
- Attribute sets & mapping to Shopify metafields (4d)
- Attachments & docs repository (2d)

Sprint 3 (ETA engine MVP + API, 2 weeks)
- Implement `darwin_eta` module with `batch` model + status workflow (5d)
- Availability API endpoint (cached) + integration tests (5d)

Sprint 4 (Pricing & B2B onboarding, 2 weeks)
- Tiered price lists module & pricing API (5d)
- B2B registration workflow + approval fields (5d)

Sprint 5 (Shopify integration MVP, 2 weeks)
- Webhook receiver (idempotent) + mapping (3d)
- Order ingestion into Odoo (SO creation for CREATE_SALES_ORDER) (5d)
- Status sync back to Shopify (2d)


Milestones and sign-offs will be refined after Sprint 0 (Discovery).


---
Use this backlog as the starting point for planning sessions and estimates; refine tasks to JIRA/Trello items during Sprint 0.
