# Minimal batch model placeholder for darwin_eta
from odoo import models, fields


class DarwinBatch(models.Model):
    _name = 'darwin.batch'
    _description = 'Inventory Batch / ETA'

    name = fields.Char(string='Batch Reference', required=True)
    product_id = fields.Many2one('product.product', string='Product')
    quantity = fields.Float(string='Quantity')
    expected_date = fields.Date(string='Expected Date')
    status = fields.Selection([
        ('IN_PRODUCTION', 'In Production'),
        ('QC_PASSED', 'QC Passed'),
        ('PACKED', 'Packed'),
        ('ON_SEA', 'On Sea'),
        ('CUSTOMS', 'Customs'),
        ('IN_WAREHOUSE', 'In Warehouse')
    ], string='Status', default='IN_PRODUCTION')
    source_ref = fields.Char(string='Source Reference')
    region_visibility = fields.Char(string='Region Visibility')
