# CompliPilot AI Service

FastAPI-based AI service for CompliPilot.

This service provides AI-assisted compliance and evidence review for the CompliPilot platform.

It supports:

* Evidence metadata analysis
* Compliance evidence coverage review
* Missing evidence recommendations
* Structured JSON responses for backend consumption
* Gemini integration
* Rule-based fallback when Gemini is unavailable

## Tech Stack

* Python 3.12
* FastAPI
* Uvicorn
* Pydantic v2
* Pydantic Settings
* Google GenAI SDK
* Docker

## Main Features

* Analyze evidence metadata and linked compliance control context
* Estimate review risk and confidence
* Identify missing information
* Suggest next actions for evidence improvement
* Review compliance item evidence coverage
* Suggest missing evidence for audit readiness
* Support Gemini structured output
* Fall back to rule-based analysis when Gemini fails or is not configured

## Local Prerequisites

Install:

* Python 3.12
* Docker Desktop
* PowerShell or another terminal

## Project Structure

```txt
app/
  api/
    routes/
      evidence.py
      compliance.py
  core/
    config.py
  schemas/
    evidence_analysis.py
    compliance_suggestion.py
  services/
    evidence_analyzer.py
    compliance_suggester.py
    gemini_client.py
  main.py
```

## Setup

Create virtual environment:

```powershell
cd D:\GitHub\complipilot-ai-service

python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Create `.env` from `.env.example`:

```powershell
copy .env.example .env
```

Example `.env`:

```env
APP_NAME=CompliPilot AI Service
APP_ENV=local
APP_VERSION=0.1.0
API_PREFIX=/api/v1

CORS_ORIGINS=http://localhost:3000,http://localhost:3001,http://localhost:8081

AI_PROVIDER=rules
AI_FALLBACK_TO_RULES=true

GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.5-flash
```

To enable Gemini:

```env
AI_PROVIDER=gemini
GEMINI_API_KEY=your_real_gemini_api_key
AI_FALLBACK_TO_RULES=true
```

## Run Locally

```powershell
cd D:\GitHub\complipilot-ai-service

.venv\Scripts\activate

uvicorn app.main:app --reload --port 8000
```

Or explicitly:

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Useful URLs:

```txt
Swagger: http://localhost:8000/docs
Health:  http://localhost:8000/health
```

## Run with Docker

Build image:

```powershell
cd D:\GitHub\complipilot-ai-service

docker build -t complipilot-ai-service:local .
```

Run container:

```powershell
docker run --rm -p 8000:8000 `
  --env-file .env `
  --name complipilot-ai-service `
  complipilot-ai-service:local
```

Check health:

```powershell
curl.exe http://localhost:8000/health
```

## Run through Backend Docker Compose

The backend repository contains the local Docker Compose setup.

From the backend repository:

```powershell
cd D:\GitHub\complipilot-backend

docker compose up -d --build --remove-orphans
```

This can start:

```txt
PostgreSQL
MinIO
CompliPilot AI Service
```

Then check:

```powershell
curl.exe http://localhost:8000/health
```

## API Endpoints

### Health

```http
GET /health
```

### Evidence Analysis

```http
POST /api/v1/ai/evidence/analyze
```

This endpoint analyzes one evidence item using metadata and optional linked compliance requirement context.

Example request:

```json
{
  "organizationId": "org-1",
  "evidenceId": "ev-1",
  "title": "MFA configuration screenshot",
  "description": "Screenshot showing MFA enabled for administrator accounts.",
  "evidenceType": "SCREENSHOT",
  "sourceType": "FILE",
  "contentType": "image/png",
  "fileSizeBytes": 120000,
  "externalUrl": null,
  "linkedRequirementCode": "SEC-001",
  "linkedRequirementTitle": "Enable multi-factor authentication"
}
```

Example response:

```json
{
  "summary": "This evidence appears to support SEC-001 based on the available metadata and linked requirement context.",
  "riskLevel": "LOW",
  "confidence": 0.82,
  "findings": [
    "Evidence includes a clear title.",
    "Evidence is linked to a compliance requirement.",
    "File content type is available."
  ],
  "missingInformation": [
    "Confirm the screenshot includes date, system name, and visible MFA state."
  ],
  "suggestedActions": [
    "Verify that the screenshot shows the MFA setting and relevant user scope."
  ]
}
```

### Compliance Evidence Suggestion

```http
POST /api/v1/ai/compliance/suggest-evidence
```

This endpoint reviews a compliance item and its linked evidence, then suggests missing evidence and recommended next actions.

