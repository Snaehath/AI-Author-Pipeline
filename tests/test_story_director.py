"""
Unit tests for Story Director Multi-Perspective Writing Room (AI Author Studio Phase 8).
"""

from __future__ import annotations

import pytest

from AI_Author.pipeline.authoring.character_psychology import DeepCharacterModel, PsychologicalPillars
from AI_Author.pipeline.authoring.theme_engine import ThematicArchitecture, ThematicPolarity, ReaderStakesMatrix
from AI_Author.pipeline.authoring.comic_blueprint import SceneBlueprint
from AI_Author.pipeline.authoring.story_director import (
    CharacterDirector,
    PlotThemeDirector,
    ReaderDirector,
    StoryDirector,
)


def test_story_director_coordination():
    char = DeepCharacterModel(
        name="Lord Reginald Finch",
        pillars=PsychologicalPillars(
            initial_misbelief="Consequences can be deferred forever.",
            core_desire="Aristocratic leisure",
            core_fear="Public humiliation",
            tragic_flaw="Avoidance",
        ),
    )
    theme = ThematicArchitecture(
        central_question="Is social decorum a noble tradition or a collective farce?",
        polarity=ThematicPolarity(
            thesis="Conform to propriety at all costs",
            antithesis="Accidents expose propriety",
            synthesis="Embrace absurdity as high art",
        ),
    )
    stakes = ReaderStakesMatrix(
        personal_stakes="Disinheritance",
        social_stakes="Social ostracization",
        suspense_hook="Will Aunt Agatha find the green marrow ooze on the rug?",
    )
    scene = SceneBlueprint(
        scene_id="sc_01",
        scene_number=1,
        title="The Calamity in the Morning Room",
        setting="Morning Room",
        characters_present=["Lord Reginald Finch", "Barnaby"],
        scene_objective="Conceal the ruined marrow under the sofa",
        comedic_opportunity="Reginald's breathless panic vs Barnaby's stony stoicism",
        opposition="Barnaby insists on decorum and refuses to bury evidence",
        character_choice="Reginald invents the spiritual cleansing ritual",
        irreversible_consequence="The lie commits Reginald to a false religious identity",
    )

    director = StoryDirector()
    brief = director.compose_director_brief(
        scene=scene,
        characters={"Lord Reginald Finch": char},
        theme=theme,
        stakes=stakes,
    )

    assert "=== STORY DIRECTOR'S CRAFT BRIEF ===" in brief
    assert "CHARACTER DIRECTION (Agency & Motive):" in brief
    assert "Lord Reginald Finch: Driven by Avoidance" in brief
    assert "PLOT & THEME DIRECTION (Consequence & Dilemma):" in brief
    assert "Irreversible Consequence: The lie commits Reginald to a false religious identity" in brief
    assert "READER ENGAGEMENT DIRECTION (Suspense & Pacing):" in brief
    assert "Suspense Hook: Will Aunt Agatha find the green marrow ooze" in brief
