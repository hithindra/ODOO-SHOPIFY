#!/usr/bin/env python3
"""
Shopify Integration Module
Handles webhooks, order extraction, and B2B webshop frontend sync
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from datetime import datetime
import json


@dataclass
class ShopifyWebhookPayload:
    """Raw webhook data from Shopify"""
    event_type: str  # "orders/create", "orders/paid", etc.
    payload: Dict[str, Any]
    received_at: datetime


class ShopifyOrderExtractor:
    """
    Extract order data from Shopify webhooks
    
    Follows ELT principles:
    - Extract raw data
    - Load to staging
    - Transform in ERP
    """
    
    def extract_order(self, webhook: ShopifyWebhookPayload) -> Optional[Dict[str, Any]]:
        """
        Extract order from Shopify webhook payload
        
        Returns standardized order dict for ERP processing
        """
        if webhook.event_type not in ["orders/create", "orders/paid"]:
            return None
        
        raw_order = webhook.payload
        
        # Extract customer info
        customer_id = self._extract_customer_id(raw_order)
        
        # Extract line items
        lines = []
        for item in raw_order.get("line_items", []):
            lines.append({
                "sku": item.get("sku"),
                "quantity": item.get("quantity"),
                "price": float(item.get("price", 0))
            })
        
        # Extract payment status
        financial_status = raw_order.get("financial_status", "")
        is_paid = financial_status in ["paid", "partially_paid"]
        
        # Build standardized order
        order = {
            "order_id": f"SHOPIFY-{raw_order.get('id')}",
            "customer_id": customer_id,
            "company": self._determine_company(raw_order),
            "lines": lines,
            "is_paid": is_paid,
            "order_date": raw_order.get("created_at"),
            "source": "shopify",
            "raw_payload": raw_order  # Keep for audit
        }
        
        return order
    
    def _extract_customer_id(self, order: Dict[str, Any]) -> str:
        """Extract customer identifier from order"""
        customer = order.get("customer", {})
        
        # B2B customers have customer.id
        if customer.get("id"):
            return f"SHOPIFY-CUST-{customer['id']}"
        
        # Fallback to email
        return customer.get("email", "GUEST")
    
    def _determine_company(self, order: Dict[str, Any]) -> str:
        """
        Determine which company entity should process order
        Based on shipping address or customer tags
        """
        shipping = order.get("shipping_address", {})
        country = shipping.get("country_code", "")
        
        # Map to ERP companies
        if country in ["CN"]:
            return "CN"
        elif country in ["HK"]:
            return "HK"
        elif country in ["GB", "UK"]:
            return "UK"
        elif country in ["IN"]:
            return "IN"
        else:
            return "EU"  # Default to EU


class ShopifyInventorySync:
    """
    Sync inventory availability to Shopify
    
    Shopify displays:
    - Current availability
    - Batch ETAs
    - Pricing tiers
    
    Shopify never decides truth - Odoo is source of truth
    """
    
    def format_availability_for_shopify(
        self,
        sku: str,
        on_hand: int,
        batches: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Format inventory data for Shopify metafields
        
        Shopify will display this in product pages
        """
        
        # Current availability
        availability = {
            "sku": sku,
            "in_stock": on_hand > 0,
            "quantity_available": on_hand,
            "updated_at": datetime.now().isoformat()
        }
        
        # Future batches for ETA visibility
        if batches:
            availability["future_batches"] = [
                {
                    "expected_date": batch["expected_date"],
                    "quantity": batch["quantity"],
                    "status": batch["status"]
                }
                for batch in batches
            ]
        
        return availability
    
    def generate_shopify_metafield_update(
        self,
        product_id: str,
        availability_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate Shopify Admin API mutation for metafield update
        """
        return {
            "mutation": "productUpdate",
            "input": {
                "id": f"gid://shopify/Product/{product_id}",
                "metafields": [
                    {
                        "namespace": "erp",
                        "key": "availability",
                        "value": json.dumps(availability_data),
                        "type": "json"
                    }
                ]
            }
        }


class ShopifyWebhookHandler:
    """
    Main webhook handler for Shopify events
    
    Implements idempotency and retry logic
    """
    
    def __init__(self):
        self.extractor = ShopifyOrderExtractor()
        self.processed_webhooks: set = set()  # In production: use Redis/DB
    
    def handle_webhook(self, webhook: ShopifyWebhookPayload) -> Dict[str, Any]:
        """
        Process incoming Shopify webhook
        
        Returns processing result with idempotency check
        """
        
        # Generate idempotency key
        webhook_id = self._generate_webhook_id(webhook)
        
        # Check if already processed
        if webhook_id in self.processed_webhooks:
            return {
                "status": "duplicate",
                "webhook_id": webhook_id,
                "message": "Webhook already processed"
            }
        
        # Extract order data
        order_data = self.extractor.extract_order(webhook)
        
        if not order_data:
            return {
                "status": "ignored",
                "webhook_id": webhook_id,
                "message": f"Event type {webhook.event_type} not processed"
            }
        
        # Mark as processed
        self.processed_webhooks.add(webhook_id)
        
        return {
            "status": "success",
            "webhook_id": webhook_id,
            "order_data": order_data,
            "message": "Order extracted and ready for ERP processing"
        }
    
    def _generate_webhook_id(self, webhook: ShopifyWebhookPayload) -> str:
        """Generate unique ID for idempotency"""
        order_id = webhook.payload.get("id", "")
        return f"{webhook.event_type}-{order_id}-{webhook.received_at.isoformat()}"


# ============================================================================
# DEMO: Shopify Integration
# ============================================================================

def demo_shopify_integration():
    """Demonstrate Shopify webhook processing"""
    
    print("=" * 80)
    print("SHOPIFY INTEGRATION DEMO")
    print("=" * 80)
    print()
    
    handler = ShopifyWebhookHandler()
    
    # Simulate Shopify order/paid webhook
    print("Simulating Shopify 'orders/paid' webhook...")
    print()
    
    webhook = ShopifyWebhookPayload(
        event_type="orders/paid",
        payload={
            "id": 5001234567890,
            "created_at": "2026-02-01T10:30:00Z",
            "financial_status": "paid",
            "customer": {
                "id": 7001112223334,
                "email": "john.installer@example.com",
                "tags": "B2B,Installer,Gold"
            },
            "shipping_address": {
                "country_code": "UK",
                "city": "London"
            },
            "line_items": [
                {
                    "sku": "SOLAR-PANEL-400W",
                    "quantity": 20,
                    "price": "254.99"  # After tier discount
                },
                {
                    "sku": "INVERTER-5KW",
                    "quantity": 2,
                    "price": "1274.99"
                }
            ]
        },
        received_at=datetime.now()
    )
    
    # Process webhook
    result = handler.handle_webhook(webhook)
    
    print("Webhook Processing Result:")
    print(json.dumps(result, indent=2, default=str))
    print()
    
    # Test idempotency
    print("-" * 80)
    print("Testing Idempotency (processing same webhook again)...")
    print()
    
    result2 = handler.handle_webhook(webhook)
    print("Second Processing Result:")
    print(json.dumps(result2, indent=2, default=str))
    print()
    
    # Test inventory sync
    print("-" * 80)
    print("Testing Inventory Sync to Shopify...")
    print()
    
    sync = ShopifyInventorySync()
    
    availability = sync.format_availability_for_shopify(
        sku="SOLAR-PANEL-400W",
        on_hand=80,
        batches=[
            {
                "expected_date": "2026-03-15",
                "quantity": 200,
                "status": "ON_SEA"
            }
        ]
    )
    
    print("Formatted Availability for Shopify:")
    print(json.dumps(availability, indent=2))
    print()
    
    metafield_update = sync.generate_shopify_metafield_update(
        product_id="8001234567890",
        availability_data=availability
    )
    
    print("Shopify GraphQL Mutation:")
    print(json.dumps(metafield_update, indent=2))
    print()
    
    print("=" * 80)
    print("SHOPIFY INTEGRATION DEMO COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    demo_shopify_integration()
