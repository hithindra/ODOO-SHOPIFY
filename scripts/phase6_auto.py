#!/usr/bin/env python3
"""
Automated Phase-6 check: runs orchestrator flows programmatically
and asserts expected outcomes.
"""
from pathlib import Path
import sys

# Ensure repo root is on sys.path for imports when running from scripts/
sys.path.append(str(Path(__file__).resolve().parent.parent))

from datetime import datetime
from typing import Any

from e2e_orchestrator import E2EOrchestrator
from shopify_integration import ShopifyWebhookPayload


def run_checks() -> None:
    orc = E2EOrchestrator()
    orc.setup_demo_data()

    pricing = orc.erp_agent.pricing.get_price(
        "SOLAR-PANEL-400W", "SHOPIFY-CUST-7001112223334", 10
    )
    if pricing is None:
        raise AssertionError("Pricing should be present for VIP")

    avail = orc.erp_agent.inventory.get_product("SOLAR-PANEL-400W")
    if avail is None or getattr(avail, "available", 0) < 0:
        raise AssertionError("Product must exist with availability")

    payload: dict[str, Any] = {
        "id": 700111222333,
        "created_at": datetime.now().isoformat(),
        "financial_status": "paid",
        "customer": {"id": 7001112223334},
        "shipping_address": {"country_code": "NL"},
        "line_items": [{"sku": "SOLAR-PANEL-400W", "quantity": 2, "price": "299.99"}],
    }

    webhook = ShopifyWebhookPayload(
        event_type="orders/paid", payload=payload, received_at=datetime.now()
    )
    res = orc.process_shopify_webhook_to_odoo(webhook)
    if res.get("status") != "completed":
        raise AssertionError("E2E order ingestion should complete")

    payload2: dict[str, Any] = {
        "id": 700111222334,
        "created_at": datetime.now().isoformat(),
        "financial_status": "paid",
        "customer": {"id": 7002223334445},
        "shipping_address": {"country_code": "DE"},
        "line_items": [
            {"sku": "BATTERY-PACK-10KWH", "quantity": 1, "price": "4999.99"},
        ],
    }

    webhook2 = ShopifyWebhookPayload(
        event_type="orders/paid", payload=payload2, received_at=datetime.now()
    )
    res2 = orc.process_shopify_webhook_to_odoo(webhook2)
    # Should create MO (simulated) and recommend TRIGGER_MANUFACTURING
    if not any(
        line.get("recommended_action") == "TRIGGER_MANUFACTURING"
        or line.get("fulfillment") == "OUT_OF_STOCK"
        for line in res2.get("agent_responses", [])
    ):
        raise AssertionError("MTO trigger expected")


if __name__ == "__main__":
    run_checks()
