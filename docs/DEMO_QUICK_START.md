#!/usr/bin/env python3
"""
Demo Instance Quick Start Guide
=================================

Complete guide to running and extending the virtual integration demo.

## Quick Commands

# Build and show all flows + insights
python demo_instance_builder.py --insights

# Just build the instance (no output)
python demo_instance_builder.py --build

# Run integration flows showcase
python demo_instance_builder.py --showcase

## Architecture Overview

The demo simulates a complete order-to-cash flow:

┌─────────────────┐
│ SHOPIFY STORE   │  (Virtual - emits webhook events)
└────────┬────────┘
         │ orders/paid webhook
         ▼
┌─────────────────┐
│  INTEGRATION    │  (API Gateway - handles webhooks, pricing, availability)
│  LAYER          │
└────────┬────────┘
         │ Standardized format
         ▼
┌─────────────────┐
│ VIRTUAL ODOO    │  (In-memory ERP - source of truth)
│ ├─ Products     │
│ ├─ Inventory    │
│ ├─ Pricing      │
│ └─ Orders       │
└─────────────────┘

## Domain Models Implemented

### Product
- SKU, name, description
- Attributes (wattage, efficiency, warranty, etc.)
- BOM (bill of materials)
- MTO flag (manufacturing-to-order)

### Batch
- Lot name, quantity
- Status: PLANNED, ON_ORDER, IN_TRANSIT, ON_SEA, ARRIVED, QC_PENDING, AVAILABLE, RESERVED
- Expected arrival date
- Regional visibility rules (EU, UK, IN, etc.)

### StockLevel
- Current on-hand quantity
- Reserved quantity
- Calculated available quantity

### CustomerTier
- Tier name (Bronze, Silver, Gold, Platinum)
- Discount percentage
- Minimum order quantity
- Payment terms

### SalesOrder
- Shopify → Odoo mapping
- Order lines with SKU, quantity, pricing
- Lifecycle: DRAFT → CONFIRMED → IN_PROGRESS → SHIPPED → DELIVERED

## API Endpoints

### 1. GET /api/availability?sku={sku}&region={region}

Query product availability (current + future batches)

Example:
  GET /api/availability?sku=SOLAR-PANEL-400W&region=EU

Response:
  {
    "status": "success",
    "data": {
      "sku": "SOLAR-PANEL-400W",
      "quantity_available": 400,
      "in_stock": true,
      "future_batches": [
        {
          "expected_date": "2026-02-22T...",
          "quantity": 200,
          "status": "ON_SEA",
          "region_visibility": ["EU", "UK", "IN"]
        }
      ],
      "timestamp": "2026-02-02T..."
    },
    "cache_ttl_seconds": 60
  }

Use Cases:
  - Shopify storefront: Display real-time stock status
  - Checkout: Show ETA before purchase
  - Fulfillment: Plan shipping based on available stock

---

### 2. GET /api/pricing?sku={sku}&customer_id={id}&qty={n}

Calculate tiered pricing for customer

Example:
  GET /api/pricing?sku=SOLAR-PANEL-400W&customer_id=SHOPIFY-CUST-7001112223334&qty=5

Response:
  {
    "status": "success",
    "data": {
      "sku": "SOLAR-PANEL-400W",
      "customer_id": "SHOPIFY-CUST-7001112223334",
      "quantity": 5,
      "unit_price": 216.7415,      // After 15% Gold tier discount
      "total_price": 1083.7075,
      "currency": "EUR",
      "tier_applied": "Gold"
    }
  }

Use Cases:
  - Shopify checkout: Show tier-based pricing
  - Cart: Update price when customer identified
  - Sales: Volume-based quoting

---

### 3. POST /webhooks/shopify

Receive and process Shopify events idempotently

Example Payload:
  {
    "event_type": "orders/paid",
    "payload": {
      "id": 5001234567890,
      "customer": {
        "id": 7001112223334,
        "email": "buyer@example.com"
      },
      "line_items": [
        {
          "sku": "SOLAR-PANEL-400W",
          "quantity": 5,
          "price": "254.99"
        }
      ]
    },
    "signature": "...",
    "received_at": "2026-02-02T..."
  }

Response (First Call):
  {
    "status": "success",
    "message": "Order ingested",
    "sales_order_id": "6846999f-...",
    "lines_count": 1
  }

Response (Duplicate Call - Same Order):
  {
    "status": "duplicate",
    "message": "Already processed"
  }

Key Features:
  - Idempotency: Same webhook processed only once
  - HMAC validation: Authentic Shopify origin verified
  - Error handling: Graceful failures, no data loss

---

## Extending the Demo

### Adding a New Product

```python
new_product = Product(
    id="prod_3",
    sku="BATTERY-48V-100AH",
    name="Battery 48V 100Ah",
    description="Lithium battery for energy storage",
    default_company=Company.EU,
    is_manufacturing_to_order=False,
    attributes={
        "voltage": "48V",
        "capacity": "100Ah",
        "chemistry": "LiFePO4",
        "warranty_years": "10"
    }
)
orchestrator.odoo.products[new_product.sku] = new_product
```

### Adding a New Batch

```python
new_batch = Batch(
    id="batch_3",
    product_sku="BATTERY-48V-100AH",
    lot_name="BATCH-BAT-2026-01",
    quantity=100,
    status=BatchStatus.AVAILABLE,
    company=Company.EU,
    expected_date=datetime.now(timezone.utc),
    region_visibility=["EU", "UK"]
)
orchestrator.odoo.batches[new_batch.id] = new_batch
```

### Adding a New Customer Tier

```python
platinum_tier = CustomerTier(
    id="tier_2",
    customer_id="SHOPIFY-CUST-9999999999999",
    tier_name="Platinum",
    min_order_qty=100,
    discount_percentage=Decimal("25.0"),
    payment_terms_days=60,
    company=Company.EU
)
orchestrator.odoo.customer_tiers[platinum_tier.customer_id] = platinum_tier
```

### Adding a New API Endpoint

```python
# In IntegrationLayer class
def get_inventory_forecast(self, sku: str, days: int = 30) -> dict[str, Any]:
    \"\"\"GET /api/forecast?sku={sku}&days={days}\"\"\"
    product = self.odoo.get_product(sku)
    if not product:
        return {"error": f"Product {sku} not found"}
    
    # Calculate forecast for next N days
    forecast = []
    for batch in self.odoo.batches.values():
        if batch.product_sku == sku:
            days_until = (batch.expected_date - datetime.now(timezone.utc)).days
            if 0 <= days_until <= days:
                forecast.append({
                    "date": batch.expected_date.date().isoformat(),
                    "quantity": batch.quantity,
                    "status": batch.status.value
                })
    
    return {
        "status": "success",
        "sku": sku,
        "forecast_days": days,
        "forecast": forecast
    }
```

## Performance Tuning

### Current Baseline (Demo):
- Availability API: 5ms
- Pricing API: 8ms
- Webhook Handler: 10ms

### Production Targets:
- Availability API: <200ms (with caching: 5-50ms)
- Pricing API: <200ms (with caching: 5-50ms)
- Webhook Handler: <1000ms (with async processing)

### Optimization Opportunities:
1. Add Redis caching for availability (60s TTL)
2. Pre-compute pricing for common tier/quantity combos
3. Async webhook processing (Fire & forget, retry queue)
4. Database indexing on (sku, region, status)

## Testing Scenarios

### Scenario 1: High Stock, High Demand
- Product: SOLAR-PANEL-400W
- Current: 400 units
- Incoming: 200 units (20 days)
- Action: Launch promotional campaign
- Expected: Sell 150-200 units/week
- Risk: None (stock for 2 weeks of demand)

### Scenario 2: Low Stock, High Demand (MTO)
- Product: INVERTER-5KW
- Current: 0 units
- Lead time: 10 days (MTO)
- Action: Create backorder, communicate ETA
- Expected: 10-20 orders before stock arrives
- Risk: Customer satisfaction if lead time not visible

### Scenario 3: Regional Stockout
- Region: UK
- Product: SOLAR-PANEL-400W
- Current UK-visible stock: 0
- EU stock: 400 units
- Action: Offer EU stock with shipping cost
- Expected: Some uptick in cross-border orders

### Scenario 4: Price Tier Optimization
- Customer upgrades from Bronze (5% discount) to Gold (15% discount)
- Order value: 100 units @ €254.99 base
- Bronze: €24,224.05
- Gold: €21,628.91
- Savings: €2,595.14 (10.7% discount)
- Action: Highlight savings in portal

## Monitoring & Observability

Key Metrics to Track:
1. Order ingestion latency: P50, P95, P99
2. Webhook success rate: % successfully processed
3. Pricing accuracy: % matching expected tier
4. Inventory accuracy: actual vs system (daily reconciliation)
5. Regional demand: orders by region

Dashboards to Create:
1. Real-time Order Status (last 24h)
2. Inventory Heatmap (by SKU, region, time)
3. Pricing Tier Distribution (% customers in each tier)
4. API Performance (latency trends, error rate)
5. Forecast vs Actual (weekly review)

## Troubleshooting

### "Product not found" Error
- Check SKU spelling (case-sensitive)
- Verify product was seeded in demo data
- Add product using demo_instance_builder.py

### "Customer tier not found" Error
- Customer will get base pricing (no discount)
- Create new tier if this is recurring
- Use demo data as template

### "Webhook already processed" (Expected)
- This is idempotency working correctly
- Safe to retry failed webhook submissions
- Check DLQ for permanent failures

### "High API latency" Warning
- Demo: <10ms expected (in-memory)
- Check for debug logging enabled
- Profile with cProfile if > 50ms

## Next Steps

1. **Extend Demo**:
   - Add 10 more realistic SKUs
   - Create 5 customer segments
   - Load 100 sample orders

2. **Prepare for Phase 2**:
   - Document actual Odoo instance credentials
   - Export demo products to CSV
   - Plan data migration scripts

3. **Plan Go-Live**:
   - Staging environment replica (docker-compose)
   - Load testing playbook (1000 req/min)
   - Cutover runbook (parallel run strategy)

---

**Demo Version**: 1.0  
**Last Updated**: 2026-02-02  
**Maintainer**: Engineering Team
"""

if __name__ == "__main__":
    print(__doc__)
