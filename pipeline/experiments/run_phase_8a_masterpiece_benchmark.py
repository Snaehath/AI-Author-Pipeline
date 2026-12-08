"""
Phase 8A: Masterpiece Engine Controlled Benchmark (AI Author Studio).

Executes a head-to-head controlled comparison between:
- Phase 7 Engine (Structural continuity baseline)
- Phase 8 Engine (Literary intelligence, character psychology, thematic polarity, critic & targeted revision, live canon)

Runs on the EXACT same story brief:
'The Hampshire Horticultural Conspiracy' (10 Chapters).

Evaluates:
- Engineering: 0 raw text leakage, 0 knowledge leaks, 0 invariant violations
- Craft: Prose originality, cliché reduction, character agency, emotional movement, setup/payoff realization
- Human Blind Evaluation: Produces a blind evaluation pack for unbiased human reader preference testing.
"""

from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path
from typing import Dict, Any, List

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
from AI_Author.pipeline.authoring.character_psychology import (
    DeepCharacterModel,
    PsychologicalPillars,
    SceneDramaticDrive,
    CharacterStakes,
)
from AI_Author.pipeline.authoring.theme_engine import (
    ThematicArchitecture,
    ThematicPolarity,
    ReaderStakesMatrix,
    EmotionalArcTracker,
)
from AI_Author.pipeline.authoring.story_director import StoryDirector
from AI_Author.pipeline.authoring.chapter_critic import ChapterCritic
from AI_Author.pipeline.authoring.targeted_chapter_reviser import TargetedChapterReviser
from AI_Author.pipeline.authoring.live_canon import LiveCanonManager
from AI_Author.pipeline.inference.gguf_writer import GGUFWriter
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Experiments.Phase8ABenchmark")


def build_phase_8_characters() -> Dict[str, DeepCharacterModel]:
    """Instantiates the 7-pillar psychology models for key characters."""
    return {
        "Lord Reginald Finch": DeepCharacterModel(
            name="Lord Reginald Finch",
            archetype="Aristocratic dandy",
            pillars=PsychologicalPillars(
                initial_misbelief="If I present an impeccably confident aristocratic exterior, no catastrophe can touch me.",
                core_desire="To preserve my social standing, leisurely independence, and inheritance without labor.",
                core_fear="Complete public disgrace and being disowned by Aunt Agatha.",
                tragic_flaw="Pathological avoidance of uncomfortable truths leading to manic improvisational lying.",
                inner_contradiction="Demands utter dignity while constantly triggering absurd, undignified physical calamities.",
                escalating_pressure="Each lie requires a grander public spectacle, culminating in an avant-garde horticultural exhibition.",
            ),
            current_drive=SceneDramaticDrive(
                active_goal="Deflect suspicion from the squashed vegetable.",
                active_obstacle="The unmistakable smell of rotting squash and Aunt Agatha's stare.",
                stakes=CharacterStakes(
                    personal="Social ruin and complete disinheritance.",
                    social="Loss of aristocratic standing at the Hampshire Club.",
                    philosophical="Truth versus face-saving pretense.",
                ),
            ),
        ),
        "Barnaby": DeepCharacterModel(
            name="Barnaby",
            archetype="Deadpan butler",
            pillars=PsychologicalPillars(
                initial_misbelief="Proper domestic protocol can neutralize any degree of aristocratic madness.",
                core_desire="To maintain perfect household decorum and protect Lord Reginald from self-destruction.",
                core_fear="A lapse in domestic decorum so egregious it breaches the valet code.",
                tragic_flaw="Unshakable deadpan compliance that enables and amplifies Reginald's schemes.",
                inner_contradiction="Possesses vast intellect and resourcefulness yet chooses to serve an eccentric aristocrat.",
                escalating_pressure="Must invent increasingly implausible explanations for decomposing produce.",
            ),
        ),
        "Aunt Agatha": DeepCharacterModel(
            name="Aunt Agatha",
            archetype="Formidable matriarch",
            pillars=PsychologicalPillars(
                initial_misbelief="Discipline, terror, and Victorian moral superiority can bend reality to my will.",
                core_desire="To secure undisputed horticultural supremacy at the Hampshire Gala.",
                core_fear="Being made a laughingstock by the Countess of Dumbleton.",
                tragic_flaw="Imperious authoritarianism that blinds her to what is happening beneath her own roof.",
                inner_contradiction="Demands absolute truth yet accepts the most outrageous flattery if it flatters her vanity.",
                escalating_pressure="The impending arrival of national judges and the mysterious disappearance of her marrow.",
            ),
        ),
    }


