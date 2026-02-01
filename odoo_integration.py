#!/usr/bin/env python3
"""
Odoo Integration Module
Handles ERP operations via XML-RPC API
Maintains Odoo as single source of truth
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime, date
import json


@dataclass
class OdooConnection:
    """Odoo server connection configuration"""
    url: str
    db: str
    username: str
    password: str
    uid: Optional[int] = None


class OdooClient:
    """
    Odoo XML-RPC client wrapper
    
    Implements common ERP operations:
    - Product management
    - Stock operations
    - Sales order creation
    - CRM operations
    - Multi-company handling
    """
    
    def __init__(self, connection: OdooConnection):
        self.connection = connection
        self.authenticated = False
        
        # In production: use xmlrpc.client
        # import xmlrpc.client
        # self.common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
        # self.models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
        
        # For POC: simulate connection
        self._simulate_connection()
    
    def _simulate_connection(self):
        """Simulate Odoo connection for demo"""
        print(f"[ODOO] Connecting to {self.connection.url}")
        print(f"[ODOO] Database: {self.connection.db}")
        self.connection.uid = 1  # Simulate authenticated user
        self.authenticated = True
        print("[ODOO] ✓ Connected successfully")
        print()
    
    def authenticate(self) -> bool:
        """Authenticate with Odoo"""
        if self.authenticated:
            return True
        
        # In production:
        # self.connection.uid = self.common.authenticate(
        #     self.connection.db,
        #     self.connection.username,
        #     self.connection.password,
        #     {}
        # )
        
        return self.connection.uid is not None
    
    def search_read(
        self,
        model: str,
        domain: List[Any],
        fields: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Search and read records from Odoo
        
        Args:
            model: Odoo model name (e.g., 'product.product')
            domain: Odoo domain filter
            fields: Fields to retrieve
        """
        
        # In production:
        # return self.models.execute_kw(
        #     self.connection.db,
        #     self.connection.uid,
        #     self.connection.password,
        #     model,
        #     'search_read',
        #     [domain],
        #     {'fields': fields}
        # )
        
        # Simulated response
        print(f"[ODOO] search_read: {model}")
        print(f"[ODOO] domain: {domain}")
        return []
    
    def create(self, model: str, values: Dict[str, Any]) -> int:
        """Create new record in Odoo"""
        
        # In production:
        # return self.models.execute_kw(
        #     self.connection.db,
        #     self.connection.uid,
        #     self.connection.password,
        #     model,
        #     'create',
        #     [values]
        # )
        
        print(f"[ODOO] create: {model}")
        print(f"[ODOO] values: {json.dumps(values, indent=2, default=str)}")
        return 999  # Simulated record ID
    
    def write(self, model: str, ids: List[int], values: Dict[str, Any]) -> bool:
        """Update existing record(s) in Odoo"""
        
        # In production:
        # return self.models.execute_kw(
        #     self.connection.db,
        #     self.connection.uid,
        #     self.connection.password,
        #     model,
        #     'write',
        #     [ids, values]
        # )
        
        print(f"[ODOO] write: {model}")
        print(f"[ODOO] ids: {ids}")
        print(f"[ODOO] values: {json.dumps(values, indent=2, default=str)}")
        return True


class OdooProductService:
    """Service for product-related operations"""
    
    def __init__(self, client: OdooClient):
        self.client = client
    
    def get_product_by_sku(self, sku: str) -> Optional[Dict[str, Any]]:
        """Retrieve product by SKU (default_code in Odoo)"""
        
        domain = [('default_code', '=', sku)]
        fields = [
            'id', 'name', 'default_code', 'categ_id',
            'qty_available', 'outgoing_qty', 'incoming_qty',
            'virtual_available', 'list_price'
        ]
        
        results = self.client.search_read('product.product', domain, fields)
        return results[0] if results else None
    
    def get_stock_by_location(
        self,
        product_id: int,
        location_id: int
    ) -> Dict[str, Any]:
        """Get stock levels for product at specific location"""
        
        domain = [
            ('product_id', '=', product_id),
            ('location_id', '=', location_id)
        ]
        fields = ['quantity', 'reserved_quantity']
        
        results = self.client.search_read('stock.quant', domain, fields)
        
        if results:
            return {
                'on_hand': results[0].get('quantity', 0),
                'reserved': results[0].get('reserved_quantity', 0)
            }
        
        return {'on_hand': 0, 'reserved': 0}


