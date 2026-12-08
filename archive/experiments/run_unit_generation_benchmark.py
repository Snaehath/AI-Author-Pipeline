"""
Unit 1 & Unit 2 Generation Benchmark (AI Author Studio Phase 5).

Evaluates the 1.5B model's generative comedic craft across:
- Unit 1: Narrative Micro-Beats (Paragraphs)
- Unit 2: Contrasting Dialogue Exchanges
Measures Draft 0 -> Audit -> Revision -> Draft 1 progression across literary quality dimensions.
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

from AI_Author.pipeline.authoring.comic_blueprint import ComedicBeat, CharacterSpec
from AI_Author.pipeline.authoring.authoring_state import AuthoringState, StoryBible
from AI_Author.pipeline.authoring.beat_generator import BeatGenerator
from AI_Author.pipeline.authoring.comedy_auditor import ComedyAuditor
from AI_Author.pipeline.authoring.beat_reviser import BeatReviser
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Experiments.UnitGenBenchmark")


def build_benchmark_story_bible() -> StoryBible:
    """Builds a rich comedic story bible for testing."""
    bible = StoryBible(
        title="The Affair of the Prize Marrow",
        premise="Lord Reginald must conceal the accidental squashing of Lady Beatrice's prize marrow before the 4 o'clock garden fete.",
        setting="Highclere Manor, Hampshire, August 1926",
        timeline="Saturday afternoon, 2:15 PM",
    )
    reginald = CharacterSpec(
        name="Lord Reginald Finch",
        archetype="POMPOUS_GENTLEMAN",
        voice_cadence="Excited, breathless upper-class banter with grandiose vocabulary and sudden panics.",
        core_vulnerability="Desperate terror of being disinherited by Aunt Agatha; cannot endure public ridicule.",
        status_level=8,
        max_words_per_turn=25,
        catchphrases=["By Jove!", "Absolute dashed catastrophe!", "Old bean"],
        behavioral_contradiction="Considers himself a master of diplomacy while constantly stepping into floral centerpieces.",
    )
    barnaby = CharacterSpec(
        name="Barnaby",
        archetype="PRAGMATIC_VALET",
        voice_cadence="Chilled, minimalist deadpan delivery. Complete absence of emotional panic. Max 12 words per sentence.",
        core_vulnerability="An aversion to disorganized pantry shelves.",
        status_level=3,
        max_words_per_turn=12,
        catchphrases=["Indeed, my Lord.", "Undoubtedly so, my Lord."],
        behavioral_contradiction="A servant who subtly commands his master through mild devastating observations.",
    )
    agatha = CharacterSpec(
        name="Aunt Agatha",
        archetype="IMPERIOUS_MATRIARCH",
        voice_cadence="Booming, inquisitorial sentences that demand instant subjugation.",
        core_vulnerability="Obsessed with family dignity and parish floral superiority.",
        status_level=10,
        max_words_per_turn=25,
        catchphrases=["Do not mumble, Reginald!", "Preposterous nonsense!"],
        behavioral_contradiction="Champions high Christian charity while terrorizing clergymen.",
    )
    bible.add_character(reginald)
    bible.add_character(barnaby)
    bible.add_character(agatha)
    return bible


def get_benchmark_beats() -> list[ComedicBeat]:
    """Returns test battery covering Unit 1 and Unit 2 across multiple mechanisms."""
    return [
        # Unit 1: Narrative Micro-Beats
        ComedicBeat(
            beat_id="u1_beat_status_reversal",
            mechanism="STATUS_REVERSAL",
            beat_type="NARRATIVE_BEAT",
            objective="Reginald attempts to inspect the drawing room like an invincible field marshal.",
            setup="Reginald straightens his immaculate pearl stickpin and casts a haughty eye over the assembled flower arrangements.",
            escalation_trigger="His left heel catches upon the tiger-skin rug, sending him hurtling toward the potted ferns with immense momentum.",
            payoff="He lands with severe dignity directly into the soil of a prize Boston fern, refusing to acknowledge the change in elevation.",
            target_tokens=180,
        ),
        ComedicBeat(
            beat_id="u1_beat_deadpan_reaction",
            mechanism="DEADPAN_REACTION",
            beat_type="NARRATIVE_BEAT",
            objective="Establish Barnaby's total immunity to domestic ruin.",
            setup="The drawing room chandeliers tremble as a tremendous crash of porcelain echoes from the conservatory.",
            escalation_trigger="Reginald bursts through the french doors covered in soot, brandishing half a broken cucumber frame.",
            payoff="Barnaby silently adjusts the angle of the mustard pot by one eighth of an inch, murmuring that tea will be served precisely at four.",
            target_tokens=180,
        ),
        ComedicBeat(
            beat_id="u1_beat_escalation",
            mechanism="ESCALATION",
            beat_type="NARRATIVE_BEAT",
            objective="Show a minor oversight spiraling into a catastrophic crisis.",
            setup="Reginald merely intended to conceal the cracked silver sugar bowl behind a sofa cushion.",
            escalation_trigger="A sudden draft displaces the antimacassar, causing Aunt Agatha's prize Pekingese to pounce upon the hidden shards.",
            payoff="Within forty seconds, three footmen, the vicar, and a shrieking spaniel are wrestling beneath the ottoman in total darkness.",
            target_tokens=190,
        ),
        # Unit 2: Dialogue Exchanges
        ComedicBeat(
            beat_id="u2_beat_misunderstanding",
            mechanism="MISUNDERSTANDING",
            beat_type="DIALOGUE_EXCHANGE",
            objective="Reginald frantically interrogates Barnaby about the whereabouts of the squashed marrow.",
            setup="Reginald paces the study carpet in agony; Barnaby polishing a salver.",
            escalation_trigger="Reginald refers to 'the colossal green monster' meaning the marrow, while Barnaby assumes he refers to Aunt Agatha's traveling trunk.",
            payoff="Barnaby calmly reports that he had the colossal green monster deposited in the coal cellar twenty minutes ago.",
            target_tokens=320,
            dialogue_participants=["Lord Reginald Finch", "Barnaby"],
        ),
        ComedicBeat(
            beat_id="u2_beat_dramatic_irony",
            mechanism="DRAMATIC_IRONY",
            beat_type="DIALOGUE_EXCHANGE",
            objective="Reginald attempts to bluff Aunt Agatha about the condition of the garden pavilion.",
            setup="Aunt Agatha sits rigidly on the settee; Reginald sweating profusely behind an open newspaper.",
            escalation_trigger="Agatha demands to know why the curate smelled strongly of fermented marrow wine.",
            payoff="Reginald declares that the parish curate is a gentleman of ascetic temperance, just as a loud hiccup echoes from the umbrella stand.",
            target_tokens=320,
            dialogue_participants=["Lord Reginald Finch", "Aunt Agatha"],
        ),
    ]


def run_benchmark():
    logger.info("Initializing Unit 1 & Unit 2 Generation Benchmark...")
    bible = build_benchmark_story_bible()
    beats = get_benchmark_beats()

    # Load generator
    generator = BeatGenerator()
    auditor = ComedyAuditor()
    reviser = BeatReviser(generator=generator, auditor=auditor)

    results = []
    logger.info(f"Loaded model. Running benchmark over {len(beats)} test beats...")

    for i, beat in enumerate(beats, 1):
        logger.info(f"\n--- [{i}/{len(beats)}] Running Beat: {beat.beat_id} ({beat.mechanism}) ---")
        state = AuthoringState(
            current_chapter=1,
            current_scene="scene_drawing_room",
            current_characters=beat.dialogue_participants if beat.dialogue_participants else ["Lord Reginald Finch", "Barnaby"],
            props=["Prize Marrow", "Silver Salver", "Tiger-skin Rug"],
            hidden_facts=["The prize marrow was crushed under the sofa"],
            escalation_level=2,
            embarrassment_level=3,
        )

        t0 = time.time()
        beat_result = reviser.run_iterative_generation(
            beat=beat,
            state=state,
            bible=bible,
            max_revision_passes=1,
        )
        elapsed = round(time.time() - t0, 2)
        beat_result["elapsed_seconds"] = elapsed
        results.append(beat_result)

        logger.info(
            f"[OK] Beat '{beat.beat_id}' complete in {elapsed}s. "
            f"Draft 0 Score: {beat_result['initial_score']}/10 -> "
            f"Final Score: {beat_result['final_score']}/10 "
            f"(Delta: {beat_result['score_delta']:+0.2f})"
        )

    # Compile benchmark report
    out_dir = WORKSPACE_ROOT / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "unit_generation_benchmark.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    # Markdown report
    md_path = out_dir / "unit_generation_benchmark.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# Phase 5 — Unit 1 & Unit 2 Generation Benchmark Report\n\n")
        f.write("## Executive Summary\n")
        f.write("Evaluation of the 1.5B parameter model on calibrated comic units:\n")
        f.write("- **Unit 1**: Comic Micro-Beats (Paragraphs)\n")
        f.write("- **Unit 2**: Snappy Dialogue Exchanges\n\n")
        f.write("### Benchmark Scoreboard\n\n")
        f.write("| Beat ID | Unit | Mechanism | Draft 0 Score | Final Score | Score Delta | Passes |\n")
        f.write("| :--- | :--- | :--- | :---: | :---: | :---: | :---: |\n")

        for r in results:
            unit_type = "Unit 1 (Paragraph)" if "u1_" in r["beat_id"] else "Unit 2 (Dialogue)"
            f.write(
                f"| `{r['beat_id']}` | {unit_type} | `{r['mechanism']}` | "
                f"{r['initial_score']:.2f} | {r['final_score']:.2f} | "
                f"**{r['score_delta']:+0.2f}** | {len(r['history'])} |\n"
            )

        f.write("\n---\n\n## Qualitative Analysis of Generated Beats\n\n")
        for r in results:
            f.write(f"### Beat: `{r['beat_id']}` ({r['mechanism']})\n\n")
            f.write(f"**Initial Draft (Draft 0):**\n> {r['history'][0]['text']}\n\n")
            if len(r['history']) > 1:
                f.write(f"**Audit Feedback:**\n")
                for note in r['history'][0]['audit']['revision_instructions']:
                    f.write(f"- {note}\n")
                f.write(f"\n**Revised Draft (Draft 1):**\n> {r['history'][1]['text']}\n\n")
            f.write(f"**Final Literary Rating:** {r['final_score']}/10\n\n---\n\n")

    logger.info(f"Benchmark completed successfully! Reports saved to:\n  {json_path}\n  {md_path}")


if __name__ == "__main__":
    run_benchmark()
