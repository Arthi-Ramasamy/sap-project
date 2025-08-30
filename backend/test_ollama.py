import asyncio
from app.prompts import build_parse_prompt
from app.ollama_client import generate_json

async def main():
    prompt = "Return ONLY valid JSON: {\"item\": \"chair\", \"quantity\": 1}"
    result = await generate_json(prompt)
    print(result)

if __name__ == "__main__":
    asyncio.run(main())
