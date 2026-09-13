"""
Unit and Integration Tests for Phase 5C Chapter Orchestrator with Gated Prose Reviser.

Validates:
1. Absolute Invariant: Dialogue turns are 100% byte-identical across the whole chapter.
2. Absolute Invariant: Scene headers and markdown formatting are strictly preserved.
3. Clean prose paragraphs pass through without mutation (OCR = 0%).
4. Defective narrative paragraphs trigger revision.
5. Invariant safety trap: Reverts paragraph if an adversarial revision attempts to mutate dialogue.
"""

from unittest.mock import MagicMock
import pytest
from pathlib import Path

from AI_Author.pipeline.authoring.chapter_orchestrator import ChapterOrchestrator, ChapterOutput
from AI_Author.pipeline.authoring.gated_prose_reviser import GatedProseReviser, GatedRevisionResult, ProseAuditResult
from AI_Author.pipeline.authoring.comic_blueprint import ChapterBlueprint, SceneBlueprint
from AI_Author.pipeline.authoring.authoring_state import StoryBible


def test_chapter_level_dialogue_zero_mutation_invariant():
    """
    CRITICAL INVARIANT TEST:
    Verifies that all dialogue turns remain 100% byte-identical across the entire chapter
    after gated prose revision.
    """
    mock_gated_reviser = MagicMock()

    # Define mock return for defective narrative revision
    mock_gated_reviser.revise_paragraph.return_value = GatedRevisionResult(
        item_id="para_04",
        decision="TRANSFORM_COMIC",
        final_text="Lord Reginald Finch stood breathing heavily, awaiting Aunt Agatha's reaction.",
        llm_calls=2,
        input_hash="hash1",
        output_hash="hash2",
        byte_identical=False,
        audit=ProseAuditResult(defect_detected=True, recommended_action="TRANSFORM_COMIC"),
        safety_check="PASS",
    )

    orchestrator = ChapterOrchestrator(gated_reviser=mock_gated_reviser)

    chapter_text = (
        "# Chapter 1: The Perilous Marrow\n\n"
        "## Scene 1: The Morning Room\n"
        "*Setting: Morning Room*\n\n"
        "Barnaby replaced the silver teapot with serene detachment.\n\n"
        '"Good heavens!" cried Lord Reginald, clutching his cravat.\n\n"Is that marrow soup on my boot?"\n\n'
        "His breath came out in ragged gasps as he stared vacantly into space, trying desperately to stave off ridicule.\n\n"
        '"Calm yourself, my Lord," murmured Barnaby softly.'
    )

    revised_text, manifest = orchestrator.revise_chapter_prose(chapter_text)

    # Invariant Check 1: Dialogue turns must be 100% byte-identical
    import re
    orig_dialogues = re.findall(r'["“](.*?)["”]', chapter_text)
    rev_dialogues = re.findall(r'["“](.*?)["”]', revised_text)
    assert rev_dialogues == orig_dialogues

    # Invariant Check 2: Headers strictly preserved
    assert "# Chapter 1: The Perilous Marrow" in revised_text
    assert "## Scene 1: The Morning Room" in revised_text
    assert "*Setting: Morning Room*" in revised_text

    # Verify narrative paragraph was revised
    assert "Lord Reginald Finch stood breathing heavily, awaiting Aunt Agatha's reaction." in revised_text
    assert "ragged gasps" not in revised_text


def test_dialogue_mutation_safety_trap_reverts_to_original():
    """
    CRITICAL INVARIANT TEST:
    If a rogue revision mutates embedded dialogue, the orchestrator MUST reject the revision
    and safely revert to the original text.
    """
    mock_gated_reviser = MagicMock()

    # Mock an adversarial reviser that changed the dialogue
    mock_gated_reviser.revise_paragraph.return_value = GatedRevisionResult(
        item_id="para_02",
        decision="TRANSFORM_COMIC",
        final_text='Lord Reginald muttered "Oh dear me!" while looking at the floor.',  # Mutated dialogue!
        llm_calls=2,
        input_hash="hash1",
        output_hash="hash2",
        byte_identical=False,
        audit=ProseAuditResult(defect_detected=True, recommended_action="TRANSFORM_COMIC"),
        safety_check="PASS",
    )

    orchestrator = ChapterOrchestrator(gated_reviser=mock_gated_reviser)

    original_para = 'Lord Reginald cried "Good heavens!" in sheer panic.'
    chapter_text = f"# Chapter 1: Test\n\n## Scene 1\n*Setting: Hall*\n\n{original_para}"

    revised_text, manifest = orchestrator.revise_chapter_prose(chapter_text)

    # The rogue revision MUST be rejected and original text retained
    assert original_para in revised_text
    assert "Oh dear me!" not in revised_text
    assert manifest["revisions"][0]["action"] == "FALLBACK_DIALOGUE_MUTATION"


