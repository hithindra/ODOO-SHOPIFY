#!/usr/bin/env python3
"""
Enterprise ERP Agent - Production-Grade Order Processing System
Follows Domain-Driven Design and ELT principles
"""

from dataclasses import dataclass, asdict
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum
import json


# ============================================================================
# ENUMERATIONS - Domain Value Objects
# ============================================================================

class FulfillmentStatus(Enum):
    """Order fulfillment states"""
    IMMEDIATE = "IMMEDIATE"
    BACKORDER = "BACKORDER"
    OUT_OF_STOCK = "OUT_OF_STOCK"
    SKU_NOT_FOUND = "SKU_NOT_FOUND"


class ExceptionType(Enum):
    """System exception categories"""
    NONE = "NONE"
    SKU_NOT_FOUND = "SKU_NOT_FOUND"
    OUT_OF_STOCK = "OUT_OF_STOCK"
    PRICING_MISSING = "PRICING_MISSING"
    DATA_INVALID = "DATA_INVALID"


class RecommendedAction(Enum):
    """Agent action recommendations"""
    CREATE_SALES_ORDER = "CREATE_SALES_ORDER"
    QUEUE_BACKORDER = "QUEUE_BACKORDER"
    TRIGGER_MANUFACTURING = "TRIGGER_MANUFACTURING"
    ASSIGN_INSTALLER = "ASSIGN_INSTALLER"
    MANUAL_REVIEW = "MANUAL_REVIEW"
    DATA_FIX_REQUIRED = "DATA_FIX_REQUIRED"


class BatchStatus(Enum):
    """Inventory batch lifecycle states"""
    IN_PRODUCTION = "IN_PRODUCTION"
    QC_PASSED = "QC_PASSED"
    PACKED = "PACKED"
    ON_SEA = "ON_SEA"
    CUSTOMS = "CUSTOMS"
    IN_WAREHOUSE = "IN_WAREHOUSE"


class PipelineStage(Enum):
    """B2B CRM pipeline stages"""
    NEW = "NEW"
    QUALIFIED = "QUALIFIED"
    MEETING = "MEETING"
    PROPOSAL = "PROPOSAL"
    WON = "WON"
    ONBOARDING = "ONBOARDING"
    ACTIVE = "ACTIVE"


# ============================================================================
# DATA MODELS - Domain Entities
# ============================================================================

@dataclass
class Product:
    """Product master data entity"""
    sku: str
    name: str
    category: str
    on_hand: int
    reserved: int
    incoming_qty: int
    incoming_date: Optional[date]
    manufacturing_lead_time_days: int
    is_make_to_order: bool
    
    @property
    def available(self) -> int:
        """Net available inventory"""
        return self.on_hand - self.reserved


@dataclass
class PricingTier:
    """Customer pricing tier configuration"""
    customer_id: str
    tier_name: str
    discount_percent: float
    min_order_value: float
    payment_terms_days: int


@dataclass
class InventoryBatch:
    """Batch tracking entity for ETA visibility"""
    batch_id: str
    product_sku: str
    quantity: int
    location: str
    expected_date: date
    status: BatchStatus
    source: str  # supplier_name or "internal"
    region_visibility: List[str]  # ["EU", "UK", "CN", "HK", "IN"]


@dataclass
class OrderLine:
    """Individual order line item"""
    sku: str
    quantity: int
    unit_price: Optional[float] = None


@dataclass
class Order:
    """Sales order aggregate root"""
    order_id: str
    customer_id: str
    company: str  # CN, HK, EU, UK, IN
    lines: List[OrderLine]
    is_paid: bool
    order_date: datetime
    source: str  # "shopify", "manual", "portal"


@dataclass
class AgentResponse:
    """Standardized agent output"""
    entity_type: str
    entity_id: str
    fulfillment: str
    eta: str
    price: Optional[float]
    pricing_exception: bool
    exception_type: str
    recommended_action: str
    erp_payload: Dict[str, Any]
    reasoning: str
    
    def to_json(self) -> str:
        """Serialize to JSON for ERP consumption"""
        return json.dumps(asdict(self), indent=2, default=str)


# ============================================================================
# DOMAIN SERVICES
# ============================================================================

