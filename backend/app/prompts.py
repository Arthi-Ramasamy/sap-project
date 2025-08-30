import json

REQUEST_SCHEMA = {
    "type": "object",
    "properties": {
        "item": {"type": "string"},
        "quantity": {"type": "integer"},
        "max_price": {"type": ["number", "null"]},
        "currency": {"type": ["string", "null"]},
        "vendor_preference": {"type": "array", "items": {"type": "string"}},
        "delivery_deadline_days": {"type": ["integer", "null"]},
        "must_be_preferred_vendor": {"type": "boolean"},
        "additional_notes": {"type": ["string", "null"]}
    },
    "required": ["item", "quantity"],
    "additionalProperties": False
}

def build_parse_prompt(user_text: str) -> str:
    return f"""
You are a strict information extractor for procurement requests.

Return ONLY a single JSON object that matches this JSON Schema exactly:

{json.dumps(REQUEST_SCHEMA, indent=2)}

Rules:
- Infer quantity from text (default 1 if not specified).
- If price is mentioned (e.g., "$200", "₹5000", "under 200"), set max_price to the numeric value and set currency to the detected currency (USD/INR/etc.) if obvious, else null.
- Extract vendor names into vendor_preference (empty list if none).
- If a delivery deadline like "by Friday" or "within 3 days" is mentioned, estimate delivery_deadline_days as an integer (else null).
- Set must_be_preferred_vendor to true only if the user explicitly says "preferred vendor", "from approved list", etc.
- Put any extra relevant info in additional_notes.
- Output must be pure JSON with no markdown or explanations.

Text to parse:
\"\"\"{user_text}\"\"\"
"""
