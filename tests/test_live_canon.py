"""
Unit tests for Live Canon & Three-Way Controlled Emergence Gate (AI Author Studio Phase 8).
"""

from __future__ import annotations

import pytest

from AI_Author.pipeline.authoring.authoring_state import StoryBible
from AI_Author.pipeline.authoring.live_canon import (
    EmergenceGateDecision,
    EmergenceCandidate,
    LiveCanonManager,
)


def test_three_way_emergence_gate_keep():
    bible = StoryBible(
        title="The Hampshire Horticultural Conspiracy",
        premise="Test",
        setting="Test",
        timeline="Test",
    )
    manager = LiveCanonManager()

    # High dramatic value, zero contradiction -> KEEP
    cand = EmergenceCandidate(
        candidate_id="em_01",
        source_chapter=3,
        discovered_element="Countess claims the lopsided gourd is Dadaist sculpture",
        category="comic_twist",
        rationale="Amplifies high-society pretensions and resolves the ruined vegetable crisis",
        dramatic_value_score=8.5,
        contradiction_risk=0.05,
    )

    decision = manager.evaluate_emergence(cand, bible)
    assert decision == EmergenceGateDecision.KEEP
    assert "em_01" in manager.active_canon_elements
    assert len(manager.latent_candidates) == 0


def test_three_way_emergence_gate_defer():
    bible = StoryBible(
        title="Test",
        premise="Test",
        setting="Test",
        timeline="Test",
    )
    manager = LiveCanonManager()

    # Moderate value, possible future friction -> DEFER
    cand = EmergenceCandidate(
        candidate_id="em_02",
        source_chapter=4,
        discovered_element="Vicar suggests parish may hold an annual vegetable blessing festival",
        category="lore",
        rationale="Interesting world expansion but might complicate Act III timetable",
        dramatic_value_score=6.5,
        contradiction_risk=0.35,
    )

    decision = manager.evaluate_emergence(cand, bible)
    assert decision == EmergenceGateDecision.DEFER
    assert len(manager.latent_candidates) == 1
    assert "em_02" not in manager.active_canon_elements

    # Test promotion
    promoted = manager.promote_deferred_candidate("em_02", bible)
    assert promoted is True
    assert "em_02" in manager.active_canon_elements


def test_three_way_emergence_gate_reject():
    bible = StoryBible(
        title="Test",
        premise="Test",
        setting="Test",
        timeline="Test",
    )
    manager = LiveCanonManager()

    # Hard contradiction or low value -> REJECT
    cand = EmergenceCandidate(
        candidate_id="em_03",
        source_chapter=5,
        discovered_element="Reginald reveals he secretly owns a submarine in the duck pond",
        category="prop",
        rationale="Absurd anachronism with high contradiction risk",
        dramatic_value_score=3.0,
        contradiction_risk=0.90,
    )

    decision = manager.evaluate_emergence(cand, bible)
    assert decision == EmergenceGateDecision.REJECT
    assert len(manager.rejected_elements) == 1
    assert "em_03" not in manager.active_canon_elements
