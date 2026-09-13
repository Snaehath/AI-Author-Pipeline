"""
Unit tests for Thematic Architecture & Emotional State Engine (AI Author Studio Phase 8).
"""

from __future__ import annotations

import pytest

from AI_Author.pipeline.authoring.theme_engine import (
    ThematicPolarity,
    ThematicArchitecture,
    EmotionalMovement,
    EmotionalArcTracker,
    ReaderStakesMatrix,
)


def test_thematic_architecture_initialization():
    polarity = ThematicPolarity(
        thesis="Aristocratic decorum and external propriety define human worth.",
        antithesis="Uncontrollable physical reality inevitably exposes false propriety.",
        synthesis="Genuine authenticity emerges when absurdity is embraced as high art.",
    )
    theme = ThematicArchitecture(
        central_question="Is social status an authentic measure of worth, or an elaborate collective farce?",
        polarity=polarity,
        primary_motif="The fragile vegetable as a mirror of aristocratic vanity",
    )

    assert "collective farce" in theme.central_question
    assert theme.polarity.thesis.startswith("Aristocratic decorum")
    assert theme.polarity.synthesis.startswith("Genuine authenticity")


def test_emotional_movement_tracking():
    tracker = EmotionalArcTracker()

    # Track emotional change from scene start to scene climax
    e1 = tracker.record_scene_transition(
        scene_id="ch01_sc01",
        starting_state="Frivolous aristocratic complacency",
        ending_state="Sudden paralyzing dread",
        trigger="The Charleston kick pulverizes the prize marrow",
        intensity_delta=4.0,  # 1.0 (calm) -> 5.0 (acute panic)
    )

    assert e1.scene_id == "ch01_sc01"
    assert e1.has_significant_movement() is True
    assert "Frivolous" in e1.starting_state
    assert "dread" in e1.ending_state

    # Track an ineffective scene with zero emotional movement
    e2 = tracker.record_scene_transition(
        scene_id="ch01_sc02_flat",
        starting_state="Mild irritation",
        ending_state="Mild irritation",
        trigger="Polishing a teaspoon",
        intensity_delta=0.0,
    )
    assert e2.has_significant_movement() is False


def test_reader_stakes_matrix_generation():
    matrix = ReaderStakesMatrix(
        personal_stakes="Lord Reginald faces complete disinheritance and eviction from Finch Hall",
        social_stakes="Aunt Agatha loses her 20-year reign over the Hampshire Horticultural Society",
        philosophical_stakes="The entire county's belief in strict British decorum collapses into absurdity",
        suspense_hook="Will Aunt Agatha smell the boiled squash before the Countess inspects the plinth?",
    )

    prompt_context = matrix.to_prompt_context()
    assert "=== DRAMATIC STAKES & SUSPENSE HOOK ===" in prompt_context
    assert "Personal Stakes: Lord Reginald faces complete disinheritance" in prompt_context
    assert "Suspense Hook: Will Aunt Agatha smell" in prompt_context


def test_theme_prompt_context_injection():
    theme = ThematicArchitecture(
        central_question="Can high art redeem a pathetic blunder?",
        polarity=ThematicPolarity(
            thesis="Errors must be ruthlessly punished",
            antithesis="Errors are chaotic accidents",
            synthesis="Errors can be reinterpreted as visionary creativity",
        ),
    )
    ctx = theme.to_prompt_context(scene_focus="Synthesis")
    assert "THEMATIC UNDERPINNING" in ctx
    assert "Central Dilemma: Can high art redeem a pathetic blunder?" in ctx
    assert "Active Thematic Polarity (Synthesis)" in ctx
