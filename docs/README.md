# Enterprise ERP Agent System
## Production-Grade Odoo + Shopify Integration

A deterministic, agent-based system for automating order processing, fulfillment determination, and multi-company ERP operations.

---

## 🏗️ Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────────────┐
│                         SHOPIFY B2B                              │
│                    (Webshop Frontend)                            │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 │ Webhooks (orders/paid, orders/create)
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    INTEGRATION LAYER                             │
│  ┌────────────────┐         ┌─────────────────────────┐        │
│  │ Shopify Handler│◄────────┤  Webhook Validation     │        │
│  │  - Idempotency │         │  - Retry Logic          │        │
│  │  - Extraction  │         │  - Dead Letter Queue    │        │
│  └────────┬───────┘         └─────────────────────────┘        │
└───────────┼──────────────────────────────────────────────────────┘
            │
            │ Standardized Order Format
            │
            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      ERP AGENT (Core Logic)                      │
│                                                                  │
│  ┌──────────────────┐  ┌──────────────────┐  ┌───────────────┐ │
│  │ Inventory Service│  │ Pricing Service  │  │   Fulfillment │ │
│  │  - Stock calc    │  │  - Tier pricing  │  │     Engine    │ │
│  │  - Batch ETA     │  │  - Discounts     │  │  - Business   │ │
│  │  - Reservations  │  │  - Min order     │  │    Rules      │ │
│  └──────────────────┘  └──────────────────┘  └───────────────┘ │
│                                                                  │
│  Decision Output: JSON with fulfillment, ETA, action            │
└───────────┬──────────────────────────────────────────────────────┘
            │
            │ ERP Payload + Actions
            │
            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      ODOO ERP (Source of Truth)                  │
│                                                                  │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐          │
│  │  Sales   │ │   MRP    │ │   Stock  │ │   CRM    │          │
│  │  Orders  │ │  (Mfg)   │ │  Batches │ │  Leads   │          │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘          │
│                                                                  │
│  Multi-Company: CN | HK | EU | UK | IN                          │
└─────────────────────────────────────────────────────────────────┘
```

### Design Principles Applied

1. **Domain-Driven Design (DDD)**
   - Clear domain boundaries (Sales, Inventory, Manufacturing, CRM)
   - Aggregate roots (Order, Product, Batch)
   - Value objects (Enums for status types)

2. **ELT Pattern**
   - Extract from Shopify
   - Load raw data
   - Transform in Agent/ERP

3. **Single Source of Truth**
   - Odoo owns all master data
   - Shopify displays only
   - Agent computes decisions

4. **Event-Driven**
   - Webhook-based triggers
   - Idempotent processing
   - Retry mechanisms built-in

---

## 📁 Project Structure

```
erp-agent-system/
├── erp_agent.py              # Core agent with business logic
├── shopify_integration.py    # Shopify webhook handling
├── odoo_integration.py       # Odoo XML-RPC client
├── e2e_orchestrator.py       # End-to-end workflow
└── README.md                 # This file
```

---

## 🚀 Quick Start

### Prerequisites

```bash
# Python 3.9+
python --version

# Dependencies (for production)
pip install --break-system-packages requests xmlrpc
```

### Run POC Demo

```bash
# Option 1: Run individual demos
python erp_agent.py              # Core agent demo
python shopify_integration.py    # Shopify webhook demo
python odoo_integration.py       # Odoo operations demo

# Option 2: Run complete E2E flow
python e2e_orchestrator.py       # Full workflow demo
```

---

## 🔧 Configuration

### Connecting to Real Odoo

Edit `odoo_integration.py`:

```python
connection = OdooConnection(
    url="https://your-odoo-instance.com",
    db="production_db",
    username="integration_user",
    password="your_api_key"
)
```

### Shopify Webhook Setup

1. Go to Shopify Admin → Settings → Notifications
2. Add webhook for `orders/paid`
3. Point to your endpoint: `https://your-domain.com/webhooks/shopify`
4. Implement webhook handler:

```python
from flask import Flask, request
from e2e_orchestrator import E2EOrchestrator

app = Flask(__name__)
orchestrator = E2EOrchestrator()

@app.route('/webhooks/shopify', methods=['POST'])
def handle_shopify_webhook():
    payload = request.json
    webhook = ShopifyWebhookPayload(
        event_type=request.headers.get('X-Shopify-Topic'),
        payload=payload,
        received_at=datetime.now()
    )
    result = orchestrator.process_shopify_webhook_to_odoo(webhook)
    return {'status': 'success', 'result': result}
```

