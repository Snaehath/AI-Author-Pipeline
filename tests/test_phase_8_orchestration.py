"""
Tests for Phase 8 Chapter Orchestration Integration.

Verifies that StoryDirector, ChapterCritic, TargetedChapterReviser,
and LiveCanonManager operate seamlessly within ChapterOrchestrator.
"""

import pytest
from pathlib import Path
from typing import Dict, Any

from AI_Author.pipeline.authoring.comic_blueprint import (
    ChapterBlueprint,
    SceneBlueprint,
    ComedicBeat,
)
from AI_Author.pipeline.authoring.authoring_state import AuthoringState, StoryBible
from AI_Author.pipeline.authoring.scene_composer import SceneComposer, SceneOutput
from AI_Author.pipeline.authoring.chapter_orchestrator import ChapterOrchestrator
from AI_Author.pipeline.authoring.story_director import StoryDirector
from AI_Author.pipeline.authoring.chapter_critic import ChapterCritic
from AI_Author.pipeline.authoring.targeted_chapter_reviser import TargetedChapterReviser
from AI_Author.pipeline.authoring.live_canon import LiveCanonManager, CanonFact, CanonDecision


class MockComposer(SceneComposer):
    """Mock composer producing controlled test scenes."""
    def compose_scene(self, blueprint: SceneBlueprint, state: AuthoringState, bible: StoryBible, max_beat_revisions: int = 1) -> SceneOutput:
        prose = (
            f"Lord Reginald Finch inspected the monocle carefully. "
            f"The silence was palpable as Barnaby coughed discreetly behind him.\n\n"
            f'"Indeed," said Reginald, tapping his silver cane against the desk.\n\n'
            f'"Quite so, sir," replied Barnaby with utmost gravity.'
        )
        # Introduce a discovered prop into state during the scene
        state.props.append("silver snuffbox")
        return SceneOutput(
            scene_id=blueprint.scene_id,
            scene_number=blueprint.scene_number,
            title=blueprint.title,
            setting=blueprint.setting,
            full_prose=prose,
            word_count=45,
            beat_results=[],
            scene_audit={},
            final_state=state.to_dict(),
        )


def test_phase_8_orchestration_full_stack(tmp_path: Path):
    """Verifies ChapterOrchestrator coordinates director, critic, targeted reviser, and live canon."""
    bible = StoryBible(
        title="The Hampshire Horticultural Conspiracy",
        premise="A comedic novel about prize vegetable rivalries.",
        setting="Hampshire, 1926",
        timeline="Late Summer",
        important_objects={"monocle": "A brass-rimmed monocle"},
    )

    scene_bp = SceneBlueprint(
        scene_number=1,
        scene_id="ch01_sc01",
        title="The Discovery",
        setting="Reginald's Study",
        characters_present=["Lord Reginald Finch", "Barnaby"],
        props=["monocle"],
        scene_objective="Inspect the mysterious missive",
        comedic_opportunity="Exaggerated aristocratic solemnity",
        opposition="Barnaby's skeptical posture",
        character_choice="Reginald ignores the warning and resolves to compete",
        emotional_movement="Smug complacency -> sudden startled irritation",
        information_asymmetry="Reginald does not know Barnaby already warned Lady Agatha",
        thematic_function="Pride vs Practicality in high-stakes horticulture",
        irreversible_consequence="The contest entry is officially signed and stamped",
        setup_payoff_relationship="Sets up the blue envelope payoff in Scene 3",
        beats=[
            ComedicBeat(
                beat_id="beat_01",
                mechanism="MISUNDERSTANDING",
                beat_type="NARRATIVE_BEAT",
                objective="Discuss the letter",
                setup="Letter arrives",
                escalation_trigger="Monocle falls",
                payoff="Deadpan realization",
            )
        ],
    )

    chapter_bp = ChapterBlueprint(
        chapter_num=1,
        title="A Curious Missive",
        chapter_premise="Reginald receives a challenging letter from the Bishop.",
        scenes=[scene_bp],
        dramatic_irony_secrets=["Barnaby tipped off the Vicar"],
        callbacks_planned=["silver cane"],
    )

    director = StoryDirector()
    critic = ChapterCritic()
    targeted_reviser = TargetedChapterReviser()
    live_canon = LiveCanonManager()

    mock_composer = MockComposer()
    orchestrator = ChapterOrchestrator(
        composer=mock_composer,
        director=director,
        critic=critic,
        targeted_reviser=targeted_reviser,
        live_canon=live_canon,
    )

    output = orchestrator.generate_chapter(
        blueprint=chapter_bp,
        bible=bible,
        output_dir=tmp_path,
        max_beat_revisions=0,
    )

    # 1. Output structure assertions
    assert output.chapter_num == 1
    assert len(output.scenes) == 1
    assert "Scene 1: The Discovery" in output.full_text

    # 2. Critic report verification
    assert "critic_report" in output.to_dict()
    critic_data = output.critic_report
    assert "diagnoses" in critic_data
    # "silence was palpable" should trigger cliché diagnosis
    assert any("silence was palpable" in d["problem"].lower() for d in critic_data["diagnoses"])

    # 3. Targeted revision verification
    # Targeted reviser produces structured revision manifest
    assert "repairs_applied" in output.revision_manifest or "revisions" in output.revision_manifest

    # 4. Live canon gating verification
    assert "live_canon_updates" in output.to_dict()
    live_updates = output.live_canon_updates
    assert "evaluations" in live_updates
    # Discovered prop "silver snuffbox" was submitted to live canon
    eval_props = [e["fact"] for e in live_updates["evaluations"]]
    assert any("silver snuffbox" in p for p in eval_props)
    assert live_canon.get_canon_summary()["total_facts"] >= 1

    # 5. File artifact persistence
    md_files = list(tmp_path.glob("*.md"))
    json_files = list(tmp_path.glob("*.json"))
    assert len(md_files) == 1
    assert len(json_files) == 1
