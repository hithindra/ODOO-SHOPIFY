#!/usr/bin/env python3
"""
Automated Phase-6 check: runs orchestrator flows programmatically and asserts expected outcomes.
"""
import os
import sys
# Ensure repo root is on sys.path for imports when running from scripts/
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from e2e_orchestrator import E2EOrchestrator
from shopify_integration import ShopifyWebhookPayload
from datetime import datetime


def run_checks():
    orc = E2EOrchestrator()
    orc.setup_demo_data()

    print('\n[Phase6] Running pricing/availability checks...')
    pricing = orc.erp_agent.pricing.get_price('SOLAR-PANEL-400W', 'SHOPIFY-CUST-7001112223334', 10)
    assert pricing is not None, 'Pricing should be present for VIP'
    avail = orc.erp_agent.inventory.get_product('SOLAR-PANEL-400W')
    assert avail is not None and avail.available >= 0, 'Product must exist with availability'
    print('  - Pricing and availability checks passed')

    print('\n[Phase6] Running E2E order ingestion test (shopify webhook)')
    payload={
        'id': 700111222333,
        'created_at': datetime.now().isoformat(),
        'financial_status': 'paid',
        'customer': {'id': 7001112223334},
        'shipping_address': {'country_code': 'NL'},
        'line_items': [{'sku':'SOLAR-PANEL-400W','quantity':2,'price':'299.99'}]
    }
    webhook = ShopifyWebhookPayload(event_type='orders/paid', payload=payload, received_at=datetime.now())
    res = orc.process_shopify_webhook_to_odoo(webhook)
    assert res.get('status') == 'completed', 'E2E order ingestion should complete'
    print('  - E2E order ingestion passed')

    print('\n[Phase6] Running MTO trigger test (battery)')
    payload2={
        'id': 700111222334,
        'created_at': datetime.now().isoformat(),
        'financial_status': 'paid',
        'customer': {'id': 7002223334445},
        'shipping_address': {'country_code': 'DE'},
        'line_items': [{'sku':'BATTERY-PACK-10KWH','quantity':1,'price':'4999.99'}]
    }
    webhook2 = ShopifyWebhookPayload(event_type='orders/paid', payload=payload2, received_at=datetime.now())
    res2 = orc.process_shopify_webhook_to_odoo(webhook2)
    # Should create MO (simulated) and recommend TRIGGER_MANUFACTURING
    assert any(line['recommended_action']=='TRIGGER_MANUFACTURING' or line['fulfillment']=='OUT_OF_STOCK' for line in res2.get('agent_responses', [])), 'MTO trigger expected'
    print('  - MTO trigger test passed')

    print('\n[Phase6] All checks passed')

if __name__ == '__main__':
    run_checks()
