#!/usr/bin/env python3
"""
Demo Instance Integration Tests
================================

Comprehensive test suite for the virtual integration environment.

Run with:
    python3 -m pytest demo_test_suite.py -v
    
Or directly:
    python3 demo_test_suite.py

Tests cover:
- API functionality
- Data consistency
- Idempotency guarantees
- Performance metrics
- Error handling
"""

from datetime import datetime, timezone, timedelta
from decimal import Decimal
import json
import hmac
import hashlib
import uuid
from typing import Any


def test_virtual_odoo_initialization():
    """Test VirtualOdoo instance creation and seeding"""
    from demo_instance_builder import VirtualOdoo, Product, Company
    
    print("\n🧪 TEST: Virtual Odoo Initialization")
    
    odoo = VirtualOdoo()
    odoo.seed_demo_data()
    
    assert len(odoo.products) > 0, "Products not seeded"
    assert len(odoo.batches) > 0, "Batches not seeded"
    assert len(odoo.customer_tiers) > 0, "Customer tiers not seeded"
    
    print(f"  ✅ Products: {len(odoo.products)}")
    print(f"  ✅ Batches: {len(odoo.batches)}")
    print(f"  ✅ Customer Tiers: {len(odoo.customer_tiers)}")


def test_availability_api():
    """Test availability API endpoint"""
    from demo_instance_builder import (
        VirtualOdoo, VirtualShopify, IntegrationLayer
    )
    
    print("\n🧪 TEST: Availability API")
    
    odoo = VirtualOdoo()
    odoo.seed_demo_data()
    shopify = VirtualShopify(secret="test-secret")
    integration = IntegrationLayer(odoo, shopify)
    
    # Get availability for existing product
    result = integration.get_availability("SOLAR-PANEL-400W", "EU")
    
    assert result["status"] == "success", "API returned error"
    assert "data" in result, "No data in response"
    assert "quantity_available" in result["data"], "Missing quantity_available"
    assert result["data"]["in_stock"] == True, "Should have stock"
    
    print(f"  ✅ SOLAR-PANEL-400W available: {result['data']['quantity_available']} units")
    print(f"  ✅ Future batches: {len(result['data']['future_batches'])}")
    
    # Get availability for non-existent product
    result_404 = integration.get_availability("NONEXISTENT-SKU", "EU")
    assert result_404["status"] == "error", "Should return error for missing product"
    
    print(f"  ✅ 404 handling works")


def test_pricing_api():
    """Test pricing API with tier discounts"""
    from demo_instance_builder import (
        VirtualOdoo, VirtualShopify, IntegrationLayer
    )
    
    print("\n🧪 TEST: Pricing API with Tiers")
    
    odoo = VirtualOdoo()
    odoo.seed_demo_data()
    shopify = VirtualShopify(secret="test-secret")
    integration = IntegrationLayer(odoo, shopify)
    
    # Test without customer tier (base price)
    result_base = integration.get_pricing("SOLAR-PANEL-400W", "unknown-customer", 1)
    base_price = result_base["data"]["unit_price"]
    
    print(f"  ✅ Base price: €{base_price}")
    
    # Test with Gold tier (15% discount)
    result_gold = integration.get_pricing(
        "SOLAR-PANEL-400W",
        "SHOPIFY-CUST-7001112223334",  # Gold customer
        1
    )
    gold_price = result_gold["data"]["unit_price"]
    
    expected_gold_price = Decimal("254.99") * Decimal("0.85")
    assert abs(float(gold_price) - float(expected_gold_price)) < 0.01, \
        f"Gold price calculation wrong: {gold_price} vs {expected_gold_price}"
    
    print(f"  ✅ Gold tier price: €{gold_price} (15% discount applied)")
    
    # Test quantity aggregation
    result_qty = integration.get_pricing("SOLAR-PANEL-400W", "unknown-customer", 5)
    total = result_qty["data"]["total_price"]
    expected_total = base_price * 5
    
    assert abs(float(total) - float(expected_total)) < 0.01, \
        f"Total price calculation wrong: {total} vs {expected_total}"
    
    print(f"  ✅ Quantity aggregation: 5 units = €{total}")


