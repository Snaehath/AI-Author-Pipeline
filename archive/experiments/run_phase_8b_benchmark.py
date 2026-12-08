"""
Phase 8B: Targeted Quality Refinement Benchmark & 6-Chapter Masterpiece Evaluation.

Executes a 3-way controlled comparison:
- Phase 7 (Baseline structural continuity)
- Phase 8A (Frozen baseline: 7-pillar psychology, theme engine, critic & targeted reviser, live canon)
- Phase 8B (Phase 8A + Catchphrase Frequency Gate + Beat Boundary Validator + 280-token dialogue budget)

Evaluates:
- Level 1: Engineering Invariants (0 leakage, 0 knowledge leaks, 0 prop regressions, 0 plot violations, 0 canon corruption, 0 boundary failures)
- Level 2: Craft Metrics (Boundary repair rate, catchphrase saturation & cooldown metrics, tokens/words per beat, cliché count, callbacks, setup/payoff)
- Level 3: 6-Chapter Blind Human Evaluation Pack (Chapters 1, 3, 5, 7, 8, 10 randomized per chapter across Versions A, B, C)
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
from AI_Author.pipeline.authoring.character_psychology import (
    DeepCharacterModel,
    PsychologicalPillars,
    SceneDramaticDrive,
    CharacterStakes,
)
from AI_Author.pipeline.authoring.theme_engine import (
    ThematicArchitecture,
    ThematicPolarity,
)
from AI_Author.pipeline.authoring.story_director import StoryDirector
from AI_Author.pipeline.authoring.chapter_critic import ChapterCritic
from AI_Author.pipeline.authoring.targeted_chapter_reviser import TargetedChapterReviser
from AI_Author.pipeline.authoring.live_canon import LiveCanonManager
from AI_Author.pipeline.inference.gguf_writer import GGUFWriter
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Experiments.Phase8BBenchmark")


def build_phase_8b_characters() -> Dict[str, DeepCharacterModel]:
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


def generate_6_chapter_blind_pack(
    phase_7_dir: Path,
    phase_8a_dir: Path,
    phase_8b_dir: Path,
    output_pack_dir: Path,
) -> Dict[str, Any]:
    """
    Creates randomized blind comparisons for Chapters 1, 3, 5, 7, 8, and 10
    comparing Phase 7 vs Phase 8A vs Phase 8B.
    """
    output_pack_dir.mkdir(parents=True, exist_ok=True)
    target_chapters = [1, 3, 5, 7, 8, 10]
    chapter_purposes = {
        1: "Opening / Voice",
        3: "Early Development",
        5: "Midpoint / Crisis",
        7: "Escalation",
        8: "Inquest / Pressure",
        10: "Climax / Comic Resolution",
    }

    key_manifest: Dict[str, Any] = {
        "test_name": "Phase 7 vs Phase 8A vs Phase 8B 6-Chapter Blind Evaluation",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "chapters": {},
    }

    for ch_num in target_chapters:
        # Find manuscript files
        p7_files = list(phase_7_dir.glob(f"chapter_{ch_num:02d}_*.md"))
        p8a_files = list(phase_8a_dir.glob(f"chapter_{ch_num:02d}_*.md"))
        p8b_files = list(phase_8b_dir.glob(f"chapter_{ch_num:02d}_*.md"))

        if not p7_files or not p8a_files or not p8b_files:
            logger.warning(f"Missing chapter {ch_num} in one of the directories. Skipping blind pack for Ch {ch_num}.")
            continue

        p7_text = p7_files[0].read_text(encoding="utf-8")
        p8a_text = p8a_files[0].read_text(encoding="utf-8")
        p8b_text = p8b_files[0].read_text(encoding="utf-8")

        # Randomize order to prevent positional bias
        versions = [
            ("Phase 7", p7_text),
            ("Phase 8A", p8a_text),
            ("Phase 8B", p8b_text),
        ]
        random.seed(42 + ch_num)  # Deterministic seed per chapter
        random.shuffle(versions)

        version_labels = ["Version A", "Version B", "Version C"]
        mapping = {}
        for label, (v_name, _) in zip(version_labels, versions):
            mapping[label] = v_name

        key_manifest["chapters"][f"Chapter_{ch_num:02d}"] = {
            "purpose": chapter_purposes.get(ch_num, ""),
            "mapping": mapping,
        }

        # Write blinded comparison markdown
        comparison_md_lines = [
            f"# Chapter {ch_num} Blind Quality Evaluation",
            f"**Dramatic Function:** {chapter_purposes.get(ch_num, '')}",
            "",
            "Please evaluate the three versions below without knowing which model or architecture generated them.",
            "",
            "---",
            "",
            f"# {version_labels[0]}",
            "",
            versions[0][1],
            "",
            "---",
            "",
            f"# {version_labels[1]}",
            "",
            versions[1][1],
            "",
            "---",
            "",
            f"# {version_labels[2]}",
            "",
            versions[2][1],
            "",
            "---",
            "",
            "## Reader Scorecard",
            "1. Which version is better written? (A / B / C)",
            "2. Which has stronger character agency? (A / B / C)",
            "3. Which feels less AI-generated? (A / B / C)",
            "4. Which has better emotional impact? (A / B / C)",
            "5. Which has better comedic timing? (A / B / C)",
            "6. Which has stronger prose? (A / B / C)",
            "7. Which would you continue reading? (A / B / C)",
            "8. What specifically made the preferred version better?",
        ]

        out_file = output_pack_dir / f"Chapter_{ch_num:02d}_Blind_Comparison.md"
        out_file.write_text("\n".join(comparison_md_lines), encoding="utf-8")
        logger.info(f"Wrote blind comparison for Chapter {ch_num} to: {out_file}")

    # Write key
    key_file = output_pack_dir / "blind_evaluation_key_6ch.json"
    key_file.write_text(json.dumps(key_manifest, indent=2), encoding="utf-8")
    logger.info(f"Wrote 6-chapter blind evaluation key to: {key_file}")

    # Write overall questionnaire
    questionnaire_file = output_pack_dir / "BLIND_EVALUATION_QUESTIONNAIRE.md"
    questionnaire_content = """# 6-Chapter Blind Evaluation Questionnaire (Phase 7 vs Phase 8A vs Phase 8B)

