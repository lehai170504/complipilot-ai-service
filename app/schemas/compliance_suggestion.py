from enum import Enum
from pydantic import BaseModel, Field


class CoverageLevel(str, Enum):
    NONE = "NONE"
    WEAK = "WEAK"
    PARTIAL = "PARTIAL"
    STRONG = "STRONG"


class SuggestionRiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class LinkedEvidenceItem(BaseModel):
    evidence_id: str = Field(..., alias="evidenceId")
    title: str
    description: str | None = None
    evidence_type: str = Field(..., alias="evidenceType")
    source_type: str = Field(..., alias="sourceType")
    content_type: str | None = Field(default=None, alias="contentType")
    external_url: str | None = Field(default=None, alias="externalUrl")

    class Config:
        populate_by_name = True


class ComplianceEvidenceSuggestionRequest(BaseModel):
    organization_id: str = Field(..., alias="organizationId")
    compliance_item_id: str = Field(..., alias="complianceItemId")

    requirement_code: str = Field(..., alias="requirementCode")
    requirement_title: str = Field(..., alias="requirementTitle")
    requirement_description: str | None = Field(default=None, alias="requirementDescription")
    compliance_status: str = Field(..., alias="complianceStatus")
    notes: str | None = None

    linked_evidence: list[LinkedEvidenceItem] = Field(default_factory=list, alias="linkedEvidence")

    class Config:
        populate_by_name = True


class ComplianceEvidenceSuggestionResponse(BaseModel):
    summary: str
    coverage_level: CoverageLevel = Field(..., alias="coverageLevel")
    risk_level: SuggestionRiskLevel = Field(..., alias="riskLevel")
    confidence: float = Field(..., ge=0, le=1)

    existing_evidence_assessment: list[str] = Field(..., alias="existingEvidenceAssessment")
    missing_evidence: list[str] = Field(..., alias="missingEvidence")
    suggested_actions: list[str] = Field(..., alias="suggestedActions")
    reviewer_note: str = Field(..., alias="reviewerNote")

    class Config:
        populate_by_name = True