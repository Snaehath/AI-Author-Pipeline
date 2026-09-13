"""
Chapter 2 Comic Blueprint: The Perilous Substitution (AI Author Studio Phase 6).

Follows Chapter 1: The Affair of the Prize Marrow.
Premise: Reginald and Barnaby must conceal the ruined marrow in the conservatory
and negotiate a decoy before Aunt Agatha's 3:00 PM horticultural inspection.
"""

from __future__ import annotations

from AI_Author.pipeline.authoring.comic_blueprint import (
    ChapterBlueprint,
    SceneBlueprint,
    ComedicBeat,
)


def build_chapter_2_blueprint() -> ChapterBlueprint:
    """Builds the canonical 3-scene blueprint for Chapter 2."""

    # Scene 1: The Conservatory Reconnaissance
    s1_beats = [
        ComedicBeat(
            beat_id="ch2_s1_b1_crime_scene",
            mechanism="PHYSICAL_COMPLICATION",
            beat_type="NARRATIVE_BEAT",
            objective="Reginald examines the crime scene in the conservatory.",
            setup="Lord Reginald creeps into the glass conservatory where sunlight illuminates the disaster.",
            escalation_trigger="The crushed prize marrow rests beneath an old garden burlap sack next to the shattered cucumber frame.",
            payoff="Reginald notes that the vegetable now resembles a deflated rugby ball rather than the pride of Hampshire.",
            target_tokens=180,
            required_callback="shattered cucumber frame",
        ),
        ComedicBeat(
            beat_id="ch2_s1_b2_plan",
            mechanism="DEADPAN_REACTION",
            beat_type="DIALOGUE_EXCHANGE",
            objective="Barnaby presents the decoy marrow plan.",
            setup="Barnaby materializes quietly with gardening shears and an austere expression.",
            escalation_trigger="Reginald frantically suggests painting a large melon green before three o'clock.",
            payoff="Barnaby observes with icy calm that Aunt Agatha's horticultural expertise extends beyond painted fruit.",
            target_tokens=220,
            dialogue_participants=["Lord Reginald Finch", "Barnaby"],
        ),
    ]

    scene_1 = SceneBlueprint(
        scene_id="scene_01_conservatory_recon",
        scene_number=1,
        title="The Relic of the Cucumber Frame",
        setting="The Glass Conservatory",
        characters_present=["Lord Reginald Finch", "Barnaby"],
        scene_objective="Assess the ruined marrow and plan the decoy substitution.",
        comedic_opportunity="Contrast between Reginald's frantic improvisations and Barnaby's minimalist realism.",
        beats=s1_beats,
        props=["Ruined Marrow", "Shattered Cucumber Frame", "Burlap Sack"],
    )

    # Scene 2: The Drawing Room Skirmish
    s2_beats = [
        ComedicBeat(
            beat_id="ch2_s2_b1_agatha_vigil",
            mechanism="DRAMATIC_IRONY",
            beat_type="NARRATIVE_BEAT",
            objective="Aunt Agatha investigates the persistent boiled squash aroma in the drawing room.",
            setup="Aunt Agatha sits erect in the drawing room polishing her brass magnifying glass, loudly sniffing the lingering odor of boiled squash.",
            escalation_trigger="She remarks with mounting suspicion that the morning's boiled squash aroma has penetrated from the hallway into the parlor.",
            payoff="She reminds Reginald that failure at the flower show would result in an immediate alteration to his inheritance.",
            target_tokens=240,
            required_callback="boiled squash",
        ),
        ComedicBeat(
            beat_id="ch2_s2_b2_inquisition",
            mechanism="MISUNDERSTANDING",
            beat_type="DIALOGUE_EXCHANGE",
            objective="Aunt Agatha quizzes Reginald on his strange behavior and smell.",
            setup="Reginald tries to slip past to the vestibule without displaying his verdant shoes.",
            escalation_trigger="Agatha demands to know why he smells strange and walks like a wounded flamingo.",
            payoff="Reginald declares: 'It is merely vital spiritual fumigating!'",
            target_tokens=240,
            dialogue_participants=["Lord Reginald Finch", "Aunt Agatha"],
            required_callback="vital spiritual fumigating",
        ),
    ]

    scene_2 = SceneBlueprint(
        scene_id="scene_02_drawing_room_skirmish",
        scene_number=2,
        title="The Magnifying Glass of Doom",
        setting="The Drawing Room",
        characters_present=["Lord Reginald Finch", "Aunt Agatha"],
        scene_objective="Survive Aunt Agatha's pre-inspection interrogation.",
        comedic_opportunity="Dramatic irony of Agatha praising the marrow's imminent triumph while Reginald hides his shoes.",
        beats=s2_beats,
        props=["Silver Shears", "Inspection Glass", "Stained Shoe"],
    )

    # Scene 3: The Countess Arrives
    s3_beats = [
        ComedicBeat(
            beat_id="ch2_s3_b1_terrace_standoff",
            mechanism="STATUS_REVERSAL",
            beat_type="NARRATIVE_BEAT",
            objective="The Countess of Dumbleton arrives on the terrace as the clock strikes quarter to three.",
            setup="The Countess sweeps onto the terrace like a galleon under full sail, accompanied by her prize Pomeranian.",
            escalation_trigger="She announces she has come to inspect the Finch marrow before the committee arrives.",
            payoff="Barnaby intercepts her with a silver tray of cucumber sandwiches, stepping precisely between her gaze and the conservatory door.",
            target_tokens=200,
        ),
        ComedicBeat(
            beat_id="ch2_s3_b2_climax_dialogue",
            mechanism="VERBAL_WIT",
            beat_type="DIALOGUE_EXCHANGE",
            objective="Stall the Countess and Agatha while the substitution clock ticks down.",
            setup="Reginald, Agatha, and the Countess assemble on the terrace steps.",
            escalation_trigger="The Countess asks if the marrow is truly as magnificent as the county rumors claim.",
            payoff="Barnaby deadpans that the marrow's magnificence must be approached with the utmost solemnity.",
            target_tokens=260,
            dialogue_participants=["Lord Reginald Finch", "Aunt Agatha", "Countess of Dumbleton", "Barnaby"],
        ),
    ]

    scene_3 = SceneBlueprint(
        scene_id="scene_03_terrace_standoff",
        scene_number=3,
        title="The Standoff on the Terrace",
        setting="The Front Terrace and Conservatory Steps",
        characters_present=["Lord Reginald Finch", "Barnaby", "Aunt Agatha", "Countess of Dumbleton"],
        scene_objective="Hold the terrace line against the combined scrutiny of Agatha and the Countess.",
        comedic_opportunity="Escalating farcical tension as two formidable matriarchs converge on the hidden disaster.",
        beats=s3_beats,
        props=["Silver Tray", "Cucumber Sandwiches", "Carriage"],
    )

    return ChapterBlueprint(
        chapter_num=2,
        title="The Perilous Substitution",
        chapter_premise="Reginald and Barnaby must stave off Aunt Agatha and the Countess while concealing the ruined prize marrow.",
        scenes=[scene_1, scene_2, scene_3],
        dramatic_irony_secrets=[
            "The prize marrow in the conservatory is crushed; Agatha and the Countess believe it is pristine.",
        ],
        callbacks_planned=[
            "shattered cucumber frame",
            "vital spiritual fumigating",
            "boiled squash",
        ],
    )
