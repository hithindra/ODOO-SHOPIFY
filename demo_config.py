"""
Demo Instance Configuration
============================

Central configuration for the virtual integration demo.
Easily modify for different scenarios/testing.

Usage:
    from demo_config import DemoConfig
    config = DemoConfig()
    
    # Or customize:
    config.enable_debug = True
    config.products_count = 20
    config.webhook_secret = "your-custom-secret"
"""

from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime, timezone, timedelta
from enum import Enum


class Environment(Enum):
    """Deployment environment"""
    DEMO = "demo"
    STAGING = "staging"
    PRODUCTION = "production"


@dataclass
class DemoConfig:
    """Central configuration for demo instance"""
    
    # Environment
    environment: Environment = Environment.DEMO
    enable_debug: bool = True
    enable_logging: bool = True
    
    # Demo Data Scale
    products_count: int = 2
    batches_per_product: int = 1
    customer_tiers_count: int = 1
    sample_orders_count: int = 0
    
    # API Configuration
    api_timeout_ms: int = 5000
    api_cache_ttl_seconds: int = 60
    
    # Webhook Configuration
    webhook_secret: str = "shopify-secret-123"
    webhook_timeout_ms: int = 10000
    webhook_retry_max_attempts: int = 3
    webhook_retry_backoff_ms: int = 1000
    
    # Performance Settings
    enable_idempotency: bool = True
    enable_request_logging: bool = False
    enable_performance_metrics: bool = True
    
    # Regional Configuration
    default_region: str = "EU"
    supported_regions: list[str] = None
    region_currency_map: dict[str, str] = None
    
    # Pricing Configuration
    default_currency: str = "EUR"
    pricing_decimal_places: int = 2
    
    # Inventory Configuration
    stock_alert_threshold: int = 50
    
    def __post_init__(self):
        """Initialize defaults"""
        if self.supported_regions is None:
            self.supported_regions = ["EU", "UK", "IN", "HK", "CN"]
        
        if self.region_currency_map is None:
            self.region_currency_map = {
                "EU": "EUR",
                "UK": "GBP",
                "IN": "INR",
                "HK": "HKD",
                "CN": "CNY"
            }
    
    def get_demo_products(self) -> list[dict]:
        """Get demo product specifications"""
        return [
            {
                "sku": "SOLAR-PANEL-400W",
                "name": "Solar Panel 400W Monocrystalline",
                "description": "High-efficiency 400W monocrystalline solar panel",
                "attributes": {
                    "type": "Monocrystalline",
                    "power_output_w": "400",
                    "efficiency": "19.8%",
                    "temp_coefficient": "-0.38%/°C",
                    "warranty_years": "25",
                    "size_m2": "1.956"
                },
                "base_price": Decimal("254.99"),
                "is_mto": False
            },
            {
                "sku": "INVERTER-5KW",
                "name": "Inverter 5kW Hybrid",
                "description": "5kW hybrid inverter with battery management",
                "attributes": {
                    "type": "Hybrid",
                    "power_kw": "5",
                    "battery_compatible": True,
                    "mppt_trackers": "2",
                    "warranty_years": "10",
                    "efficiency": "97.5%"
                },
                "base_price": Decimal("1899.99"),
                "is_mto": True
            },
            {
                "sku": "BATTERY-48V-100AH",
                "name": "Battery 48V 100Ah LiFePO4",
                "description": "Lithium iron phosphate battery for energy storage",
                "attributes": {
                    "voltage": "48V",
                    "capacity": "100Ah",
                    "chemistry": "LiFePO4",
                    "cycle_life": "6000",
                    "warranty_years": "10"
                },
                "base_price": Decimal("3999.99"),
                "is_mto": False
            }
        ][:self.products_count]
    
    def get_demo_batches(self) -> list[dict]:
        """Get demo batch specifications"""
        base_date = datetime.now(timezone.utc)
        
        batches = [
            # SOLAR-PANEL-400W batches
            {
                "product_sku": "SOLAR-PANEL-400W",
                "lot_name": "BATCH-SOL-2026-01",
                "quantity": 400,
                "expected_date": base_date + timedelta(days=0),
                "region_visibility": ["EU", "UK"],
                "status": "AVAILABLE"
            },
            {
                "product_sku": "SOLAR-PANEL-400W",
                "lot_name": "BATCH-SOL-2026-02",
                "quantity": 200,
                "expected_date": base_date + timedelta(days=20),
                "region_visibility": ["EU", "UK", "IN"],
                "status": "ON_SEA"
            },
            # INVERTER-5KW batches
            {
                "product_sku": "INVERTER-5KW",
                "lot_name": "BATCH-INV-2026-01",
                "quantity": 0,
                "expected_date": base_date + timedelta(days=10),
                "region_visibility": ["EU"],
                "status": "IN_TRANSIT"
            },
            # BATTERY-48V-100AH batches
            {
                "product_sku": "BATTERY-48V-100AH",
                "lot_name": "BATCH-BAT-2026-01",
                "quantity": 150,
                "expected_date": base_date + timedelta(days=0),
                "region_visibility": ["EU", "UK"],
                "status": "AVAILABLE"
            }
        ]
        
        return batches[:self.batches_per_product]
    
    def get_demo_customer_tiers(self) -> list[dict]:
        """Get demo customer tier specifications"""
        return [
            {
                "tier_name": "Bronze",
                "discount_percentage": Decimal("5.0"),
                "min_order_qty": 1,
                "payment_terms_days": 30
            },
            {
                "tier_name": "Silver",
                "discount_percentage": Decimal("10.0"),
                "min_order_qty": 10,
                "payment_terms_days": 45
            },
            {
                "tier_name": "Gold",
                "discount_percentage": Decimal("15.0"),
                "min_order_qty": 50,
                "payment_terms_days": 60
            },
            {
                "tier_name": "Platinum",
                "discount_percentage": Decimal("25.0"),
                "min_order_qty": 100,
                "payment_terms_days": 90
            }
        ][:self.customer_tiers_count]
    
    def get_sample_customer_ids(self) -> list[dict]:
        """Get sample Shopify customer IDs for testing"""
        return [
            {
                "customer_id": "SHOPIFY-CUST-7001112223334",
                "tier_name": "Gold",
                "region": "EU",
                "email": "buyer@company.eu"
            },
            {
                "customer_id": "SHOPIFY-CUST-8002223334445",
                "tier_name": "Silver",
                "region": "UK",
                "email": "buyer@company.uk"
            },
            {
                "customer_id": "SHOPIFY-CUST-9003334445556",
                "tier_name": "Bronze",
                "region": "IN",
                "email": "buyer@company.in"
            }
        ]
    
    def to_dict(self) -> dict:
        """Export configuration as dictionary"""
        return {
            "environment": self.environment.value,
            "debug": self.enable_debug,
            "logging": self.enable_logging,
            "api": {
                "timeout_ms": self.api_timeout_ms,
                "cache_ttl_seconds": self.api_cache_ttl_seconds
            },
            "webhook": {
                "secret": self.webhook_secret,
                "timeout_ms": self.webhook_timeout_ms,
                "retry_max_attempts": self.webhook_retry_max_attempts,
                "retry_backoff_ms": self.webhook_retry_backoff_ms
            },
            "regions": self.supported_regions,
            "currency_map": self.region_currency_map
        }


