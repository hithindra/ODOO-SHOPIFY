"""Integration modules - Odoo and Shopify connectors"""

from .odoo import OdooClient, OdooConnection, OdooProductService, OdooSalesService
from .shopify import ShopifyOrderExtractor

__all__ = ["OdooClient", "OdooConnection", "OdooProductService", "OdooSalesService", "ShopifyOrderExtractor"]
