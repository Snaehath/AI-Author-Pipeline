"""
Unit tests for Targeted Chapter Reviser (AI Author Studio Phase 8).
"""

from __future__ import annotations

import pytest
from unittest.mock import MagicMock

from AI_Author.pipeline.authoring.chapter_critic import CriticDiagnosis, ChapterCriticReport
from AI_Author.pipeline.authoring.targeted_chapter_reviser import TargetedChapterReviser, ChapterRevisionResult
from AI_Author.pipeline.authoring.plot_invariant_checker import PlotInvariantChecker


def test_targeted_reviser_repairs_specific_paragraph():
    mock_generator = MagicMock()
    mock_generator._generate.return_value = (
        "Lord Reginald Finch inspected the decanter with severe attention. "
        "He decided at once to bury the vegetable in the rose garden."
    )

    checker = PlotInvariantChecker()
    reviser = TargetedChapterReviser(generator=mock_generator, invariant_checker=checker)

    original_text = (
        "# Chapter 1: The Calamity\n\n"
        "Lord Reginald Finch sat on the chaise lounge.\n\n"
        "A ragged gasp escaped his throat as the silence was palpable in the room.\n\n"
        "Barnaby: Indeed, my Lord."
    )

    diagnoses = [
        CriticDiagnosis(
            problem="Generic AI cliché 'silence was palpable'",
            location="Paragraph 3",
            severity=8,
            category="generic_ai_prose",
            prescription="Replace generic cliché with concrete inspection.",
        )
    ]
    report = ChapterCriticReport(chapter_num=1, passed_review=False, diagnoses=diagnoses)

    result = reviser.revise_chapter(
        chapter_text=original_text,
        critic_report=report,
    )

    assert result.repairs_applied == 1
    assert "silence was palpable" not in result.revised_text
    assert "Barnaby: Indeed, my Lord." in result.revised_text  # Dialogue strictly preserved!


def test_targeted_reviser_fallback_on_invariant_violation():
    # If the LLM tries to hallucinate an unauthorized new prop/character
    mock_generator = MagicMock()
    mock_generator._generate.return_value = (
        "Reginald bought a giant cheese wheel and rolled it through the hall."
    )

    checker = PlotInvariantChecker()
    reviser = TargetedChapterReviser(generator=mock_generator, invariant_checker=checker)

    original_text = (
        "Lord Reginald Finch pondered his predicament.\n\n"
        "He whimpered behind the sofa like a lost spaniel."
    )

    diagnoses = [
        CriticDiagnosis(
            problem="Passive character reaction",
            location="Paragraph 2",
            severity=8,
            category="character_agency",
            prescription="Have character take decisive action.",
        )
    ]
    report = ChapterCriticReport(chapter_num=1, passed_review=False, diagnoses=diagnoses)

    result = reviser.revise_chapter(
        chapter_text=original_text,
        critic_report=report,
    )

    # Invariant guard should reject "Uncle Montgomery" / "revolver" and preserve original
    assert "Uncle Montgomery" not in result.revised_text
    assert result.repairs_rejected >= 1
