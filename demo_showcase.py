#!/usr/bin/env python3
"""
Demo showcase for Darwin Energy Odoo platform features (POC level).
Runs a series of simulated flows using the repo's orchestrator and
integration helpers to demonstrate:
 - Multi-company routing (via shipping country)
 - Batch ETA visibility
 - Tiered pricing differences
 - B2B onboarding (lead creation + approval simulation)
 - B2C lead intake and installer routing
 - Supplier portal: create incoming batch and update QC status

Run:
    /path/to/.venv/bin/python demo_showcase.py
"""

from datetime import datetime
from typing import List, Dict, Any

from e2e_orchestrator import E2EOrchestrator
from shopify_integration import ShopifyWebhookPayload


def print_header(title: str) -> None:
    print('\n' + '=' * 80)
    print(title)
    print('=' * 80 + '\n')


def main():
    orchestrator = E2EOrchestrator()

    print_header('DEMO: Setup demo data (products, pricing, batches)')
    orchestrator.setup_demo_data()

    # Show configured companies (conceptual)
    companies = ['CN (China Factory)', 'HK (HK Trading)', 'BE (Belgium EU)', 'NL (Netherlands EU)', 'UK (United Kingdom)', 'IN (India)']
    print('Configured companies:')
    for c in companies:
        print(' -', c)

    # Show product master samples
    print_header('Product master (sample SKUs)')
    for sku in ['SOLAR-PANEL-400W', 'INVERTER-5KW', 'BATTERY-PACK-10KWH']:
        p = orchestrator.erp_agent.inventory.get_product(sku)
        if p:
            print(f"SKU: {p.sku} | Name: {p.name} | On hand: {p.on_hand} | Reserved: {p.reserved} | Incoming: {p.incoming_qty} | MTO: {p.is_make_to_order}")

    # Batch ETA visibility
    print_header('Batch ETA visibility for SOLAR-PANEL-400W')
    batches = orchestrator.erp_agent.inventory.get_future_batches('SOLAR-PANEL-400W')
    for b in batches:
        print(f"Batch {b.batch_id}: qty={b.quantity} expected={b.expected_date} status={b.status.value} regions={b.region_visibility}")

    # Tiered pricing demonstration
    print_header('Tiered pricing demo')
    # Price for VIP (only set tier if mapping exists)
    tier = orchestrator.erp_agent.pricing.tier_pricing.get('SHOPIFY-CUST-7001112223334')
    if tier is not None:
        orchestrator.erp_agent.pricing.set_tier('SHOPIFY-CUST-7001112223334', tier)
    price_vip = orchestrator.erp_agent.pricing.get_price('SOLAR-PANEL-400W', 'SHOPIFY-CUST-7001112223334', 10)
    price_std = orchestrator.erp_agent.pricing.get_price('SOLAR-PANEL-400W', 'SHOPIFY-CUST-0000', 10)
    print(f'VIP price (10 units): {price_vip}')
    print(f'Standard price (10 units): {price_std}')

    # Simulate Shopify order from EU customer (should use EU company/warehouse)
    print_header('Shopify → Agent → Odoo (order ingestion demo)')
    webhook_eu = ShopifyWebhookPayload(
        event_type='orders/paid',
        payload={
            'id': 900111222333,
            'created_at': datetime.now().isoformat(),
            'financial_status': 'paid',
            'customer': {'id': 7001112223334, 'email': 'vip@example.com'},
            'shipping_address': {'country_code': 'NL', 'city': 'Amsterdam'},
            'line_items': [{'sku': 'SOLAR-PANEL-400W', 'quantity': 5, 'price': '299.99'}]
        },
        received_at=datetime.now()
    )
    res = orchestrator.process_shopify_webhook_to_odoo(webhook_eu)
    print('\nOrder processing result (EU):')
    print(res)

    # Simulate MTO order (battery) -> triggers manufacturing recommendation
    webhook_mto = ShopifyWebhookPayload(
        event_type='orders/paid',
        payload={
            'id': 900111222334,
            'created_at': datetime.now().isoformat(),
            'financial_status': 'paid',
            'customer': {'id': 7002223334445, 'email': 'projects@dev.com'},
            'shipping_address': {'country_code': 'DE', 'city': 'Berlin'},
            'line_items': [{'sku': 'BATTERY-PACK-10KWH', 'quantity': 3, 'price': '4999.99'}]
        },
        received_at=datetime.now()
    )
    res2 = orchestrator.process_shopify_webhook_to_odoo(webhook_mto)
    print('\nOrder processing result (MTO battery):')
    print(res2)

    # B2B onboarding simulation (lead + approval)
    print_header('B2B onboarding (lead creation & approval simulation)')
    lead_id = orchestrator.odoo_client.create('crm.lead', {
        'name': 'Installer Application - UK Installers Ltd',
        'email_from': 'apply@ukinstallers.example.com',
        'type': 'opportunity'
    })
    print(f'Created lead id (simulated): {lead_id}')
    print('Simulating approval workflow: pending -> verified -> approved')
    orchestrator.odoo_client.write('crm.lead', [lead_id], {'x_b2b_status': 'verified'})
    orchestrator.odoo_client.write('crm.lead', [lead_id], {'x_b2b_status': 'approved'})
    print('Lead approved; customer may be granted B2B access and pricing tiers in Odoo')

    # B2C lead intake and installer routing (simple demo)
    print_header('B2C lead intake & installer routing')
    installers: List[Dict[str, Any]] = [
        {'id': 101, 'regions': ['NL', 'BE'], 'name': 'Installer NL-EU'},
        {'id': 102, 'regions': ['UK'], 'name': 'Installer UK'},
        {'id': 103, 'regions': ['IN'], 'name': 'Installer India'}
    ]

    def route_lead(country_code: str) -> Dict[str, Any]:
        for ins in installers:
            if country_code in ins['regions']:
                return ins
        return installers[0]

    lead = {'name': 'Homeowner lead', 'country': 'NL', 'product': 'SOLAR-PANEL-400W'}
    assigned = route_lead(lead['country'])
    print(f"Lead for {lead['country']} assigned to installer: {assigned['name']} (id {assigned['id']})")

    # Supplier portal simulation: create incoming batch + QC update
    print_header('Supplier portal: create incoming batch and update QC status')
    lot_id = orchestrator.odoo_batch.create_incoming_batch(product_id=450, lot_name='BATCH-DEMO-2026-01', quantity=120, expected_date=datetime(2026,3,15).date())
    orchestrator.odoo_batch.update_batch_status(lot_id, 'QC_PASSED')
    print(f'Created lot id: {lot_id} and updated status to QC_PASSED')

    # Final: format availability for Shopify for a SKU
    print_header('Formatted availability payload for Shopify (sample)')
    p = orchestrator.erp_agent.inventory.get_product('SOLAR-PANEL-400W')
    batches = orchestrator.erp_agent.inventory.get_future_batches('SOLAR-PANEL-400W')
    on_hand = p.on_hand if p is not None else 0
    availability = orchestrator.shopify_sync.format_availability_for_shopify(
        sku='SOLAR-PANEL-400W',
        on_hand=on_hand,
        batches=[{'expected_date': b.expected_date.isoformat(), 'quantity': b.quantity, 'status': b.status.value} for b in batches]
    )
    print(availability)

    print_header('DEMO COMPLETE')


if __name__ == '__main__':
    main()
