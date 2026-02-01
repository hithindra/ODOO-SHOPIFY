# Minimal Odoo model placeholders for darwin_core
from odoo import models, fields  # type: ignore


class DarwinProductExtension(models.Model):
    _inherit = 'product.product'

    x_sku = fields.Char(string='SKU', related='default_code', store=True)
    x_import_hash = fields.Char(string='Import Hash', help='Dedup key for imports')
    x_supplier_lead_time = fields.Integer(string='Supplier Lead Time (days)')
