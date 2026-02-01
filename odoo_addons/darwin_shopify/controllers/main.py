from odoo import http


class ShopifyController(http.Controller):
    @http.route(
        "/shopify/availability",
        type="json",
        auth="none",
        methods=["GET"],
        csrf=False,
    )
    def availability(self, **kw: object) -> dict[str, object]:
        # In production: call internal Odoo services to return availability
        sku = kw.get("sku")
        return {"sku": sku, "quantity_available": 0, "future_batches": []}

    @http.route(
        "/shopify/webhook",
        type="json",
        auth="none",
        methods=["POST"],
        csrf=False,
    )
    def webhook(self, **kw: object) -> dict[str, object]:
        # Receive webhook payload and hand to orchestrator (if embedded)
        payload = kw.get("payload")
        # For demo we just echo
        return {"status": "received", "payload": payload}
