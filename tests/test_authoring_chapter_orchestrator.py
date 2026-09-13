"""
Unit tests for Chapter Orchestrator (Unit 4 & Unit 5).
"""

from unittest.mock import MagicMock
import pytest
from pathlib import Path

from AI_Author.pipeline.authoring.comic_blueprint import ChapterBlueprint, SceneBlueprint, ComedicBeat
from AI_Author.pipeline.authoring.authoring_state import StoryBible
from AI_Author.pipeline.authoring.chapter_orchestrator import ChapterOrchestrator
from AI_Author.pipeline.authoring.scene_composer import SceneOutput


def test_chapter_orchestrator_multi_scene_coordination(tmp_path):
    mock_composer = MagicMock()

    # Create dummy scene outputs
    s1 = SceneOutput(
        scene_id="s1",
        scene_number=1,
        title="The Invitation",
        setting="Morning Room",
        full_prose="Lord Reginald opened the blue envelope. 'Good heavens!' he cried.",
        word_count=12,
        beat_results=[],
        scene_audit={"literary_scorecard": {"overall_composite": 7.5}},
        final_state={},
    )
    s2 = SceneOutput(
        scene_id="s2",
        scene_number=2,
        title="The Confrontation",
        setting="Conservatory",
        full_prose="Barnaby handed him the silver marrow. 'Your squash, my Lord.'",
        word_count=10,
        beat_results=[],
        scene_audit={"literary_scorecard": {"overall_composite": 7.8}},
        final_state={},
    )
    mock_composer.compose_scene.side_effect = [s1, s2]

    chapter_bp = ChapterBlueprint(
        chapter_num=1,
        title="The Perilous Marrow",
        chapter_premise="Reginald must hide the squashed vegetable.",
        dramatic_irony_secrets=["The marrow was crushed by Reginald's heel"],
        callbacks_planned=["blue envelope", "squash"],
        scenes=[
            SceneBlueprint(
                scene_id="s1",
                scene_number=1,
                title="The Invitation",
                setting="Morning Room",
                characters_present=["Reginald"],
                scene_objective="Read letter",
                comedic_opportunity="Alarming news",
            ),
            SceneBlueprint(
                scene_id="s2",
                scene_number=2,
                title="The Confrontation",
                setting="Conservatory",
                characters_present=["Reginald", "Barnaby"],
                scene_objective="Conceal prop",
                comedic_opportunity="Awkward discovery",
            ),
        ],
    )

    bible = StoryBible(
        title="Test Book",
        premise="Test Premise",
        setting="Hampshire",
        timeline="1926",
    )

    orchestrator = ChapterOrchestrator(composer=mock_composer)
    output = orchestrator.generate_chapter(
        blueprint=chapter_bp,
        bible=bible,
        output_dir=tmp_path,
        max_beat_revisions=0,
    )

    assert output.chapter_num == 1
    assert len(output.scenes) == 2
    assert "Scene 1: The Invitation" in output.full_text
    assert "Scene 2: The Confrontation" in output.full_text
    assert "blue envelope" in output.callbacks_fulfilled
    assert "squash" in output.callbacks_fulfilled
    assert output.total_words > 20

    # Verify file saved
    files = list(tmp_path.glob("*.md"))
    assert len(files) == 1
    json_files = list(tmp_path.glob("*.json"))
    assert len(json_files) == 1
