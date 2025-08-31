from fastapi import FastAPI, HTTPException
from pydantic import ValidationError
from .schemas import ParseInput, ParsedRequest
from .prompts import build_parse_prompt
from .ollama_client import generate_json
from .products import search_amazon, search_flipkart, compute_match

# Example policy defaults
POLICY_MAX_BUDGET = 5000.0
DEFAULT_VENDOR = ["Amazon Business", "Office Depot"]
DEFAULT_DELIVERY_DAYS = 7

app = FastAPI(title="Conversational Buying Assistant")

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

@app.post("/llm/parse", response_model=ParsedRequest)
async def parse_request(payload: ParseInput):
    prompt = build_parse_prompt(payload.text)
    try:
        raw = await generate_json(prompt)
        parsed = ParsedRequest.model_validate(raw)

        # Autofill missing fields
        if parsed.max_price is None:
            parsed.max_price = POLICY_MAX_BUDGET
            parsed.currency = parsed.currency or "USD"
        if not parsed.vendor_preference:
            parsed.vendor_preference = DEFAULT_VENDOR
        if parsed.delivery_deadline_days is None:
            parsed.delivery_deadline_days = DEFAULT_DELIVERY_DAYS

        # Fallback: if critical info missing, ask clarification
        if not parsed.item or parsed.item.lower() in ["thing", "item", "stuff"]:
            parsed.clarification_needed = True
            parsed.clarification_question = "Can you specify the product you need (e.g., chair, monitor, laptop)?"

        return parsed
    except ValidationError as ve:
        raise HTTPException(status_code=422, detail={"error": "Schema validation failed", "details": ve.errors()})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/products/search")
async def product_search(request: ParsedRequest):
    query = request.item
    amazon_results = search_amazon(query)
    flipkart_results = search_flipkart(query)
    all_products = amazon_results + flipkart_results

    # Add match %
    for p in all_products:
        p["match_percent"] = compute_match(p, request)

    # Sort by match %
    all_products.sort(key=lambda x: x["match_percent"], reverse=True)
    return {"products": all_products[:5]}