class OdooSalesService:
    """Service for sales order operations"""
    
    def __init__(self, client: OdooClient):
        self.client = client
    
    def create_sales_order(
        self,
        customer_id: int,
        company_id: int,
        order_lines: List[Dict[str, Any]],
        source: str = "shopify"
    ) -> int:
        """
        Create sales order in Odoo
        
        Args:
            customer_id: Odoo partner ID
            company_id: Odoo company ID
            order_lines: List of order line dicts
            source: Order source system
        """
        
        # Build order line tuples (Odoo format)
        # (0, 0, {values}) = create new line
        line_tuples = []
        for line in order_lines:
            line_tuples.append((0, 0, {
                'product_id': line['product_id'],
                'product_uom_qty': line['quantity'],
                'price_unit': line['price_unit']
            }))
        
        # Create sales order
        order_values = {
            'partner_id': customer_id,
            'company_id': company_id,
            'order_line': line_tuples,
            'client_order_ref': source,
            'date_order': datetime.now().isoformat()
        }
        
        order_id = self.client.create('sale.order', order_values)
        
        print(f"[ODOO] ✓ Created sales order: {order_id}")
        return order_id
    
    def confirm_order(self, order_id: int) -> bool:
        """Confirm sales order (trigger procurement)"""
        
        # In production: call action_confirm method
        # self.client.models.execute_kw(
        #     self.client.connection.db,
        #     self.client.connection.uid,
        #     self.client.connection.password,
        #     'sale.order',
        #     'action_confirm',
        #     [[order_id]]
        # )
        
        print(f"[ODOO] ✓ Confirmed order: {order_id}")
        return True


class OdooManufacturingService:
    """Service for manufacturing/production operations"""
    
    def __init__(self, client: OdooClient):
        self.client = client
    
    def create_manufacturing_order(
        self,
        product_id: int,
        quantity: float,
        bom_id: int
    ) -> int:
        """
        Create manufacturing order for MTO products
        
        Args:
            product_id: Product to manufacture
            quantity: Quantity to produce
            bom_id: Bill of Materials ID
        """
        
        mo_values = {
            'product_id': product_id,
            'product_qty': quantity,
            'bom_id': bom_id,
            'date_planned_start': datetime.now().isoformat(),
            'origin': 'MTO'
        }
        
        mo_id = self.client.create('mrp.production', mo_values)
        
        print(f"[ODOO] ✓ Created manufacturing order: {mo_id}")
        return mo_id


class OdooIntercompanyService:
    """Service for intercompany operations"""
    
    def __init__(self, client: OdooClient):
        self.client = client
    
    def create_intercompany_transfer(
        self,
        source_company_id: int,
        dest_company_id: int,
        product_id: int,
        quantity: float
    ) -> Dict[str, int]:
        """
        Create intercompany transfer (PO + SO)
        
        Returns dict with purchase_order_id and sale_order_id
        """
        
        # In production: use Odoo's intercompany module
        # This auto-creates matching PO/SO
        
        print(f"[ODOO] Creating intercompany transfer:")
        print(f"  From: Company {source_company_id}")
        print(f"  To: Company {dest_company_id}")
        print(f"  Product: {product_id}, Qty: {quantity}")
        
        # Simulated IDs
        return {
            'purchase_order_id': 7001,
            'sale_order_id': 7002
        }


class OdooCRMService:
    """Service for CRM operations"""
    
    def __init__(self, client: OdooClient):
        self.client = client
    
    def create_lead(
        self,
        name: str,
        partner_id: Optional[int],
        email: str,
        phone: Optional[str],
        lead_type: str = "B2C"
    ) -> int:
        """
        Create CRM lead
        
        Args:
            name: Lead name/title
            partner_id: Existing partner ID (if any)
            email: Contact email
            phone: Contact phone
            lead_type: B2B or B2C
        """
        
        lead_values = {
            'name': name,
            'partner_id': partner_id,
            'email_from': email,
            'phone': phone,
            'type': 'opportunity',
            'tag_ids': [(6, 0, [self._get_tag_id(lead_type)])]
        }
        
        lead_id = self.client.create('crm.lead', lead_values)
        
        print(f"[ODOO] ✓ Created CRM lead: {lead_id}")
        return lead_id
    
    def assign_to_installer(
        self,
        lead_id: int,
        installer_id: int
    ) -> bool:
        """Assign lead to installer based on geography"""
        
        return self.client.write(
            'crm.lead',
            [lead_id],
            {'user_id': installer_id}
        )
    
    def _get_tag_id(self, tag_name: str) -> int:
        """Get CRM tag ID by name"""
        # In production: search for tag
        return 1 if tag_name == "B2C" else 2


