#!/usr/bin/env python3
"""End-to-End ERP Orchestrator
Demonstrates complete flow: Shopify → Agent → Odoo.

This orchestrator implements:
- Webhook ingestion
- Order validation
- Fulfillment determination
- ERP payload generation
- Odoo sync
"""

from datetime import date, datetime
from typing import Any

# Import our modules
from erp_agent import (
    BatchStatus,
    ERPAgent,
    InventoryBatch,
    Order,
    OrderLine,
    PricingTier,
    Product,
)
from odoo_integration import (
    OdooBatchService,
    OdooClient,
    OdooConnection,
    OdooManufacturingService,
    OdooSalesService,
)
from shopify_integration import (
    ShopifyInventorySync,
    ShopifyWebhookHandler,
    ShopifyWebhookPayload,
)


class E2EOrchestrator:
    """End-to-End orchestration of ERP operations.

    Flow:
    1. Shopify webhook received
    2. Extract order data
    3. Agent processes order (fulfillment + pricing)
    4. Create/update records in Odoo
    5. Sync availability back to Shopify
    """

    def __init__(self) -> None:
        # Initialize components
        self.shopify_handler = ShopifyWebhookHandler()
        self.erp_agent = ERPAgent()

        # Odoo connection (would use real credentials in production)
        import os as _os

        odoo_conn = OdooConnection(
            url="https://erp.renewable-energy-co.com",
            db="production",
            username="integration_user",
            password=_os.getenv("ODOO_PASSWORD", ""),
        )
        self.odoo_client = OdooClient(odoo_conn)
        self.odoo_client.authenticate()

        # Odoo services
        self.odoo_sales = OdooSalesService(self.odoo_client)
        self.odoo_manufacturing = OdooManufacturingService(self.odoo_client)
        self.odoo_batch = OdooBatchService(self.odoo_client)

        # Shopify sync
        self.shopify_sync = ShopifyInventorySync()

    def setup_demo_data(self) -> None:
        """Initialize demo inventory and pricing."""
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
            is_make_to_order=False,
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
            is_make_to_order=False,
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
            is_make_to_order=True,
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
            payment_terms_days=30,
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
            region_visibility=["EU", "UK"],
        ))

        self.erp_agent.inventory.add_batch(InventoryBatch(
            batch_id="BATCH-INV-2026-02",
            product_sku="INVERTER-5KW",
            quantity=50,
            location="Warehouse-EU-Rotterdam",
            expected_date=date(2026, 2, 15),
            status=BatchStatus.CUSTOMS,
            source="China-Electronics-Co",
            region_visibility=["EU", "UK"],
        ))


    def process_shopify_webhook_to_odoo(
        self,
        webhook: ShopifyWebhookPayload,
    ) -> dict[str, Any]:
        """Complete flow: Shopify webhook → Agent → Odoo.

        Returns processing summary
        """
        # Step 1: Process webhook

        webhook_result = self.shopify_handler.handle_webhook(webhook)

        if webhook_result["status"] != "success":
            return webhook_result

        # Step 2: Convert to agent Order

        order_data = webhook_result["order_data"]
        order = Order(
            order_id=order_data["order_id"],
            customer_id=order_data["customer_id"],
            company=order_data["company"],
            lines=[
                OrderLine(
                    sku=line["sku"],
                    quantity=line["quantity"],
                )
                for line in order_data["lines"]
            ],
            is_paid=order_data["is_paid"],
            order_date=datetime.fromisoformat(order_data["order_date"]),
            source=order_data["source"],
        )


        # Step 3: Agent processes order

        agent_responses: list[Any] = self.erp_agent.process_order(order)

        for response in agent_responses:
            pass

        # Step 4: Create records in Odoo

        odoo_results: list[dict[str, Any]] = []

        for response in agent_responses:
            if response.recommended_action == "CREATE_SALES_ORDER":
                # Create sales order
                order_id = self.odoo_sales.create_sales_order(
                    customer_id=152,  # Would lookup by customer_id
                    company_id=1,     # Would map from order.company
                    order_lines=[{
                        "product_id": 450,  # Would lookup by SKU
                        "quantity": response.erp_payload["quantity"],
                        "price_unit": response.erp_payload["unit_price"],
                    }],
                    source=response.entity_id,
                )

                self.odoo_sales.confirm_order(order_id)
                odoo_results.append({"type": "sales_order", "id": order_id})

            elif response.recommended_action == "TRIGGER_MANUFACTURING":
                # Create manufacturing order
                mo_id = self.odoo_manufacturing.create_manufacturing_order(
                    product_id=478,  # Would lookup by SKU
                    quantity=response.erp_payload["quantity"],
                    bom_id=89,       # Would lookup BOM
                )
                odoo_results.append({"type": "manufacturing_order", "id": mo_id})


        # Step 5: Sync availability back to Shopify
        for response in agent_responses:
            sku = response.erp_payload["sku"]
            product = self.erp_agent.inventory.get_product(sku)

            if product:
                batches: list[Any] = self.erp_agent.inventory.get_future_batches(sku)

                availability: dict[str, Any] = (
                    self.shopify_sync.format_availability_for_shopify(
                        sku=sku,
                        on_hand=product.on_hand - response.erp_payload["quantity"],
                        batches=[
                            {
                                "expected_date": b.expected_date.isoformat(),
                                "quantity": b.quantity,
                                "status": b.status.value,
                            }
                            for b in batches
                        ],
                    )
                )


                if availability.get("future_batches"):
                    pass

        # Summary

        return {
            "webhook_id": webhook_result["webhook_id"],
            "order_id": order.order_id,
            "agent_responses": [asdict(r) for r in agent_responses],
            "odoo_records": odoo_results,
            "status": "completed",
        }


