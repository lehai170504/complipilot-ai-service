from enum import Enum
from pydantic import BaseModel, Field


class EvidenceType(str, Enum):
    POLICY = "POLICY"
    PROCEDURE = "PROCEDURE"
    SCREENSHOT = "SCREENSHOT"
    REPORT = "REPORT"
    CONTRACT = "CONTRACT"
    CERTIFICATE = "CERTIFICATE"
    AUDIT_NOTE = "AUDIT_NOTE"
    OTHER = "OTHER"


class EvidenceSourceType(str, Enum):
    FILE = "FILE"
    URL = "URL"
    TEXT_NOTE = "TEXT_NOTE"


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class EvidenceAnalysisRequest(BaseModel):
    organization_id: str = Field(..., alias="organizationId")
    evidence_id: str = Field(..., alias="evidenceId")

    title: str
    description: str | None = None
    evidence_type: EvidenceType = Field(..., alias="evidenceType")
    source_type: EvidenceSourceType = Field(..., alias="sourceType")

    content_type: str | None = Field(default=None, alias="contentType")
    file_size_bytes: int | None = Field(default=None, alias="fileSizeBytes")
    external_url: str | None = Field(default=None, alias="externalUrl")

    linked_requirement_code: str | None = Field(
        default=None,
        alias="linkedRequirementCode",
    )
    linked_requirement_title: str | None = Field(
        default=None,
        alias="linkedRequirementTitle",
    )

    class Config:
        populate_by_name = True


class EvidenceAnalysisResponse(BaseModel):
    summary: str
    risk_level: RiskLevel = Field(..., alias="riskLevel")
    confidence: float = Field(..., ge=0, le=1)
    findings: list[str]
    missing_information: list[str] = Field(..., alias="missingInformation")
    suggested_actions: list[str] = Field(..., alias="suggestedActions")

    class Config:
        populate_by_name = True