Example request:

```json
{
  "organizationId": "org-1",
  "complianceItemId": "item-1",
  "requirementCode": "SEC-001",
  "requirementTitle": "Enable multi-factor authentication",
  "requirementDescription": "Administrative accounts must use multi-factor authentication.",
  "complianceStatus": "IN_PROGRESS",
  "notes": "MFA setup is being reviewed.",
  "linkedEvidence": [
    {
      "evidenceId": "ev-1",
      "title": "MFA screenshot",
      "description": "Screenshot showing MFA enabled.",
      "evidenceType": "SCREENSHOT",
      "sourceType": "FILE",
      "contentType": "image/png",
      "externalUrl": null
    }
  ]
}
```

Example response:

```json
{
  "summary": "Requirement SEC-001 has partial evidence coverage based on the linked evidence.",
  "coverageLevel": "PARTIAL",
  "riskLevel": "MEDIUM",
  "confidence": 0.76,
  "existingEvidenceAssessment": [
    "MFA screenshot provides implementation evidence."
  ],
  "missingEvidence": [
    "Policy or procedure describing MFA requirements.",
    "Review evidence showing MFA is periodically checked."
  ],
  "suggestedActions": [
    "Attach the MFA policy or access control procedure.",
    "Add review or approval evidence with date and owner."
  ],
  "reviewerNote": "Use these suggestions as a review aid. A human reviewer should confirm evidence scope and freshness."
}
```

## AI Provider Modes

### Rule-based mode

```env
AI_PROVIDER=rules
```

Uses deterministic local logic.

No external API key is required.

This mode is useful for:

* Local development
* Offline testing
* Stable demo behavior
* Avoiding external API cost

### Gemini mode

```env
AI_PROVIDER=gemini
GEMINI_API_KEY=your_real_gemini_api_key
AI_FALLBACK_TO_RULES=true
```

Uses Gemini structured output.

If Gemini fails and fallback is enabled, the service returns rule-based output.

Fallback can happen when:

* `GEMINI_API_KEY` is missing
* Gemini quota is exhausted
* The external request fails
* Gemini returns invalid structured output
* Network connection is unavailable

If fallback should not happen, set:

```env
AI_FALLBACK_TO_RULES=false
```

## Backend Integration

The Spring Boot backend calls this AI service through:

```txt
http://localhost:8000
```

Backend local config:

```yml
app:
  ai:
    base-url: http://localhost:8000
```

If backend and AI service both run inside Docker Compose in the future, the backend should use:

```txt
http://ai-service:8000
```

Frontend should call the backend only.

The frontend should not call the AI service directly.

## Compile Check

```powershell
cd D:\GitHub\complipilot-ai-service

.venv\Scripts\activate

python -m compileall app
```

## Docker Build Check

```powershell
cd D:\GitHub\complipilot-ai-service

docker build -t complipilot-ai-service:local .
```

## Common Issues

### Port 8000 already in use

Stop existing container:

```powershell
docker stop complipilot-ai-service
```

Or stop local uvicorn terminal with `Ctrl + C`.

### Container name already in use

If Docker reports that `complipilot-ai-service` already exists:

```powershell
docker rm -f complipilot-ai-service
```

Then run the container again.

### Gemini does not seem active

Check `.env`:

```env
AI_PROVIDER=gemini
GEMINI_API_KEY=your_real_key
```

Restart the service after changing `.env`.

### Service falls back to rule-based analysis

This can happen when:

* `GEMINI_API_KEY` is missing
* Gemini quota is exhausted
* Gemini returns invalid structured output
* Network call fails

To disable fallback:

```env
AI_FALLBACK_TO_RULES=false
```

### Import error after adding dependencies

Reinstall requirements:

```powershell
cd D:\GitHub\complipilot-ai-service

.venv\Scripts\activate
pip install -r requirements.txt
```

## Useful Local URLs

```txt
AI Swagger: http://localhost:8000/docs
AI Health:  http://localhost:8000/health
```

## Recommended Commit Check

Before pushing AI service changes:

```powershell
cd D:\GitHub\complipilot-ai-service

.venv\Scripts\activate
python -m compileall app
```

Then commit:

```powershell
git status
git add .
git commit -m "docs: document AI service setup"
git push
```

## Related Repositories

Recommended local setup:

```txt
complipilot-backend      Spring Boot backend API and local Docker Compose
complipilot-frontend     Next.js frontend
complipilot-ai-service   FastAPI AI service
```
