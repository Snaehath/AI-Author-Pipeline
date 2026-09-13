"""
Full Chapter Generation Pipeline Execution (AI Author Studio Phase 5).

Runs Unit 4 (Multi-Scene Chapter Generation) and Unit 5 (Full Chapter Two-Layer Audit & Revision)
to produce a complete comedic chapter.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

# Path resolution
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))
if str(WORKSPACE_ROOT.parent) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT.parent))

from AI_Author.pipeline.authoring.comic_blueprint import (
    ChapterBlueprint,
    SceneBlueprint,
    ComedicBeat,
    CharacterSpec,
)
from AI_Author.pipeline.authoring.authoring_state import StoryBible, AuthoringState
from AI_Author.pipeline.authoring.beat_generator import BeatGenerator
from AI_Author.pipeline.authoring.comedy_auditor import ComedyAuditor
from AI_Author.pipeline.authoring.beat_reviser import BeatReviser
from AI_Author.pipeline.authoring.scene_composer import SceneComposer
from AI_Author.pipeline.authoring.chapter_orchestrator import ChapterOrchestrator
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Experiments.FullChapterGen")


def build_full_chapter_story_bible() -> StoryBible:
    """Builds StoryBible for Chapter 1: The Affair of the Prize Marrow."""
    bible = StoryBible(
        title="The Code of the Finches",
        premise="Lord Reginald Finch must survive a weekend country party hosted by his formidable Aunt Agatha after accidentally obliterating her prize vegetable.",
        setting="Highclere Manor, Hampshire, August 1926",
        timeline="Saturday afternoon, 2:30 PM to 4:30 PM",
        important_objects={
            "Prize Marrow": "Flattened to pulp under Reginald's heel; hastily stuffed into the mahogany umbrella stand.",
            "Silver Teapot": "Pristine heirloom on the drawing room table.",
            "Umbrella Stand": "Victorian brass-banded mahogany receptacle in the vestibule emitting a suspicious fermented aroma.",
        },
        secrets=[
            {
                "fact": "Reginald smashed the prize marrow while attempting to demonstrate the Charleston.",
                "known_by": ["Lord Reginald Finch", "Barnaby"],
                "hidden_from": ["Aunt Agatha", "Vicar Goodfellow"],
            }
        ],
        running_jokes=[
            "Vegetables behaving as fugitive criminals",
            "Barnaby's obsession with pantry geometry",
            "Aunt Agatha's dread inquisitions",
        ],
        callbacks=[
            "The Charleston demonstration",
            "Fermented vegetable fumes",
            "Mahogany umbrella stand",
        ],
    )

    reginald = CharacterSpec(
        name="Lord Reginald Finch",
        archetype="POMPOUS_GENTLEMAN",
        voice_cadence="Breathless, enthusiastic aristocratic banter filled with grandiose vocabulary and sudden panics.",
        core_vulnerability="Paralyzing dread of Aunt Agatha's financial disinheritance; inability to withstand social embarrassment.",
        status_level=8,
        max_words_per_turn=25,
        catchphrases=["By Jove!", "Absolute dashed catastrophe!", "Old bean"],
        behavioral_contradiction="Believes himself a master of diplomacy while constantly stepping on domestic treasures.",
    )
    barnaby = CharacterSpec(
        name="Barnaby",
        archetype="PRAGMATIC_VALET",
        voice_cadence="Deadpan, minimalist, unflappable. Sentences strictly under 12 words.",
        core_vulnerability="A profound aesthetic objection to disordered neckties and pantry shelves.",
        status_level=3,
        max_words_per_turn=12,
        catchphrases=["Indeed, my Lord.", "Undoubtedly so, my Lord."],
        behavioral_contradiction="A valet whose mild, monosyllabic murmurs wield absolute control over his master.",
    )
    agatha = CharacterSpec(
        name="Aunt Agatha",
        archetype="IMPERIOUS_MATRIARCH",
        voice_cadence="Booming, inquisitorial sentences that demand instant submission.",
        core_vulnerability="Obsession with village social dominance and floral supremacy.",
        status_level=10,
        max_words_per_turn=25,
        catchphrases=["Do not mumble, Reginald!", "Preposterous nonsense!"],
        behavioral_contradiction="Preaches Christian meekness while terrifying the county magistracy.",
    )

    bible.add_character(reginald)
    bible.add_character(barnaby)
    bible.add_character(agatha)
    return bible


def build_full_chapter_blueprint() -> ChapterBlueprint:
    """Builds flexible 3-scene blueprint for Chapter 1."""
    # Scene 1: The Vestibule Crisis
    s1_beats = [
        ComedicBeat(
            beat_id="ch1_s1_b1_setup",
            mechanism="VERBAL_WIT",
            beat_type="NARRATIVE_BEAT",
            objective="Reginald contemplates the pleasant afternoon before remembering the catastrophe.",
            setup="Reginald lounges by the french windows in an immaculate flannel suit.",
            escalation_trigger="His gaze falls upon the green sticky residue adhering to the heel of his bespoke shoe.",
            payoff="He remembers with sudden horror that the prize marrow is currently wedged inside the umbrella stand.",
            target_tokens=180,
        ),
        ComedicBeat(
            beat_id="ch1_s1_b2_dialogue",
            mechanism="DEADPAN_REACTION",
            beat_type="DIALOGUE_EXCHANGE",
            objective="Reginald seeks emergency counsel from Barnaby.",
            setup="Barnaby enters carrying freshly pressed cravats.",
            escalation_trigger="Reginald frantically asks if an umbrella stand can be quietly buried in the rose garden.",
            payoff="Barnaby observes that Victorian furniture rarely thrives in horticultural soil.",
            target_tokens=260,
            dialogue_participants=["Lord Reginald Finch", "Barnaby"],
        ),
    ]
    scene_1 = SceneBlueprint(
        scene_id="scene_01_vestibule_crisis",
        scene_number=1,
        title="The Secret of the Umbrella Stand",
        setting="The Vestibule and Morning Room",
        characters_present=["Lord Reginald Finch", "Barnaby"],
        scene_objective="Assess the damage to the squashed marrow and establish a plan of concealment.",
        comedic_opportunity="Contrast between Reginald's manic terror and Barnaby's chilled valet pragmatism.",
        beats=s1_beats,
        props=["Umbrella Stand", "Sticky Shoe", "Silk Cravats"],
    )

    # Scene 2: The Drawing Room Inquisition
    s2_beats = [
        ComedicBeat(
            beat_id="ch1_s2_b1_irony",
            mechanism="DRAMATIC_IRONY",
            beat_type="NARRATIVE_BEAT",
            objective="Establish Aunt Agatha presiding over tea unaware of the impending vegetable disaster.",
            setup="Aunt Agatha sits erect as a cavalry sergeant behind the silver tea service.",
            escalation_trigger="She announces that the Horticultural Committee judges will arrive in precisely twenty minutes.",
            payoff="She compliments Reginald on the 'delightfully earthy, rustic fragrance' currently wafting into the hall.",
            target_tokens=180,
        ),
        ComedicBeat(
            beat_id="ch1_s2_b2_dialogue",
            mechanism="MISUNDERSTANDING",
            beat_type="DIALOGUE_EXCHANGE",
            objective="Reginald attempts to divert Agatha's attention from the foyer.",
            setup="Agatha prepares to inspect the front hall.",
            escalation_trigger="Reginald claims the vestibule is undergoing vital spiritual fumigation.",
            payoff="Agatha demands to know since when the Church of England required boiled squash for spiritual hygiene.",
            target_tokens=260,
            dialogue_participants=["Lord Reginald Finch", "Aunt Agatha"],
        ),
        ComedicBeat(
            beat_id="ch1_s2_b3_escalation",
            mechanism="ESCALATION",
            beat_type="NARRATIVE_BEAT",
            objective="The domestic tension reaches a boiling point.",
            setup="A sudden gust of wind rattles the vestibule door.",
            escalation_trigger="The heavy brass handle of the umbrella stand gives way with a metallic snap.",
            payoff="A slow, emerald-tinted trickle begins its majestic journey across the Persian hall runner toward Aunt Agatha's satin slippers.",
            target_tokens=190,
        ),
    ]
    scene_2 = SceneBlueprint(
        scene_id="scene_02_drawing_room_inquisition",
        scene_number=2,
        title="Tea, Temperance, and Trouble",
        setting="The Grand Drawing Room",
        characters_present=["Lord Reginald Finch", "Aunt Agatha", "Barnaby"],
        scene_objective="Prevent Aunt Agatha from discovering the decaying vegetable before tea concludes.",
        comedic_opportunity="Rising social embarrassment and dramatic irony under the eye of the family matriarch.",
        beats=s2_beats,
        props=["Silver Teapot", "Persian Hall Runner", "Satin Slippers"],
    )

    # Scene 3: The Climax and Absurd Payoff
    s3_beats = [
        ComedicBeat(
            beat_id="ch1_s3_b1_farce",
            mechanism="STATUS_REVERSAL",
            beat_type="NARRATIVE_BEAT",
            objective="The truth threatens to explode into complete social disgrace.",
            setup="Aunt Agatha stands and points an accusatory lorgnette at the green tide on the carpet.",
            escalation_trigger="Reginald attempts to step onto the stain to hide it, slipping and performing an accidental waltz across the polished floor.",
            payoff="He lands on one knee before his aunt, clutching half a broken cucumber frame in a posture of desperate devotion.",
            target_tokens=190,
        ),
        ComedicBeat(
            beat_id="ch1_s3_b2_callback",
            mechanism="CALLBACK",
            beat_type="DIALOGUE_EXCHANGE",
            objective="Barnaby delivers the absurd but socially infallible resolution.",
            setup="Aunt Agatha inhales for a shrieking condemnation.",
            escalation_trigger="Barnaby glides smoothly into the room with a silver tray and an urgent telegram.",
            payoff="Barnaby solemnly announces that Lord Emsworth's prize pig has conceded defeat to Reginald's avant-garde vegetable puree.",
            target_tokens=280,
            dialogue_participants=["Lord Reginald Finch", "Barnaby", "Aunt Agatha"],
            required_callback="The Charleston demonstration",
        ),
    ]
    scene_3 = SceneBlueprint(
        scene_id="scene_03_terrace_resolution",
        scene_number=3,
        title="The Victory of Puree",
        setting="The Grand Vestibule and Terrace",
        characters_present=["Lord Reginald Finch", "Barnaby", "Aunt Agatha"],
        scene_objective="Resolve the catastrophic vegetable squashing with family honor intact.",
        comedic_opportunity="Absurd status reversal and deadpan valet salvation.",
        beats=s3_beats,
        props=["Silver Tray", "Telegram", "Broken Cucumber Frame"],
    )

    return ChapterBlueprint(
        chapter_num=1,
        title="The Affair of the Prize Marrow",
        chapter_premise="Reginald accidentally squashes Aunt Agatha's prized horticultural exhibit and must survive tea through desperate deception and Barnaby's deadpan intervention.",
        dramatic_irony_secrets=[
            "Reginald destroyed the marrow attempting the Charleston.",
            "The green fluid seeping across the rug is Aunt Agatha's pride and joy.",
        ],
        callbacks_planned=[
            "The Charleston demonstration",
            "Mahogany umbrella stand",
            "Bespoke shoe residue",
        ],
        scenes=[scene_1, scene_2, scene_3],
    )


def run_full_chapter():
    logger.info("Initializing Phase 5 End-to-End Chapter Generation...")
    bible = build_full_chapter_story_bible()
    blueprint = build_full_chapter_blueprint()

    # Generator and orchestrator setup
    generator = BeatGenerator()
    auditor = ComedyAuditor()
    reviser = BeatReviser(generator=generator, auditor=auditor)
    composer = SceneComposer(generator=generator, auditor=auditor, reviser=reviser)
    orchestrator = ChapterOrchestrator(composer=composer, auditor=auditor)

    out_dir = WORKSPACE_ROOT / "reports" / "phase_5_chapter_1"
    out_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    chapter_out = orchestrator.generate_chapter(
        blueprint=blueprint,
        bible=bible,
        output_dir=out_dir,
        max_beat_revisions=1,
    )
    total_time = round(time.time() - t0, 2)

    logger.info(
        f"[OK] Full Chapter 1 Generated in {total_time}s! "
        f"Words: {chapter_out.total_words}. "
        f"Composite Score: {chapter_out.final_score:.2f}/10"
    )

    # Write executive report
    summary_report_path = WORKSPACE_ROOT / "reports" / "phase_5_chapter_generation_report.md"
    with open(summary_report_path, "w", encoding="utf-8") as f:
        f.write("# Phase 5 — Full Chapter Generation & Literary Audit Report\n\n")
        f.write("## Executive Summary\n")
        f.write(
            "Phase 5 successfully demonstrated the end-to-end AI Authoring Pipeline for the 1.5B model, "
            "progressing through the 5-step generation ladder (Paragraph -> Dialogue -> Scene -> Multi-scene -> Chapter Polish).\n\n"
        )
        f.write("### Chapter Metadata\n\n")
        f.write(f"- **Book Title:** *{bible.title}*\n")
        f.write(f"- **Chapter:** Chapter {chapter_out.chapter_num}: *{chapter_out.title}*\n")
        f.write(f"- **Total Word Count:** {chapter_out.total_words} words\n")
        f.write(f"- **Total Generation Time:** {total_time}s\n")
        f.write(f"- **Literary Quality Composite Score:** **{chapter_out.final_score:.2f}/10**\n")
        f.write(f"- **Callbacks Fulfilled:** {len(chapter_out.callbacks_fulfilled)} / {len(blueprint.callbacks_planned)}\n\n")

        f.write("### Two-Layer Audit Scorecard\n\n")
        scorecard = chapter_out.chapter_audit["literary_scorecard"]
        f.write("| Dimension | Score (/10) |\n| :--- | :---: |\n")
        f.write(f"| Prose Quality | {scorecard['prose_quality']:.1f} |\n")
        f.write(f"| Character Distinctiveness | {scorecard['character_distinctiveness']:.1f} |\n")
        f.write(f"| Dialogue Snappiness | {scorecard['dialogue']:.1f} |\n")
        f.write(f"| Comic Timing | {scorecard['comic_timing']:.1f} |\n")
        f.write(f"| Escalation Profile | {scorecard['escalation']:.1f} |\n")
        f.write(f"| Originality | {scorecard['originality']:.1f} |\n")
        f.write(f"| Coherence & Continuity | {scorecard['coherence']:.1f} |\n")
        f.write(f"| Comic Payoff / Clincher | {scorecard['payoff']:.1f} |\n")
        f.write(f"| Reader Entertainment | {scorecard['entertainment']:.1f} |\n")
        f.write(f"| **Overall Composite Score** | **{scorecard['overall_composite']:.2f}** |\n\n")

        f.write("---\n\n## Generated Chapter Prose\n\n")
        f.write(chapter_out.full_text)
        f.write("\n\n---\n\n## Scene Breakdown & Beat Progression\n\n")
        for s in chapter_out.scenes:
            f.write(f"### Scene {s.scene_number}: {s.title} ({s.word_count} words)\n")
            f.write(f"- **Setting:** {s.setting}\n")
            f.write(f"- **Scene Literary Score:** {s.scene_audit['literary_scorecard']['overall_composite']:.2f}/10\n")
            f.write(f"- **Beats Executed:** {len(s.beat_results)}\n\n")

    logger.info(f"Full Chapter Report written to: {summary_report_path}")


if __name__ == "__main__":
    run_full_chapter()
