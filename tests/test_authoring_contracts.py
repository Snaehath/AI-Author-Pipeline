"""
Unit tests for Phase 5 authoring contracts and state machine.
"""

import pytest
from AI_Author.pipeline.authoring.comic_blueprint import (
    CharacterSpec,
    ComedicBeat,
    SceneBlueprint,
    ChapterBlueprint,
)
from AI_Author.pipeline.authoring.authoring_state import (
    StoryBible,
    AuthoringState,
)


def test_character_spec_serialization_and_prompt():
    char = CharacterSpec(
        name="Lord Reginald Finch",
        archetype="POMPOUS_GENTLEMAN",
        voice_cadence="Excited, breathless upper-class banter with florid indignation.",
        core_vulnerability="Terrified of social snub by Aunt Agatha.",
        status_level=8,
        max_words_per_turn=20,
        catchphrases=["By Jove!", "Absolute dashed rot!"],
        behavioral_contradiction="Claims supreme financial wisdom while overdrawn at the bank.",
    )
    data = char.to_dict()
    char_loaded = CharacterSpec.from_dict(data)
    assert char_loaded.name == char.name
    assert char_loaded.status_level == 8
    guidance = char.to_prompt_guidance()
    assert "Lord Reginald Finch" in guidance
    assert "By Jove!" in guidance
    assert "POMPOUS_GENTLEMAN" in guidance


def test_comedic_beat_canonical_mechanism_validation():
    # Valid canonical mechanism
    beat = ComedicBeat(
        beat_id="beat_01",
        mechanism="STATUS_REVERSAL",
        beat_type="NARRATIVE_BEAT",
        objective="Reginald attempts to assert authority over the butler.",
        setup="Reginald straightens his cravat with commanding dignity.",
        escalation_trigger="The butler hands him an overdue laundry bill.",
        payoff="Reginald's posture collapses into guilty stammering.",
    )
    assert beat.mechanism == "STATUS_REVERSAL"
    assert beat.to_dict()["beat_id"] == "beat_01"

    # Invalid mechanism rejected
    with pytest.raises(ValueError, match="not in canonical taxonomy"):
        ComedicBeat(
            beat_id="beat_bad",
            mechanism="INVALID_MECHANISM_NAME",
            beat_type="NARRATIVE_BEAT",
            objective="fail",
            setup="fail",
            escalation_trigger="fail",
            payoff="fail",
        )

    # Invalid beat_type rejected
    with pytest.raises(ValueError, match="beat_type"):
        ComedicBeat(
            beat_id="beat_bad_type",
            mechanism="DEADPAN_REACTION",
            beat_type="POETRY_VERSE",
            objective="fail",
            setup="fail",
            escalation_trigger="fail",
            payoff="fail",
        )


def test_story_bible_and_authoring_state_flow():
    bible = StoryBible(
        title="The Affair of the Stolen Marrow",
        premise="A gentleman thief steals a prize squash hours before the village fair.",
        setting="Blandings Parva, 1928",
        timeline="Saturday morning",
    )
    lord = CharacterSpec(
        name="Reginald",
        archetype="POMPOUS_GENTLEMAN",
        voice_cadence="Breathless, enthusiastic.",
        core_vulnerability="Family honor.",
        status_level=8,
    )
    butler = CharacterSpec(
        name="Barnaby",
        archetype="PRAGMATIC_VALET",
        voice_cadence="Deadpan, monosyllabic, under 10 words.",
        core_vulnerability="Dislikes untidiness.",
        status_level=3,
        max_words_per_turn=12,
    )
    bible.add_character(lord)
    bible.add_character(butler)

    state = AuthoringState(
        current_chapter=1,
        current_scene="scene_breakfast",
        current_characters=["Reginald", "Barnaby"],
        props=["Silver Marrow", "Toast Rack"],
        hidden_facts=["The marrow was hidden in the umbrella stand."],
    )

    beat = ComedicBeat(
        beat_id="beat_01",
        mechanism="DEADPAN_REACTION",
        beat_type="DIALOGUE_EXCHANGE",
        objective="Reginald inquires about the missing vegetable.",
        setup="Reginald bursts into the dining room.",
        escalation_trigger="Barnaby calmly serves kippers without acknowledging the emergency.",
        payoff="Barnaby observes that squashes rarely walk unassisted.",
        dialogue_participants=["Reginald", "Barnaby"],
    )

    context_slice = state.get_relevant_context_slice(beat, story_bible=bible)
    assert "CURRENT COMIC BEAT STATE" in context_slice
    assert "Silver Marrow" in context_slice
    assert "umbrella stand" in context_slice
    assert "Reginald" in context_slice
    assert "Barnaby" in context_slice

    # Advance state
    state.advance_beat(
        beat_summary="Reginald was informed squashes do not possess legs.",
        jokes_used=["walking squash"],
        escalation_delta=2,
        embarrassment_delta=1,
    )
    assert state.current_beat_index == 1
    assert state.escalation_level == 2
    assert state.embarrassment_level == 1
    assert "walking squash" in state.used_jokes

    # Serialization test
    state_dict = state.to_dict()
    state_restored = AuthoringState.from_dict(state_dict)
    assert state_restored.escalation_level == 2
    assert state_restored.used_jokes == ["walking squash"]


def test_scene_and_chapter_blueprint_nesting():
    beat1 = ComedicBeat(
        beat_id="b1",
        mechanism="VERBAL_WIT",
        beat_type="NARRATIVE_BEAT",
        objective="Establish morning tranquility before disaster.",
        setup="Reginald admires the sunny morning.",
        escalation_trigger="A telegram arrives on a silver tray.",
        payoff="The telegram is from Aunt Agatha.",
    )
    scene = SceneBlueprint(
        scene_id="s1",
        scene_number=1,
        title="Breakfast Intrusion",
        setting="Breakfast Room",
        characters_present=["Reginald"],
        scene_objective="Reginald wants a peaceful breakfast.",
        comedic_opportunity="Peace shattered by terrifying telegram.",
        beats=[beat1],
    )
    chapter = ChapterBlueprint(
        chapter_num=1,
        title="The Telegram of Doom",
        chapter_premise="Reginald must evade his aunt's arrival.",
        scenes=[scene],
    )

    chap_dict = chapter.to_dict()
    chap_loaded = ChapterBlueprint.from_dict(chap_dict)
    assert chap_loaded.chapter_num == 1
    assert len(chap_loaded.scenes) == 1
    assert chap_loaded.scenes[0].beats[0].mechanism == "VERBAL_WIT"
