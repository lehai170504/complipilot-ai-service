from app.schemas.compliance_suggestion import (
    ComplianceEvidenceSuggestionRequest,
    ComplianceEvidenceSuggestionResponse,
    CoverageLevel,
    SuggestionRiskLevel,
)


class ComplianceEvidenceSuggester:
    def suggest(
        self,
        request: ComplianceEvidenceSuggestionRequest,
    ) -> ComplianceEvidenceSuggestionResponse:
        evidence_count = len(request.linked_evidence)

        existing_evidence_assessment: list[str] = []
        missing_evidence: list[str] = []
        suggested_actions: list[str] = []

        if evidence_count == 0:
            coverage_level = CoverageLevel.NONE
            existing_evidence_assessment.append(
                "No evidence is currently linked to this compliance requirement."
            )
            missing_evidence.extend(
                [
                    "Control policy or procedure describing the expected requirement.",
                    "Operational proof showing the control is implemented.",
                    "Review or approval evidence showing the control is maintained.",
                ]
            )
            suggested_actions.append(
                "Upload or link at least one evidence document that directly supports this requirement."
            )
        else:
            has_policy_like = False
            has_operational_like = False
            has_review_like = False

            for evidence in request.linked_evidence:
                title = evidence.title.lower()
                description = (evidence.description or "").lower()
                evidence_type = evidence.evidence_type.upper()

                existing_evidence_assessment.append(
                    f"{evidence.title} is linked as {evidence.evidence_type} evidence."
                )

                if evidence_type in {"POLICY", "PROCEDURE", "CONTRACT"} or any(
                    keyword in title or keyword in description
                    for keyword in ["policy", "procedure", "standard", "guideline"]
                ):
                    has_policy_like = True

                if evidence_type in {"SCREENSHOT", "REPORT", "CERTIFICATE"} or any(
                    keyword in title or keyword in description
                    for keyword in ["screenshot", "report", "enabled", "configuration", "log"]
                ):
                    has_operational_like = True

                if any(
                    keyword in title or keyword in description
                    for keyword in ["review", "approval", "approved", "attestation", "audit"]
                ):
                    has_review_like = True

            if not has_policy_like:
                missing_evidence.append(
                    "Policy or procedure evidence explaining the control requirement."
                )

            if not has_operational_like:
                missing_evidence.append(
                    "Operational evidence proving the control is implemented."
                )

            if not has_review_like:
                missing_evidence.append(
                    "Review, approval, or audit evidence proving the control is periodically assessed."
                )

            if len(missing_evidence) == 0:
                coverage_level = CoverageLevel.STRONG
            elif len(missing_evidence) == 1:
                coverage_level = CoverageLevel.PARTIAL
            else:
                coverage_level = CoverageLevel.WEAK

            suggested_actions.extend(
                self._build_actions(missing_evidence)
            )

        risk_level = self._risk_from_coverage(coverage_level)
        confidence = self._confidence_from_evidence_count(evidence_count, coverage_level)

        summary = (
            f"Requirement {request.requirement_code} has {coverage_level.value.lower()} "
            f"evidence coverage based on {evidence_count} linked evidence item(s)."
        )

        reviewer_note = (
            "Use these suggestions as a review aid. A human reviewer should confirm "
            "that the evidence is current, scoped correctly, and sufficient for the audit objective."
        )

        return ComplianceEvidenceSuggestionResponse(
            summary=summary,
            coverageLevel=coverage_level,
            riskLevel=risk_level,
            confidence=confidence,
            existingEvidenceAssessment=existing_evidence_assessment,
            missingEvidence=missing_evidence,
            suggestedActions=self._deduplicate(suggested_actions),
            reviewerNote=reviewer_note,
        )

    def _build_actions(self, missing_evidence: list[str]) -> list[str]:
        actions: list[str] = []

        for item in missing_evidence:
            lower = item.lower()

            if "policy" in lower or "procedure" in lower:
                actions.append(
                    "Attach the relevant policy, procedure, or standard document."
                )

            if "operational" in lower or "implemented" in lower:
                actions.append(
                    "Upload a screenshot, system export, or report showing the control is active."
                )

            if "review" in lower or "approval" in lower or "audit" in lower:
                actions.append(
                    "Add evidence of review, approval, or audit sign-off with date and owner."
                )

        if not actions:
            actions.append("Add clearer evidence descriptions and link them to this requirement.")

        return actions

    def _risk_from_coverage(self, coverage_level: CoverageLevel) -> SuggestionRiskLevel:
        if coverage_level == CoverageLevel.NONE:
            return SuggestionRiskLevel.HIGH

        if coverage_level == CoverageLevel.WEAK:
            return SuggestionRiskLevel.MEDIUM

        if coverage_level == CoverageLevel.PARTIAL:
            return SuggestionRiskLevel.MEDIUM

        return SuggestionRiskLevel.LOW

    def _confidence_from_evidence_count(
        self,
        evidence_count: int,
        coverage_level: CoverageLevel,
    ) -> float:
        if evidence_count == 0:
            return 0.55

        if coverage_level == CoverageLevel.STRONG:
            return 0.85

        if coverage_level == CoverageLevel.PARTIAL:
            return 0.75

        return 0.65

    def _deduplicate(self, items: list[str]) -> list[str]:
        seen: set[str] = set()
        result: list[str] = []

        for item in items:
            if item not in seen:
                seen.add(item)
                result.append(item)

        return result