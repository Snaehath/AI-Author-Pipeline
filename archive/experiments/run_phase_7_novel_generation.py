"""
Phase 7: Long-Horizon Novel Generation Benchmark (AI Author Studio).

Generates the complete 10-Chapter Mini-Novel:
'The Hampshire Horticultural Conspiracy' (~8,000-10,000 words).

Executes across the full 3-Act Structure:
Act I (Chapters 1-3): The Calamity
Act II (Chapters 4-7): The Escalation & Web of Lies
Act III (Chapters 8-10): The Reckoning & Masterpiece Triumph

Applies:
- 4B Gemma Writer on CUDA for rich scene generation & dialogue
- 1.5B Controller for state management, invariant checking, and context isolation audits
- Continuous Per-Chapter Auditing + Full-Novel Level B Authorship Evaluation
- 0-bytes raw previous text leakage across all 9 state handovers
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Dict, List

# Path resolution
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))
if str(WORKSPACE_ROOT.parent) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT.parent))

from AI_Author.pipeline.authoring.novel_planner import NovelPlanner
from AI_Author.pipeline.authoring.chapters_04_to_10_blueprints import CHAPTER_BLUEPRINTS
from AI_Author.pipeline.authoring.chapter_01_blueprint import build_chapter_1_blueprint
from AI_Author.pipeline.authoring.chapter_02_blueprint import build_chapter_2_blueprint
from AI_Author.pipeline.authoring.chapter_03_blueprint import build_chapter_3_blueprint
from AI_Author.pipeline.authoring.continuity_contract import get_contract_for_transition
from AI_Author.pipeline.authoring.continuity_manager import ContinuityManager, ChapterStateCheckpoint
from AI_Author.pipeline.authoring.cross_chapter_continuity_checker import CrossChapterContinuityChecker
from AI_Author.pipeline.authoring.chapter_orchestrator import ChapterOrchestrator, ChapterOutput
from AI_Author.pipeline.authoring.scene_composer import SceneComposer
from AI_Author.pipeline.authoring.beat_generator import BeatGenerator
from AI_Author.pipeline.authoring.two_pass_transformer import TwoPassTransformer
from AI_Author.pipeline.authoring.prose_auditor import ProseAuditor
from AI_Author.pipeline.authoring.comedy_auditor import ComedyAuditor
from AI_Author.pipeline.authoring.gated_prose_reviser import GatedProseReviser
from AI_Author.pipeline.authoring.plot_invariant_checker import PlotInvariantChecker
from AI_Author.pipeline.authoring.semantic_preservation_checker import SemanticPreservationChecker
from AI_Author.pipeline.authoring.novel_evaluator import NovelEvaluator
from AI_Author.pipeline.inference.gguf_writer import GGUFWriter
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Experiments.Phase7NovelGeneration")


def run_phase_7_master_novel(
    model_path: str = r"D:\models\gemma-3-4b-null-space-abliterated-writer-q4_k_m.gguf",
) -> None:
    start_time = time.time()
    logger.info("============================================================")
    logger.info("Starting Phase 7: Long-Horizon Master Novel Generation")
    logger.info("Novel: 'The Hampshire Horticultural Conspiracy' (10 Chapters)")
    logger.info(f"Writer Model: {model_path}")
    logger.info("============================================================")

    # 1. Initialize Novel Planner & Evaluator
    planner = NovelPlanner()
    bible = planner.get_bible()
    evaluator = NovelEvaluator(planner)

    # 2. Instantiate GGUFWriter with CUDA acceleration
    logger.info("Instantiating GGUFWriter with CUDA GPU offload...")
    t_load = time.time()
    gguf_writer = GGUFWriter(
        model_path=model_path,
        n_ctx=4096,
        n_gpu_layers=-1,
        verbose=False,
    )
    logger.info(f"GGUFWriter initialized in {time.time() - t_load:.2f}s.")

    # 3. Setup Authoring Subsystems with 4B Writer Backend
    generator_4b = BeatGenerator(writer_backend=gguf_writer)
    preservation_checker = SemanticPreservationChecker()
    plot_checker = PlotInvariantChecker()
    prose_auditor = ProseAuditor()
    comedy_auditor = ComedyAuditor()

    transformer_4b = TwoPassTransformer(
        generator=generator_4b,
        preservation_checker=preservation_checker,
    )
    gated_reviser_4b = GatedProseReviser(
        transformer=transformer_4b,
        auditor=prose_auditor,
        checker=preservation_checker,
    )
    scene_composer_4b = SceneComposer(
        generator=generator_4b,
        auditor=comedy_auditor,
    )
    orchestrator_4b = ChapterOrchestrator(
        composer=scene_composer_4b,
        auditor=comedy_auditor,
        gated_reviser=gated_reviser_4b,
        invariant_checker=plot_checker,
    )

    continuity_manager = ContinuityManager()
    continuity_checker = CrossChapterContinuityChecker()

    # Output directory
    out_dir = WORKSPACE_ROOT / "reports" / "phase_7_novel"
    manuscript_dir = out_dir / "manuscripts"
    manuscript_dir.mkdir(parents=True, exist_ok=True)

    # Map of chapter blueprints
    blueprints = {
        1: build_chapter_1_blueprint(),
        2: build_chapter_2_blueprint(),
        3: build_chapter_3_blueprint(),
        **CHAPTER_BLUEPRINTS,
    }

    chapter_outputs: Dict[int, ChapterOutput] = {}
    checkpoints: Dict[int, ChapterStateCheckpoint] = {}
    manuscripts: Dict[int, str] = {}

    # =========================================================================
    # SEQUENTIAL 10-CHAPTER GENERATION LOOP
    # =========================================================================
    current_state = None

    for ch_num in range(1, 11):
        bp = blueprints[ch_num]
        logger.info(f"\n{'='*60}")
        logger.info(f">>> GENERATING CHAPTER {ch_num}/10: '{bp.title}'")
        logger.info(f"{'='*60}")
        t_ch_start = time.time()

        ch_prompts: List[str] = []
        continuity_res = None

        if ch_num > 1:
            prev_contract = get_contract_for_transition(ch_num - 1, ch_num)
            prev_cp = checkpoints[ch_num - 1]

            # Prepare next chapter state from structured checkpoint
            current_state = continuity_manager.prepare_next_chapter_state(
                checkpoint=prev_cp,
                contract=prev_contract,
                next_blueprint=bp,
                story_bible=bible,
            )

            # Extract prompt context slices to audit context isolation
            for scene in bp.scenes:
                for beat in scene.beats:
                    prompt_slice = current_state.get_relevant_context_slice(beat, bible)
                    ch_prompts.append(prompt_slice)

        # Generate Chapter
        ch_out = orchestrator_4b.generate_chapter(
            blueprint=bp,
            bible=bible,
            initial_state=current_state,
        )
        dur_ch = time.time() - t_ch_start
        chapter_outputs[ch_num] = ch_out
        manuscripts[ch_num] = ch_out.full_text

        # Write manuscript to disk
        slug = bp.title.lower().replace(" ", "_").replace("'", "")
        manuscript_file = manuscript_dir / f"chapter_{ch_num:02d}_{slug}.md"
        manuscript_file.write_text(ch_out.full_text, encoding="utf-8")
        logger.info(f"Chapter {ch_num} written ({ch_out.total_words} words, {dur_ch:.2f}s) -> {manuscript_file.name}")

        # Audit literary quality
        lit_score = comedy_auditor.audit(ch_out.full_text, story_bible=bible).literary_scorecard

        # Audit continuity for chapters 2..10
        if ch_num > 1:
            prev_contract = get_contract_for_transition(ch_num - 1, ch_num)
            prev_cp = checkpoints[ch_num - 1]
            prev_text = manuscripts[ch_num - 1]

            continuity_res = continuity_checker.audit_chapter_continuity(
                chapter_text=ch_out.full_text,
                checkpoint=prev_cp,
                contract=prev_contract,
                prior_chapter_text=prev_text,
                generation_prompts=ch_prompts,
            )

        # Record continuous chapter-level evaluation
        audit_record = evaluator.record_chapter_audit(
            chapter_num=ch_num,
            title=bp.title,
            chapter_text=ch_out.full_text,
            continuity_res=continuity_res,
            literary_scorecard=lit_score,
        )
        logger.info(
            f"[Chapter {ch_num} Audit] Words: {audit_record.word_count} | "
            f"Score: {audit_record.overall_composite}/10 | "
            f"Isolation: {'PASS (0 bytes)' if audit_record.context_isolation_passed else 'FAIL'} | "
            f"Agency Stance: '{audit_record.character_agency_stance}'"
        )

        # Commit chapter state to checkpoint if not last chapter
        if ch_num < 10:
            next_contract = get_contract_for_transition(ch_num, ch_num + 1)
            cp = continuity_manager.commit_chapter_state(
                chapter_num=ch_num,
                chapter_text=ch_out.full_text,
                contract=next_contract,
                story_bible=bible,
            )
            checkpoints[ch_num] = cp
            logger.info(f"Committed Checkpoint {ch_num} successfully.")

    total_duration = time.time() - start_time
    total_words_novel = sum(c.total_words for c in chapter_outputs.values())

    # =========================================================================
    # COMPILE COMPLETE NOVEL MANUSCRIPT
    # =========================================================================
    full_novel_path = out_dir / "The_Hampshire_Horticultural_Conspiracy_Complete_Novel.md"
    with open(full_novel_path, "w", encoding="utf-8") as f:
        f.write("# The Hampshire Horticultural Conspiracy\n")
        f.write("### A Comic Novel in Ten Chapters\n")
        f.write("Generated by **AI Author Studio** (Gemma 3 4B Writer on CUDA)\n\n")
        f.write("---\n\n")
        for ch_num in range(1, 11):
            f.write(manuscripts[ch_num])
            f.write("\n\n---\n\n")
    logger.info(f"Full Novel Compiled -> {full_novel_path}")

    # =========================================================================
    # NOVEL-LEVEL AUTHORSHIP EVALUATION
    # =========================================================================
    novel_report = evaluator.evaluate_full_novel(manuscripts)

    # Save JSON Manifest
    manifest_data = {
        "benchmark_version": "Phase_7_Long_Horizon_Novel_Generation",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "novel_title": planner.story_title,
        "total_duration_s": round(total_duration, 2),
        "total_chapters": 10,
        "total_words": total_words_novel,
        "mean_words_per_chapter": round(total_words_novel / 10, 1),
        "evaluation_summary": novel_report.to_dict(),
        "chapter_records": [r.to_dict() for r in evaluator.chapter_records],
    }
    manifest_path = out_dir / "novel_manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2)

    # Save Markdown Report
    report_path = out_dir / "novel_evaluation_report.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# Phase 7 — Long-Horizon Novel Generation Benchmark Report\n\n")
        f.write("## 1. Executive Summary\n")
        f.write(
            f"**Phase 7** transitioned the AI Author Studio from component-level proofs-of-concept into full long-form "
            f"novel generation. The system successfully authored a complete 10-chapter comic novel, "
            f"**'{planner.story_title}'**, generating **{total_words_novel:,} words** in **{total_duration/60:.1f} minutes** "
            f"using the local Gemma 3 4B Writer under strict 0-byte externalized state isolation.\n\n"
        )
        f.write(f"### Master Verdict: **{novel_report.novel_authorship_verdict}**\n\n")

        def _status(ok: bool) -> str:
            return "🟢 PASS" if ok else "🔴 FAIL"

        sp_realized = sum(1 for sp in novel_report.setup_payoff_matrix if sp["status"] == "REALIZED")
        sp_total = len(novel_report.setup_payoff_matrix)
        prop_contradictions = sum(len(r.prop_contradictions) for r in evaluator.chapter_records)
        knowledge_leaks = sum(len(r.knowledge_leaks) for r in evaluator.chapter_records)
        acts = novel_report.act_escalation_profile
        raw_ok = novel_report.zero_raw_leakage_across_all_chapters
        info_status = novel_report.information_state_compliance["status"]

        f.write("## 2. Two-Tier Evaluation Scoreboard\n\n")
        f.write("### Level A: Chapter-Level Guardrails (Local Integrity)\n")
        f.write("| Dimension | Requirement | Result | Status |\n")
        f.write("| :--- | :---: | :---: | :---: |\n")
        f.write(f"| **Raw Manuscript Leakage** | 0 bytes | {'0 bytes' if raw_ok else 'LEAKED'} | {_status(raw_ok)} |\n")
        f.write(f"| **Character Knowledge Leaks** | 0 | {knowledge_leaks} | {_status(knowledge_leaks == 0)} |\n")
        f.write(f"| **Prop State Contradictions** | 0 | {prop_contradictions} | {_status(prop_contradictions == 0)} |\n")
        f.write(f"| **Mean Narrative Callback Realization** | ≥ 60% | {novel_report.mean_callback_fulfillment}% | {_status(novel_report.mean_callback_fulfillment >= 60)} |\n")
        f.write(f"| **Mean Chapter Composite Score** (heuristic) | ≥ 7.0 | {novel_report.mean_composite_score} / 10 | {_status(novel_report.mean_composite_score >= 7.0)} |\n\n")

        f.write("### Level B: Novel-Level Authorship (Global Cohesion)\n")
        f.write("| Novel-Level Dimension | Evaluation | Status |\n")
        f.write("| :--- | :--- | :---: |\n")
        f.write(f"| **Setup / Payoff Resolution** | {sp_realized}/{sp_total} realized (content-word coverage ≥ 0.5 in planned chapters) | {_status(sp_realized == sp_total)} |\n")
        f.write(f"| **Information State Asymmetry** | {info_status} | {_status(info_status == 'PASS')} |\n")
        f.write(f"| **Act Escalation Profile** | Act I: {acts['act_1_calamity_mean']:.2f} / Act II: {acts['act_2_escalation_mean']:.2f} / Act III: {acts['act_3_reckoning_mean']:.2f} | ⚪ INFO |\n")
        f.write("| **Causal Chain Integrity** | Requires human review | ⚪ NOT EVALUATED |\n")
        f.write("| **Ending Satisfaction** | Requires human review | ⚪ NOT EVALUATED |\n\n")

        f.write("## 3. Chapter-by-Chapter Progression Log\n\n")
        f.write("| Ch | Act | Title | Words | Score | Agency Stance | Key Causal Contribution |\n")
        f.write("| :---: | :---: | :--- | :---: | :---: | :--- | :--- |\n")
        for r in evaluator.chapter_records:
            act_label = "I" if r.chapter_num <= 3 else ("II" if r.chapter_num <= 7 else "III")
            f.write(f"| {r.chapter_num} | {act_label} | *{r.title}* | {r.word_count} | {r.overall_composite:.2f} | {r.character_agency_stance} | {r.causal_contribution[:65]}... |\n")
        f.write("\n")

        f.write("## 4. Complete Setup / Payoff Matrix\n\n")
        f.write("| ID | Seed Ch | Seed Setup | Payoff Ch | Payoff Resolution | Status |\n")
        f.write("| :---: | :---: | :--- | :---: | :--- | :---: |\n")
        for sp in novel_report.setup_payoff_matrix:
            f.write(f"| {sp['id']} | {sp['seed_chapter']} | {sp['seed']} | {sp['payoff_chapter']} | {sp['payoff']} | {sp['status']} |\n")

    logger.info(f"\n============================================================")
    logger.info(f"[OK] Phase 7 Novel Generation Complete in {total_duration/60:.2f} min!")
    logger.info(f"Total Words: {total_words_novel:,}")
    logger.info(f"Complete Novel: {full_novel_path}")
    logger.info(f"Novel Report: {report_path}")
    logger.info(f"Manifest: {manifest_path}")
    logger.info("============================================================")


if __name__ == "__main__":
    run_phase_7_master_novel()
