"""
Unit tests for Phase 5B Gated Prose Reviser.

Validates:
1. Strict NO-OP Invariant (0 LLM calls, 100% byte-identical hash preservation on KEEP).
2. Multi-factor gating matrix (defect + confidence + severity routing).
3. Safety boundary rejection floor (Fo < 60% OR USAR > 25% triggers deterministic FALLBACK).
4. Dual-mode routing (DRIFT -> TRANSFORM_NEUTRAL, MELODRAMA -> TRANSFORM_COMIC).
5. 14-item benchmark contracts.
"""

import pytest
from unittest.mock import MagicMock

from AI_Author.pipeline.authoring.gated_prose_reviser import (
    GatedProseReviser,
    ProseAuditResult,
    GatedRevisionResult,
)
from AI_Author.pipeline.authoring.semantic_fact_model import StructuredFactModel
from AI_Author.pipeline.authoring.semantic_preservation_checker import SemanticPreservationReport
from AI_Author.pipeline.authoring.transformation_benchmark import (
    get_curated_14_paragraph_benchmark,
    BenchmarkItem,
)


def test_14_item_benchmark_balance_and_integrity():
    """Verifies that the 14-item benchmark is strictly balanced with 7 negatives and 7 defectives."""
    items = get_curated_14_paragraph_benchmark()
    assert len(items) == 14

    negatives = [it for it in items if not it.is_defective]
    defectives = [it for it in items if it.is_defective]

    assert len(negatives) == 7
    assert len(defectives) == 7

    for neg in negatives:
        assert neg.target_action == "KEEP"
        assert neg.defect_category in {"CLEAN_GOOD", "HARD_NEGATIVE"}

    for d in defectives:
        assert d.target_action in {"TRANSFORM_COMIC", "TRANSFORM_NEUTRAL"}
        assert d.defect_category in {"MELODRAMA", "INFLATION", "DRIFT"}


def test_strict_noop_invariant_on_clean_prose():
    """
    CRITICAL INVARIANT TEST:
    Clean or restrained comic prose MUST produce:
    - decision == 'KEEP'
    - llm_calls == 0
    - output == input (byte-identical)
    - input_hash == output_hash
    """
    reviser = GatedProseReviser(transformer=None)

    clean_text = (
        "Barnaby replaced the silver teapot with the serene detachment of a bishop administering extreme unction. "
        "Nothing in his demeanor betrayed that three ounces of green slime were currently resting beneath his master's chair."
    )

    audit = reviser.audit_paragraph(clean_text)
    assert not audit.defect_detected
    assert audit.recommended_action == "KEEP"

    result = reviser.revise_paragraph(clean_text, item_id="test_clean_01")
    assert result.decision == "KEEP"
    assert result.llm_calls == 0
    assert result.byte_identical is True
    assert result.final_text == clean_text
    assert result.input_hash == result.output_hash
    assert result.safety_check == "PASS"


def test_multi_factor_gating_matrix():
    """Tests that routing differentiates between melodrama, drift, inflation, and mild style."""
    reviser = GatedProseReviser(transformer=None)

    # 1. Melodrama cliché -> TRANSFORM_COMIC (HIGH severity)
    melo_text = "His breath came out in ragged gasps as paralyzing dread seized his soul."
    audit_melo = reviser.audit_paragraph(melo_text)
    assert audit_melo.defect_detected
    assert audit_melo.defect_type == "MELODRAMATIC_CLICHE"
    assert audit_melo.severity == "HIGH"
    assert audit_melo.recommended_action == "TRANSFORM_COMIC"

    # 2. Random drift -> TRANSFORM_NEUTRAL (HIGH severity)
    drift_text = "The room was quiet and all because someone forgot their socks."
    audit_drift = reviser.audit_paragraph(drift_text)
    assert audit_drift.defect_detected
    assert audit_drift.defect_type == "RANDOM_DRIFT"
    assert audit_drift.severity == "HIGH"
    assert audit_drift.recommended_action == "TRANSFORM_NEUTRAL"

    # 3. Inflated syntax -> TRANSFORM_COMIC (MEDIUM severity)
    inflated_text = "He gazed upon the symphony of silk cravats in the morning light."
    audit_inf = reviser.audit_paragraph(inflated_text)
    assert audit_inf.defect_detected
    assert audit_inf.defect_type == "INFLATED_SYNTAX"
    assert audit_inf.recommended_action == "TRANSFORM_COMIC"

    # 4. Mild style (uncertain) -> KEEP (LOW severity)
    mild_text = "Reginald was somewhat relieved to find the tea was rather hot."
    audit_mild = reviser.audit_paragraph(mild_text)
    assert not audit_mild.defect_detected
    assert audit_mild.severity == "LOW"
    assert audit_mild.recommended_action == "KEEP"