class InventoryService:
    """Domain service for inventory calculations"""
    
    def __init__(self):
        # In production: connect to Odoo database
        self.products: Dict[str, Product] = {}
        self.batches: List[InventoryBatch] = []
    
    def get_product(self, sku: str) -> Optional[Product]:
        """Retrieve product by SKU"""
        return self.products.get(sku)
    
    def get_future_batches(self, sku: str) -> List[InventoryBatch]:
        """Get upcoming batches for a product"""
        return [b for b in self.batches if b.product_sku == sku]
    
    def add_product(self, product: Product):
        """Register product in inventory"""
        self.products[product.sku] = product
    
    def add_batch(self, batch: InventoryBatch):
        """Register incoming batch"""
        self.batches.append(batch)


class PricingService:
    """Domain service for pricing calculations"""
    
    def __init__(self):
        self.base_prices: Dict[str, float] = {}
        self.tier_pricing: Dict[str, PricingTier] = {}
    
    def get_price(self, sku: str, customer_id: str, quantity: int) -> Optional[float]:
        """Calculate tiered pricing"""
        base_price = self.base_prices.get(sku)
        if not base_price:
            return None
        
        tier = self.tier_pricing.get(customer_id)
        if tier:
            discount = tier.discount_percent / 100
            return base_price * (1 - discount) * quantity
        
        return base_price * quantity
    
    def set_base_price(self, sku: str, price: float):
        """Set product base price"""
        self.base_prices[sku] = price
    
    def set_tier(self, customer_id: str, tier: PricingTier):
        """Configure customer pricing tier"""
        self.tier_pricing[customer_id] = tier


class FulfillmentEngine:
    """Core business logic for order fulfillment determination"""
    
    def __init__(self, inventory: InventoryService, pricing: PricingService):
        self.inventory = inventory
        self.pricing = pricing
    
    def calculate_fulfillment(
        self, 
        sku: str, 
        qty: int
    ) -> tuple[FulfillmentStatus, str]:
        """
        Apply fulfillment rules as specified in requirements
        
        Returns: (status, eta_string)
        """
        product = self.inventory.get_product(sku)
        
        if not product:
            return FulfillmentStatus.SKU_NOT_FOUND, "UNKNOWN"
        
        # Rule 1: Immediate fulfillment
        if product.available >= qty:
            return FulfillmentStatus.IMMEDIATE, "NOW"
        
        # Rule 2: Backorder fulfillment
        total_available = product.available + product.incoming_qty
        if total_available >= qty:
            eta = product.incoming_date.isoformat() if product.incoming_date else "UNKNOWN"
            return FulfillmentStatus.BACKORDER, eta
        
        # Rule 3: Out of stock
        return FulfillmentStatus.OUT_OF_STOCK, "UNKNOWN"
    
    def recommend_action(
        self, 
        fulfillment: FulfillmentStatus,
        product: Optional[Product]
    ) -> RecommendedAction:
        """Determine recommended action based on fulfillment status"""
        
        if fulfillment == FulfillmentStatus.SKU_NOT_FOUND:
            return RecommendedAction.DATA_FIX_REQUIRED
        
        if fulfillment == FulfillmentStatus.IMMEDIATE:
            return RecommendedAction.CREATE_SALES_ORDER
        
        if fulfillment == FulfillmentStatus.BACKORDER:
            if product and product.is_make_to_order:
                return RecommendedAction.TRIGGER_MANUFACTURING
            return RecommendedAction.QUEUE_BACKORDER
        
        if fulfillment == FulfillmentStatus.OUT_OF_STOCK:
            if product and product.is_make_to_order:
                return RecommendedAction.TRIGGER_MANUFACTURING
            return RecommendedAction.MANUAL_REVIEW
        
        return RecommendedAction.MANUAL_REVIEW


# ============================================================================
# AGENT ORCHESTRATOR
# ============================================================================

