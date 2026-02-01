"""Minimal batch model placeholder for darwin_eta.

This file provides lightweight runtime stubs and TYPE_CHECKING imports so
editors using Pylance/pyright don't report missing imports when Odoo is not
available in the development environment.

# pyright: reportMissingImports=false
# pyright: reportUnknownMemberType=false
# pyright: reportUntypedBaseClass=false
# pyright: reportUnknownVariableType=false
"""

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    # Import for type-checking only. Mark with ignore because Odoo is not
    # available in the plain dev environment; the import is only used by
    # static analysers that understand TYPE_CHECKING.
    from odoo import fields as fields  # type: ignore[reportMissingImports]
    from odoo import models as models  # type: ignore[reportMissingImports]
else:
    try:
        # Normal runtime import when Odoo is installed.
        from odoo import fields, models  # type: ignore
    except Exception:
        # Provide tiny runtime stubs so the module can be imported in a
        # non-Odoo environment (tests, linters, demo runs).
        class _StubFields:  # pragma: no cover
            Char = object
            Many2one = object
            Float = object
            Date = object
            Selection = object

        class _StubModels:  # pragma: no cover
            class Model:  # type: ignore
                pass

        fields: Any = _StubFields()  # type: ignore
        models: Any = _StubModels()  # type: ignore


class DarwinBatch(models.Model):  # type: ignore
    _name = "darwin.batch"
    _description = "Inventory Batch / ETA"

    name = fields.Char(string="Batch Reference", required=True)  # type: ignore
    product_id = fields.Many2one("product.product", string="Product")  # type: ignore
    quantity = fields.Float(string="Quantity")  # type: ignore
    expected_date = fields.Date(string="Expected Date")  # type: ignore
    status = fields.Selection([
        ("IN_PRODUCTION", "In Production"),
        ("QC_PASSED", "QC Passed"),
        ("PACKED", "Packed"),
        ("ON_SEA", "On Sea"),
        ("CUSTOMS", "Customs"),
        ("IN_WAREHOUSE", "In Warehouse"),
    ], string="Status", default="IN_PRODUCTION")
    source_ref = fields.Char(string="Source Reference")  # type: ignore
    region_visibility = fields.Char(string="Region Visibility")  # type: ignore
