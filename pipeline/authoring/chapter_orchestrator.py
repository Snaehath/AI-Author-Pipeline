"""
Chapter Orchestrator Module for Unit 4 & Unit 5 (AI Author Studio Phase 5 & 5C).

Coordinates multi-scene generation, cross-scene callbacks, escalating chapter arcs,
two-layer chapter auditing, and automated GatedProseReviser integration for final draft polish.
"""

from __future__ import annotations

import json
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

from AI_Author.pipeline.authoring.comic_blueprint import ChapterBlueprint
from AI_Author.pipeline.authoring.authoring_state import AuthoringState, StoryBible
from AI_Author.pipeline.authoring.comedy_auditor import ComedyAuditor
from AI_Author.pipeline.authoring.scene_composer import SceneComposer, SceneOutput
from AI_Author.pipeline.authoring.gated_prose_reviser import GatedProseReviser, GatedRevisionResult
from AI_Author.pipeline.authoring.plot_invariant_checker import PlotInvariantChecker
from AI_Author.pipeline.authoring.story_director import StoryDirector
from AI_Author.pipeline.authoring.theme_engine import ThematicArchitecture, ReaderStakesMatrix
from AI_Author.pipeline.authoring.chapter_critic import ChapterCritic, ChapterCriticReport
from AI_Author.pipeline.authoring.targeted_chapter_reviser import TargetedChapterReviser
from AI_Author.pipeline.authoring.live_canon import (
    LiveCanonManager,
    EmergenceCandidate,
)
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Authoring.ChapterOrchestrator")


@dataclass
class ChapterOutput:
    """Represents the complete generated and audited chapter."""
    chapter_num: int
    title: str
    premise: str
    total_words: int
    scenes: List[SceneOutput]
    full_text: str
    chapter_audit: Dict[str, Any]
    callbacks_fulfilled: List[str]
    initial_score: float
    final_score: float
    score_delta: float
    revision_manifest: Dict[str, Any] = field(default_factory=dict)
    critic_report: Dict[str, Any] = field(default_factory=dict)
    live_canon_updates: Dict[str, Any] = field(default_factory=dict)
    boundary_stats: Dict[str, Any] = field(default_factory=dict)
    catchphrase_stats: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "chapter_num": self.chapter_num,
            "title": self.title,
            "premise": self.premise,
            "total_words": self.total_words,
            "scenes": [s.to_dict() for s in self.scenes],
            "full_text": self.full_text,
            "chapter_audit": self.chapter_audit,
            "callbacks_fulfilled": self.callbacks_fulfilled,
            "initial_score": self.initial_score,
            "final_score": self.final_score,
            "score_delta": self.score_delta,
            "revision_manifest": self.revision_manifest,
            "critic_report": self.critic_report,
            "live_canon_updates": self.live_canon_updates,
            "boundary_stats": self.boundary_stats,
            "catchphrase_stats": self.catchphrase_stats,
        }


