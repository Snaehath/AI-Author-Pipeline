"""
Chapter 1 Comic Blueprint: The Affair of the Prize Marrow.

Premise: Reginald accidentally squashes Aunt Agatha's prized horticultural exhibit
and must survive tea through desperate deception and Barnaby's deadpan intervention.
"""

from __future__ import annotations

from AI_Author.pipeline.authoring.comic_blueprint import (
    ChapterBlueprint,
    SceneBlueprint,
    ComedicBeat,
)


def build_chapter_1_blueprint() -> ChapterBlueprint:
    """Builds canonical 3-scene blueprint for Chapter 1."""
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
            payoff="She compliments Reginald on the delightfully earthy, rustic fragrance currently wafting into the hall.",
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
            required_callback="vital spiritual fumigating",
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
        scenes=[scene_1, scene_2, scene_3],
        dramatic_irony_secrets=[
            "Reginald destroyed the marrow attempting the Charleston.",
            "The green fluid seeping across the rug is Aunt Agatha's pride and joy.",
        ],
        callbacks_planned=[
            "vital spiritual fumigating",
            "boiled squash",
            "shattered cucumber frame",
        ],
    )
