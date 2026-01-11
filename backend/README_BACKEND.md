Backend quickstart (WSL2 / Ubuntu)

1) Create venv (recommended)
   python3 -m venv .venv
   source .venv/bin/activate

2) Install deps
   pip install -r backend/requirements.txt

3) Run with MOCK LLM (wiring test)
   export LLM_PROVIDER=mock
   uvicorn backend.main:app --reload --port 8000

4) Run with Ollama (free, local)
   - Install Ollama and pull a model, e.g.:
       ollama pull llama3.1:8b
   - Then:
       export LLM_PROVIDER=ollama
       export OLLAMA_MODEL=llama3.1:8b
       uvicorn backend.main:app --reload --port 8000

POST http://localhost:8000/analyze
Body:
{
  "strategy":"self_critique",
  "objective":"Allow VLAN10 to reach VLAN20",
  "config_text":"...paste config..."
}
