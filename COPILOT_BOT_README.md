# 🤖 Copilot Bot - Odoo + Shopify Integration Assistant

An intelligent CLI bot that dynamically reads your project task document and provides context-aware guidance for the 13-phase Odoo + Shopify integration project.

## Core Purpose
This project is a **multi-phase Odoo + Shopify integration for solar/energy products**, including:
- Multi-company ERP configuration (6 companies: China, HK, EU, UK, India)
- Product master + attribute taxonomy
- B2B onboarding with approval workflow & tiered pricing
- B2C lead routing to installers with SLA tracking
- Full commerce integration (orders, inventory, status sync)
- Supply chain automation (MTO, OEM, intercompany invoicing)
- Supplier portal (QC, serials, production tracking)
- EMS/warranty/RMA foundations
- Logistics tracking integration
- CRM pipeline with online meeting booking
- Full testing, migration, UAT, and go-live

**13 Phases total**, spanning discovery → production go-live.

## Usage

### Basic Commands

```bash
# Show project purpose and all phases
python3 copilot_bot.py

# Get help on available commands
python3 copilot_bot.py help

# Ask a contextual question (loads task doc + identifies relevant phases)
python3 copilot_bot.py ask "what should I build for B2B approval?"
python3 copilot_bot.py ask "how do I integrate Shopify orders?"
python3 copilot_bot.py ask "what's the supplier portal workflow?"

# List all 13 phases
python3 copilot_bot.py phases

# Get details for a specific phase
python3 copilot_bot.py phase 5

# Generate an actionable checklist for a phase
python3 copilot_bot.py checklist 6

# View all project milestones
python3 copilot_bot.py milestones
```

## The 13 Phases

| Phase | Title | Focus |
|-------|-------|-------|
| 1 | Discovery & Architecture | Scope, Odoo version, hosting |
| 2 | Multi-Company Foundation | Configure 6 companies, currencies, tax, warehouses |
| 3 | Product Master | ~200 SKUs, attributes, BOMs, suppliers |
| 4 | Availability & ETA Engine | Batch status, regional availability, forecasts |
| 5 | B2B Onboarding & Pricing | Approval workflow, tiered pricing, VAT validation |
| 6 | Shopify ↔ Odoo Integration | Orders, inventory, status sync, regional rules |
| 7 | Supply Chain Automation | MTO, OEM assembly, intercompany invoicing |
| 8 | Supplier Portal | QC, serial numbers, packing, production updates |
| 9 | B2B CRM & Meetings | Pipeline stages, lead scoring, meeting booking |
| 10 | B2C Lead Routing | Landing pages → installer routing + SLA escalation |
| 11 | Logistics Tracking | Carrier integration, ETA enrichment |
| 12 | EMS/Warranty/RMA | Device registry, warranty activation, RMA workflows |
| 13 | Testing & Go-Live | UAT, migration, monitoring, cutover plan |

## Key Deliverables per Phase

### Phase 5 Example (B2B Onboarding)
- Approval workflow (pending → verified → approved → rejected)
- Tiered price lists (Tier 1-4 + region-based)
- Shopify sync endpoints
- VAT/GSTIN validation

### Phase 6 Example (Shopify Integration)
- Idempotent order ingestion
- Regional sales rules (EU/UK/India)
- Status sync webhooks
- Pricing/availability consistency

## How It Works

The bot **dynamically reads** your task document on **every invocation**:
1. Extracts the 13 phases and their descriptions
2. Parses deliverables, steps, and milestones
3. Matches your query to relevant phases
4. Provides context-aware recommendations
5. Checks project state (which integrations exist)

This ensures you always get the **latest instructions** without hardcoding.

## Example Queries

```bash
# "What's the next phase?"
python3 copilot_bot.py ask "what should I work on after B2B approval?"

# "How do I handle manufacturing?"
python3 copilot_bot.py ask "MTO and OEM assembly automation"

# "Warranty workflow?"
python3 copilot_bot.py ask "device registration and warranty activation"

# "Installer routing?"
python3 copilot_bot.py ask "B2C lead routing installer SLA"

# "Shopify data mapping?"
python3 copilot_bot.py ask "Shopify export mapping fields"
```

## Project Structure

```
.
├── copilot_bot.py              ← The bot (this file)
├── odoo_integration.py         ← Odoo API integration
├── shopify_integration.py      ← Shopify API integration
├── api_server.py               ← FastAPI server
├── day_agent.py                ← Day-to-day task manager
├── requirements.txt            ← Python dependencies
└── [Task Document].docx        ← Dynamic source of truth
```

## Integration Points

The bot is aware of:
- ✓ odoo_integration.py
- ✓ shopify_integration.py  
- ✓ api_server.py
- ✓ day_agent.py
- ✓ e2e_orchestrator.py

It can call methods in these modules when available.

## Tips

1. **Before starting a phase**, run:
   ```bash
   python3 copilot_bot.py checklist 5
   ```

2. **To understand flow**, ask about adjacent phases:
   ```bash
   python3 copilot_bot.py ask "how does phase 4 ETA flow into phase 6?"
   ```

3. **For delivery sign-off**, reference milestones:
   ```bash
   python3 copilot_bot.py milestones
   ```

---

**Built with 💡 Copilot CLI | Always reads the latest task document**