class ChapterOrchestrator:
    """Orchestrates end-to-end multi-scene chapter generation, callbacks, and revision."""

    def __init__(
        self,
        composer: Optional[SceneComposer] = None,
        auditor: Optional[ComedyAuditor] = None,
        gated_reviser: Optional[GatedProseReviser] = None,
        invariant_checker: Optional[PlotInvariantChecker] = None,
        director: Optional[StoryDirector] = None,
        critic: Optional[ChapterCritic] = None,
        targeted_reviser: Optional[TargetedChapterReviser] = None,
        live_canon: Optional[LiveCanonManager] = None,
        theme: Optional[ThematicArchitecture] = None,
        stakes: Optional[ReaderStakesMatrix] = None,
    ):
        self.theme = theme
        self.stakes = stakes
        self.auditor = auditor or ComedyAuditor()
        self.composer = composer or SceneComposer(auditor=self.auditor)
        self.gated_reviser = gated_reviser
        self.invariant_checker = invariant_checker or PlotInvariantChecker()
        self.director = director
        self.critic = critic
        self.targeted_reviser = targeted_reviser
        self.live_canon = live_canon

    def revise_chapter_prose(
        self,
        chapter_text: str,
        bible: Optional[StoryBible] = None,
        state: Optional[AuthoringState] = None,
    ) -> Tuple[str, Dict[str, Any]]:
        """
        Applies GatedProseReviser across narrative paragraphs of a chapter while strictly
        preserving dialogue turns and scene structure.
        """
        if self.gated_reviser is None:
            return chapter_text, {"revisions": [], "summary": "No GatedProseReviser configured."}

        # Extract all dialogue turns from the original text for zero-mutation verification
        original_dialogues = re.findall(r'["“](.*?)["”]', chapter_text)

        raw_paragraphs = chapter_text.split("\n\n")
        revised_paragraphs: List[str] = []
        revision_log: List[Dict[str, Any]] = []

        for idx, para in enumerate(raw_paragraphs):
            para_strip = para.strip()

            # 1. Structural markdown elements (headers, scene settings, dividers) are strictly preserved
            if (
                para_strip.startswith("#")
                or para_strip.startswith("*Setting:")
                or para_strip == "---"
                or not para_strip
            ):
                revised_paragraphs.append(para)
                continue

            # 2. Dialogue-dominant paragraphs are strictly preserved
            dialogue_turns = re.findall(r'["“](.*?)["”]', para_strip)
            is_dialogue_dominant = (
                len(dialogue_turns) >= 2
                and len(" ".join(dialogue_turns)) > len(para_strip) * 0.65
            )
            if is_dialogue_dominant:
                revised_paragraphs.append(para)
                continue

            # 3. Narrative paragraph -> pass through GatedProseReviser
            context_before = raw_paragraphs[idx - 1].strip() if idx > 0 else ""
            context_after = raw_paragraphs[idx + 1].strip() if idx < len(raw_paragraphs) - 1 else ""

            rev_result: GatedRevisionResult = self.gated_reviser.revise_paragraph(
                text=para_strip,
                item_id=f"para_{idx:02d}",
                context_before=context_before,
                context_after=context_after,
                bible=bible,
                state=state,
            )

            # Invariant check: if revision accidentally damaged embedded dialogue, revert immediately!
            rev_dialogue = re.findall(r'["“](.*?)["”]', rev_result.final_text)
            orig_para_dialogue = re.findall(r'["“](.*?)["”]', para_strip)
            if rev_dialogue != orig_para_dialogue:
                logger.warning(
                    f"[INVARIANT VIOLATION] Revision in para_{idx:02d} mutated dialogue turns! Reverting."
                )
                revised_paragraphs.append(para)
                revision_log.append({
                    "para_idx": idx,
                    "action": "FALLBACK_DIALOGUE_MUTATION",
                    "original": para_strip,
                    "final": para_strip,
                })
                continue

            # Invariant check: if revision mutated plot/canon entities or added ungrounded random props, revert immediately!
            if self.invariant_checker is not None and not rev_result.byte_identical:
                inv_res = self.invariant_checker.check_invariants(
                    original_text=para_strip,
                    revised_text=rev_result.final_text,
                    bible=bible,
                    state=state,
                    protected_dialogue_turns=orig_para_dialogue,
                )
                if not inv_res.passed:
                    logger.warning(
                        f"[INVARIANT VIOLATION] Revision in para_{idx:02d} violated plot invariants ({inv_res.violations})! Reverting."
                    )
                    revised_paragraphs.append(para)
                    revision_log.append({
                        "para_idx": idx,
                        "action": "FALLBACK_PLOT_INVARIANT_VIOLATION",
                        "violations": inv_res.violations,
                        "original": para_strip,
                        "final": para_strip,
                    })
                    continue

            revised_paragraphs.append(rev_result.final_text)
            revision_log.append({
                "para_idx": idx,
                "action": rev_result.decision,
                "llm_calls": rev_result.llm_calls,
                "byte_identical": rev_result.byte_identical,
                "safety_check": rev_result.safety_check,
                "fact_retention": rev_result.fact_retention,
                "usar": rev_result.usar,
                "original": para_strip,
                "final": rev_result.final_text,
            })

        final_chapter_text = "\n\n".join(revised_paragraphs)

        # Global Invariant Check: Extract all dialogue turns from final chapter text
        final_dialogues = re.findall(r'["“](.*?)["”]', final_chapter_text)
        if final_dialogues != original_dialogues:
            logger.error("[CRITICAL INVARIANT FAILURE] Chapter dialogue turns were mutated! Reverting whole chapter.")
            return chapter_text, {"revisions": revision_log, "error": "Dialogue mutation detected; reverted."}

        return final_chapter_text, {"revisions": revision_log}

    def generate_chapter(
        self,
        blueprint: ChapterBlueprint,
        bible: StoryBible,
        output_dir: Optional[Path] = None,
        max_beat_revisions: int = 1,
        initial_state: Optional[AuthoringState] = None,
    ) -> ChapterOutput:
        """Executes Unit 4 (Multi-scene assembly) and Unit 5 (Audit & Revision)."""
        logger.info(f"============================================================")
        logger.info(f"Generating Chapter {blueprint.chapter_num}: '{blueprint.title}' ({len(blueprint.scenes)} scenes)")
        logger.info(f"Premise: {blueprint.chapter_premise}")
        logger.info(f"============================================================")

        state = initial_state or AuthoringState(
            current_chapter=blueprint.chapter_num,
            hidden_facts=list(blueprint.dramatic_irony_secrets),
            pending_callbacks=list(blueprint.callbacks_planned),
        )

        completed_scenes: List[SceneOutput] = []

        # Unit 4 & Phase 8: Generate scenes sequentially with evolving state, dramatic function, and director brief
        for scene_bp in blueprint.scenes:
            if hasattr(scene_bp, "to_dramatic_context"):
                state.dramatic_context = scene_bp.to_dramatic_context()
            if self.director is not None:
                state.director_brief = self.director.compose_director_brief(
                    chapter_num=blueprint.chapter_num,
                    scene_blueprint=scene_bp,
                    bible=bible,
                    current_state=state,
                    theme=self.theme,
                    stakes=self.stakes,
                )

            scene_out = self.composer.compose_scene(
                blueprint=scene_bp,
                state=state,
                bible=bible,
                max_beat_revisions=max_beat_revisions,
            )
            completed_scenes.append(scene_out)

            # Record chapter history into StoryBible
            scene_summary = f"Scene {scene_bp.scene_number} ({scene_bp.title}): {scene_out.full_prose[:100]}..."
            state.previous_scene_summary = scene_summary
            state.previous_beat_summary = ""  # Reset beat summary across scenes
            state.dramatic_context = ""
            state.director_brief = ""

        # Assemble full draft chapter text
        scene_texts = []
        for s in completed_scenes:
            header = f"## Scene {s.scene_number}: {s.title}\n*Setting: {s.setting}*\n"
            scene_texts.append(f"{header}\n{s.full_prose}")

        chapter_raw_text = f"# Chapter {blueprint.chapter_num}: {blueprint.title}\n\n" + "\n\n---\n\n".join(scene_texts)
        raw_words = re.findall(r"\b[A-Za-z0-9'-]+\b", chapter_raw_text)

        # Audit Raw Draft (Initial Score)
        initial_audit_res = self.auditor.audit(chapter_raw_text, story_bible=bible)
        initial_score = initial_audit_res.literary_scorecard.overall_composite

        # Phase 8: Chapter Critic Audit
        critic_dict: Dict[str, Any] = {}
        critic_rep: Optional[ChapterCriticReport] = None
        if self.critic is not None:
            logger.info(f"Running Phase 8 ChapterCritic on Chapter {blueprint.chapter_num}...")
            critic_rep = self.critic.audit_chapter(blueprint.chapter_num, chapter_raw_text)
            critic_dict = critic_rep.to_dict()

        # Apply Revision: TargetedChapterReviser (Phase 8) or GatedProseReviser (Phase 5C)
        final_chapter_text = chapter_raw_text
        revision_manifest: Dict[str, Any] = {"revisions": []}

        if self.targeted_reviser is not None and critic_rep is not None:
            logger.info("Applying Phase 8 Targeted Chapter Revision based on critic diagnoses...")
            rev_res = self.targeted_reviser.revise_chapter(
                chapter_text=chapter_raw_text,
                critic_report=critic_rep,
                bible=bible,
                state=state,
            )
            final_chapter_text = rev_res.revised_text
            revision_manifest = rev_res.to_dict()
        elif self.gated_reviser is not None:
            logger.info("Applying Gated Prose Revision across narrative paragraphs...")
            final_chapter_text, revision_manifest = self.revise_chapter_prose(
                chapter_text=chapter_raw_text,
                bible=bible,
                state=state,
            )

        # Phase 8: Live Canon Gating (evaluate emergent discoveries from the chapter)
        live_canon_dict: Dict[str, Any] = {}
        if self.live_canon is not None:
            evaluations = []
            for prop in state.props:
                if prop not in bible.important_objects:
                    cand = EmergenceCandidate(
                        candidate_id=f"emergent_prop_{len(evaluations)+1}",
                        source_chapter=blueprint.chapter_num,
                        discovered_element=f"Discovered prop: {prop}",
                        category="prop",
                        rationale="Discovered during scene action",
                        dramatic_value_score=8.0,
                        contradiction_risk=0.05,
                    )
                    decision = self.live_canon.evaluate_emergence(
                        candidate=cand,
                        story_bible=bible,
                    )
                    evaluations.append({
                        "fact": cand.discovered_element,
                        "decision": decision.value,
                    })
            live_canon_dict = {
                "evaluations": evaluations,
                "summary": self.live_canon.get_canon_summary(),
            }

        final_words = re.findall(r"\b[A-Za-z0-9'-]+\b", final_chapter_text)
        total_word_count = len(final_words)

        # Unit 5: Comprehensive Two-Layer Chapter Audit on Final Revised Text
        logger.info("Running Unit 5 Two-Layer Chapter Audit on Final Chapter...")
        chapter_audit_res = self.auditor.audit(final_chapter_text, story_bible=bible)
        final_score = chapter_audit_res.literary_scorecard.overall_composite
        score_delta = round(final_score - initial_score, 2)

        # Check callback fulfillment
        callbacks_fulfilled = []
        lower_text = final_chapter_text.lower()
        for cb in blueprint.callbacks_planned:
            cb_words = [w.lower() for w in re.findall(r"\b[A-Za-z0-9'-]+\b", cb) if len(w) > 3]
            if any(w in lower_text for w in cb_words):
                callbacks_fulfilled.append(cb)

        logger.info(
            f"[OK] Chapter {blueprint.chapter_num} Complete! Words: {total_word_count} (Raw: {len(raw_words)}). "
            f"Score: {initial_score:.2f} -> {final_score:.2f} (Delta: {score_delta:+.2f}). "
            f"Callbacks Fulfilled: {len(callbacks_fulfilled)}/{len(blueprint.callbacks_planned)}"
        )

        # Save outputs if output_dir provided
        if output_dir:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)

            ch_file = output_dir / f"chapter_{blueprint.chapter_num:02d}_{blueprint.title.lower().replace(' ', '_')}.md"
            with open(ch_file, "w", encoding="utf-8") as f:
                f.write(final_chapter_text)

            boundary_stats_dict = dict(getattr(self.composer.generator, "boundary_stats", {}))
            boundary_stats_dict["grounding"] = dict(getattr(self.composer.generator, "grounding_stats", {}))
            catchphrase_stats_dict = {
                "usage_counts": dict(state.phrase_usage_counts),
                "last_seen_beat": dict(state.phrase_last_seen_beat),
            }

            manifest_file = output_dir / f"chapter_{blueprint.chapter_num:02d}_manifest.json"
            out_data = {
                "chapter_num": blueprint.chapter_num,
                "title": blueprint.title,
                "total_words": total_word_count,
                "initial_score": initial_score,
                "final_score": final_score,
                "score_delta": score_delta,
                "callbacks_fulfilled": callbacks_fulfilled,
                "chapter_audit": chapter_audit_res.to_dict(),
                "revision_manifest": revision_manifest,
                "critic_report": critic_dict,
                "live_canon_updates": live_canon_dict,
                "boundary_stats": boundary_stats_dict,
                "catchphrase_stats": catchphrase_stats_dict,
            }
            with open(manifest_file, "w", encoding="utf-8") as f:
                json.dump(out_data, f, indent=2)

            logger.info(f"Saved chapter text to: {ch_file}")
            logger.info(f"Saved manifest to: {manifest_file}")

        boundary_stats_dict = dict(getattr(self.composer.generator, "boundary_stats", {}))
        boundary_stats_dict["grounding"] = dict(getattr(self.composer.generator, "grounding_stats", {}))
        catchphrase_stats_dict = {
            "usage_counts": dict(state.phrase_usage_counts),
            "last_seen_beat": dict(state.phrase_last_seen_beat),
        }

        return ChapterOutput(
            chapter_num=blueprint.chapter_num,
            title=blueprint.title,
            premise=blueprint.chapter_premise,
            total_words=total_word_count,
            scenes=completed_scenes,
            full_text=final_chapter_text,
            chapter_audit=chapter_audit_res.to_dict(),
            callbacks_fulfilled=callbacks_fulfilled,
            initial_score=initial_score,
            final_score=final_score,
            score_delta=score_delta,
            revision_manifest=revision_manifest,
            critic_report=critic_dict,
            live_canon_updates=live_canon_dict,
            boundary_stats=boundary_stats_dict,
            catchphrase_stats=catchphrase_stats_dict,
        )
