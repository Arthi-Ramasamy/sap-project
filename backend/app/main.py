from fastapi import FastAPI, HTTPException
from pydantic import ValidationError
from .schemas import ParseInput, ParsedRequest
from .prompts import build_parse_prompt
from .ollama_client import generate_json

app = FastAPI(title="Conversational Buying Assistant (Parser API)")

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

@app.post("/llm/parse", response_model=ParsedRequest)
async def parse_request(payload: ParseInput):
    prompt = build_parse_prompt(payload.text)
    try:
        raw = await generate_json(prompt)
        # Validate via Pydantic before returning
        parsed = ParsedRequest.model_validate(raw)
        return parsed
    except ValidationError as ve:
        raise HTTPException(status_code=422, detail={"error": "Schema validation failed", "details": ve.errors()})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
