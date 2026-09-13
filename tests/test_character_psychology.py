"""
Unit tests for Deep Character Psychology Engine (AI Author Studio Phase 8).
"""

from __future__ import annotations

import pytest

from AI_Author.pipeline.authoring.character_psychology import (
    DeepCharacterModel,
    PsychologicalPillars,
    SceneDramaticDrive,
    CharacterStakes,
    TransformationMilestone,
)


def test_deep_character_initialization():
    pillars = PsychologicalPillars(
        initial_misbelief="I can avoid all consequences through wealth and charm.",
        core_desire="Recognition and aristocratic leisure without vulnerability.",
        core_fear="Public social humiliation and disinheritance.",
        tragic_flaw="Avoidance and blame shifting.",
        inner_contradiction="Wants high-society admiration but terrified of genuine inspection.",
        escalating_pressure="The deception becomes increasingly difficult to maintain.",
    )
    char = DeepCharacterModel(
        name="Lord Reginald Finch",
        archetype="Aristocratic dandy",
        pillars=pillars,
    )
    assert char.name == "Lord Reginald Finch"
    assert char.pillars.initial_misbelief.startswith("I can avoid")
    assert char.pillars.tragic_flaw == "Avoidance and blame shifting."


def test_character_transformation_milestones():
    char = DeepCharacterModel(name="Lord Reginald Finch")
    char.add_milestone(TransformationMilestone(
        chapter_num=1,
        psychological_state="Denial and panic",
        dominant_defense="Blaming external forces",
        agency_type="PASSIVE_EVASION",
    ))
    char.add_milestone(TransformationMilestone(
        chapter_num=9,
        psychological_state="Acceptance of reality",
        dominant_defense="Abandoning defense to protect ally",
        agency_type="ACTIVE_SACRIFICE",
    ))

    m1 = char.get_milestone(1)
    m9 = char.get_milestone(9)
    assert m1 is not None and m1.agency_type == "PASSIVE_EVASION"
    assert m9 is not None and m9.agency_type == "ACTIVE_SACRIFICE"
    assert char.get_milestone(5) is None


def test_scene_dramatic_drive_and_prompt_formatting():
    stakes = CharacterStakes(
        personal="Aunt Agatha will revoke his inheritance",
        social="Ostracized by London society clubs",
        philosophical="Proves he is merely an inconsequential ornament",
    )
    drive = SceneDramaticDrive(
        active_goal="Prevent Aunt Agatha from entering the glasshouse",
        active_obstacle="Agatha is brandishing ceremonial shears and moving briskly",
        stakes=stakes,
        chosen_action="Spills tea across her path to create an urgent domestic crisis",
        is_active_choice=True,
    )
    char = DeepCharacterModel(
        name="Lord Reginald Finch",
        pillars=PsychologicalPillars(
            initial_misbelief="Consequences can be deferred forever.",
            core_desire="Peaceful leisure",
            core_fear="Disinheritance",
            tragic_flaw="Avoidance",
            inner_contradiction="Desires esteem without effort",
            escalating_pressure="Matriarchs closing in",
        ),
        current_drive=drive,
    )

    prompt_slice = char.to_prompt_context(chapter_num=2)
    assert "PSYCHOLOGICAL PROFILE: Lord Reginald Finch" in prompt_slice
    assert "Core Fear: Disinheritance" in prompt_slice
    assert "Active Goal: Prevent Aunt Agatha from entering the glasshouse" in prompt_slice
    assert "Personal Stakes: Aunt Agatha will revoke his inheritance" in prompt_slice


def test_evaluate_character_agency():
    char = DeepCharacterModel(name="Lord Reginald Finch")

    # Active choice
    active_res = char.evaluate_action_agency(
        "Reginald decisively steps between Aunt Agatha and the butler, declaring full responsibility."
    )
    assert active_res["is_active_choice"] is True
    assert active_res["agency_level"] in ["HIGH", "MEDIUM"]

    # Passive reaction
    passive_res = char.evaluate_action_agency(
        "Reginald whimpers and cowers behind the sofa, praying the storm passes."
    )
    assert passive_res["is_active_choice"] is False
    assert passive_res["agency_level"] == "LOW"


def test_serialization_roundtrip():
    pillars = PsychologicalPillars(
        initial_misbelief="Status protects against truth.",
        core_desire="Admiration",
        core_fear="Exposure",
        tragic_flaw="Frivolity",
        inner_contradiction="Proud yet cowardly",
        escalating_pressure="Countess investigation",
    )
    char = DeepCharacterModel(
        name="Lord Reginald Finch",
        pillars=pillars,
    )
    char.add_milestone(TransformationMilestone(1, "Cowardice", "Flight", "PASSIVE_EVASION"))

    data = char.to_dict()
    reconstructed = DeepCharacterModel.from_dict(data)

    assert reconstructed.name == char.name
    assert reconstructed.pillars.core_fear == "Exposure"
    assert reconstructed.get_milestone(1).agency_type == "PASSIVE_EVASION"
