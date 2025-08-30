# Backend (FastAPI + Ollama/Mistral)

## Prereqs
- Python 3.11+
- Ollama running locally at http://localhost:11434 and model `mistral` pulled.

## Setup
```bash
cd backend
python -m venv .venv
# Windows:
. .venv/Scripts/activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
