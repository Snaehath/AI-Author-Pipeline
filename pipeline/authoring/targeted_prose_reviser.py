"""
Targeted Prose Reviser Module (AI Author Studio Phase 5A).

Executes surgical paragraph-level rewriting conditioned on:
- The specific RevisionBrief contract.
- Local neighboring context (paragraph before/after) to preserve seamless transitions.
- Character comic sensibility filter.
- Strict machine-checked invariant enforcement (zero unauthorized entities, byte-identical dialogue).
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Any, List, Dict, Tuple

# Path resolution
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))
if str(WORKSPACE_ROOT.parent) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT.parent))

from AI_Author.pipeline.authoring.revision_brief import RevisionBrief
from AI_Author.pipeline.authoring.plot_invariant_checker import PlotInvariantChecker, InvariantCheckResult
from AI_Author.pipeline.authoring.authoring_state import StoryBible, AuthoringState
from AI_Author.pipeline.authoring.comedy_auditor import ComedyAuditor
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Authoring.TargetedProseReviser")


@dataclass
class ParagraphRevisionOutcome:
    """Record of a single paragraph surgical revision."""
    location_id: str
    original_text: str
    revised_text: str
    brief: RevisionBrief
    invariant_result: InvariantCheckResult
    accepted: bool
    initial_score: float
    revised_score: float
    score_delta: float
    damage_occurred: bool


class TargetedProseReviser:
    """Executes constrained, paragraph-bounded prose rewrites."""

    def __init__(
        self,
        generator: Any,
        invariant_checker: Optional[PlotInvariantChecker] = None,
        auditor: Optional[ComedyAuditor] = None,
    ):
        self.generator = generator
        self.invariant_checker = invariant_checker or PlotInvariantChecker()
        self.auditor = auditor or ComedyAuditor()

    def revise_paragraph(
        self,
        target_paragraph: str,
        brief: RevisionBrief,
        context_before: str = "",
        context_after: str = "",
        bible: Optional[StoryBible] = None,
        state: Optional[AuthoringState] = None,
    ) -> ParagraphRevisionOutcome:
        """Surgically rewrites a single paragraph under strict brief constraints."""
        # Extract any dialogue lines in the original paragraph to protect them
        protected_dialogue = re.findall(r'["“](.*?)["”]', target_paragraph)

        system_prompt = (
            "You are a master comic prose stylist in the classic tradition of Wodehouse, Waugh, and British satire.\n"
            "Your task is to surgically rewrite ONE SINGLE PARAGRAPH to resolve a specific craft defect.\n"
            "Rules:\n"
            "1. Output ONLY the replacement paragraph. Do NOT write multiple paragraphs. Do NOT add preamble or meta-commentary.\n"
            "2. Preserve the comic sensibility, tone, and character voice.\n"
            "3. Seamlessly connect with the preceding and following sentences.\n"
            "4. NEVER invent random modern items (e.g. socks, submarines, cheese wheels).\n"
            "5. If there is dialogue in the paragraph, keep the spoken words byte-for-byte identical."
        )

        prompt_lines = [
            brief.to_prompt_block(),
            "\nLOCAL SURROUNDING CONTEXT:",
        ]
        if context_before:
            prompt_lines.append(f"[PRECEDING CONTEXT]:\n...{context_before[-200:]}")
        prompt_lines.append(f"\n[TARGET PARAGRAPH TO REWRITE]:\n{target_paragraph}")
        if context_after:
            prompt_lines.append(f"\n[FOLLOWING CONTEXT]:\n{context_after[:200]}...")

        prompt_lines.append("\nWrite the polished replacement paragraph now:")
        user_prompt = "\n".join(prompt_lines)

        # Generate candidate revision
        raw_revised = self.generator._generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_new_tokens=180,
            temperature=0.65,
            top_p=0.88,
            repetition_penalty=1.15,
        ).strip()

        # Clean output: take only first paragraph if multiple emitted
        revised_paragraph = raw_revised.split("\n\n")[0].strip()

        # Deterministic invariant check
        inv_res = self.invariant_checker.check_invariants(
            original_text=target_paragraph,
            revised_text=revised_paragraph,
            bible=bible,
            state=state,
            protected_dialogue_turns=protected_dialogue,
        )

        # Audit quality scores
        init_audit = self.auditor.audit(target_paragraph, story_bible=bible)
        rev_audit = self.auditor.audit(revised_paragraph, story_bible=bible)

        init_score = init_audit.literary_scorecard.overall_composite
        rev_score = rev_audit.literary_scorecard.overall_composite
        delta = round(rev_score - init_score, 2)

        # A revision damages the text if invariants fail or score regresses by > 0.5
        damage = not inv_res.passed or delta < -0.3
        accepted = inv_res.passed and (delta >= -0.1)

        # If rejected due to invariant failure or severe damage, fall back to original
        final_text = revised_paragraph if accepted else target_paragraph

        return ParagraphRevisionOutcome(
            location_id=brief.location_id,
            original_text=target_paragraph,
            revised_text=final_text,
            brief=brief,
            invariant_result=inv_res,
            accepted=accepted,
            initial_score=init_score,
            revised_score=rev_score if accepted else init_score,
            score_delta=delta if accepted else 0.0,
            damage_occurred=damage,
        )

    def revise_chapter(
        self,
        chapter_text: str,
        briefs: List[RevisionBrief],
        bible: Optional[StoryBible] = None,
        state: Optional[AuthoringState] = None,
        min_confidence: float = 0.75,
    ) -> Tuple[str, List[ParagraphRevisionOutcome], Dict[str, Any]]:
        """Applies targeted revisions to all flagged paragraphs in the chapter."""
        paragraphs = [p.strip() for p in chapter_text.split("\n\n") if p.strip()]
        outcomes: List[ParagraphRevisionOutcome] = []

        # Filter briefs by confidence threshold
        active_briefs = [b for b in briefs if b.diagnostic_confidence >= min_confidence]
        brief_map: Dict[int, RevisionBrief] = {}
        for b in active_briefs:
            try:
                idx = int(b.location_id.replace("para_", ""))
                brief_map[idx] = b
            except ValueError:
                continue

        revised_paragraphs = list(paragraphs)

        for idx, brief in brief_map.items():
            if idx >= len(paragraphs):
                continue

            target_p = paragraphs[idx]
            ctx_before = paragraphs[idx - 1] if idx > 0 else ""
            ctx_after = paragraphs[idx + 1] if idx < len(paragraphs) - 1 else ""

            outcome = self.revise_paragraph(
                target_paragraph=target_p,
                brief=brief,
                context_before=ctx_before,
                context_after=ctx_after,
                bible=bible,
                state=state,
            )
            outcomes.append(outcome)

            if outcome.accepted:
                revised_paragraphs[idx] = outcome.revised_text
                logger.info(
                    f"✓ Accepted revision at {brief.location_id} ({brief.defect_type}): "
                    f"Score {outcome.initial_score} -> {outcome.revised_score} (Delta: {outcome.score_delta:+0.2f})"
                )
            else:
                logger.warning(
                    f"✗ Rejected revision at {brief.location_id}: Invariant passed={outcome.invariant_result.passed}, "
                    f"Delta={outcome.score_delta:+0.2f}. Preserved original."
                )

        new_chapter_text = "\n\n".join(revised_paragraphs)

        # Compute Revision Damage Rate
        total_ops = len(outcomes)
        damaged_ops = sum(1 for o in outcomes if o.damage_occurred)
        rdr = round((damaged_ops / max(1, total_ops)) * 100.0, 1)

        stats = {
            "total_briefs": len(briefs),
            "active_briefs": len(active_briefs),
            "accepted_revisions": sum(1 for o in outcomes if o.accepted),
            "rejected_revisions": sum(1 for o in outcomes if not o.accepted),
            "revision_damage_rate_pct": rdr,
            "mean_score_delta": round(sum(o.score_delta for o in outcomes) / max(1, total_ops), 2),
        }

        return new_chapter_text, outcomes, stats
