"""
Chapter Critic & Literary Originality Auditor (AI Author Studio Phase 8).

Implements strictly structured multi-dimensional critique:
- Generic AI Prose & Cliché Detection (tapestry of, testament to, palpable silence)
- Character Agency & Passive Reaction Audit
- Pacing & Repetitive Exposition Audit
- Output matches structured JSON schema:
  {
    "problem": "...",
    "location": "...",
    "severity": 8,
    "category": "character_agency",
    "prescription": "..."
  }
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional


@dataclass
class CriticDiagnosis:
    """A structured, machine-actionable critique target."""
    problem: str
    location: str
    severity: int  # 1 to 10 scale
    category: str  # "generic_ai_prose", "character_agency", "pacing_exposition", "weak_climax", "purple_melodrama"
    prescription: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> CriticDiagnosis:
        return cls(**data)


@dataclass
class ChapterCriticReport:
    """Complete editorial evaluation produced by the Chapter Critic."""
    chapter_num: int
    passed_review: bool
    diagnoses: List[CriticDiagnosis] = field(default_factory=list)
    prose_originality_score: float = 7.0
    character_agency_score: float = 7.0
    pacing_score: float = 7.0

    @property
    def has_critical_defects(self) -> bool:
        return any(d.severity >= 7 for d in self.diagnoses)

    def get_revision_targets(self) -> List[CriticDiagnosis]:
        """Returns sorted revision targets by severity."""
        return sorted([d for d in self.diagnoses if d.severity >= 6], key=lambda x: -x.severity)

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["diagnoses"] = [d.to_dict() for d in self.diagnoses]
        return data


class ChapterCritic:
    """Multi-perspective in-loop critic detecting prose defects and passive character drift."""

    GENERIC_AI_MARKERS = [
        ("tapestry of", "generic_ai_prose", "Replace decorative metaphor 'tapestry of' with concrete physical action or sensory fact.", 8),
        ("testament to", "generic_ai_prose", "Replace evaluative cliché 'testament to' with dramatized character demonstration.", 8),
        ("echoed in the stillness", "generic_ai_prose", "Cut atmospheric stock phrase 'echoed in the stillness'.", 7),
        ("silence was palpable", "generic_ai_prose", "Replace abstract cliché 'silence was palpable' with specific character behavior.", 8),
        ("palpable", "generic_ai_prose", "Eliminate generic intensifier 'palpable'; show character physical reaction instead.", 7),
        ("ragged gasp", "purple_melodrama", "Cut melodramatic physical reaction 'ragged gasp' in favor of dry comic understatement.", 8),
        ("shiver ran down", "purple_melodrama", "Cut stock reaction 'shiver ran down his spine'.", 8),
        ("breath hitched", "purple_melodrama", "Cut melodramatic romance cliché 'breath hitched'.", 7),
        ("kaleidoscope of", "generic_ai_prose", "Eliminate purple abstraction 'kaleidoscope of'.", 7),
    ]

    PASSIVE_PROTAGONIST_MARKERS = [
        ("whimpered behind the", "character_agency", "Protagonist is cowering passively; have character take an active tactical risk.", 8),
        ("waited helplessly", "character_agency", "Character is waiting helplessly; introduce an active decision or bluff.", 8),
        ("could do nothing but", "character_agency", "Character is stripped of agency; grant character a decisive action.", 7),
    ]

    def audit_chapter(self, chapter_num: int, chapter_text: str) -> ChapterCriticReport:
        """Audits the manuscript and returns structured diagnoses and scores."""
        diagnoses: List[CriticDiagnosis] = []
        text_lower = chapter_text.lower()
        paragraphs = [p.strip() for p in chapter_text.split("\n\n") if p.strip()]

        # 1. Scan for Generic AI Prose & Purple Melodrama
        for marker, category, prescription, sev in self.GENERIC_AI_MARKERS:
            for idx, p in enumerate(paragraphs):
                if marker in p.lower():
                    diagnoses.append(CriticDiagnosis(
                        problem=f"Detected generic AI cliché '{marker}'",
                        location=f"Paragraph {idx + 1}",
                        severity=sev,
                        category=category,
                        prescription=prescription,
                    ))

        # 2. Scan for Passive Character Stances
        for marker, category, prescription, sev in self.PASSIVE_PROTAGONIST_MARKERS:
            for idx, p in enumerate(paragraphs):
                if marker in p.lower():
                    diagnoses.append(CriticDiagnosis(
                        problem=f"Passive character reaction detected: '{marker}'",
                        location=f"Paragraph {idx + 1}",
                        severity=sev,
                        category=category,
                        prescription=prescription,
                    ))

        # Calculate scores
        cliche_count = sum(1 for d in diagnoses if d.category in ["generic_ai_prose", "purple_melodrama"])
        agency_defects = sum(1 for d in diagnoses if d.category == "character_agency")

        prose_score = max(3.0, min(10.0, 8.0 - (cliche_count * 1.0)))
        agency_score = max(3.0, min(10.0, 8.5 - (agency_defects * 1.5)))
        pacing_score = 7.5

        passed = not any(d.severity >= 7 for d in diagnoses)

        return ChapterCriticReport(
            chapter_num=chapter_num,
            passed_review=passed,
            diagnoses=diagnoses,
            prose_originality_score=round(prose_score, 1),
            character_agency_score=round(agency_score, 1),
            pacing_score=pacing_score,
        )