class ERPAgent:
    """
    Enterprise Systems Architect Agent
    
    Responsible for:
    - Order validation and processing
    - Fulfillment calculation
    - Pricing application
    - Action recommendation
    - ERP payload generation
    """
    
    def __init__(self):
        self.inventory = InventoryService()
        self.pricing = PricingService()
        self.fulfillment_engine = FulfillmentEngine(self.inventory, self.pricing)
    
    def process_order(self, order: Order) -> List[AgentResponse]:
        """
        Main entry point for order processing
        
        Implements the 15-step operational responsibility checklist
        """
        
        # Step 1: Validate inputs
        if not order.is_paid:
            # Ignore unpaid orders per requirements
            return []
        
        responses = []
        
        for line in order.lines:
            response = self._process_order_line(order, line)
            responses.append(response)
        
        return responses
    
    def _process_order_line(self, order: Order, line: OrderLine) -> AgentResponse:
        """Process individual order line through business rules"""
        
        # Step 2: Maintain domain ownership
        product = self.inventory.get_product(line.sku)
        
        # Step 3: Compute availability + batch ETAs
        fulfillment_status, eta = self.fulfillment_engine.calculate_fulfillment(
            line.sku, 
            line.quantity
        )
        
        # Step 4: Apply pricing tiers
        price = self.pricing.get_price(line.sku, order.customer_id, line.quantity)
        pricing_exception = price is None
        
        # Step 5-12: Route orders, manufacturing, intercompany, CRM, logistics, etc.
        # (Simplified in POC - full implementation connects to Odoo modules)
        
        # Step 13: Detect exceptions
        exception_type = self._determine_exception(fulfillment_status, pricing_exception)
        
        # Step 14: Recommend actions
        recommended_action = self.fulfillment_engine.recommend_action(
            fulfillment_status, 
            product
        )
        
        # Step 15: Produce ERP-ready JSON
        erp_payload = {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "company": order.company,
            "sku": line.sku,
            "quantity": line.quantity,
            "fulfillment_status": fulfillment_status.value,
            "eta": eta,
            "unit_price": price / line.quantity if price else None,
            "total_price": price,
            "timestamp": datetime.now().isoformat()
        }
        
        # Step 16: Produce short reasoning
        reasoning = self._generate_reasoning(
            fulfillment_status, 
            product, 
            line.quantity,
            pricing_exception
        )
        
        return AgentResponse(
            entity_type="ORDER_LINE",
            entity_id=f"{order.order_id}-{line.sku}",
            fulfillment=fulfillment_status.value,
            eta=eta,
            price=price,
            pricing_exception=pricing_exception,
            exception_type=exception_type.value,
            recommended_action=recommended_action.value,
            erp_payload=erp_payload,
            reasoning=reasoning
        )
    
    def _determine_exception(
        self, 
        fulfillment: FulfillmentStatus, 
        pricing_exception: bool
    ) -> ExceptionType:
        """Map fulfillment status to exception type"""
        
        if fulfillment == FulfillmentStatus.SKU_NOT_FOUND:
            return ExceptionType.SKU_NOT_FOUND
        
        if fulfillment == FulfillmentStatus.OUT_OF_STOCK:
            return ExceptionType.OUT_OF_STOCK
        
        if pricing_exception:
            return ExceptionType.PRICING_MISSING
        
        return ExceptionType.NONE
    
    def _generate_reasoning(
        self,
        fulfillment: FulfillmentStatus,
        product: Optional[Product],
        qty: int,
        pricing_exception: bool
    ) -> str:
        """Generate one-sentence reasoning per requirements"""
        
        if fulfillment == FulfillmentStatus.SKU_NOT_FOUND:
            return "Product SKU not found in inventory system."
        
        if fulfillment == FulfillmentStatus.IMMEDIATE:
            return f"Sufficient stock available ({product.available} units)."
        
        if fulfillment == FulfillmentStatus.BACKORDER:
            return f"Backorder required, incoming stock expected {product.incoming_date}."
        
        if fulfillment == FulfillmentStatus.OUT_OF_STOCK:
            return f"Insufficient inventory and no incoming batches scheduled."
        
        return "Processing completed successfully."


# ============================================================================
# DEMONSTRATION / POC
# ============================================================================

