"""
Unit tests for Chapter Critic & Originality Auditor (AI Author Studio Phase 8).
"""

from __future__ import annotations

import pytest

from AI_Author.pipeline.authoring.chapter_critic import (
    CriticDiagnosis,
    ChapterCriticReport,
    ChapterCritic,
)


def test_critic_diagnosis_structure():
    diag = CriticDiagnosis(
        problem="Protagonist merely cowers behind the furniture instead of making an active choice",
        location="Scene 2, Beat 1",
        severity=8,
        category="character_agency",
        prescription="Make Reginald actively propose an outrageous lie to redirect Agatha's suspicion.",
    )
    assert diag.severity == 8
    assert diag.category == "character_agency"
    d_dict = diag.to_dict()
    assert d_dict["problem"].startswith("Protagonist merely cowers")


def test_chapter_critic_detects_generic_ai_prose():
    critic = ChapterCritic()
    flawed_text = (
        "The silence was palpable, a testament to the intricate tapestry of fear that echoed in the stillness. "
        "A ragged gasp escaped his throat as a cold shiver ran down his spine."
    )
    report = critic.audit_chapter(chapter_num=1, chapter_text=flawed_text)

    assert report.passed_review is False
    assert any(d.category == "generic_ai_prose" for d in report.diagnoses)
    assert report.prose_originality_score < 7.0


def test_chapter_critic_approves_vivid_restrained_prose():
    critic = ChapterCritic()
    vivid_text = (
        "Lord Reginald Finch, resplendent in a flannel suit cut with ecclesiastical severity, inspected the decanter. "
        "Barnaby stood beside him with the stoic gravity of a Hampshire headstone. "
        "Reginald made his decision: he would bury the vegetable beneath the third rosebush before dusk."
    )
    report = critic.audit_chapter(chapter_num=1, chapter_text=vivid_text)

    # Should have no critical severe defects
    severe = [d for d in report.diagnoses if d.severity >= 7]
    assert len(severe) == 0
    assert report.passed_review is True
    assert report.prose_originality_score >= 7.0
