#!/usr/bin/env python3
"""
Import a small set of product SKUs into the in-memory demo inventory (ERPAgent)
This helps populate the demo agent so API endpoints return realistic values.
"""
from e2e_orchestrator import E2EOrchestrator
from erp_agent import Product
from datetime import date


def run():
    agent = E2EOrchestrator().erp_agent

    agent.inventory.add_product(Product(
        sku='SOLAR-PANEL-400W',
        name='400W Solar Panel',
        category='Solar Panels',
        on_hand=150,
        reserved=30,
        incoming_qty=200,
        incoming_date=date(2026, 2, 20),
        manufacturing_lead_time_days=30,
        is_make_to_order=False
    ))

    agent.inventory.add_product(Product(
        sku='INVERTER-5KW',
        name='5kW Inverter',
        category='Inverters',
        on_hand=8,
        reserved=3,
        incoming_qty=50,
        incoming_date=date(2026, 2, 15),
        manufacturing_lead_time_days=45,
        is_make_to_order=False
    ))

    agent.inventory.add_product(Product(
        sku='BATTERY-PACK-10KWH',
        name='10kWh Battery Pack',
        category='Energy Storage',
        on_hand=0,
        reserved=0,
        incoming_qty=0,
        incoming_date=None,
        manufacturing_lead_time_days=60,
        is_make_to_order=True
    ))

    print('Imported sample products into demo agent')

if __name__ == '__main__':
    run()
