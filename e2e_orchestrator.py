#!/usr/bin/env python3
"""
End-to-End ERP Orchestrator
Demonstrates complete flow: Shopify → Agent → Odoo

This orchestrator implements:
- Webhook ingestion
- Order validation
- Fulfillment determination
- ERP payload generation
- Odoo sync
"""

from datetime import datetime, date
from typing import List, Dict, Any
import json

# Import our modules
from erp_agent import (
    ERPAgent, Order, OrderLine, Product, PricingTier,
    InventoryBatch, BatchStatus, AgentResponse
)
from shopify_integration import (
    ShopifyWebhookHandler, ShopifyWebhookPayload,
    ShopifyInventorySync
)
from odoo_integration import (
    OdooClient, OdooConnection,
    OdooProductService, OdooSalesService,
    OdooManufacturingService, OdooBatchService
)


class E2EOrchestrator:
    """
    End-to-End orchestration of ERP operations
    
    Flow:
    1. Shopify webhook received
    2. Extract order data
    3. Agent processes order (fulfillment + pricing)
    4. Create/update records in Odoo
    5. Sync availability back to Shopify
    """
    
    def __init__(self):
        # Initialize components
        self.shopify_handler = ShopifyWebhookHandler()
        self.erp_agent = ERPAgent()
        
        # Odoo connection (would use real credentials in production)
        odoo_conn = OdooConnection(
            url="https://erp.renewable-energy-co.com",
            db="production",
            username="integration_user",
            password="secure_password"
        )
        self.odoo_client = OdooClient(odoo_conn)
        self.odoo_client.authenticate()
        
        # Odoo services
        self.odoo_sales = OdooSalesService(self.odoo_client)
        self.odoo_manufacturing = OdooManufacturingService(self.odoo_client)
        self.odoo_batch = OdooBatchService(self.odoo_client)
        
        # Shopify sync
        self.shopify_sync = ShopifyInventorySync()
    
    def setup_demo_data(self):
        """Initialize demo inventory and pricing"""
        
        print("Setting up demo data...")
        print()
        
        # Products
        self.erp_agent.inventory.add_product(Product(
            sku="SOLAR-PANEL-400W",
            name="400W Monocrystalline Solar Panel",
            category="Solar Panels",
            on_hand=150,
            reserved=30,
            incoming_qty=200,
            incoming_date=date(2026, 2, 20),
            manufacturing_lead_time_days=30,
            is_make_to_order=False
        ))
        
        self.erp_agent.inventory.add_product(Product(
            sku="INVERTER-5KW",
            name="5kW Hybrid Inverter",
            category="Inverters",
            on_hand=8,
            reserved=3,
            incoming_qty=50,
            incoming_date=date(2026, 2, 15),
            manufacturing_lead_time_days=45,
            is_make_to_order=False
        ))
        
        self.erp_agent.inventory.add_product(Product(
            sku="BATTERY-PACK-10KWH",
            name="10kWh LiFePO4 Battery Pack",
            category="Energy Storage",
            on_hand=0,
            reserved=0,
            incoming_qty=0,
            incoming_date=None,
            manufacturing_lead_time_days=60,
            is_make_to_order=True
        ))
        
        # Pricing
        self.erp_agent.pricing.set_base_price("SOLAR-PANEL-400W", 299.99)
        self.erp_agent.pricing.set_base_price("INVERTER-5KW", 1499.99)
        self.erp_agent.pricing.set_base_price("BATTERY-PACK-10KWH", 4999.99)
        
        # Tier pricing
        self.erp_agent.pricing.set_tier("SHOPIFY-CUST-7001112223334", PricingTier(
            customer_id="SHOPIFY-CUST-7001112223334",
            tier_name="Gold",
            discount_percent=15.0,
            min_order_value=5000.0,
            payment_terms_days=30
        ))
        
        # Batches
        self.erp_agent.inventory.add_batch(InventoryBatch(
            batch_id="BATCH-PANEL-2026-02",
            product_sku="SOLAR-PANEL-400W",
            quantity=200,
            location="Warehouse-EU-Rotterdam",
            expected_date=date(2026, 2, 20),
            status=BatchStatus.ON_SEA,
            source="China-Solar-Manufacturing-Ltd",
            region_visibility=["EU", "UK"]
        ))
        
        self.erp_agent.inventory.add_batch(InventoryBatch(
            batch_id="BATCH-INV-2026-02",
            product_sku="INVERTER-5KW",
            quantity=50,
            location="Warehouse-EU-Rotterdam",
            expected_date=date(2026, 2, 15),
            status=BatchStatus.CUSTOMS,
            source="China-Electronics-Co",
            region_visibility=["EU", "UK"]
        ))
        
        print("✓ Demo data loaded")
        print()
    
    def process_shopify_webhook_to_odoo(
        self,
        webhook: ShopifyWebhookPayload
    ) -> Dict[str, Any]:
        """
        Complete flow: Shopify webhook → Agent → Odoo
        
        Returns processing summary
        """
        
        print("=" * 80)
        print("PROCESSING SHOPIFY ORDER")
        print("=" * 80)
        print()
        
        # Step 1: Process webhook
        print("STEP 1: Processing Shopify Webhook")
        print("-" * 80)
        
        webhook_result = self.shopify_handler.handle_webhook(webhook)
        print(json.dumps(webhook_result, indent=2, default=str))
        print()
        
        if webhook_result['status'] != 'success':
            return webhook_result
        
        # Step 2: Convert to agent Order
        print("STEP 2: Converting to ERP Order Format")
        print("-" * 80)
        
        order_data = webhook_result['order_data']
        order = Order(
            order_id=order_data['order_id'],
            customer_id=order_data['customer_id'],
            company=order_data['company'],
            lines=[
                OrderLine(
                    sku=line['sku'],
                    quantity=line['quantity']
                )
                for line in order_data['lines']
            ],
            is_paid=order_data['is_paid'],
            order_date=datetime.fromisoformat(order_data['order_date']),
            source=order_data['source']
        )
        
        print(f"Order ID: {order.order_id}")
        print(f"Customer: {order.customer_id}")
        print(f"Company: {order.company}")
        print(f"Lines: {len(order.lines)}")
        print()
        
        # Step 3: Agent processes order
        print("STEP 3: Agent Processing (Fulfillment + Pricing)")
        print("-" * 80)
        
        agent_responses = self.erp_agent.process_order(order)
        
        for response in agent_responses:
            print(f"SKU: {response.erp_payload['sku']}")
            print(f"  Fulfillment: {response.fulfillment}")
            print(f"  ETA: {response.eta}")
            print(f"  Price: €{response.price:.2f}" if response.price else "  Price: MISSING")
            print(f"  Action: {response.recommended_action}")
            print(f"  Reasoning: {response.reasoning}")
            print()
        
        # Step 4: Create records in Odoo
        print("STEP 4: Creating Records in Odoo ERP")
        print("-" * 80)
        
        odoo_results = []
        
        for response in agent_responses:
            if response.recommended_action == "CREATE_SALES_ORDER":
                # Create sales order
                order_id = self.odoo_sales.create_sales_order(
                    customer_id=152,  # Would lookup by customer_id
                    company_id=1,     # Would map from order.company
                    order_lines=[{
                        'product_id': 450,  # Would lookup by SKU
                        'quantity': response.erp_payload['quantity'],
                        'price_unit': response.erp_payload['unit_price']
                    }],
                    source=response.entity_id
                )
                
                self.odoo_sales.confirm_order(order_id)
                odoo_results.append({'type': 'sales_order', 'id': order_id})
            
            elif response.recommended_action == "TRIGGER_MANUFACTURING":
                # Create manufacturing order
                mo_id = self.odoo_manufacturing.create_manufacturing_order(
                    product_id=478,  # Would lookup by SKU
                    quantity=response.erp_payload['quantity'],
                    bom_id=89       # Would lookup BOM
                )
                odoo_results.append({'type': 'manufacturing_order', 'id': mo_id})
        
        print()
        
        # Step 5: Sync availability back to Shopify
        print("STEP 5: Syncing Availability to Shopify")
        print("-" * 80)
        
        for response in agent_responses:
            sku = response.erp_payload['sku']
            product = self.erp_agent.inventory.get_product(sku)
            
            if product:
                batches = self.erp_agent.inventory.get_future_batches(sku)
                
                availability = self.shopify_sync.format_availability_for_shopify(
                    sku=sku,
                    on_hand=product.on_hand - response.erp_payload['quantity'],
                    batches=[{
                        'expected_date': b.expected_date.isoformat(),
                        'quantity': b.quantity,
                        'status': b.status.value
                    } for b in batches]
                )
                
                print(f"SKU: {sku}")
                print(f"  Updated availability: {availability['quantity_available']} units")
                
                if availability.get('future_batches'):
                    print(f"  Future batches: {len(availability['future_batches'])}")
                print()
        
        # Summary
        print("=" * 80)
        print("PROCESSING SUMMARY")
        print("=" * 80)
        print(f"✓ Webhook processed: {webhook_result['webhook_id']}")
        print(f"✓ Order lines processed: {len(agent_responses)}")
        print(f"✓ Odoo records created: {len(odoo_results)}")
        print(f"✓ Availability synced to Shopify")
        print()
        
        return {
            'webhook_id': webhook_result['webhook_id'],
            'order_id': order.order_id,
            'agent_responses': [asdict(r) for r in agent_responses],
            'odoo_records': odoo_results,
            'status': 'completed'
        }