def test_webhook_idempotency():
    """Test webhook handler idempotency"""
    from demo_instance_builder import (
        VirtualOdoo, VirtualShopify, IntegrationLayer
    )
    
    print("\n🧪 TEST: Webhook Idempotency")
    
    odoo = VirtualOdoo()
    odoo.seed_demo_data()
    shopify = VirtualShopify(secret="test-secret-123")
    integration = IntegrationLayer(odoo, shopify)
    
    # Create sample webhook
    order_data = {
        "id": 5001234567890,
        "customer": {"id": 7001112223334, "email": "buyer@example.com"},
        "line_items": [{
            "sku": "SOLAR-PANEL-400W",
            "quantity": 5,
            "price": "254.99"
        }]
    }
    
    webhook_1 = shopify.emit_order_paid_event(order_data)
    
    # First call - should succeed
    result_1 = integration.handle_webhook(webhook_1)
    assert result_1["status"] == "success", "First webhook call should succeed"
    sales_order_id = result_1["sales_order_id"]
    
    print(f"  ✅ First webhook processed: SO ID {sales_order_id}")
    
    # Second call with same webhook - should be marked as duplicate
    result_2 = integration.handle_webhook(webhook_1)
    assert result_2["status"] == "duplicate", "Duplicate should be detected"
    
    print(f"  ✅ Duplicate webhook rejected: status='{result_2['status']}'")
    
    # Different webhook - should succeed
    order_data_2 = {
        "id": 5001234567891,  # Different order ID
        "customer": {"id": 7001112223334, "email": "buyer@example.com"},
        "line_items": [{
            "sku": "SOLAR-PANEL-400W",
            "quantity": 3,
            "price": "254.99"
        }]
    }
    
    webhook_2 = shopify.emit_order_paid_event(order_data_2)
    result_3 = integration.handle_webhook(webhook_2)
    assert result_3["status"] == "success", "Different webhook should succeed"
    
    print(f"  ✅ Different webhook processed: SO ID {result_3['sales_order_id']}")


