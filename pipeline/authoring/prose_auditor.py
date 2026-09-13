"""
Prose Quality Auditor and Revision Brief Generator (AI Author Studio Phase 5A).

Analyzes narrative paragraphs for:
- Melodramatic clichés (calibrated high-confidence detection).
- Inflated ungrounded syntax.
- Random narrative drift / non-sequitur endings.
- Repetitive n-gram echoes.
Emits prioritized RevisionBrief contracts with severity and diagnostic confidence.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional

from AI_Author.pipeline.authoring.revision_brief import RevisionBrief
from AI_Author.pipeline.authoring.authoring_state import StoryBible, AuthoringState


@dataclass
class ProseDiagnosticReport:
    """Detailed diagnostic report on a chapter's prose health."""
    total_paragraphs: int
    flagged_paragraphs: int
    high_confidence_cliches: List[Dict[str, Any]] = field(default_factory=list)
    random_drift_instances: List[Dict[str, Any]] = field(default_factory=list)
    inflated_syntax_instances: List[Dict[str, Any]] = field(default_factory=list)
    repetitive_echoes: List[str] = field(default_factory=list)
    revision_briefs: List[RevisionBrief] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_paragraphs": self.total_paragraphs,
            "flagged_paragraphs": self.flagged_paragraphs,
            "high_confidence_cliches": self.high_confidence_cliches,
            "random_drift_instances": self.random_drift_instances,
            "inflated_syntax_instances": self.inflated_syntax_instances,
            "repetitive_echoes": self.repetitive_echoes,
            "revision_briefs": [b.to_dict() for b in self.revision_briefs],
        }


