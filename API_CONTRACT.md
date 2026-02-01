# Darwin Energy — Shopify ↔ Odoo API Contract (Phase 1)

## Auth
- Webhooks (Shopify → Integration): HMAC-SHA256 using shared `SHOPIFY_SECRET`. Header: `X-Shopify-Hmac-Sha256`.
- API (Integration → Odoo/Shopify): API keys or OAuth2 for admin calls. Internal services communicate over mTLS/secure network.

## Endpoints (Integration Layer)

1. POST /webhooks/shopify
   - Purpose: Receive Shopify events (orders/paid, orders/create)
   - Auth: HMAC header (see above) if `SHOPIFY_SECRET` is set
   - Body: Shopify webhook payload (embedded). Integration extracts and normalizes.
   - Responses: `200` with processing summary or `4xx/5xx`.

2. GET /api/pricing?sku={sku}&customer_id={id}&qty={n}
   - Purpose: Return active unit and total price for given customer tier
   - Response: {"sku":"..","customer_id":"..","unit_price":float,"total_price":float,"currency":"EUR"}

3. GET /api/availability?sku={sku}&region={EU|UK|IN}
   - Purpose: Return current availability + future batches for region
   - Response: {"sku":"..","quantity_available":int,"in_stock":bool,"future_batches":[{batch}]}
   - Cache: 30s–300s depending on SKU velocity

4. POST /api/orders/ack
   - Purpose: Acknowledge order status change to Shopify (shipments, partials)
   - Body: {"order_id":"..","status":"confirmed|shipped|delivered","lines":[..],"carrier":{}}

5. GET /api/customers/{shopify_customer_id}
   - Purpose: Map Shopify customer to Odoo partner and tier
   - Response: partner_id, tier_name, approved

## Webhook Events (Odoo → Shopify)
- availability.update: When on-hand or batch ETA changes for SKU (metafield mutation)
- order.status: SO confirmation / partial shipment / shipment complete
- pricing.update: Tier change for customer

## Payload examples
- Availability response:
```
{
  "sku": "SOLAR-PANEL-400W",
  "quantity_available": 120,
  "in_stock": true,
  "future_batches":[{"expected_date":"2026-02-20","quantity":200,"status":"ON_SEA","region_visibility":["EU","UK"]}]
}
```

- Pricing response:
```
{
  "sku": "SOLAR-PANEL-400W",
  "customer_id": "SHOPIFY-CUST-7001112223334",
  "unit_price": 254.9915,
  "total_price": 2549.915,
  "currency": "EUR"
}
```

## Rate limiting & performance
- Pricing & availability endpoints should aim for <=200ms P50. Use caching + CDN where appropriate.
- Rate limits: start with 200 req/min per key; adjust after load testing.

## Idempotency
- All inbound webhooks must be processed idempotently. Use a composite key: `{event_type}-{order_id}-{received_at}`.

## Error handling
- Return structured errors `{code, message, details}` and use retry semantics for transient errors.

## Security
- Enforce HTTPS.
- HMAC for webhook authenticity.
- API keys rotated and scoped.


---
Draft: refine during M1 discovery and sign-off.
