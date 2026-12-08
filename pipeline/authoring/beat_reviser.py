"""
Targeted Revision Engine for Comic Beats and Scenes (AI Author Studio Phase 5).

Applies line-level craft revisions based on Two-Layer Comedy Auditor feedback:
Draft 0 -> Audit -> Revision -> Draft 1 -> Final
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional, Any

# Path resolution
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))
if str(WORKSPACE_ROOT.parent) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT.parent))

from AI_Author.pipeline.authoring.comic_blueprint import ComedicBeat
from AI_Author.pipeline.authoring.authoring_state import AuthoringState, StoryBible
from AI_Author.pipeline.authoring.comedy_auditor import CompleteAuditResult, ComedyAuditor
from AI_Author.pipeline.authoring.entity_grounding import EntityGroundingGate
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Authoring.BeatReviser")


class BeatReviser:
    """Executes targeted revisions informed by actionable audit feedback."""

    def __init__(self, generator: Any, auditor: Optional[ComedyAuditor] = None):
        self.generator = generator
        self.auditor = auditor or ComedyAuditor()

    def revise_beat(
        self,
        draft: str,
        audit_result: CompleteAuditResult,
        beat: ComedicBeat,
        state: AuthoringState,
        bible: StoryBible,
    ) -> str:
        """Applies a targeted rewrite to improve draft quality based on audit notes."""
        if not audit_result.revision_instructions:
            return draft

        instructions_block = "\n".join(f"• {note}" for note in audit_result.revision_instructions)

        system_prompt = (
            "You are a master literary editor polishing a comedic draft.\n"
            "Your objective is to rewrite the draft to fix specific craft issues while preserving the funny core.\n"
            "CRITICAL REVISION INSTRUCTIONS:\n"
            f"{instructions_block}\n"
            "Rules:\n"
            "1. Address every line-editor note directly.\n"
            "2. Enforce crisp rhythm, voice contrast, and punchy timing.\n"
            "3. Output ONLY the improved, polished story prose/dialogue. No meta-commentary."
        )

        user_prompt = (
            f"ORIGINAL DRAFT:\n{draft}\n\n"
            f"COMIC MECHANISM: {beat.mechanism}\n"
            f"TARGET PAYOFF: {beat.payoff}\n"
            f"CAST (do not add any other named person): {', '.join(bible.characters)}\n\n"
            "Rewrite and polish this draft now:"
        )

        max_tokens = max(420, int(beat.target_tokens * 1.6))
        revised = self.generator._generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_new_tokens=max_tokens,
            temperature=0.68,
        )
        if hasattr(self.generator, "validator"):
            check = self.generator.validator.validate(revised)
            if not check.is_valid and check.suggested_action == "TRIM_SAFE" and check.safe_trimmed_text:
                repaired, ok = self.generator.validator.repair(revised, check)
                if ok:
                    return repaired
        return revised

    def _revision_is_acceptable(
        self,
        draft: str,
        draft_audit: CompleteAuditResult,
        revised: str,
        revised_audit: CompleteAuditResult,
        bible: StoryBible,
    ) -> bool:
        """A revision must not lower the audit score or introduce characters outside the StoryBible."""
        if not revised.strip():
            return False
        if revised_audit.literary_scorecard.overall_composite < draft_audit.literary_scorecard.overall_composite:
            return False
        grounding = getattr(self.generator, "grounding", None)
        if isinstance(grounding, EntityGroundingGate):
            if grounding.check(revised, bible).violation_count > grounding.check(draft, bible).violation_count:
                return False
        return True

    def run_iterative_generation(
        self,
        beat: ComedicBeat,
        state: AuthoringState,
        bible: StoryBible,
        max_revision_passes: int = 1,
    ) -> dict:
        """Executes the full Draft 0 -> Audit -> Revision -> Draft 1 progression."""
        # 1. Draft 0
        draft_0 = self.generator.generate_beat(beat, state, bible)
        audit_0 = self.auditor.audit(draft_0, beat=beat, story_bible=bible)

        history = [{
            "pass": 0,
            "text": draft_0,
            "audit": audit_0.to_dict(),
        }]

        current_draft = draft_0
        current_audit = audit_0

        # 2. Revisions
        for pass_idx in range(1, max_revision_passes + 1):
            if not current_audit.needs_revision:
                break

            logger.info(f"Applying Revision Pass {pass_idx} on beat '{beat.beat_id}'...")
            revised_text = self.revise_beat(current_draft, current_audit, beat, state, bible)
            revised_audit = self.auditor.audit(revised_text, beat=beat, story_bible=bible)

            accepted = self._revision_is_acceptable(current_draft, current_audit, revised_text, revised_audit, bible)
            history.append({
                "pass": pass_idx,
                "text": revised_text,
                "audit": revised_audit.to_dict(),
                "accepted": accepted,
            })
            if not accepted:
                logger.info(f"Rejected revision pass {pass_idx} on beat '{beat.beat_id}' (regressed score or grounding).")
                break

            current_draft = revised_text
            current_audit = revised_audit

        score_delta = round(
            current_audit.literary_scorecard.overall_composite
            - audit_0.literary_scorecard.overall_composite,
            2,
        )

        return {
            "beat_id": beat.beat_id,
            "mechanism": beat.mechanism,
            "final_text": current_draft,
            "initial_score": audit_0.literary_scorecard.overall_composite,
            "final_score": current_audit.literary_scorecard.overall_composite,
            "score_delta": score_delta,
            "history": history,
        }
