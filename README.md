# CompliPilot AI Service

Python FastAPI service for AI-assisted compliance and evidence analysis.

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000