# Predefined configurations for different scenarios

class DemoConfigMinimal(DemoConfig):
    """Minimal configuration for quick testing"""
    products_count: int = 1
    batches_per_product: int = 1
    customer_tiers_count: int = 1
    enable_debug: bool = False


class DemoConfigExtended(DemoConfig):
    """Extended configuration for comprehensive testing"""
    products_count: int = 10
    batches_per_product: int = 3
    customer_tiers_count: int = 4
    sample_orders_count: int = 100
    enable_request_logging: bool = True


class DemoConfigStaging(DemoConfig):
    """Staging-like configuration (production-similar but with debug)"""
    environment: Environment = Environment.STAGING
    enable_debug: bool = True
    enable_request_logging: bool = True
    webhook_retry_max_attempts: int = 5
    webhook_retry_backoff_ms: int = 500


class DemoConfigProduction(DemoConfig):
    """Production-ready configuration"""
    environment: Environment = Environment.PRODUCTION
    enable_debug: bool = False
    enable_logging: bool = True
    enable_request_logging: bool = False
    enable_performance_metrics: bool = True
    api_cache_ttl_seconds: int = 300


# Load appropriate config based on environment variable or default
def get_config(env: str = "demo") -> DemoConfig:
    """Get appropriate configuration based on environment string"""
    configs = {
        "minimal": DemoConfigMinimal,
        "demo": DemoConfig,
        "extended": DemoConfigExtended,
        "staging": DemoConfigStaging,
        "production": DemoConfigProduction
    }
    
    config_class = configs.get(env.lower(), DemoConfig)
    return config_class()


# Example usage and testing
if __name__ == "__main__":
    import json
    
    print("=" * 60)
    print("DEMO CONFIGURATION - Example Outputs")
    print("=" * 60)
    
    # Default config
    config = get_config("demo")
    print("\n✅ Default Demo Config:")
    print(f"  - Environment: {config.environment.value}")
    print(f"  - Debug: {config.enable_debug}")
    print(f"  - Products: {config.products_count}")
    print(f"  - Webhook secret: {config.webhook_secret}")
    
    # Sample products
    print("\n📦 Sample Products:")
    for product in config.get_demo_products():
        print(f"  - {product['sku']}: {product['name']} (€{product['base_price']})")
    
    # Sample batches
    print("\n📦 Sample Batches:")
    for batch in config.get_demo_batches():
        print(f"  - {batch['lot_name']}: {batch['quantity']} units ({batch['status']})")
    
    # Sample tiers
    print("\n💰 Customer Tiers:")
    for tier in config.get_demo_customer_tiers():
        print(f"  - {tier['tier_name']}: {tier['discount_percentage']}% discount")
    
    # Compare configurations
    print("\n" + "=" * 60)
    print("CONFIGURATION COMPARISON")
    print("=" * 60)
    
    for env_name in ["minimal", "demo", "extended", "staging"]:
        cfg = get_config(env_name)
        print(f"\n{env_name.upper()}:")
        print(f"  Products: {cfg.products_count} | Batches: {cfg.batches_per_product}")
        print(f"  Debug: {cfg.enable_debug} | Logging: {cfg.enable_request_logging}")
