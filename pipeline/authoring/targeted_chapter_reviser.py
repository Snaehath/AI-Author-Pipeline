"""
Targeted Chapter Reviser (AI Author Studio Phase 8).

Executes surgical in-loop paragraph repairs guided by ChapterCritic diagnoses:
- Strictly protects dialogue turns from mutation.
- Enforces differential plot invariants (blocks unauthorized new characters/props).
- Preserves clean prose while transforming specific diagnosed defects.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional

from AI_Author.pipeline.authoring.chapter_critic import CriticDiagnosis, ChapterCriticReport
from AI_Author.pipeline.authoring.plot_invariant_checker import PlotInvariantChecker
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Authoring.TargetedChapterReviser")


@dataclass
class ChapterRevisionResult:
    """Outcome of targeted chapter revision."""
    original_text: str
    revised_text: str
    repairs_applied: int = 0
    repairs_rejected: int = 0
    repaired_paragraphs: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class TargetedChapterReviser:
    """Executes surgical repair on diagnosed weaknesses without full-chapter rewrites."""

    def __init__(
        self,
        generator: Optional[Any] = None,
        invariant_checker: Optional[PlotInvariantChecker] = None,
    ):
        self.generator = generator
        self.invariant_checker = invariant_checker or PlotInvariantChecker()

    def _is_dialogue_paragraph(self, paragraph: str) -> bool:
        """Determines if paragraph contains dialogue that must be strictly protected."""
        p_clean = paragraph.strip()
        if re.match(r"^[A-Z][A-Za-z\s]+:\s+", p_clean):
            return True
        if p_clean.startswith('"') and p_clean.endswith('"'):
            return True
        if p_clean.startswith('“') and p_clean.endswith('”'):
            return True
        return False

    def revise_chapter(
        self,
        chapter_text: str,
        critic_report: ChapterCriticReport,
        bible: Optional[Any] = None,
        state: Optional[Any] = None,
    ) -> ChapterRevisionResult:
        """Surgically repairs diagnosed paragraphs in place."""
        if self.generator is None:
            return ChapterRevisionResult(
                original_text=chapter_text,
                revised_text=chapter_text,
                repairs_applied=0,
                repairs_rejected=0,
                repaired_paragraphs=[],
            )

        paragraphs = chapter_text.split("\n\n")
        applied = 0
        rejected = 0
        repaired_log = []

        targets = critic_report.get_revision_targets()
        if not targets:
            return ChapterRevisionResult(
                original_text=chapter_text,
                revised_text=chapter_text,
                repairs_applied=0,
                repairs_rejected=0,
            )

        for diag in targets:
            # Parse paragraph index from location: "Paragraph K"
            match = re.search(r"paragraph\s+(\d+)", diag.location, re.IGNORECASE)
            if not match:
                continue
            p_idx = int(match.group(1)) - 1
            if p_idx < 0 or p_idx >= len(paragraphs):
                continue

            orig_para = paragraphs[p_idx].strip()
            if not orig_para:
                continue

            # Protect dialogue
            if self._is_dialogue_paragraph(orig_para):
                logger.info(f"Skipping targeted revision on dialogue paragraph: '{orig_para[:40]}...'")
                continue

            # Context
            ctx_before = paragraphs[p_idx - 1] if p_idx > 0 else ""
            ctx_after = paragraphs[p_idx + 1] if p_idx < len(paragraphs) - 1 else ""

            # Prompt surgical repair
            sys_prompt = (
                "You are an expert literary prose editor practicing surgical paragraph repair.\n"
                "Your objective is to rewrite ONE single paragraph to resolve a diagnosed editorial defect.\n"
                "Rules:\n"
                "1. Maintain character voices and comedic tone.\n"
                "2. Strictly follow the editorial prescription.\n"
                "3. Do NOT add new characters, props, or plot events.\n"
                "4. Output ONLY the replacement paragraph."
            )
            user_prompt = (
                f"[PRECEDING CONTEXT]: {ctx_before}\n\n"
                f"[PARAGRAPH TO REPAIR]:\n{orig_para}\n\n"
                f"[FOLLOWING CONTEXT]: {ctx_after}\n\n"
                f"EDITORIAL DEFECT: {diag.problem}\n"
                f"PRESCRIPTION: {diag.prescription}\n\n"
                "Write the repaired replacement paragraph now:"
            )

            try:
                revised_para = self.generator._generate(
                    system_prompt=sys_prompt,
                    user_prompt=user_prompt,
                    max_new_tokens=180,
                    temperature=0.65,
                ).strip()

                # Clean to single paragraph
                revised_para = revised_para.split("\n\n")[0].strip()

                # Check invariants
                inv_report = self.invariant_checker.check_invariants(
                    original_text=orig_para,
                    revised_text=revised_para,
                )

                if inv_report.passed:
                    paragraphs[p_idx] = revised_para
                    applied += 1
                    repaired_log.append({
                        "location": diag.location,
                        "category": diag.category,
                        "original": orig_para,
                        "revised": revised_para,
                    })
                    logger.info(f"Targeted repair applied to {diag.location} ({diag.category}).")
                else:
                    rejected += 1
                    logger.warning(f"Targeted repair rejected due to invariant violations: {inv_report.violations}")

            except Exception as e:
                rejected += 1
                logger.warning(f"Failed to generate targeted repair ({e}). Preserving original text.")

        new_chapter_text = "\n\n".join(paragraphs)
        return ChapterRevisionResult(
            original_text=chapter_text,
            revised_text=new_chapter_text,
            repairs_applied=applied,
            repairs_rejected=rejected,
            repaired_paragraphs=repaired_log,
        )