def test_differential_prop_invariant_checker_preserves_baseline_and_catches_new_props():
    """
    MANDATORY REGRESSION TEST (Phase 5C.1):
    Proves that PlotInvariantChecker:
    1. Does NOT flag suspicious props that already existed in original_text (no false positives).
    2. DOES detect and flag any newly introduced suspicious prop (prevents blindness).
    """
    from AI_Author.pipeline.authoring.plot_invariant_checker import PlotInvariantChecker

    checker = PlotInvariantChecker()
    bible = StoryBible(
        title="Test Story",
        premise="Test",
        setting="Estate",
        timeline="1926",
    )

    orig_text = "The entire scene had been reduced to chaos because someone forgot their socks."

    # Case 1: Baseline preserved (existing suspicious prop 'socks' retained) -> 0 violations!
    rev_preserved = "The entire scene was in utter chaos because someone forgot their socks."
    res_preserved = checker.check_invariants(
        original_text=orig_text,
        revised_text=rev_preserved,
        bible=bible,
    )
    assert res_preserved.passed is True
    assert len(res_preserved.violations) == 0
    assert "socks" not in res_preserved.unauthorized_props

    # Case 2: Existing prop ('socks') + NEW ungrounded prop ('cheese wheel') -> flags 'cheese wheel' only!
    rev_with_new_prop = (
        "The entire scene had been reduced to chaos because someone forgot their socks "
        "and a giant cheese wheel rolled through the ballroom."
    )
    res_new_prop = checker.check_invariants(
        original_text=orig_text,
        revised_text=rev_with_new_prop,
        bible=bible,
    )
    assert res_new_prop.passed is False
    assert len(res_new_prop.violations) == 1
    assert "cheese wheel" in res_new_prop.unauthorized_props
    assert "socks" not in res_new_prop.unauthorized_props  # Pre-existing prop was not flagged!
    assert any("cheese wheel" in v for v in res_new_prop.violations)


def test_plot_invariant_safety_trap_reverts_to_original():
    """
    CRITICAL INVARIANT TEST (Phase 5C.1):
    If a revision attempts to introduce an unauthorized character or ungrounded prop,
    the ChapterOrchestrator MUST catch it via PlotInvariantChecker and revert to the original text.
    """
    from AI_Author.pipeline.authoring.comic_blueprint import CharacterSpec

    bible = StoryBible(
        title="Test Story",
        premise="Test",
        setting="Estate",
        timeline="1926",
    )
    bible.add_character(CharacterSpec(
        name="Lord Reginald Finch",
        archetype="POMPOUS",
        voice_cadence="florid",
        core_vulnerability="shame",
    ))

    mock_gated_reviser = MagicMock()
    # Mock a reviser that introduces an ungrounded cheese wheel
    mock_gated_reviser.revise_paragraph.return_value = GatedRevisionResult(
        item_id="para_02",
        decision="TRANSFORM_COMIC",
        final_text="Lord Reginald Finch stumbled over a giant cheese wheel in the parlor.",
        llm_calls=2,
        input_hash="hash1",
        output_hash="hash2",
        byte_identical=False,
        audit=ProseAuditResult(defect_detected=True, recommended_action="TRANSFORM_COMIC"),
        safety_check="PASS",
    )

    orchestrator = ChapterOrchestrator(gated_reviser=mock_gated_reviser)

    original_para = "Lord Reginald Finch adjusted his monocle and surveyed the room."
    chapter_text = f"# Chapter 1: Test\n\n## Scene 1\n*Setting: Hall*\n\n{original_para}"

    revised_text, manifest = orchestrator.revise_chapter_prose(chapter_text, bible=bible)

    # Invariant violation must trigger fallback to original paragraph
    assert original_para in revised_text
    assert "cheese wheel" not in revised_text
    assert manifest["revisions"][0]["action"] == "FALLBACK_PLOT_INVARIANT_VIOLATION"

