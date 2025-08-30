import os
import json
import httpx

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")

async def generate_json(prompt: str) -> dict:
    url = f"{OLLAMA_URL}/api/generate"
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "format": "json",
        "stream": False,
        "options": {"temperature": 0.2}
    }
    print("DEBUG sending to Ollama:", payload)   # 👈 new
    async with httpx.AsyncClient(timeout=300) as client:   # ⬆ bump timeout
        r = await client.post(url, json=payload)
        r.raise_for_status()
        data = r.json()
        print("DEBUG raw Ollama response:", data)   # 👈 new
        return json.loads(data["response"])
