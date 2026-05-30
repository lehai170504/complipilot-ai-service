from fastapi import APIRouter

from app.schemas.compliance_suggestion import (
    ComplianceEvidenceSuggestionRequest,
    ComplianceEvidenceSuggestionResponse,
)
from app.services.compliance_suggester import ComplianceEvidenceSuggester

router = APIRouter(prefix="/ai/compliance", tags=["Compliance AI"])

suggester = ComplianceEvidenceSuggester()


@router.post("/suggest-evidence", response_model=ComplianceEvidenceSuggestionResponse)
def suggest_evidence(
    request: ComplianceEvidenceSuggestionRequest,
) -> ComplianceEvidenceSuggestionResponse:
    return suggester.suggest(request)