def asdict(obj):
    """Convert dataclass to dict"""
    from dataclasses import asdict as dc_asdict
    return dc_asdict(obj)


# ============================================================================
# MAIN DEMO
# ============================================================================

def run_e2e_demo():
    """Run complete end-to-end demonstration"""
    
    print()
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 15 + "ENTERPRISE ERP SYSTEM - END-TO-END DEMO" + " " * 24 + "║")
    print("║" + " " * 20 + "Shopify → Agent → Odoo Flow" + " " * 30 + "║")
    print("╚" + "═" * 78 + "╝")
    print()
    
    # Initialize orchestrator
    orchestrator = E2EOrchestrator()
    orchestrator.setup_demo_data()
    
    # Scenario 1: Normal B2B order
    print("\n" + "╔" + "═" * 78 + "╗")
    print("║  SCENARIO 1: B2B Order - Mixed Fulfillment" + " " * 39 + "║")
    print("╚" + "═" * 78 + "╝\n")
    
    webhook1 = ShopifyWebhookPayload(
        event_type="orders/paid",
        payload={
            "id": 5001234567890,
            "created_at": "2026-02-01T10:30:00Z",
            "financial_status": "paid",
            "customer": {
                "id": 7001112223334,
                "email": "purchasing@installer-uk.com",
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
                    "price": "254.99"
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
    
    result1 = orchestrator.process_shopify_webhook_to_odoo(webhook1)
    
    # Scenario 2: MTO order requiring manufacturing
    print("\n" + "╔" + "═" * 78 + "╗")
    print("║  SCENARIO 2: MTO Order - Manufacturing Required" + " " * 31 + "║")
    print("╚" + "═" * 78 + "╝\n")
    
    webhook2 = ShopifyWebhookPayload(
        event_type="orders/paid",
        payload={
            "id": 5001234567891,
            "created_at": "2026-02-01T11:45:00Z",
            "financial_status": "paid",
            "customer": {
                "id": 7002223334445,
                "email": "projects@large-developer.com",
                "tags": "B2B,Developer,Platinum"
            },
            "shipping_address": {
                "country_code": "DE",
                "city": "Berlin"
            },
            "line_items": [
                {
                    "sku": "BATTERY-PACK-10KWH",
                    "quantity": 10,
                    "price": "4249.99"
                }
            ]
        },
        received_at=datetime.now()
    )
    
    result2 = orchestrator.process_shopify_webhook_to_odoo(webhook2)
    
    # Final summary
    print("\n" + "╔" + "═" * 78 + "╗")
    print("║  DEMO COMPLETE - System Ready for Production" + " " * 33 + "║")
    print("╚" + "═" * 78 + "╝\n")
    
    print("Next Steps:")
    print("  1. Connect to real Odoo instance (update OdooConnection)")
    print("  2. Configure Shopify webhooks (point to this orchestrator)")
    print("  3. Implement retry logic and dead-letter queues")
    print("  4. Add monitoring and alerting")
    print("  5. Deploy as containerized service")
    print()


if __name__ == "__main__":
    run_e2e_demo()
