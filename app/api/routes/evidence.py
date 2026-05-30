from fastapi import APIRouter

from app.schemas.evidence_analysis import (
    EvidenceAnalysisRequest,
    EvidenceAnalysisResponse,
)
from app.services.evidence_analyzer import EvidenceAnalyzer

router = APIRouter(prefix="/ai/evidence", tags=["Evidence AI"])

analyzer = EvidenceAnalyzer()


@router.post("/analyze", response_model=EvidenceAnalysisResponse)
def analyze_evidence(
    request: EvidenceAnalysisRequest,
) -> EvidenceAnalysisResponse:
    return analyzer.analyze(request)