"""
Live Canon & Three-Way Controlled Emergence Gate (AI Author Studio Phase 8).

Implements controlled emergence allowing the AI to surprise itself safely:
- KEEP: Immediately promotes candidate into live canon and updates future blueprints.
- DEFER: Stores discovery as latent candidate without immediate canon commitment.
- REJECT: Discards contradictory or disruptive mutations.
"""

from __future__ import annotations

from enum import Enum
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional

from AI_Author.pipeline.authoring.authoring_state import StoryBible
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Authoring.LiveCanon")


class EmergenceGateDecision(str, Enum):
    KEEP = "KEEP"       # Promoted immediately into live canon
    DEFER = "DEFER"     # Stored as latent candidate for future consideration
    REJECT = "REJECT"   # Discarded due to contradiction or low dramatic value


@dataclass
class EmergenceCandidate:
    """An unexpected narrative twist, prop, or relationship discovered during generation."""
    candidate_id: str
    source_chapter: int
    discovered_element: str
    category: str  # "prop", "lore", "character_relationship", "comic_twist"
    rationale: str
    dramatic_value_score: float  # 1 to 10 scale
    contradiction_risk: float    # 0.0 (zero risk) to 1.0 (fatal contradiction)
    decision: Optional[EmergenceGateDecision] = None
    status_note: str = ""

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        if self.decision:
            data["decision"] = self.decision.value
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> EmergenceCandidate:
        dec_raw = data.pop("decision", None)
        dec = EmergenceGateDecision(dec_raw) if dec_raw else None
        return cls(decision=dec, **data)


class LiveCanonManager:
    """Manages the evolution of canon across the novel under three-way gate governance."""

    def __init__(self):
        self.active_canon_elements: Dict[str, EmergenceCandidate] = {}
        self.latent_candidates: List[EmergenceCandidate] = []
        self.rejected_elements: List[EmergenceCandidate] = []

    def evaluate_emergence(
        self,
        candidate: EmergenceCandidate,
        story_bible: StoryBible,
    ) -> EmergenceGateDecision:
        """Applies the three-way gate decision to an emergent discovery."""
        # Hard contradiction check
        if candidate.contradiction_risk >= 0.5 or candidate.dramatic_value_score < 5.0:
            candidate.decision = EmergenceGateDecision.REJECT
            candidate.status_note = f"Rejected: Contradiction risk ({candidate.contradiction_risk}) too high or value ({candidate.dramatic_value_score}) insufficient."
            self.rejected_elements.append(candidate)
            logger.info(f"[Live Canon Gate] REJECT {candidate.candidate_id}: {candidate.discovered_element[:40]}...")
            return EmergenceGateDecision.REJECT

        # High dramatic value + low contradiction -> KEEP
        if candidate.dramatic_value_score >= 7.5 and candidate.contradiction_risk < 0.2:
            candidate.decision = EmergenceGateDecision.KEEP
            candidate.status_note = "Accepted into active live canon."
            self.active_canon_elements[candidate.candidate_id] = candidate
            logger.info(f"[Live Canon Gate] KEEP {candidate.candidate_id}: {candidate.discovered_element[:40]}...")
            return EmergenceGateDecision.KEEP

        # Moderate value with potential downstream friction -> DEFER
        if candidate.dramatic_value_score >= 6.0:
            candidate.decision = EmergenceGateDecision.DEFER
            candidate.status_note = "Deferred to latent candidate registry."
            self.latent_candidates.append(candidate)
            logger.info(f"[Live Canon Gate] DEFER {candidate.candidate_id}: {candidate.discovered_element[:40]}...")
            return EmergenceGateDecision.DEFER

        candidate.decision = EmergenceGateDecision.REJECT
        self.rejected_elements.append(candidate)
        return EmergenceGateDecision.REJECT

    def promote_deferred_candidate(self, candidate_id: str, story_bible: StoryBible) -> bool:
        """Promotes a previously deferred candidate into active live canon."""
        for idx, cand in enumerate(self.latent_candidates):
            if cand.candidate_id == candidate_id:
                cand.decision = EmergenceGateDecision.KEEP
                cand.status_note = "Promoted from deferred to active canon."
                self.active_canon_elements[candidate_id] = cand
                self.latent_candidates.pop(idx)
                logger.info(f"[Live Canon Gate] Promoted deferred candidate {candidate_id} to canon.")
                return True
        return False

    def evaluate_emergent_fact(
        self,
        candidate: EmergenceCandidate,
        current_bible: StoryBible,
        invariant_checker: Optional[Any] = None,
    ) -> EmergenceGateDecision:
        """Convenience method for evaluating an emergent discovery against current bible."""
        return self.evaluate_emergence(candidate=candidate, story_bible=current_bible)

    def get_canon_summary(self) -> Dict[str, Any]:
        """Returns summary counts of the three-way emergence gate."""
        return {
            "active_canon": len(self.active_canon_elements),
            "deferred_latent": len(self.latent_candidates),
            "rejected": len(self.rejected_elements),
            "total_facts": len(self.active_canon_elements) + len(self.latent_candidates),
        }

    def get_live_canon_prompt_context(self) -> str:
        """Formats active live canon discoveries into a high-signal prompt slice."""
        if not self.active_canon_elements:
            return ""
        lines = ["=== ACTIVE LIVE CANON DISCOVERIES ==="]
        for cid, cand in self.active_canon_elements.items():
            lines.append(f"• [Ch {cand.source_chapter} {cand.category.upper()}]: {cand.discovered_element}")
        return "\n".join(lines)


# Convenient Aliases for architectural flexibility
CanonFact = EmergenceCandidate
CanonDecision = EmergenceGateDecision

