"""
Constrained Revision Brief Schemas (AI Author Studio Phase 5A).

Provides strongly typed, prioritized contracts directing surgical prose revisions:
- Identifies exact defect, severity, and diagnostic confidence.
- Sets inviolable character voice and plot invariants.
- Enforces strict negative constraints to prevent hallucination and drift.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional

CANONICAL_DEFECT_TYPES = [
    "MELODRAMATIC_CLICHE",
    "RANDOM_DRIFT",
    "INFLATED_SYNTAX",
    "REPETITIVE_ECHO",
    "RHYTHM_COLLAPSE",
    "VOICE_INCONSISTENCY",
]

SEVERITY_LEVELS = ["HIGH", "MEDIUM", "LOW"]


@dataclass
class RevisionBrief:
    """Explicit, constrained contract for a targeted paragraph revision."""
    brief_id: str
    defect_type: str
    severity: str  # "HIGH", "MEDIUM", "LOW"
    diagnostic_confidence: float  # 0.0 to 1.0
    target_type: str  # "NARRATION" or "DIALOGUE"
    location_id: str  # e.g. "scene_1_para_2"
    original_passage: str
    stylistic_directive: str
    character_filter: str = ""
    preserve_invariants: List[str] = field(default_factory=list)
    negative_constraints: List[str] = field(default_factory=list)

    def __post_init__(self):
        if self.defect_type not in CANONICAL_DEFECT_TYPES:
            raise ValueError(
                f"defect_type '{self.defect_type}' must be one of {CANONICAL_DEFECT_TYPES}"
            )
        if self.severity not in SEVERITY_LEVELS:
            raise ValueError(f"severity '{self.severity}' must be one of {SEVERITY_LEVELS}")
        if not (0.0 <= self.diagnostic_confidence <= 1.0):
            raise ValueError(f"diagnostic_confidence must be between 0.0 and 1.0, got {self.diagnostic_confidence}")

    def to_prompt_block(self) -> str:
        """Formats the brief as a structured prompt for the model."""
        lines = [
            "=== CONSTRAINED REVISION BRIEF ===",
            f"• Defect: {self.defect_type} (Severity: {self.severity}, Confidence: {self.diagnostic_confidence:.2f})",
            f"• Target: {self.target_type} at [{self.location_id}]",
            f"• Stylistic Directive: {self.stylistic_directive}",
        ]
        if self.character_filter:
            lines.append(f"• Character Comic Sensibility: {self.character_filter}")
        if self.preserve_invariants:
            lines.append(f"• MANDATORY INVARIANTS TO PRESERVE: {'; '.join(self.preserve_invariants)}")
        if self.negative_constraints:
            lines.append(f"• STRICT PROHIBITIONS: {'; '.join(self.negative_constraints)}")
        lines.append("===================================")
        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> RevisionBrief:
        return cls(**data)