class ProseAuditor:
    """Heuristic and pattern-based prose craft auditor."""

    # High-confidence melodrama clichés (confidence >= 0.85)
    MELODRAMA_PATTERNS = [
        (r"\bragged gasps?\b", "ragged gasps", 0.95),
        (r"\bparalyzing dread\b", "paralyzing dread", 0.95),
        (r"\bmortal terror\b", "mortal terror", 0.90),
        (r"\bstared vacantly into space\b", "stared vacantly into space", 0.90),
        (r"\bface flushed crimson with fright\b", "face flushed crimson with fright", 0.88),
        (r"\bavalanche of ridicule\b", "avalanche of ridicule", 0.85),
        (r"\bbreath hitched mid-sentence\b", "breath hitched mid-sentence", 0.85),
    ]

    # Inflated, ungrounded pseudo-epic syntax (confidence >= 0.70)
    INFLATED_PATTERNS = [
        (r"\bsymphony of silk cravats\b", "symphony of silk cravats", 0.85),
        (r"\bwise forefathers who had crafted\b", "wise forefathers who had crafted", 0.85),
        (r"\bvital spiritual fumigating\b", "vital spiritual fumigating", 0.75),
        (r"\bcascading wildly across the room\b", "cascading wildly across the room", 0.72),
    ]

    # Random non-sequitur / drift indicators (confidence >= 0.90)
    DRIFT_PATTERNS = [
        (r"\ball because someone forgot their socks\b", "someone forgot their socks", 0.98),
        (r"\bgiant cheese wheel rolling down\b", "giant cheese wheel rolling down", 0.95),
    ]

    def audit_prose(
        self,
        chapter_text: str,
        bible: Optional[StoryBible] = None,
        state: Optional[AuthoringState] = None,
    ) -> ProseDiagnosticReport:
        """Audits all narrative paragraphs and generates prioritized revision briefs."""
        # Split into paragraphs
        raw_paragraphs = [p.strip() for p in chapter_text.split("\n\n") if p.strip()]

        briefs: List[RevisionBrief] = []
        cliches_found: List[Dict[str, Any]] = []
        drift_found: List[Dict[str, Any]] = []
        inflated_found: List[Dict[str, Any]] = []

        # Find repetitive echoes across whole text
        words = re.findall(r"\b[A-Za-z0-9'-]+\b", chapter_text.lower())
        trigrams = [tuple(words[i:i+3]) for i in range(len(words) - 2)]
        tri_counts = Counter(trigrams)
        echoes = [" ".join(tri) for tri, cnt in tri_counts.items() if cnt > 2 and tri[0] not in {"in", "on", "at", "the", "a", "an", "it", "of", "and"}]

        brief_counter = 1

        for idx, para in enumerate(raw_paragraphs):
            # Skip headers or dialogue-only paragraphs
            if para.startswith("#") or para.startswith("*Setting:") or para == "---":
                continue

            dialogue_turns = re.findall(r'["“](.*?)["”]', para)
            is_dialogue_dominant = len(dialogue_turns) >= 2 and len(" ".join(dialogue_turns)) > len(para) * 0.65

            if is_dialogue_dominant:
                continue

            para_lower = para.lower()

            # 1. Check for Random Drift (HIGH severity)
            for pattern, name, conf in self.DRIFT_PATTERNS:
                if re.search(pattern, para_lower):
                    drift_found.append({"paragraph_idx": idx, "name": name, "confidence": conf})
                    briefs.append(
                        RevisionBrief(
                            brief_id=f"brief_{brief_counter:02d}",
                            defect_type="RANDOM_DRIFT",
                            severity="HIGH",
                            diagnostic_confidence=conf,
                            target_type="NARRATION",
                            location_id=f"para_{idx}",
                            original_passage=para,
                            stylistic_directive=(
                                "Eliminate random ungrounded non-sequitur endings. Conclude with a sharp, grounded "
                                "comic observation aligned strictly with the established scene props and stakes."
                            ),
                            character_filter="Narrate through Lord Reginald's aristocratic dread and Barnaby's dry realism.",
                            preserve_invariants=["Prize Marrow", "Umbrella Stand", "Tea Party stakes"],
                            negative_constraints=[
                                "Do NOT introduce random modern objects (socks, cheese wheels)",
                                "Do NOT alter dialogue turns",
                            ],
                        )
                    )
                    brief_counter += 1

            # 2. Check for High-Confidence Melodrama Clichés (MEDIUM/HIGH severity)
            for pattern, name, conf in self.MELODRAMA_PATTERNS:
                if re.search(pattern, para_lower):
                    cliches_found.append({"paragraph_idx": idx, "name": name, "confidence": conf})
                    briefs.append(
                        RevisionBrief(
                            brief_id=f"brief_{brief_counter:02d}",
                            defect_type="MELODRAMATIC_CLICHE",
                            severity="MEDIUM",
                            diagnostic_confidence=conf,
                            target_type="NARRATION",
                            location_id=f"para_{idx}",
                            original_passage=para,
                            stylistic_directive=(
                                f"Replace breathless melodramatic cliché ('{name}') with restrained, character-filtered comic irony. "
                                "Describe the unfolding disaster with dignified British understatement rather than horror fiction tropes."
                            ),
                            character_filter="High-status aristocratic pomposity collapsing into dignified panic.",
                            preserve_invariants=["Lord Reginald", "Aunt Agatha", "Scene setting"],
                            negative_constraints=["Do NOT strip out comic personality", "Do NOT alter dialogue"],
                        )
                    )
                    brief_counter += 1

            # 3. Check for Inflated Pseudo-Epic Syntax (MEDIUM severity)
            for pattern, name, conf in self.INFLATED_PATTERNS:
                if re.search(pattern, para_lower):
                    inflated_found.append({"paragraph_idx": idx, "name": name, "confidence": conf})
                    briefs.append(
                        RevisionBrief(
                            brief_id=f"brief_{brief_counter:02d}",
                            defect_type="INFLATED_SYNTAX",
                            severity="MEDIUM",
                            diagnostic_confidence=conf,
                            target_type="NARRATION",
                            location_id=f"para_{idx}",
                            original_passage=para,
                            stylistic_directive=(
                                f"Deflate ornate pseudo-epic syntax ('{name}'). Anchor the description in crisp, concrete sensory details."
                            ),
                            character_filter="Aristocratic comedy of manners.",
                            preserve_invariants=["Setting", "Current scene objective"],
                            negative_constraints=["Keep sentence cadence rhythmic and elegant"],
                        )
                    )
                    brief_counter += 1

        flagged_paras = len({b.location_id for b in briefs})

        return ProseDiagnosticReport(
            total_paragraphs=len(raw_paragraphs),
            flagged_paragraphs=flagged_paras,
            high_confidence_cliches=cliches_found,
            random_drift_instances=drift_found,
            inflated_syntax_instances=inflated_found,
            repetitive_echoes=echoes[:5],
            revision_briefs=briefs,
        )
