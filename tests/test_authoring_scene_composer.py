"""
Unit tests for Scene Composer (Unit 3).
"""

from unittest.mock import MagicMock
import pytest

from AI_Author.pipeline.authoring.comic_blueprint import SceneBlueprint, ComedicBeat, CharacterSpec
from AI_Author.pipeline.authoring.authoring_state import AuthoringState, StoryBible
from AI_Author.pipeline.authoring.comedy_auditor import ComedyAuditor
from AI_Author.pipeline.authoring.scene_composer import SceneComposer


def test_scene_composer_beat_sequencing_and_state_accumulation():
    # Setup mocks
    mock_generator = MagicMock()
    mock_generator.generate_beat.side_effect = [
        "Lord Reginald straightened his waistcoat. 'The morning is sublime,' he remarked.",
        '"Indeed, my Lord," Barnaby murmured, placing the telegram upon the silver salver.',
        "Lord Reginald collapsed into the armchair. 'Ruined! Absolute ruin!'",
    ]
    mock_generator._generate.side_effect = [
        "Lord Reginald gasped. 'By Jove! We are done for!'",
    ]

    auditor = ComedyAuditor()
    composer = SceneComposer(generator=mock_generator, auditor=auditor)

    beat1 = ComedicBeat(
        beat_id="b1",
        mechanism="VERBAL_WIT",
        beat_type="NARRATIVE_BEAT",
        objective="Morning peace",
        setup="Breakfast room",
        escalation_trigger="Telegram arrival",
        payoff="Aunt Agatha announces arrival",
    )
    beat2 = ComedicBeat(
        beat_id="b2",
        mechanism="DEADPAN_REACTION",
        beat_type="DIALOGUE_EXCHANGE",
        objective="Reginald inquires about sender",
        setup="Barnaby brings tray",
        escalation_trigger="Barnaby reveals sender name",
        payoff="Barnaby remains unmoved",
        dialogue_participants=["Reginald", "Barnaby"],
    )
    beat3 = ComedicBeat(
        beat_id="b3",
        mechanism="ESCALATION",
        beat_type="NARRATIVE_BEAT",
        objective="Panic sets in",
        setup="Reading the telegram",
        escalation_trigger="She arrives at noon",
        payoff="Reginald prepares to flee",
    )

    scene_bp = SceneBlueprint(
        scene_id="scene_01",
        scene_number=1,
        title="The Telegram of Calamity",
        setting="Breakfast Room",
        characters_present=["Reginald", "Barnaby"],
        scene_objective="Survive breakfast",
        comedic_opportunity="Peace shattered by terrifying correspondence",
        beats=[beat1, beat2, beat3],
        props=["Silver Salver", "Yellow Telegram"],
    )

    bible = StoryBible(
        title="Test Story",
        premise="Test",
        setting="Country House",
        timeline="Morning",
    )
    state = AuthoringState()

    output = composer.compose_scene(scene_bp, state, bible, max_beat_revisions=0)

    assert output.scene_number == 1
    assert output.scene_id == "scene_01"
    assert len(output.beat_results) == 3
    assert "Silver Salver" in output.final_state["props"]
    assert output.final_state["escalation_level"] == 3
    assert output.final_state["current_beat_index"] == 3
    assert output.word_count > 20
    assert "scene_audit" in output.to_dict()
