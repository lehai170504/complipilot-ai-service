from app.core.config import get_settings
from app.schemas.evidence_analysis import (
    EvidenceAnalysisRequest,
    EvidenceAnalysisResponse,
    EvidenceSourceType,
    EvidenceType,
    RiskLevel,
)
from app.services.gemini_client import GeminiClient


class EvidenceAnalyzer:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.gemini_client: GeminiClient | None = None

        if self.settings.ai_provider.lower() == "gemini":
            self.gemini_client = GeminiClient(self.settings)

    def analyze(self, request: EvidenceAnalysisRequest) -> EvidenceAnalysisResponse:
        if self.gemini_client is not None:
            try:
                return self._analyze_with_gemini(request)
            except Exception:
                if not self.settings.ai_fallback_to_rules:
                    raise

        return self._analyze_with_rules(request)

    def _analyze_with_gemini(
        self,
        request: EvidenceAnalysisRequest,
    ) -> EvidenceAnalysisResponse:
        prompt = f"""
You are an AI compliance evidence reviewer for CompliPilot.

Analyze the evidence metadata below and return a strict JSON object matching the response schema.

Rules:
- Be practical and audit-focused.
- Do not invent facts not present in the metadata.
- If evidence is not linked to a requirement, mention that as missing information.
- If linked to a requirement, evaluate whether the evidence appears to support it.
- Keep findings and suggested actions concise.
- Confidence must be between 0 and 1.
- riskLevel must be one of LOW, MEDIUM, HIGH, CRITICAL.

Evidence:
organizationId: {request.organization_id}
evidenceId: {request.evidence_id}
title: {request.title}
description: {request.description}
evidenceType: {request.evidence_type}
sourceType: {request.source_type}
contentType: {request.content_type}
fileSizeBytes: {request.file_size_bytes}
externalUrl: {request.external_url}
linkedRequirementCode: {request.linked_requirement_code}
linkedRequirementTitle: {request.linked_requirement_title}
"""

        parsed = self.gemini_client.generate_structured(
            prompt=prompt,
            response_schema=EvidenceAnalysisResponse,
        )

        return parsed

    def _analyze_with_rules(self, request: EvidenceAnalysisRequest) -> EvidenceAnalysisResponse:
        findings: list[str] = []
        missing_information: list[str] = []
        suggested_actions: list[str] = []

        title = request.title.strip()
        description = (request.description or "").strip()

        if title:
            findings.append("Evidence has a clear title.")
        else:
            missing_information.append("Evidence title is missing.")

        if description:
            findings.append("Evidence includes a description for reviewer context.")
        else:
            missing_information.append("Evidence description is missing or too short.")
            suggested_actions.append(
                "Add a short description explaining what the evidence proves."
            )

        if request.linked_requirement_code and request.linked_requirement_title:
            findings.append(
                f"Evidence is linked to requirement {request.linked_requirement_code}."
            )
        else:
            missing_information.append("Evidence is not linked to a compliance requirement.")
            suggested_actions.append(
                "Link this evidence to the relevant compliance control."
            )

        if request.source_type == EvidenceSourceType.FILE:
            findings.extend(self._analyze_file_source(request))
        elif request.source_type == EvidenceSourceType.URL:
            findings.extend(self._analyze_url_source(request))
        else:
            findings.append("Evidence source is stored as a text note.")

        if request.evidence_type == EvidenceType.SCREENSHOT:
            suggested_actions.append(
                "Confirm the screenshot includes date, system name, and visible control state."
            )
        elif request.evidence_type == EvidenceType.POLICY:
            suggested_actions.append(
                "Confirm the policy includes owner, approval date, and review cadence."
            )
        elif request.evidence_type == EvidenceType.REPORT:
            suggested_actions.append(
                "Confirm the report has generation date and scope."
            )

        risk_level = self._estimate_risk(
            missing_count=len(missing_information),
            request=request,
        )

        confidence = self._estimate_confidence(
            findings_count=len(findings),
            missing_count=len(missing_information),
        )

        summary = self._build_summary(request, risk_level)

        return EvidenceAnalysisResponse(
            summary=summary,
            riskLevel=risk_level,
            confidence=confidence,
            findings=findings,
            missingInformation=missing_information,
            suggestedActions=self._deduplicate(suggested_actions),
        )

    def _analyze_file_source(self, request: EvidenceAnalysisRequest) -> list[str]:
        findings: list[str] = []

        if request.content_type:
            findings.append(f"File content type is {request.content_type}.")
        else:
            findings.append("File evidence exists, but content type was not provided.")

        if request.file_size_bytes:
            findings.append("File size metadata is available.")
        else:
            findings.append("File size metadata is not available.")

        return findings

    def _analyze_url_source(self, request: EvidenceAnalysisRequest) -> list[str]:
        if request.external_url:
            return ["External URL evidence is available for reviewer access."]

        return ["Evidence source is URL, but external URL is missing."]

    def _estimate_risk(
        self,
        missing_count: int,
        request: EvidenceAnalysisRequest,
    ) -> RiskLevel:
        if missing_count >= 3:
            return RiskLevel.HIGH

        if missing_count >= 1:
            return RiskLevel.MEDIUM

        if request.evidence_type in {EvidenceType.POLICY, EvidenceType.CERTIFICATE}:
            return RiskLevel.LOW

        return RiskLevel.LOW

    def _estimate_confidence(self, findings_count: int, missing_count: int) -> float:
        total = findings_count + missing_count

        if total == 0:
            return 0.5

        score = findings_count / total
        return round(max(0.35, min(score, 0.95)), 2)

    def _build_summary(
        self,
        request: EvidenceAnalysisRequest,
        risk_level: RiskLevel,
    ) -> str:
        requirement = request.linked_requirement_code or "an unlinked requirement"

        return (
            f"This evidence appears to support {requirement}. "
            f"The current estimated review risk is {risk_level.value.lower()} "
            "based on available metadata, linkage, and reviewer context."
        )

    def _deduplicate(self, items: list[str]) -> list[str]:
        seen: set[str] = set()
        result: list[str] = []

        for item in items:
            if item not in seen:
                seen.add(item)
                result.append(item)

        return result