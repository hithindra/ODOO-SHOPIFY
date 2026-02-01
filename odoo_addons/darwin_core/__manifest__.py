from typing import Any

manifest: dict[str, Any] = {
    "name": "Darwin Core",
    "version": "0.1.0",
    "summary": "Core utilities and company mappings for Darwin Energy",
    "category": "Custom",
    "author": "Darwin Energy",
    "depends": ["base", "product", "sale", "stock"],
    "data": [
        "data/demo_products.xml",
    ],
    "installable": True,
    "application": False,
}

# Expose manifest variable for clarity to linters and tools
__manifest__ = manifest