This evaluation pack compares three versions of six strategic chapters from *The Hampshire Horticultural Conspiracy*:
- **Chapter 1**: Opening & Character Voice Establishment
- **Chapter 3**: Early Comedic Escalation
- **Chapter 5**: Midpoint Crisis & Antagonist Confrontation
- **Chapter 7**: Late Escalation & Social Ruin Stakes
- **Chapter 8**: The Horticultural Inquest (Psychological Pressure)
- **Chapter 10**: Grand Climax & Comic Resolution

---

## Instructions for Human Evaluator
For each chapter file (`Chapter_01_Blind_Comparison.md`, etc.), read all three versions (Version A, Version B, Version C) and answer:

| Question | Chapter 1 | Chapter 3 | Chapter 5 | Chapter 7 | Chapter 8 | Chapter 10 |
|---|---|---|---|---|---|---|
| **1. Which version is better written?** | | | | | | |
| **2. Which has stronger character agency?** | | | | | | |
| **3. Which feels less AI-generated?** | | | | | | |
| **4. Which has better emotional impact?** | | | | | | |
| **5. Which has better comedic timing?** | | | | | | |
| **6. Which has stronger prose?** | | | | | | |
| **7. Which would you continue reading?** | | | | | | |

### Qualitative Analysis:
For each chapter, note specifically:
- What made the winning version stand out?
- Did any version suffer from repetitive catchphrases (*"By Jove!"*, *"dashed catastrophe"*), cut-off sentences, or purple prose?
"""
    questionnaire_file.write_text(questionnaire_content, encoding="utf-8")
    return key_manifest


def run_phase_8b_benchmark(
    model_path: str = r"D:\models\gemma-3-4b-null-space-abliterated-writer-q4_k_m.gguf",
) -> None:
    start_time = time.time()
    logger.info("============================================================")
    logger.info("Starting Phase 8B: Targeted Quality Refinement Benchmark")
    logger.info("Controlled 3-Way Evaluation: Phase 7 vs Phase 8A vs Phase 8B")
    logger.info("Novel: 'The Hampshire Horticultural Conspiracy' (10 Chapters)")
    logger.info(f"Writer Model: {model_path}")
    logger.info("============================================================")

    # Output directory
    out_dir = WORKSPACE_ROOT / "reports" / "phase_8b_masterpiece"
    manuscript_dir = out_dir / "manuscripts"
    manuscript_dir.mkdir(parents=True, exist_ok=True)
    blind_pack_dir = out_dir / "blind_evaluation_pack_6ch"
    blind_pack_dir.mkdir(parents=True, exist_ok=True)

    # 1. Initialize Novel Architecture
    planner = NovelPlanner()
    bible = planner.get_bible()

    # 2. Phase 8 Components
    build_phase_8b_characters()
    theme_engine = ThematicArchitecture(
        central_question="Does maintaining a polished facade of aristocratic dignity justify any degree of manic deceit?",
        polarity=ThematicPolarity(
            thesis="Polished Pretense & Absurd Deception",
            antithesis="Radical Truth & Authentic Ruin",
        ),
        primary_motif="An oversized, prize marrow that looks majestic on the outside while rotting into liquid mush beneath.",
    )
    story_director = StoryDirector()
    chapter_critic = ChapterCritic()
    live_canon = LiveCanonManager()

    # 3. Model Backends
    logger.info("Loading Gemma 3 4B Writer Backend on CUDA...")
    writer_backend = GGUFWriter(model_path=model_path, n_ctx=4096, n_gpu_layers=-1)

    # 4. Orchestration Pipeline
    beat_gen = BeatGenerator(writer_backend=writer_backend)
    targeted_reviser = TargetedChapterReviser(generator=beat_gen)
    composer = SceneComposer(generator=beat_gen)
    orchestrator = ChapterOrchestrator(
        composer=composer,
        director=story_director,
        critic=chapter_critic,
        targeted_reviser=targeted_reviser,
        live_canon=live_canon,
        theme=theme_engine,
    )

    # 5. Continuity Framework
    continuity_mgr = ContinuityManager(workspace_root=WORKSPACE_ROOT)
    continuity_checker = CrossChapterContinuityChecker()

    # Chapter Blueprints
    raw_bps = [
        build_chapter_1_blueprint(),
        build_chapter_2_blueprint(),
        build_chapter_3_blueprint(),
    ] + [CHAPTER_BLUEPRINTS[n] for n in sorted(CHAPTER_BLUEPRINTS)]

    blueprints = [planner.enrich_blueprint_with_dramatic_functions(bp) for bp in raw_bps]

    # Run 10-Chapter Generation Loop
    chapter_outputs: List[ChapterOutput] = []
    checkpoint_history: List[ChapterStateCheckpoint] = []
    initial_scores = []
    final_scores = []
    total_words = 0
    cliche_counts = 0
    purple_counts = 0
    total_beats = 0

    state = None
    for bp in blueprints:
        logger.info(f"\n>>> [PHASE 8B] Processing Chapter {bp.chapter_num}/10: {bp.title} <<<")
        t_ch_start = time.time()

        ch_out = orchestrator.generate_chapter(
            blueprint=bp,
            bible=bible,
            output_dir=manuscript_dir,
            initial_state=state,
        )
        ch_elapsed = round(time.time() - t_ch_start, 2)
        logger.info(f"Chapter {bp.chapter_num} finished in {ch_elapsed}s.")

        chapter_outputs.append(ch_out)
        initial_scores.append(ch_out.initial_score)
        final_scores.append(ch_out.final_score)
        total_words += ch_out.total_words
        total_beats += sum(len(s.beat_results) for s in ch_out.scenes)

        critic_rep = ch_out.critic_report
        cliche_counts += len(critic_rep.get("cliche_flags", []))
        purple_counts += len(critic_rep.get("purple_prose_flags", []))

        # Checkpoint state
        last_scene = ch_out.scenes[-1]
        active_state = last_scene.final_state
        chk = ChapterStateCheckpoint(
            chapter_num=bp.chapter_num,
            title=bp.title,
            current_characters=active_state.get("current_characters", []),
            props_present=active_state.get("props", []),
            known_facts=active_state.get("known_facts", []),
            hidden_facts=active_state.get("hidden_facts", []),
            active_conflicts=active_state.get("active_conflicts", []),
            running_jokes_used=active_state.get("used_jokes", []),
            callbacks_fulfilled=ch_out.callbacks_fulfilled,
            chapter_summary=f"Chapter {bp.chapter_num}: {ch_out.full_text[:120]}...",
        )
        continuity_mgr.save_checkpoint(chk)
        checkpoint_history.append(chk)

        # Context isolation: carry only structured state forward
        from AI_Author.pipeline.authoring.authoring_state import AuthoringState
        state = AuthoringState(
            current_chapter=bp.chapter_num + 1,
            hidden_facts=list(active_state.get("hidden_facts", [])),
            pending_callbacks=list(bp.callbacks_planned),
            embarrassment_level=active_state.get("embarrassment_level", 0),
            escalation_level=active_state.get("escalation_level", 0),
            props=list(active_state.get("props", [])),
            phrase_usage_counts=dict(active_state.get("phrase_usage_counts", {})),
            phrase_last_seen_beat=dict(active_state.get("phrase_last_seen_beat", {})),
            phrase_cooldown_beats=active_state.get("phrase_cooldown_beats", 3),
        )

    total_generation_time = round(time.time() - start_time, 2)

    # 6. Assemble Full Novel Manuscript
    full_novel_path = out_dir / "The_Hampshire_Horticultural_Conspiracy_Phase_8B.md"
    novel_sections = [
        "# The Hampshire Horticultural Conspiracy",
        "## A Comic Novel of Manners, Deception, and Giant Produce",
        "*Phase 8B Refined Masterpiece Edition*\n",
    ]
    for ch in chapter_outputs:
        novel_sections.append(ch.full_text)
    full_novel_text = "\n\n---\n\n".join(novel_sections)
    full_novel_path.write_text(full_novel_text, encoding="utf-8")
    logger.info(f"Full Phase 8B Novel compiled and written to: {full_novel_path}")

    # 7. Evaluate Invariants & Contracts
    leakage_detected = 0
    knowledge_leaks = 0
    prop_regressions = 0

    for i in range(1, len(checkpoint_history)):
        c_prior = checkpoint_history[i - 1]
        c_next = checkpoint_history[i]
        contract = get_contract_for_transition(c_prior.chapter_num, c_next.chapter_num)
        audit = continuity_checker.check_transition(contract, c_prior, c_next)
        if not audit.passed:
            for f in audit.failures:
                if "leakage" in f.lower():
                    leakage_detected += 1
                elif "knowledge" in f.lower():
                    knowledge_leaks += 1
                elif "prop" in f.lower():
                    prop_regressions += 1

    # 8. Boundary Validator & Catchphrase Statistics
    b_stats = beat_gen.boundary_stats
    manuscript_grounding = beat_gen.grounding.check(full_novel_text, bible)
    phrase_counts = state.phrase_usage_counts if state else {}

    # Calculate average beat stats
    words_per_beat = round(total_words / max(1, total_beats), 1)
    avg_score = round(sum(final_scores) / len(final_scores), 2)
    initial_avg = round(sum(initial_scores) / len(initial_scores), 2)

    # 9. Compile Benchmark Report
    report_dict = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "generation_time_seconds": total_generation_time,
        "total_words": total_words,
        "total_beats": total_beats,
        "words_per_beat": words_per_beat,
        "average_initial_score": initial_avg,
        "average_final_score": avg_score,
        "level_1_engineering": {
            "hard_invariant_failures": leakage_detected + knowledge_leaks + prop_regressions,
            "leakage_detected": leakage_detected,
            "knowledge_leaks": knowledge_leaks,
            "prop_regressions": prop_regressions,
            "final_boundary_failures": b_stats.get("final_failures", 0),
            "entity_grounding": {
                **beat_gen.grounding_stats,
                "manuscript_source_leaks": manuscript_grounding.source_leaks,
                "manuscript_ungrounded_names": manuscript_grounding.ungrounded_names,
            },
        },
        "level_2_craft": {
            "cliche_detections": cliche_counts,
            "purple_prose_detections": purple_counts,
            "boundary_repair_rate": {
                "total_beats": b_stats.get("total_beats", 0),
                "initial_failures": b_stats.get("initial_failures", 0),
                "safe_repairs": b_stats.get("safe_repairs", 0),
                "regenerations": b_stats.get("regenerations", 0),
                "final_failures": b_stats.get("final_failures", 0),
            },
            "catchphrase_metrics": {
                "phrase_usage_counts": phrase_counts,
                "cooldown_beats": 3,
            },
        },
    }

    report_json_path = out_dir / "benchmark_report.json"
    report_json_path.write_text(json.dumps(report_dict, indent=2), encoding="utf-8")

    # Generate 6-Chapter Blind Pack comparing Phase 7 vs 8A vs 8B
    phase_7_dir = WORKSPACE_ROOT / "reports" / "phase_7_novel" / "manuscripts"
    phase_8a_dir = WORKSPACE_ROOT / "reports" / "phase_8a_masterpiece" / "manuscripts"
    generate_6_chapter_blind_pack(
        phase_7_dir=phase_7_dir,
        phase_8a_dir=phase_8a_dir,
        phase_8b_dir=manuscript_dir,
        output_pack_dir=blind_pack_dir,
    )

    logger.info(f"\n=== [PHASE 8B BENCHMARK COMPLETE] ===")
    logger.info(f"Total Words: {total_words} | Total Time: {total_generation_time}s")
    logger.info(f"Boundary Initial Failures: {b_stats.get('initial_failures', 0)}, Safe Repairs: {b_stats.get('safe_repairs', 0)}, Regenerations: {b_stats.get('regenerations', 0)}, Final Failures: {b_stats.get('final_failures', 0)}")
    logger.info(f"Catchphrase Usages: {phrase_counts}")
    logger.info(f"Report: {report_json_path}")
    logger.info(f"Blind Pack: {blind_pack_dir}")


if __name__ == "__main__":
    run_phase_8b_benchmark()
