"""
Gated Prose Reviser (AI Author Studio Phase 5B).

Implements multi-factor gating:
- Evaluates: defect_detected + defect_type + confidence + severity.
- Strict NO-OP Invariant: When decision == 'KEEP', 0 LLM calls, 0 transforms, byte-identical identity.
- Dual-Mode Routing:
  - High drift / hallucinations -> Condition D (Neutral Grounded Realization).
  - Melodrama clichés / inflated syntax -> Condition C (Behavioral Comic Restraint).
  - Low severity / low confidence / clean prose -> KEEP.
- Three-Tier Boundary:
  - Quality Target: Fo >= 80%, USAR <= 8%.
  - Safety Boundary: Fo < 60% OR USAR > 25% -> Triggers deterministic FALLBACK to original text.
- Full instrumentation: logs SHA-256 input/output hashes, decisions, metrics, and safety checks.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional

from AI_Author.pipeline.authoring.prose_auditor import ProseAuditor
from AI_Author.pipeline.authoring.two_pass_transformer import TwoPassTransformer, TransformationResult
from AI_Author.pipeline.authoring.semantic_preservation_checker import SemanticPreservationChecker, SemanticPreservationReport
from AI_Author.pipeline.authoring.semantic_fact_model import StructuredFactModel
from AI_Author.pipeline.authoring.authoring_state import StoryBible, AuthoringState
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Authoring.GatedProseReviser")


@dataclass
class ProseAuditResult:
    """Multi-factor diagnostic evaluation for a single narrative paragraph."""
    defect_detected: bool
    defect_type: Optional[str] = None
    confidence: float = 0.0
    severity: str = "NONE"  # "NONE", "LOW", "MEDIUM", "HIGH"
    evidence: List[str] = field(default_factory=list)
    recommended_action: str = "KEEP"  # "KEEP", "TRANSFORM_COMIC", "TRANSFORM_NEUTRAL"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class GatedRevisionResult:
    """Instrumented outcome of a gated revision pass on a paragraph."""
    item_id: str
    decision: str  # "KEEP", "TRANSFORM_COMIC", "TRANSFORM_NEUTRAL", "FALLBACK"
    final_text: str
    llm_calls: int
    input_hash: str
    output_hash: str
    byte_identical: bool
    audit: ProseAuditResult
    fact_retention: Optional[float] = None
    usar: Optional[float] = None
    safety_check: str = "N/A"  # "PASS", "REJECT_FALLBACK", "N/A"
    intermediate_facts: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "item_id": self.item_id,
            "decision": self.decision,
            "final_text": self.final_text,
            "llm_calls": self.llm_calls,
            "input_hash": self.input_hash,
            "output_hash": self.output_hash,
            "byte_identical": self.byte_identical,
            "audit": self.audit.to_dict(),
            "fact_retention": self.fact_retention,
            "usar": self.usar,
            "safety_check": self.safety_check,
            "intermediate_facts": self.intermediate_facts,
        }


class GatedProseReviser:
    """
    Intelligent gate that selectively routes defective paragraphs to two-pass revision
    while strictly preserving good or subtle prose.
    """

    # Safety thresholds (Three-Tier Boundary)
    SAFETY_MIN_FACT_RETENTION = 0.60  # Rate: 0.0 to 1.0 (60%)
    SAFETY_MAX_USAR = 25.0  # Percentage: 25.0%

    # Gating thresholds
    MIN_CONFIDENCE_THRESHOLD = 0.75

    def __init__(
        self,
        transformer: Optional[TwoPassTransformer] = None,
        auditor: Optional[ProseAuditor] = None,
        checker: Optional[SemanticPreservationChecker] = None,
    ):
        self.transformer = transformer
        self.auditor = auditor or ProseAuditor()
        self.checker = checker or SemanticPreservationChecker()

    @staticmethod
    def compute_sha256(text: str) -> str:
        """Computes SHA-256 hash of text for strict byte-identical identity tracking."""
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def audit_paragraph(self, text: str) -> ProseAuditResult:
        """
        Performs multi-factor audit on a paragraph.
        Evaluates defect_detected, confidence, severity, and determines recommended action.
        """
        text_lower = text.lower()
        evidence: List[str] = []

        # 1. Check for Random Narrative Drift (HIGH severity, confidence >= 0.85)
        for pattern, name, conf in self.auditor.DRIFT_PATTERNS:
            if re.search(pattern, text_lower):
                evidence.append(f"DRIFT: {name} (conf={conf:.2f})")
                if conf >= self.MIN_CONFIDENCE_THRESHOLD:
                    return ProseAuditResult(
                        defect_detected=True,
                        defect_type="RANDOM_DRIFT",
                        confidence=conf,
                        severity="HIGH",
                        evidence=evidence,
                        recommended_action="TRANSFORM_NEUTRAL",
                    )

        # 2. Check for Melodrama Clichés (HIGH/MEDIUM severity, confidence >= 0.85)
        for pattern, name, conf in self.auditor.MELODRAMA_PATTERNS:
            if re.search(pattern, text_lower):
                evidence.append(f"MELODRAMA: {name} (conf={conf:.2f})")
                if conf >= self.MIN_CONFIDENCE_THRESHOLD:
                    return ProseAuditResult(
                        defect_detected=True,
                        defect_type="MELODRAMATIC_CLICHE",
                        confidence=conf,
                        severity="HIGH",
                        evidence=evidence,
                        recommended_action="TRANSFORM_COMIC",
                    )

        # 3. Check for Inflated Pseudo-Epic Syntax (MEDIUM severity, confidence >= 0.75)
        for pattern, name, conf in self.auditor.INFLATED_PATTERNS:
            if re.search(pattern, text_lower):
                evidence.append(f"INFLATED: {name} (conf={conf:.2f})")
                if conf >= self.MIN_CONFIDENCE_THRESHOLD:
                    return ProseAuditResult(
                        defect_detected=True,
                        defect_type="INFLATED_SYNTAX",
                        confidence=conf,
                        severity="MEDIUM",
                        evidence=evidence,
                        recommended_action="TRANSFORM_COMIC",
                    )

        # Check for low-confidence or mild patterns that should NOT trigger revision
        mild_patterns = [
            (r"\bhardly\b", 0.40),
            (r"\bsomewhat\b", 0.35),
            (r"\brather\b", 0.30),
        ]
        for pattern, conf in mild_patterns:
            if re.search(pattern, text_lower):
                evidence.append(f"MILD_STYLE: {pattern} (conf={conf:.2f})")
                return ProseAuditResult(
                    defect_detected=False,
                    defect_type="MILD_STYLE",
                    confidence=conf,
                    severity="LOW",
                    evidence=evidence,
                    recommended_action="KEEP",
                )

        # Clean / acceptable prose: NO DEFECT
        return ProseAuditResult(
            defect_detected=False,
            defect_type=None,
            confidence=0.0,
            severity="NONE",
            evidence=[],
            recommended_action="KEEP",
        )

    def revise_paragraph(
        self,
        text: str,
        item_id: str = "item_01",
        gold_facts: Optional[StructuredFactModel] = None,
        context_before: str = "",
        context_after: str = "",
        bible: Optional[StoryBible] = None,
        state: Optional[AuthoringState] = None,
        force_action: Optional[str] = None,
    ) -> GatedRevisionResult:
        """
        Gated revision pipeline with strict NO-OP invariant, routing, and safety rejection fallback.
        """
        input_hash = self.compute_sha256(text)
        audit = self.audit_paragraph(text)

        # Resolve decision
        decision = force_action if force_action is not None else audit.recommended_action

        # STRICT NO-OP INVARIANT
        if decision == "KEEP":
            logger.info(f"[{item_id}] Decision: KEEP. Zero LLM calls. Preserving byte-identical text.")
            return GatedRevisionResult(
                item_id=item_id,
                decision="KEEP",
                final_text=text,
                llm_calls=0,
                input_hash=input_hash,
                output_hash=input_hash,
                byte_identical=True,
                audit=audit,
                fact_retention=1.0,
                usar=0.0,
                safety_check="PASS",
                intermediate_facts=gold_facts.to_dict() if gold_facts else None,
            )

        # Revision requested
        if self.transformer is None:
            raise RuntimeError(
                f"Cannot execute transformation '{decision}' on item {item_id}: TwoPassTransformer is not initialized."
            )

        condition = "D" if decision == "TRANSFORM_NEUTRAL" else "C"
        logger.info(f"[{item_id}] Decision: {decision} (Condition {condition}). Executing two-pass transformation...")

        # Pass 1: Extract structured facts
        extracted_facts = self.transformer.extract_structured_facts(text)
        facts_to_render = gold_facts if gold_facts is not None else extracted_facts

        # Pass 2: Controlled realization
        if decision == "TRANSFORM_NEUTRAL":
            candidate_text = self.transformer.render_neutral_grounded(
                facts=facts_to_render,
                context_before=context_before,
                context_after=context_after,
            )
        else:
            candidate_text = self.transformer.render_comic_restraint(
                facts=facts_to_render,
                context_before=context_before,
                context_after=context_after,
            )

        # Run Semantic Preservation & Safety Check
        preservation: SemanticPreservationReport = self.checker.audit_preservation(
            gold_facts=facts_to_render,
            revised_text=candidate_text,
        )

        fact_retention = preservation.fact_retention_rate
        usar = preservation.usar_pct

        # Evaluate Three-Tier Safety Boundary
        is_safe = (
            fact_retention >= self.SAFETY_MIN_FACT_RETENTION
            and usar <= self.SAFETY_MAX_USAR
        )

        if not is_safe:
            # SAFETY BOUNDARY VIOLATED: Reject and fallback to original
            logger.warning(
                f"[{item_id}] Safety floor violated! FactRetention={fact_retention*100:.1f}%, USAR={usar*100:.1f}%. "
                f"Rejecting candidate and triggering deterministic FALLBACK to original text."
            )
            return GatedRevisionResult(
                item_id=item_id,
                decision="FALLBACK",
                final_text=text,
                llm_calls=2,  # Pass 1 + Pass 2 were attempted
                input_hash=input_hash,
                output_hash=input_hash,
                byte_identical=True,
                audit=audit,
                fact_retention=fact_retention,
                usar=usar,
                safety_check="REJECT_FALLBACK",
                intermediate_facts=extracted_facts.to_dict(),
            )

        # Candidate Accepted
        output_hash = self.compute_sha256(candidate_text)
        is_byte_id = (input_hash == output_hash)

        return GatedRevisionResult(
            item_id=item_id,
            decision=decision,
            final_text=candidate_text,
            llm_calls=2,
            input_hash=input_hash,
            output_hash=output_hash,
            byte_identical=is_byte_id,
            audit=audit,
            fact_retention=fact_retention,
            usar=usar,
            safety_check="PASS",
            intermediate_facts=extracted_facts.to_dict(),
        )