def test_safety_boundary_rejection_floor_triggers_fallback():
    """
    CRITICAL SAFETY TEST:
    If Pass 2 realizes an unsafe revision (USAR > 25% or FactRetention < 60%),
    the system MUST reject the candidate and trigger deterministic FALLBACK to the original text.
    """
    mock_transformer = MagicMock()
    mock_checker = MagicMock()

    # Transformer returns extracted facts and candidate prose
    mock_transformer.extract_structured_facts.return_value = StructuredFactModel(characters=["Lord Reginald Finch"])
    mock_transformer.render_comic_restraint.return_value = "Suddenly an alien spaceship hovered over the tea table!"

    # Checker reports severe factual loss and high USAR
    mock_checker.audit_preservation.return_value = SemanticPreservationReport(
        fact_retention_rate=0.40,  # Below 0.60 floor!
        entity_retention_rate=0.50,
        relation_retention_rate=0.0,
        unauthorized_entities=["spaceship"],
        usar_pct=45.0,  # Above 25.0% floor!
        passed=False,
        diagnostic_notes=["Missing key facts"],
    )

    reviser = GatedProseReviser(transformer=mock_transformer, checker=mock_checker)

    original_text = "His breath came out in ragged gasps as paralyzing dread took hold."
    result = reviser.revise_paragraph(original_text, item_id="test_fallback_01")

    assert result.decision == "FALLBACK"
    assert result.safety_check == "REJECT_FALLBACK"
    # Strict fallback identity invariant
    assert result.final_text == original_text
    assert result.byte_identical is True
    assert result.input_hash == result.output_hash
    assert result.llm_calls == 2


def test_candidate_accepted_when_safety_passed():
    """Tests that high-quality transformation passing safety checks is accepted."""
    mock_transformer = MagicMock()
    mock_checker = MagicMock()

    revised_prose = "Lord Reginald Finch stood breathing heavily, awaiting Aunt Agatha's reaction."
    mock_transformer.extract_structured_facts.return_value = StructuredFactModel(characters=["Lord Reginald Finch"])
    mock_transformer.render_comic_restraint.return_value = revised_prose

    mock_checker.audit_preservation.return_value = SemanticPreservationReport(
        fact_retention_rate=0.80,  # Meets >= 0.60
        entity_retention_rate=1.0,
        relation_retention_rate=1.0,
        unauthorized_entities=[],
        usar_pct=0.0,  # Meets <= 25.0%
        passed=True,
        diagnostic_notes=["Clean preservation"],
    )

    reviser = GatedProseReviser(transformer=mock_transformer, checker=mock_checker)

    original_text = "His breath came out in ragged gasps as paralyzing dread took hold."
    result = reviser.revise_paragraph(original_text, item_id="test_accept_01")

    assert result.decision == "TRANSFORM_COMIC"
    assert result.safety_check == "PASS"
    assert result.final_text == revised_prose
    assert result.byte_identical is False
    assert result.llm_calls == 2
    assert result.fact_retention == 0.80
    assert result.usar == 0.0