def asdict(obj: object) -> dict[str, object]:
    """Convert dataclass to dict."""
    from dataclasses import asdict as dc_asdict

    return dc_asdict(obj)  # type: ignore[return-value]


# ============================================================================
# MAIN DEMO
# ============================================================================

def run_e2e_demo() -> None:
    """Run complete end-to-end demonstration."""
    # Initialize orchestrator
    orchestrator = E2EOrchestrator()
    orchestrator.setup_demo_data()

    # Scenario 1: Normal B2B order

    webhook1 = ShopifyWebhookPayload(
        event_type="orders/paid",
        payload={
            "id": 5001234567890,
            "created_at": "2026-02-01T10:30:00Z",
            "financial_status": "paid",
            "customer": {
                "id": 7001112223334,
                "email": "purchasing@installer-uk.com",
                "tags": "B2B,Installer,Gold",
            },
            "shipping_address": {
                "country_code": "UK",
                "city": "London",
            },
            "line_items": [
                {
                    "sku": "SOLAR-PANEL-400W",
                    "quantity": 20,
                    "price": "254.99",
                },
                {
                    "sku": "INVERTER-5KW",
                    "quantity": 2,
                    "price": "1274.99",
                },
            ],
        },
        received_at=datetime.now(),
    )

    orchestrator.process_shopify_webhook_to_odoo(webhook1)

    # Scenario 2: MTO order requiring manufacturing

    webhook2 = ShopifyWebhookPayload(
        event_type="orders/paid",
        payload={
            "id": 5001234567891,
            "created_at": "2026-02-01T11:45:00Z",
            "financial_status": "paid",
            "customer": {
                "id": 7002223334445,
                "email": "projects@large-developer.com",
                "tags": "B2B,Developer,Platinum",
            },
            "shipping_address": {
                "country_code": "DE",
                "city": "Berlin",
            },
            "line_items": [
                {
                    "sku": "BATTERY-PACK-10KWH",
                    "quantity": 10,
                    "price": "4249.99",
                },
            ],
        },
        received_at=datetime.now(),
    )

    orchestrator.process_shopify_webhook_to_odoo(webhook2)

    # Final summary



if __name__ == "__main__":
    run_e2e_demo()