class OdooBatchService:
    """Service for batch/lot tracking"""
    
    def __init__(self, client: OdooClient):
        self.client = client
    
    def create_incoming_batch(
        self,
        product_id: int,
        lot_name: str,
        quantity: float,
        expected_date: date
    ) -> int:
        """
        Create incoming batch/lot with ETA
        
        Used for supplier shipments and production batches
        """
        
        # Create stock.lot
        lot_values = {
            'product_id': product_id,
            'name': lot_name,
            'company_id': 1  # Should be dynamic
        }
        
        lot_id = self.client.create('stock.lot', lot_values)
        
        # Create incoming stock move
        move_values = {
            'name': f'Incoming: {lot_name}',
            'product_id': product_id,
            'product_uom_qty': quantity,
            'lot_ids': [(6, 0, [lot_id])],
            'date_expected': expected_date.isoformat(),
            'location_id': 8,  # Supplier location
            'location_dest_id': 14  # Stock location
        }
        
        move_id = self.client.create('stock.move', move_values)
        
        print(f"[ODOO] ✓ Created batch: {lot_name} (lot_id: {lot_id})")
        return lot_id
    
    def update_batch_status(
        self,
        lot_id: int,
        status: str
    ) -> bool:
        """Update batch status (custom field)"""
        
        return self.client.write(
            'stock.lot',
            [lot_id],
            {'x_batch_status': status}
        )


# ============================================================================
# DEMO: Odoo Integration
# ============================================================================

def demo_odoo_integration():
    """Demonstrate Odoo ERP operations"""
    
    print("=" * 80)
    print("ODOO ERP INTEGRATION DEMO")
    print("=" * 80)
    print()
    
    # Connect to Odoo
    connection = OdooConnection(
        url="https://erp.example.com",
        db="production_db",
        username="api_user",
        password="secure_password"
    )
    
    client = OdooClient(connection)
    client.authenticate()
    
    # Initialize services
    product_service = OdooProductService(client)
    sales_service = OdooSalesService(client)
    manufacturing_service = OdooManufacturingService(client)
    intercompany_service = OdooIntercompanyService(client)
    crm_service = OdooCRMService(client)
    batch_service = OdooBatchService(client)
    
    # Demo 1: Product lookup
    print("-" * 80)
    print("DEMO 1: Product Lookup")
    print("-" * 80)
    
    product = product_service.get_product_by_sku("SOLAR-PANEL-400W")
    print()
    
    # Demo 2: Create sales order
    print("-" * 80)
    print("DEMO 2: Create Sales Order")
    print("-" * 80)
    
    order_id = sales_service.create_sales_order(
        customer_id=152,
        company_id=1,  # EU company
        order_lines=[
            {
                'product_id': 450,
                'quantity': 10,
                'price_unit': 299.99
            }
        ],
        source="shopify-ORD-2026-001"
    )
    
    sales_service.confirm_order(order_id)
    print()
    
    # Demo 3: Manufacturing order
    print("-" * 80)
    print("DEMO 3: Trigger Manufacturing (MTO)")
    print("-" * 80)
    
    mo_id = manufacturing_service.create_manufacturing_order(
        product_id=478,  # Battery pack
        quantity=5,
        bom_id=89
    )
    print()
    
    # Demo 4: Intercompany transfer
    print("-" * 80)
    print("DEMO 4: Intercompany Transfer (EU → UK)")
    print("-" * 80)
    
    transfer = intercompany_service.create_intercompany_transfer(
        source_company_id=1,  # EU
        dest_company_id=3,    # UK
        product_id=450,
        quantity=50
    )
    print(f"  Purchase Order: {transfer['purchase_order_id']}")
    print(f"  Sale Order: {transfer['sale_order_id']}")
    print()
    
    # Demo 5: CRM lead routing
    print("-" * 80)
    print("DEMO 5: Create B2C Lead and Assign to Installer")
    print("-" * 80)
    
    lead_id = crm_service.create_lead(
        name="Residential Solar Installation - London",
        partner_id=None,
        email="homeowner@example.com",
        phone="+44 20 1234 5678",
        lead_type="B2C"
    )
    
    crm_service.assign_to_installer(lead_id, installer_id=45)
    print(f"  ✓ Lead assigned to installer #45")
    print()
    
    # Demo 6: Batch tracking
    print("-" * 80)
    print("DEMO 6: Create Incoming Batch with ETA")
    print("-" * 80)
    
    lot_id = batch_service.create_incoming_batch(
        product_id=451,  # Inverter
        lot_name="BATCH-INV-2026-03",
        quantity=100,
        expected_date=date(2026, 3, 15)
    )
    
    batch_service.update_batch_status(lot_id, "ON_SEA")
    print()
    
    print("=" * 80)
    print("ODOO INTEGRATION DEMO COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    demo_odoo_integration()
