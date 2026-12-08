"""
Chapter 3 Comic Blueprint: The Three O'Clock Reckoning (AI Author Studio Phase 7A).

Follows Chapter 2: The Perilous Substitution.
Premise: The grandfather clock strikes three. Aunt Agatha, the Countess of Dumbleton,
and the local committee assemble for the ceremonial inspection of the prize marrow
in the conservatory, forcing Reginald and Barnaby to execute their desperate decoy gambit.
"""

from __future__ import annotations

from AI_Author.pipeline.authoring.comic_blueprint import (
    ChapterBlueprint,
    SceneBlueprint,
    ComedicBeat,
)


def build_chapter_3_blueprint() -> ChapterBlueprint:
    """Builds the canonical 3-scene blueprint for Chapter 3."""

    # Scene 1: The Gathering of the Matriarchs
    s1_beats = [
        ComedicBeat(
            beat_id="ch3_s1_b1_sherry_panic",
            mechanism="PHYSICAL_COMPLICATION",
            beat_type="NARRATIVE_BEAT",
            objective="Reginald serves sherry to stall the inspection party as three o'clock approaches.",
            setup="Lord Reginald trembles by the mahogany sideboard, his hands shaking as he attempts to pour amber sherry into fragile crystal glasses.",
            escalation_trigger="The grandfather clock begins its deep, ominous chimes, echoing through the drawing room.",
            payoff="Aunt Agatha brandishes the ceremonial silver shears, announcing the hour of Hampshire horticultural judgment has arrived.",
            target_tokens=220,
            required_callback="silver shears",
        ),
        ComedicBeat(
            beat_id="ch3_s1_b2_pedigree_dialogue",
            mechanism="DEADPAN_REACTION",
            beat_type="DIALOGUE_EXCHANGE",
            objective="Countess quizzes Barnaby on the marrow's unique temperament.",
            setup="The Countess raises her lorgnette, fixing Barnaby with an imperious glare.",
            escalation_trigger="She demands to know if the Finch marrow has been cultivated according to the latest Parisian organic methods.",
            payoff="Barnaby observes with glacial gravity that the specimen's humility is its most profound attribute.",
            target_tokens=240,
            dialogue_participants=["Countess of Dumbleton", "Barnaby", "Lord Reginald Finch"],
        ),
    ]

    scene_1 = SceneBlueprint(
        scene_id="scene_01_gathering_matriarchs",
        scene_number=1,
        title="The Chimes of Three O'Clock",
        setting="The Drawing Room",
        characters_present=["Lord Reginald Finch", "Barnaby", "Aunt Agatha", "Countess of Dumbleton"],
        scene_objective="Stave off the departure to the conservatory through hospitality and deflection.",
        comedic_opportunity="Reginald's escalating panic juxtaposed against Barnaby's unfazed butler stoicism.",
        beats=s1_beats,
        props=["Sherry Decanter", "Crystal Glasses", "Silver Shears"],
    )

    # Scene 2: The March to the Conservatory
    s2_beats = [
        ComedicBeat(
            beat_id="ch2_s2_b1_procession",
            mechanism="DRAMATIC_IRONY",
            beat_type="NARRATIVE_BEAT",
            objective="The inspection party marches along the sunlit corridor toward the glasshouse.",
            setup="Aunt Agatha leads the solemn procession down the flagstone hallway like an admiral leading a fleet into combat.",
            escalation_trigger="The Countess pauses near the threshold, sniffing the air and declaring that the atmosphere carries the unmistakable essence of boiled squash.",
            payoff="Agatha nods with grim satisfaction, reminding Reginald that deception in Hampshire always meets swift justice.",
            target_tokens=240,
            required_callback="boiled squash",
        ),
        ComedicBeat(
            beat_id="ch3_s2_b2_corridor_dialogue",
            mechanism="MISUNDERSTANDING",
            beat_type="DIALOGUE_EXCHANGE",
            objective="Reginald attempts a desperate diversion on the conservatory steps.",
            setup="Reginald throws himself in front of the brass handle of the conservatory door.",
            escalation_trigger="Agatha demands he step aside immediately or face disinheritance on the spot.",
            payoff="Reginald gasps that entering without proper prayer would disrupt the vital spiritual fumigating.",
            target_tokens=240,
            dialogue_participants=["Lord Reginald Finch", "Aunt Agatha", "Countess of Dumbleton"],
            required_callback="vital spiritual fumigating",
        ),
    ]

    scene_2 = SceneBlueprint(
        scene_id="scene_02_conservatory_march",
        scene_number=2,
        title="The Solemn Procession",
        setting="The Long Gallery and Conservatory Steps",
        characters_present=["Lord Reginald Finch", "Barnaby", "Aunt Agatha", "Countess of Dumbleton"],
        scene_objective="Cross the distance to the conservatory while Reginald tries every absurd delaying tactic.",
        comedic_opportunity="Farce mechanics of physical blocking and frantic excuses on the threshold of disaster.",
        beats=s2_beats,
        props=["Brass Door Handle", "Conservatory Key", "Magnifying Glass"],
    )

    # Scene 3: The Great Unveiling
    s3_beats = [
        ComedicBeat(
            beat_id="ch3_s3_b1_unveiling",
            mechanism="STATUS_REVERSAL",
            beat_type="NARRATIVE_BEAT",
            objective="The burlap sack is lifted to reveal the substitution.",
            setup="The party surrounds the shattered cucumber frame where sunlight glints off piles of fractured glass.",
            escalation_trigger="With a flourish of her silver shears, Aunt Agatha whips away the garden burlap sack.",
            payoff="Beneath the sacking sits the hastily concocted decoy—a bizarrely shaped, painted marrow that resembles an avant-garde modern sculpture.",
            target_tokens=260,
            required_callback="shattered cucumber frame",
        ),
        ComedicBeat(
            beat_id="ch3_s3_b2_verdict_dialogue",
            mechanism="VERBAL_WIT",
            beat_type="DIALOGUE_EXCHANGE",
            objective="Deliver the comedic resolution to the vegetable catastrophe.",
            setup="A dead silence falls over the conservatory as the Countess peers through her lorgnette.",
            escalation_trigger="Reginald closes his eyes, bracing for total ruin and immediate expulsion from the family.",
            payoff="The Countess proclaims it the most daring triumph of Post-Impressionist gardening the county has ever witnessed.",
            target_tokens=260,
            dialogue_participants=["Countess of Dumbleton", "Aunt Agatha", "Lord Reginald Finch", "Barnaby"],
        ),
    ]

    scene_3 = SceneBlueprint(
        scene_id="scene_03_the_unveiling",
        scene_number=3,
        title="The Triumph of Post-Impressionist Gardening",
        setting="The Glass Conservatory",
        characters_present=["Lord Reginald Finch", "Barnaby", "Aunt Agatha", "Countess of Dumbleton"],
        scene_objective="Survive the unveiling of the ruined vegetable and emerge with social standing miraculously intact.",
        comedic_opportunity="Pretentious high-society aestheticism misinterpreting an utter disaster as visionary art.",
        beats=s3_beats,
        props=["Shattered Cucumber Frame", "Burlap Sack", "Decoy Marrow", "Silver Shears"],
    )

    return ChapterBlueprint(
        chapter_num=3,
        title="The Three O'Clock Reckoning",
        chapter_premise="Agatha and the Countess inspect the conservatory marrow, culminating in the farcical unveiling of the decoy.",
        scenes=[scene_1, scene_2, scene_3],
        dramatic_irony_secrets=[
            "The original prize marrow was crushed by Reginald; the displayed vegetable is a desperate decoy.",
        ],
        callbacks_planned=[
            "silver shears",
            "boiled squash",
            "vital spiritual fumigating",
            "shattered cucumber frame",
        ],
    )