---

## 📊 Data Models

### Core Entities

#### Product
```python
@dataclass
class Product:
    sku: str
    name: str
    category: str
    on_hand: int              # Physical inventory
    reserved: int             # Allocated to orders
    incoming_qty: int         # In-transit inventory
    incoming_date: date       # Expected arrival
    manufacturing_lead_time_days: int
    is_make_to_order: bool
```

#### Order
```python
@dataclass
class Order:
    order_id: str
    customer_id: str
    company: str              # CN, HK, EU, UK, IN
    lines: List[OrderLine]
    is_paid: bool
    order_date: datetime
    source: str               # shopify, portal, manual
```

#### InventoryBatch
```python
@dataclass
class InventoryBatch:
    batch_id: str
    product_sku: str
    quantity: int
    location: str
    expected_date: date
    status: BatchStatus       # ON_SEA, CUSTOMS, etc.
    source: str               # Supplier name
    region_visibility: List[str]  # ["EU", "UK"]
```

---

## 🎯 Business Logic

### Fulfillment Rules

The agent applies deterministic rules:

```
IF order is NOT paid:
    → IGNORE

IF SKU not found:
    → fulfillment = SKU_NOT_FOUND
    → action = DATA_FIX_REQUIRED

IF on_hand >= quantity:
    → fulfillment = IMMEDIATE
    → eta = NOW
    → action = CREATE_SALES_ORDER

ELSE IF (on_hand + incoming_qty) >= quantity:
    → fulfillment = BACKORDER
    → eta = incoming_date
    → action = QUEUE_BACKORDER

ELSE:
    → fulfillment = OUT_OF_STOCK
    → IF is_make_to_order:
        → action = TRIGGER_MANUFACTURING
    → ELSE:
        → action = MANUAL_REVIEW
```

### Pricing Application

```python
# Base price
base_price = pricing_service.get_base_price(sku)

# Apply tier discount
if customer has tier:
    discount = tier.discount_percent / 100
    final_price = base_price * (1 - discount) * quantity
else:
    final_price = base_price * quantity
```

---

## 🔄 Integration Flows

### Flow 1: Normal Order (In Stock)

```
Shopify Order (paid)
    ↓
Webhook → ShopifyHandler
    ↓ (extract order)
Agent → FulfillmentEngine
    ↓ (check inventory: OK)
    ↓ (apply pricing)
Agent → OdooSalesService.create_sales_order()
    ↓
Odoo confirms order
    ↓
ShopifySync updates availability
    ↓
Customer sees updated stock in Shopify
```

### Flow 2: Backorder (Incoming Stock)

```
Shopify Order (paid)
    ↓
Agent checks inventory
    ↓ (on_hand insufficient)
    ↓ (but incoming_qty covers it)
Agent → recommended_action = QUEUE_BACKORDER
    ↓ (create order with future fulfillment)
Odoo creates sales order with ETA
    ↓
Shopify shows batch ETA to customer
```

### Flow 3: Make-to-Order (Manufacturing)

```
Shopify Order (paid for MTO product)
    ↓
Agent detects: is_make_to_order = True
    ↓
Agent → recommended_action = TRIGGER_MANUFACTURING
    ↓
OdooManufacturingService.create_manufacturing_order()
    ↓
Manufacturing order created
    ↓ (BOM explosion, component reservation)
Odoo schedules production
    ↓
ETA = today + manufacturing_lead_time
```

---

## 📈 Agent Response Format

Every order line produces a standardized JSON response:

```json
{
  "entity_type": "ORDER_LINE",
  "entity_id": "ORD-2026-001-SOLAR-PANEL-400W",
  "fulfillment": "IMMEDIATE",
  "eta": "NOW",
  "price": 2549.15,
  "pricing_exception": false,
  "exception_type": "NONE",
  "recommended_action": "CREATE_SALES_ORDER",
  "erp_payload": {
    "order_id": "ORD-2026-001",
    "customer_id": "CUST-VIP-001",
    "company": "EU",
    "sku": "SOLAR-PANEL-400W",
    "quantity": 10,
    "fulfillment_status": "IMMEDIATE",
    "eta": "NOW",
    "unit_price": 254.915,
    "total_price": 2549.15,
    "timestamp": "2026-02-01T12:00:00"
  },
  "reasoning": "Sufficient stock available (120 units)."
}
```

