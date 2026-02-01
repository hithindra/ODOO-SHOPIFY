#!/usr/bin/env python3
"""
Send a signed Shopify-style webhook to the local API for testing.
Usage:
  SHOPIFY_SECRET=yoursecret python scripts/send_signed_webhook.py
"""
import os
import json
import hmac
import hashlib
import base64
import requests
from datetime import datetime

SHOPIFY_SECRET = os.getenv('SHOPIFY_SECRET')
URL = os.getenv('WEBHOOK_URL', 'http://127.0.0.1:5000/webhooks/shopify')

payload = {
    "id": 6001002003001,
    "created_at": "2026-02-01T14:00:00Z",
    "financial_status": "paid",
    "customer": {"id": 7009998887776, "email": "signed@customer.com"},
    "shipping_address": {"country_code": "EU", "city": "Amsterdam"},
    "line_items": [{"sku":"SOLAR-PANEL-400W","quantity":2,"price":"299.99"}]
}
body = {
    "event_type": "orders/paid",
    "payload": payload
}

raw = json.dumps(body).encode('utf-8')
headers = {'Content-Type': 'application/json'}

if SHOPIFY_SECRET:
    digest = base64.b64encode(hmac.new(SHOPIFY_SECRET.encode('utf-8'), raw, hashlib.sha256).digest()).decode()
    headers['X-Shopify-Hmac-Sha256'] = digest

resp = requests.post(URL, data=raw, headers=headers)
print('Status:', resp.status_code)
print(resp.text)