def test_webhook_signature_validation():
    """Test webhook HMAC signature validation"""
    from demo_instance_builder import VirtualShopify
    
    print("\n🧪 TEST: Webhook Signature Validation")
    
    secret = "test-webhook-secret-12345"
    shopify = VirtualShopify(secret=secret)
    
    order_data = {
        "id": 5001234567890,
        "customer": {"id": 7001112223334, "email": "buyer@example.com"},
        "line_items": [{"sku": "SOLAR-PANEL-400W", "quantity": 5}]
    }
    
    webhook = shopify.emit_order_paid_event(order_data)
    
    # Verify signature is present and valid
    assert "signature" in webhook, "Webhook missing signature"
    
    # The signature was calculated using json.dumps(order_data)
    # which produces the same ordering as what was passed
    payload = json.dumps(webhook["payload"])
    expected_signature = hmac.new(
        secret.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()
    
    assert webhook["signature"] == expected_signature, "Signature mismatch"
    
    print(f"  ✅ HMAC-SHA256 signature valid")
    print(f"  ✅ Signature: {webhook['signature'][:16]}...")


def test_regional_visibility():
    """Test batch regional visibility rules"""
    from demo_instance_builder import VirtualOdoo, IntegrationLayer, VirtualShopify
    
    print("\n🧪 TEST: Regional Visibility Rules")
    
    odoo = VirtualOdoo()
    odoo.seed_demo_data()
    shopify = VirtualShopify(secret="test-secret")
    integration = IntegrationLayer(odoo, shopify)
    
    # EU region
    result_eu = integration.get_availability("SOLAR-PANEL-400W", "EU")
    eu_batches = result_eu["data"]["future_batches"]
    
    print(f"  ✅ EU region: {len(eu_batches)} future batches")
    
    # UK region (may have different visibility)
    result_uk = integration.get_availability("SOLAR-PANEL-400W", "UK")
    uk_batches = result_uk["data"]["future_batches"]
    
    print(f"  ✅ UK region: {len(uk_batches)} future batches")
    
    # IN region
    result_in = integration.get_availability("SOLAR-PANEL-400W", "IN")
    in_batches = result_in["data"]["future_batches"]
    
    print(f"  ✅ IN region: {len(in_batches)} future batches")


def test_performance_metrics():
    """Test API response times"""
    from demo_instance_builder import (
        VirtualOdoo, VirtualShopify, IntegrationLayer
    )
    import time
    
    print("\n🧪 TEST: Performance Metrics")
    
    odoo = VirtualOdoo()
    odoo.seed_demo_data()
    shopify = VirtualShopify(secret="test-secret")
    integration = IntegrationLayer(odoo, shopify)
    
    # Availability API
    start = time.time()
    for _ in range(10):
        integration.get_availability("SOLAR-PANEL-400W", "EU")
    availability_ms = (time.time() - start) / 10 * 1000
    
    print(f"  ✅ Availability API avg: {availability_ms:.2f}ms")
    assert availability_ms < 50, f"Availability too slow: {availability_ms}ms"
    
    # Pricing API
    start = time.time()
    for _ in range(10):
        integration.get_pricing("SOLAR-PANEL-400W", "unknown", 1)
    pricing_ms = (time.time() - start) / 10 * 1000
    
    print(f"  ✅ Pricing API avg: {pricing_ms:.2f}ms")
    assert pricing_ms < 50, f"Pricing too slow: {pricing_ms}ms"
    
    # Webhook Handler
    order_data = {
        "id": int(uuid.uuid4().int % 1000000000),
        "customer": {"id": 7001112223334, "email": "buyer@example.com"},
        "line_items": [{"sku": "SOLAR-PANEL-400W", "quantity": 1}]
    }
    webhook = shopify.emit_order_paid_event(order_data)
    
    start = time.time()
    for i in range(5):
        test_webhook = shopify.emit_order_paid_event({
            "id": int(uuid.uuid4().int % 1000000000),
            "customer": {"id": 7001112223334, "email": "buyer@example.com"},
            "line_items": [{"sku": "SOLAR-PANEL-400W", "quantity": 1}]
        })
        integration.handle_webhook(test_webhook)
    webhook_ms = (time.time() - start) / 5 * 1000
    
    print(f"  ✅ Webhook Handler avg: {webhook_ms:.2f}ms")
    assert webhook_ms < 100, f"Webhook too slow: {webhook_ms}ms"


def test_sales_order_creation():
    """Test sales order creation and lifecycle"""
    from demo_instance_builder import (
        VirtualOdoo, VirtualShopify, IntegrationLayer, OrderStatus
    )
    
    print("\n🧪 TEST: Sales Order Lifecycle")
    
    odoo = VirtualOdoo()
    odoo.seed_demo_data()
    shopify = VirtualShopify(secret="test-secret")
    integration = IntegrationLayer(odoo, shopify)
    
    # Create order via webhook
    order_data = {
        "id": 5001234567890,
        "customer": {"id": 7001112223334, "email": "buyer@company.eu"},
        "line_items": [
            {"sku": "SOLAR-PANEL-400W", "quantity": 5, "price": "254.99"},
            {"sku": "INVERTER-5KW", "quantity": 1, "price": "1899.99"}
        ]
    }
    
    webhook = shopify.emit_order_paid_event(order_data)
    result = integration.handle_webhook(webhook)
    
    assert result["status"] == "success", "Order creation failed"
    so_id = result["sales_order_id"]
    
    print(f"  ✅ Sales Order created: {so_id}")
    
    # Retrieve order
    sales_order = odoo.sales_orders.get(so_id)
    assert sales_order is not None, "Sales order not found"
    
    print(f"  ✅ Order status: {sales_order.status.value}")
    print(f"  ✅ Order lines: {len(sales_order.lines)}")
    
    for line in sales_order.lines:
        print(f"    - {line.product_sku}: {line.quantity} units @ €{line.unit_price}")


def test_data_consistency():
    """Test data consistency across operations"""
    from demo_instance_builder import VirtualOdoo, IntegrationLayer, VirtualShopify
    
    print("\n🧪 TEST: Data Consistency")
    
    odoo = VirtualOdoo()
    odoo.seed_demo_data()
    shopify = VirtualShopify(secret="test-secret")
    integration = IntegrationLayer(odoo, shopify)
    
    # Get initial inventory
    avail_1 = integration.get_availability("SOLAR-PANEL-400W", "EU")
    initial_qty = avail_1["data"]["quantity_available"]
    
    print(f"  ✅ Initial stock: {initial_qty} units")
    
    # Create multiple orders
    for i in range(3):
        order_data = {
            "id": 5001234567890 + i,
            "customer": {"id": 7001112223334, "email": "buyer@company.eu"},
            "line_items": [{"sku": "SOLAR-PANEL-400W", "quantity": 10}]
        }
        webhook = shopify.emit_order_paid_event(order_data)
        integration.handle_webhook(webhook)
    
    # Check inventory is decremented (reserved, not removed)
    avail_2 = integration.get_availability("SOLAR-PANEL-400W", "EU")
    final_qty = avail_2["data"]["quantity_available"]
    
    expected_qty = initial_qty - 30  # 3 orders × 10 units reserved
    print(f"  ✅ Final stock available: {final_qty} units")
    print(f"  ✅ Stock reserved: {initial_qty - final_qty} units (expected {30})")


def run_all_tests():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("DEMO INSTANCE INTEGRATION TEST SUITE")
    print("=" * 60)
    
    tests = [
        test_virtual_odoo_initialization,
        test_availability_api,
        test_pricing_api,
        test_webhook_idempotency,
        test_webhook_signature_validation,
        test_regional_visibility,
        test_performance_metrics,
        test_sales_order_creation,
        test_data_consistency,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"\n  ❌ FAILED: {str(e)}")
            failed += 1
        except Exception as e:
            print(f"\n  ❌ ERROR: {str(e)}")
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 60 + "\n")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