def run_phase_8a_masterpiece_benchmark(
    model_path: str = r"D:\models\gemma-3-4b-null-space-abliterated-writer-q4_k_m.gguf",
) -> None:
    start_time = time.time()
    logger.info("============================================================")
    logger.info("Starting Phase 8A: Masterpiece Engine Benchmark")
    logger.info("Controlled A/B Evaluation vs Frozen Phase 7 Baseline")
    logger.info("Novel: 'The Hampshire Horticultural Conspiracy' (10 Chapters)")
    logger.info(f"Writer Model: {model_path}")
    logger.info("============================================================")

    # Output directory
    out_dir = WORKSPACE_ROOT / "reports" / "phase_8a_masterpiece"
    manuscript_dir = out_dir / "manuscripts"
    manuscript_dir.mkdir(parents=True, exist_ok=True)
    blind_pack_dir = out_dir / "blind_evaluation_pack"
    blind_pack_dir.mkdir(parents=True, exist_ok=True)

    # 1. Initialize Novel Architecture
    planner = NovelPlanner()
    bible = planner.get_bible()
    evaluator = NovelEvaluator(planner)

    # 2. Phase 8 Components
    build_phase_8_characters()
    theme_engine = ThematicArchitecture(
        central_question="Can an authentic triumph emerge from a web of desperate, comical pretenses?",
        polarity=ThematicPolarity(
            thesis="Rigid Victorian propriety and aristocratic appearance define social worth.",
            antithesis="The chaotic, undignified reality of human accidents and physical decay.",
            synthesis="The accidental invention of Modernist Art bridges absurdity and social triumph.",
        ),
        primary_motif="The squashed vegetable as modern masterpiece",
    )
    stakes_matrix = ReaderStakesMatrix(
        personal_stakes="Disinheritance and domestic ruin for Reginald.",
        social_stakes="Total public exposure at the Hampshire Horticultural Gala.",
        philosophical_stakes="Can artifice and absurdity produce authentic human triumph?",
        suspense_hook="Every inspection by the Countess or Vicar threatens total ruin.",
    )
    emo_tracker = EmotionalArcTracker()
    story_director = StoryDirector()
    critic = ChapterCritic()
    live_canon = LiveCanonManager()

    # 3. Instantiate GGUFWriter with CUDA acceleration
    logger.info("Instantiating GGUFWriter with CUDA GPU offload...")
    t_load = time.time()
    gguf_writer = GGUFWriter(
        model_path=model_path,
        n_ctx=4096,
        n_gpu_layers=-1,
        verbose=False,
    )
    logger.info(f"GGUFWriter initialized in {time.time() - t_load:.2f}s.")

    # 4. Authoring Subsystems with 4B Writer Backend & Phase 8 Intelligence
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
    targeted_reviser_4b = TargetedChapterReviser(
        generator=generator_4b,
        invariant_checker=plot_checker,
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
        director=story_director,
        critic=critic,
        targeted_reviser=targeted_reviser_4b,
        live_canon=live_canon,
        theme=theme_engine,
        stakes=stakes_matrix,
    )

    continuity_manager = ContinuityManager()
    continuity_checker = CrossChapterContinuityChecker()

    # 5. Build and Enrich Blueprints with Dramatic Functions
    raw_blueprints = {
        1: build_chapter_1_blueprint(),
        2: build_chapter_2_blueprint(),
        3: build_chapter_3_blueprint(),
        **CHAPTER_BLUEPRINTS,
    }
    blueprints = {
        ch: planner.enrich_blueprint_with_dramatic_functions(raw_blueprints[ch])
        for ch in range(1, 11)
    }

    chapter_outputs: Dict[int, ChapterOutput] = {}
    checkpoints: Dict[int, ChapterStateCheckpoint] = {}
    manuscripts: Dict[int, str] = {}
    critic_reports: Dict[int, Dict[str, Any]] = {}

    # =========================================================================
    # CHECK FOR COMPLETED CHAPTERS OR RUN SEQUENTIAL GENERATION LOOP
    # =========================================================================
    existing_files = sorted(list(manuscript_dir.glob("chapter_*_*.md")))
    if len(existing_files) == 10:
        logger.info(f"Detected all 10 Phase 8 manuscripts on disk in '{manuscript_dir.name}'. Loading and evaluating...")
        for ch_num, f_path in enumerate(existing_files, 1):
            text = f_path.read_text(encoding="utf-8")
            manuscripts[ch_num] = text
            bp = blueprints[ch_num]
            lit_score = comedy_auditor.audit(text, story_bible=bible).literary_scorecard
            evaluator.record_chapter_audit(
                chapter_num=ch_num,
                title=bp.title,
                chapter_text=text,
                continuity_res=None,
                literary_scorecard=lit_score,
            )
            # Track emotional arc
            for scene_bp in bp.scenes:
                emo_tracker.record_movement(
                    chapter_num=ch_num,
                    scene_num=scene_bp.scene_number,
                    movement=scene_bp.emotional_movement,
                    dominant_emotion=scene_bp.emotional_movement.split("->")[-1].strip(),
                )
    else:
        current_state = None
        for ch_num in range(1, 11):
            bp = blueprints[ch_num]
            logger.info(f"\n{'='*60}")
            logger.info(f">>> [PHASE 8A] GENERATING CHAPTER {ch_num}/10: '{bp.title}'")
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

            # Generate Chapter via Phase 8 Orchestrator
            ch_out = orchestrator_4b.generate_chapter(
                blueprint=bp,
                bible=bible,
                initial_state=current_state,
            )
            dur_ch = time.time() - t_ch_start
            chapter_outputs[ch_num] = ch_out
            manuscripts[ch_num] = ch_out.full_text
            critic_reports[ch_num] = ch_out.critic_report

            # Write manuscript to disk
            slug = bp.title.lower().replace(" ", "_").replace("'", "")
            manuscript_file = manuscript_dir / f"chapter_{ch_num:02d}_{slug}.md"
            manuscript_file.write_text(ch_out.full_text, encoding="utf-8")
            logger.info(f"Chapter {ch_num} written ({ch_out.total_words} words, {dur_ch:.2f}s) -> {manuscript_file.name}")

            # Track emotional arc
            for scene_bp in bp.scenes:
                emo_tracker.record_movement(
                    chapter_num=ch_num,
                    scene_num=scene_bp.scene_number,
                    movement=scene_bp.emotional_movement,
                    dominant_emotion=scene_bp.emotional_movement.split("->")[-1].strip(),
                )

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
    # COMPILE COMPLETE MASTERPIECE MANUSCRIPT
    # =========================================================================
    masterpiece_novel_path = out_dir / "The_Hampshire_Horticultural_Conspiracy_Masterpiece_Edition.md"
    with open(masterpiece_novel_path, "w", encoding="utf-8") as f:
        f.write("# The Hampshire Horticultural Conspiracy (Masterpiece Edition)\n")
        f.write("### A Comic Novel in Ten Chapters\n")
        f.write("Penned by **AI Author Studio Phase 8 Engine** (Dual-Track 4B Gemma Writer + 1.5B Controller)\n\n")
        f.write("---\n\n")
        for ch_num in range(1, 11):
            f.write(manuscripts[ch_num])
            f.write("\n\n---\n\n")
    logger.info(f"Full Masterpiece Novel Compiled -> {masterpiece_novel_path}")

    # =========================================================================
    # LOAD PHASE 7 BASELINE FOR CONTROLLED COMPARISON
    # =========================================================================
    phase_7_eval_file = WORKSPACE_ROOT / "reports" / "phase_7_novel" / "novel_evaluation_report.json"
    phase_7_data = {}
    if phase_7_eval_file.exists():
        with open(phase_7_eval_file, "r", encoding="utf-8") as f:
            phase_7_data = json.load(f)

    novel_eval = evaluator.evaluate_full_novel(manuscripts)

    # Calculate Cliché & AI-Prose Metrics on Phase 7 vs Phase 8
    p7_cliche_count = 0
    p8_cliche_count = 0
    p7_manuscript_path = WORKSPACE_ROOT / "reports" / "phase_7_novel" / "The_Hampshire_Horticultural_Conspiracy_Complete_Novel.md"
    if p7_manuscript_path.exists():
        p7_full_text = p7_manuscript_path.read_text(encoding="utf-8")
        p7_critic_rep = critic.audit_chapter(1, p7_full_text)
        p7_cliche_count = len(p7_critic_rep.diagnoses)

    p8_full_text = masterpiece_novel_path.read_text(encoding="utf-8")
    p8_critic_rep = critic.audit_chapter(1, p8_full_text)
    p8_cliche_count = len(p8_critic_rep.diagnoses)

    cliche_reduction_pct = (
        round(((p7_cliche_count - p8_cliche_count) / max(1, p7_cliche_count)) * 100, 1)
        if p7_cliche_count > 0 else 0.0
    )

    # =========================================================================
    # CREATE BLIND EVALUATION PACK FOR HUMAN READERS
    # =========================================================================
    logger.info("Generating Blind Evaluation Pack for human evaluation...")
    blind_manifest = []
    # Sample 3 chapters for blind reading: Early (Ch 1), Middle (Ch 5), Climax (Ch 10)
    for ch_idx in [1, 5, 10]:
        p7_ch_file = list((WORKSPACE_ROOT / "reports" / "phase_7_novel" / "manuscripts").glob(f"chapter_{ch_idx:02d}_*.md"))
        p8_ch_file = list(manuscript_dir.glob(f"chapter_{ch_idx:02d}_*.md"))

        if p7_ch_file and p8_ch_file:
            t7 = p7_ch_file[0].read_text(encoding="utf-8")
            t8 = p8_ch_file[0].read_text(encoding="utf-8")

            # Randomize Version A vs Version B
            versions = [("Phase 7", t7), ("Phase 8", t8)]
            random.seed(42 + ch_idx)
            random.shuffle(versions)

            key_map = {
                "Version_A": versions[0][0],
                "Version_B": versions[1][0],
            }

            blind_file = blind_pack_dir / f"chapter_{ch_idx:02d}_blind_comparison.md"
            with open(blind_file, "w", encoding="utf-8") as f:
                f.write(f"# Blind Literary Evaluation: Chapter {ch_idx}\n\n")
                f.write("> **Instructions for Reviewer**: Please read both Version A and Version B without bias. "
                        "Rate each version on:\n"
                        "1. **Prose Originality & Vitality** (1-10): Which version has fresher phrasing and fewer clichés?\n"
                        "2. **Character Agency** (1-10): In which version do characters make active, consequential choices?\n"
                        "3. **Comedic Timing & Subtext** (1-10): Which dialogue feels sharper and more rhythmically balanced?\n"
                        "4. **Overall Preference**: Which version would you voluntarily continue reading?\n\n")
                f.write("## === VERSION A ===\n\n")
                f.write(versions[0][1])
                f.write("\n\n---\n\n## === VERSION B ===\n\n")
                f.write(versions[1][1])
                f.write("\n\n")

            blind_manifest.append({
                "chapter": ch_idx,
                "file": blind_file.name,
                "key": key_map,
            })

    key_file = blind_pack_dir / "blind_evaluation_key.json"
    key_file.write_text(json.dumps(blind_manifest, indent=2), encoding="utf-8")

    # =========================================================================
    # COMPILE BENCHMARK REPORT
    # =========================================================================
    # No invented fallbacks: a missing Phase 7 report means "no baseline", not 7.13.
    p7_composite = phase_7_data.get("mean_overall_composite")
    p8_composite = novel_eval.mean_composite_score
    p7_words = phase_7_data.get("total_novel_words")
    total_words_novel = novel_eval.total_words

    report_dict = {
        "benchmark": "Phase 8A Masterpiece Engine Controlled Benchmark",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "total_duration_minutes": round(total_duration / 60, 2),
        "writer_model": model_path,
        "engineering_invariants": {
            "context_isolation_passed": novel_eval.zero_raw_leakage_across_all_chapters,
            "prop_regressions": sum(len(r.prop_contradictions) for r in evaluator.chapter_records),
            "knowledge_leaks": sum(len(r.knowledge_leaks) for r in evaluator.chapter_records),
        },
        "craft_metrics": {
            "phase_7_mean_composite": p7_composite,
            "phase_8_mean_composite": p8_composite,
            "composite_delta": round(p8_composite - p7_composite, 2) if p7_composite is not None else None,
            "phase_7_words": p7_words,
            "phase_8_words": total_words_novel,
            "phase_7_diagnosed_cliches": p7_cliche_count,
            "phase_8_diagnosed_cliches": p8_cliche_count,
            "cliche_reduction_percent": cliche_reduction_pct,
            "setups_realized": f"{sum(1 for e in novel_eval.setup_payoff_matrix if e['status'] == 'REALIZED')}/{len(novel_eval.setup_payoff_matrix)}",
            "callbacks_realized_pct": novel_eval.mean_callback_fulfillment,
            "character_agency_progression": [c["stance"] for c in novel_eval.character_agency_progression],
            "live_canon_elements_active": len(live_canon.active_canon_elements),
            "live_canon_deferred": len(live_canon.latent_candidates),
        },
        "blind_evaluation_pack": {
            "directory": str(blind_pack_dir),
            "blinded_chapters": [m["chapter"] for m in blind_manifest],
            "key_file": str(key_file),
        },
    }

    report_json_path = out_dir / "benchmark_report.json"
    with open(report_json_path, "w", encoding="utf-8") as f:
        json.dump(report_dict, f, indent=2)

    # Markdown Report
    report_md_path = out_dir / "benchmark_report.md"
    with open(report_md_path, "w", encoding="utf-8") as f:
        f.write("# Phase 8A: Masterpiece Engine Controlled Benchmark Report\n\n")
        eng = report_dict["engineering_invariants"]
        sp_realized = sum(1 for e in novel_eval.setup_payoff_matrix if e["status"] == "REALIZED")
        sp_total = len(novel_eval.setup_payoff_matrix)

        def _status(ok: bool) -> str:
            return "PASSED" if ok else "FAILED"

        def _delta(new_val, old_val, fmt: str) -> str:
            return format(new_val - old_val, fmt) if old_val is not None else "n/a (no Phase 7 baseline)"

        f.write("## 1. Executive Summary\n")
        f.write("Phase 8A generated the 10-chapter comic novel *The Hampshire Horticultural Conspiracy* with Story Director "
                "guidance, character psychology, scene-level dramatic functions, chapter-critic audits, surgical paragraph "
                "revisions and live canon emergence. All numbers below are measured; literary quality is left to the blind "
                "human evaluation pack.\n\n")

        f.write("## 2. Engineering Verification (Hard Constraints)\n\n")
        f.write("| Invariant Check | Phase 8A Engine | Status |\n")
        f.write("| :--- | :---: | :---: |\n")
        f.write(f"| **Context Isolation (no raw prior text)** | {eng['context_isolation_passed']} | {_status(eng['context_isolation_passed'])} |\n")
        f.write(f"| **Knowledge Leaks** | {eng['knowledge_leaks']} | {_status(eng['knowledge_leaks'] == 0)} |\n")
        f.write(f"| **Prop Regressions** | {eng['prop_regressions']} | {_status(eng['prop_regressions'] == 0)} |\n\n")

        f.write("## 3. Craft & Literary Intelligence Comparison\n\n")
        f.write("| Metric | Phase 7 Baseline | Phase 8A | Delta |\n")
        f.write("| :--- | :---: | :---: | :---: |\n")
        f.write(f"| **Heuristic Composite (not a quality measure)** | {p7_composite} | {p8_composite} | {_delta(p8_composite, p7_composite, '+.2f')} |\n")
        f.write(f"| **Total Manuscript Words** | {p7_words} | {total_words_novel} | {_delta(total_words_novel, p7_words, '+')} |\n")
        f.write(f"| **Diagnosed Clichés / Purple Prose** | {p7_cliche_count} | {p8_cliche_count} | {cliche_reduction_pct}% reduction |\n")
        f.write(f"| **Setup / Payoff Realization** | — | {sp_realized}/{sp_total} | — |\n")
        f.write(f"| **Callback Realization** | — | {novel_eval.mean_callback_fulfillment}% | — |\n")
        f.write(f"| **Live Canon Active Elements** | — | {len(live_canon.active_canon_elements)} | — |\n")
        f.write(f"| **Live Canon Latent Elements** | — | {len(live_canon.latent_candidates)} | — |\n\n")

        f.write("## 4. Emotional Arc & Dramatic Movement\n\n")
        f.write("Every scene in Phase 8A was executed under explicit scene dramatic blueprints:\n\n")
        f.write("| Chapter | Title | Thematic Function | Emotional Movement |\n")
        f.write("| :---: | :--- | :--- | :--- |\n")
        for ch in range(1, 11):
            bp = blueprints[ch]
            sc1 = bp.scenes[0]
            f.write(f"| {ch} | {bp.title} | {sc1.thematic_function} | {sc1.emotional_movement} |\n")

        f.write("\n## 5. Blind Human Evaluation Pack\n\n")
        f.write("As mandated by the Phase 8 specification, **the automated evaluator does not declare a masterpiece**. "
                "A blinded human evaluation pack has been exported to:\n"
                f"`{blind_pack_dir}`\n\n"
                "Contains blinded, randomized head-to-head chapter pairs (Version A vs. Version B) for:\n"
                "- Chapter 1 (Opening crisis)\n"
                "- Chapter 5 (Midpoint escalation & spy confrontation)\n"
                "- Chapter 10 (Climactic exhibition & Modernist triumph)\n\n"
                "Reviewer evaluation key is securely externalized in `blind_evaluation_key.json`.\n")

    logger.info(f"============================================================")
    logger.info(f"[PHASE 8A BENCHMARK COMPLETE in {total_duration/60:.2f} min]")
    logger.info(f"Novel Words: {total_words_novel} | Cliché Reduction: {cliche_reduction_pct}%")
    logger.info(f"Report JSON: {report_json_path}")
    logger.info(f"Report MD:   {report_md_path}")
    logger.info(f"============================================================")


if __name__ == "__main__":
    run_phase_8a_masterpiece_benchmark()