---

## 🛡️ Error Handling

### Exception Types

- `SKU_NOT_FOUND`: Product doesn't exist in ERP
- `OUT_OF_STOCK`: No inventory and no incoming batches
- `PRICING_MISSING`: No price configured for SKU/customer
- `DATA_INVALID`: Malformed input data

### Recommended Actions

- `CREATE_SALES_ORDER`: Normal processing
- `QUEUE_BACKORDER`: Future fulfillment
- `TRIGGER_MANUFACTURING`: Create MO in Odoo
- `ASSIGN_INSTALLER`: Route B2C lead
- `MANUAL_REVIEW`: Human intervention required
- `DATA_FIX_REQUIRED`: Fix master data issue

---

## 🔍 Testing

### Test Cases Included

1. ✅ **Immediate Fulfillment** - In-stock product
2. ✅ **Backorder** - Incoming inventory covers order
3. ✅ **Manufacturing Required** - MTO product
4. ✅ **SKU Not Found** - Exception handling
5. ✅ **Unpaid Order** - Correctly ignored
6. ✅ **Tier Pricing** - Gold tier discount applied
7. ✅ **Batch ETA Visibility** - Future batches displayed
8. ✅ **Idempotency** - Duplicate webhooks rejected

### Running Tests

```bash
# Core agent tests
python erp_agent.py
# Expected: 5 test cases, all pass

# Integration tests
python shopify_integration.py
# Expected: Webhook processing + idempotency check

# Odoo operations
python odoo_integration.py
# Expected: 6 demo operations

# E2E flow
python e2e_orchestrator.py
# Expected: 2 complete scenarios
```

---

## 📦 Production Deployment

### Containerization

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY *.py .

CMD ["python", "e2e_orchestrator.py"]
```

### Environment Variables

```bash
# .env
ODOO_URL=https://erp.company.com
ODOO_DB=production
ODOO_USER=integration_api
ODOO_PASSWORD=secure_password

SHOPIFY_WEBHOOK_SECRET=whsec_xxxxx
```

### Monitoring

Implement observability:
- Prometheus metrics for order processing rate
- Grafana dashboards for fulfillment statistics
- Sentry for error tracking
- ELK stack for log aggregation

---

## 🔐 Security Considerations

1. **Webhook Validation**
   - Verify Shopify HMAC signature
   - Implement IP whitelisting

2. **Odoo Access**
   - Use dedicated integration user
   - Restrict to minimum required permissions
   - Rotate API credentials regularly

3. **Data Privacy**
   - Encrypt sensitive customer data
   - GDPR compliance for EU customers
   - Audit logging for all operations

---

## 📚 Next Steps

### Phase 1: Core Functionality (✅ Complete)
- [x] Agent-based order processing
- [x] Fulfillment determination
- [x] Pricing tier application
- [x] Shopify webhook handling
- [x] Odoo integration foundation

### Phase 2: Advanced Features
- [ ] Intercompany transfer automation
- [ ] CRM lead routing by geography
- [ ] Supplier portal integration
- [ ] Real-time batch tracking
- [ ] Warranty/RMA workflows

### Phase 3: Analytics
- [ ] Data warehouse (Snowflake/BigQuery)
- [ ] Dimensional models (Star schema)
- [ ] Power BI dashboards
- [ ] Predictive inventory analytics

### Phase 4: Scale
- [ ] Event streaming (Kafka)
- [ ] Horizontal scaling
- [ ] Multi-region deployment
- [ ] Disaster recovery

---

## 🤝 Contributing

This is an enterprise system template. Customize for your business needs:

1. Adapt domain models to your products
2. Extend fulfillment rules for your logic
3. Add integrations (3PL, payment processors, etc.)
4. Implement company-specific workflows

---

## 📄 License

Proprietary - Internal Use Only

---

## 📞 Support

For questions or issues:
- Technical Lead: ops@company.com
- Architecture Review: architecture@company.com

---

**Built with Domain-Driven Design principles for renewable energy commerce**