def run_demo():
    """Demonstrate the ERP agent with sample data"""
    
    print("=" * 80)
    print("ENTERPRISE ERP AGENT - PROOF OF CONCEPT")
    print("=" * 80)
    print()
    
    # Initialize agent
    agent = ERPAgent()
    
    # Setup demo data
    print("Setting up demo inventory...")
    
    # Product 1: In stock
    agent.inventory.add_product(Product(
        sku="SOLAR-PANEL-400W",
        name="400W Solar Panel",
        category="Solar Panels",
        on_hand=100,
        reserved=20,
        incoming_qty=0,
        incoming_date=None,
        manufacturing_lead_time_days=30,
        is_make_to_order=False
    ))
    
    # Product 2: Backorder scenario
    agent.inventory.add_product(Product(
        sku="INVERTER-5KW",
        name="5kW Inverter",
        category="Inverters",
        on_hand=5,
        reserved=2,
        incoming_qty=50,
        incoming_date=date(2026, 2, 15),
        manufacturing_lead_time_days=45,
        is_make_to_order=False
    ))
    
    # Product 3: Out of stock, MTO
    agent.inventory.add_product(Product(
        sku="BATTERY-PACK-10KWH",
        name="10kWh Battery Pack",
        category="Energy Storage",
        on_hand=0,
        reserved=0,
        incoming_qty=0,
        incoming_date=None,
        manufacturing_lead_time_days=60,
        is_make_to_order=True
    ))
    
    # Setup pricing
    agent.pricing.set_base_price("SOLAR-PANEL-400W", 299.99)
    agent.pricing.set_base_price("INVERTER-5KW", 1499.99)
    agent.pricing.set_base_price("BATTERY-PACK-10KWH", 4999.99)
    
    # Tier pricing for VIP customer
    agent.pricing.set_tier("CUST-VIP-001", PricingTier(
        customer_id="CUST-VIP-001",
        tier_name="Gold",
        discount_percent=15.0,
        min_order_value=5000.0,
        payment_terms_days=30
    ))
    
    # Add batch visibility
    agent.inventory.add_batch(InventoryBatch(
        batch_id="BATCH-INV-2026-02",
        product_sku="INVERTER-5KW",
        quantity=50,
        location="Warehouse-EU",
        expected_date=date(2026, 2, 15),
        status=BatchStatus.ON_SEA,
        source="Supplier-China-Solar-Co",
        region_visibility=["EU", "UK"]
    ))
    
    print("Demo data loaded.")
    print()
    
    # Test Order 1: Normal fulfillment
    print("-" * 80)
    print("TEST CASE 1: Immediate Fulfillment (In Stock)")
    print("-" * 80)
    
    order1 = Order(
        order_id="ORD-2026-001",
        customer_id="CUST-VIP-001",
        company="EU",
        lines=[
            OrderLine(sku="SOLAR-PANEL-400W", quantity=10)
        ],
        is_paid=True,
        order_date=datetime.now(),
        source="shopify"
    )
    
    responses1 = agent.process_order(order1)
    for response in responses1:
        print(response.to_json())
        print()
    
    # Test Order 2: Backorder scenario
    print("-" * 80)
    print("TEST CASE 2: Backorder (Incoming Stock)")
    print("-" * 80)
    
    order2 = Order(
        order_id="ORD-2026-002",
        customer_id="CUST-STD-045",
        company="EU",
        lines=[
            OrderLine(sku="INVERTER-5KW", quantity=20)
        ],
        is_paid=True,
        order_date=datetime.now(),
        source="shopify"
    )
    
    responses2 = agent.process_order(order2)
    for response in responses2:
        print(response.to_json())
        print()
    
    # Test Order 3: Out of stock, MTO
    print("-" * 80)
    print("TEST CASE 3: Out of Stock - Manufacturing Required")
    print("-" * 80)
    
    order3 = Order(
        order_id="ORD-2026-003",
        customer_id="CUST-INSTALLER-12",
        company="UK",
        lines=[
            OrderLine(sku="BATTERY-PACK-10KWH", quantity=5)
        ],
        is_paid=True,
        order_date=datetime.now(),
        source="portal"
    )
    
    responses3 = agent.process_order(order3)
    for response in responses3:
        print(response.to_json())
        print()
    
    # Test Order 4: SKU not found
    print("-" * 80)
    print("TEST CASE 4: Exception Handling (SKU Not Found)")
    print("-" * 80)
    
    order4 = Order(
        order_id="ORD-2026-004",
        customer_id="CUST-NEW-999",
        company="IN",
        lines=[
            OrderLine(sku="INVALID-SKU-123", quantity=1)
        ],
        is_paid=True,
        order_date=datetime.now(),
        source="shopify"
    )
    
    responses4 = agent.process_order(order4)
    for response in responses4:
        print(response.to_json())
        print()
    
    # Test Order 5: Unpaid order (should be ignored)
    print("-" * 80)
    print("TEST CASE 5: Unpaid Order (Should Be Ignored)")
    print("-" * 80)
    
    order5 = Order(
        order_id="ORD-2026-005",
        customer_id="CUST-TEST",
        company="CN",
        lines=[
            OrderLine(sku="SOLAR-PANEL-400W", quantity=100)
        ],
        is_paid=False,  # Not paid!
        order_date=datetime.now(),
        source="shopify"
    )
    
    responses5 = agent.process_order(order5)
    if not responses5:
        print("✓ Order correctly ignored (unpaid)")
    print()
    
    print("=" * 80)
    print("POC DEMONSTRATION COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    run_demo()
