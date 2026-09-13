"""
Unit tests for Phase 5A Prose & Revision Optimization modules.
"""

from unittest.mock import MagicMock
import pytest

from AI_Author.pipeline.authoring.revision_brief import RevisionBrief
from AI_Author.pipeline.authoring.plot_invariant_checker import PlotInvariantChecker
from AI_Author.pipeline.authoring.prose_auditor import ProseAuditor
from AI_Author.pipeline.authoring.targeted_prose_reviser import TargetedProseReviser
from AI_Author.pipeline.authoring.blind_evaluator import BlindEvaluator
from AI_Author.pipeline.authoring.authoring_state import StoryBible, AuthoringState
from AI_Author.pipeline.authoring.comic_blueprint import CharacterSpec


def test_revision_brief_schema_validation():
    brief = RevisionBrief(
        brief_id="b_01",
        defect_type="MELODRAMATIC_CLICHE",
        severity="HIGH",
        diagnostic_confidence=0.95,
        target_type="NARRATION",
        location_id="para_2",
        original_passage="His breath came out in ragged gasps.",
        stylistic_directive="Replace breathless panic with comic irony.",
        character_filter="Pompous gentleman in terror.",
        preserve_invariants=["Lord Reginald", "Umbrella Stand"],
        negative_constraints=["Do NOT alter dialogue"],
    )
    assert brief.severity == "HIGH"
    assert brief.diagnostic_confidence == 0.95
    prompt = brief.to_prompt_block()
    assert "CONSTRAINED REVISION BRIEF" in prompt
    assert "MELODRAMATIC_CLICHE" in prompt
    assert "ragged gasps" in brief.original_passage

    # Invalid severity raises ValueError
    with pytest.raises(ValueError, match="severity"):
        RevisionBrief(
            brief_id="b_bad",
            defect_type="MELODRAMATIC_CLICHE",
            severity="CATASTROPHIC",
            diagnostic_confidence=0.5,
            target_type="NARRATION",
            location_id="para_1",
            original_passage="test",
            stylistic_directive="test",
        )


def test_plot_invariant_checker_catches_unauthorized_entities_and_dialogue():
    checker = PlotInvariantChecker()
    bible = StoryBible(
        title="Test Story",
        premise="Test",
        setting="Hampshire",
        timeline="1926",
    )
    bible.add_character(CharacterSpec(
        name="Lord Reginald Finch",
        archetype="POMPOUS",
        voice_cadence="florid",
        core_vulnerability="shame",
    ))

    orig_text = 'Lord Reginald stood quietly. "Indeed," he whispered.'
    # 1. Clean revision - passes
    rev_clean = 'Lord Reginald considered the disaster with icy calm. "Indeed," he whispered.'
    res_clean = checker.check_invariants(
        original_text=orig_text,
        revised_text=rev_clean,
        bible=bible,
        protected_dialogue_turns=['"Indeed," he whispered.'],
    )
    assert res_clean.passed is True
    assert res_clean.protected_dialogue_preserved is True

    # 2. Mutated dialogue - fails
    rev_mutated_dialogue = 'Lord Reginald stood quietly. "No way," he shouted.'
    res_dialogue_fail = checker.check_invariants(
        original_text=orig_text,
        revised_text=rev_mutated_dialogue,
        bible=bible,
        protected_dialogue_turns=['"Indeed," he whispered.'],
    )
    assert res_dialogue_fail.passed is False
    assert res_dialogue_fail.protected_dialogue_preserved is False

    # 3. Unauthorized random drift entity ("socks") - fails
    rev_drift = 'Lord Reginald thought about his socks. "Indeed," he whispered.'
    res_drift_fail = checker.check_invariants(
        original_text=orig_text,
        revised_text=rev_drift,
        bible=bible,
        protected_dialogue_turns=['"Indeed," he whispered.'],
    )
    assert res_drift_fail.passed is False
    assert "socks" in res_drift_fail.unauthorized_props

    # 4. Unauthorized new character - fails
    rev_char = 'Inspector Clouseau entered the room. "Indeed," he whispered.'
    res_char_fail = checker.check_invariants(
        original_text=orig_text,
        revised_text=rev_char,
        bible=bible,
        protected_dialogue_turns=['"Indeed," he whispered.'],
    )
    assert res_char_fail.passed is False
    assert any("Inspector Clouseau" in c for c in res_char_fail.unauthorized_characters)


def test_prose_auditor_detects_cliches_and_drift():
    auditor = ProseAuditor()
    sample_text = (
        "Lord Reginald stood before the french window.\n\n"
        "His breath came out in ragged gasps as he contemplated the paralyzing dread.\n\n"
        'Barnaby nodded. "Tea is served, my Lord."\n\n'
        "The entire scene descended into utter chaos, and all because someone forgot their socks."
    )

    report = auditor.audit_prose(sample_text)
    assert report.total_paragraphs == 4
    assert len(report.high_confidence_cliches) >= 2  # ragged gasps, paralyzing dread
    assert len(report.random_drift_instances) == 1   # forgot their socks
    assert len(report.revision_briefs) >= 2


def test_targeted_prose_reviser_with_mocks():
    mock_gen = MagicMock()
    mock_gen._generate.return_value = "Lord Reginald surveyed the ruined vegetable with the grim solemnity of a defeated general."

    reviser = TargetedProseReviser(generator=mock_gen)
    brief = RevisionBrief(
        brief_id="b_01",
        defect_type="MELODRAMATIC_CLICHE",
        severity="HIGH",
        diagnostic_confidence=0.95,
        target_type="NARRATION",
        location_id="para_1",
        original_passage="His breath came out in ragged gasps as paralyzing dread overcame him.",
        stylistic_directive="Replace melodrama with comic irony.",
    )

    outcome = reviser.revise_paragraph(
        target_paragraph=brief.original_passage,
        brief=brief,
        context_before="Reginald entered the room.",
        context_after="Barnaby poured the tea.",
    )
    assert outcome.accepted is True
    assert outcome.damage_occurred is False
    assert "defeated general" in outcome.revised_text


def test_blind_evaluator_packet_creation():
    evaluator = BlindEvaluator()
    regime_texts = {
        "Regime_A_Baseline": "This is baseline text.",
        "Regime_B_WholePass": "This is whole pass text.",
        "Regime_C_Constrained": "This is constrained text.",
    }
    packet = evaluator.create_blind_packet("Chapter 1", regime_texts, seed=123)
    assert len(packet.candidates) == 3
    assert set(packet.unblinding_key.values()) == set(regime_texts.keys())
    # Generates markdown questionnaire
    md = evaluator.generate_human_review_markdown(packet)
    assert "Blind Literary Evaluation: Chapter 1" in md
    assert "Variant_Alpha" in md
