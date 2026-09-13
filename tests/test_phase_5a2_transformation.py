"""
Unit tests for Phase 5A-2 Controlled Prose Transformation modules.
"""

from unittest.mock import MagicMock
import pytest

from AI_Author.pipeline.authoring.semantic_fact_model import StructuredFactModel
from AI_Author.pipeline.authoring.semantic_preservation_checker import SemanticPreservationChecker
from AI_Author.pipeline.authoring.transformation_benchmark import get_curated_12_paragraph_benchmark
from AI_Author.pipeline.authoring.two_pass_transformer import TwoPassTransformer


def test_structured_fact_model_schema():
    model = StructuredFactModel(
        characters=["Lord Reginald Finch", "Barnaby"],
        props=["shoe", "green slime"],
        actions=["Reginald examines his shoe"],
        stakes=["fears discovery by Aunt Agatha"],
        location="Vestibule",
        required_relations=[["slime", "on", "shoe"]],
    )
    data = model.to_dict()
    loaded = StructuredFactModel.from_dict(data)
    assert loaded.characters == ["Lord Reginald Finch", "Barnaby"]
    assert len(loaded.required_relations) == 1
    prompt = model.to_prompt_context()
    assert "ATOMIC FACTUAL SCHEMA" in prompt
    assert "green slime" in prompt


def test_semantic_preservation_checker_retention_and_usar():
    checker = SemanticPreservationChecker()
    gold_facts = StructuredFactModel(
        characters=["Lord Reginald Finch"],
        props=["shoe", "green slime"],
        actions=["Reginald notices green slime on his shoe"],
        stakes=["fears Aunt Agatha"],
        location="Vestibule",
        required_relations=[["slime", "on", "shoe"]],
    )

    # 1. High retention, 0% USAR
    good_revised = "Lord Reginald Finch looked down with dismay at the green slime clinging to his shoe."
    rep_good = checker.audit_preservation(gold_facts, good_revised)
    assert rep_good.entity_retention_rate >= 0.8
    assert rep_good.relation_retention_rate >= 0.8
    assert rep_good.usar_pct == 0.0
    assert rep_good.passed is True

    # 2. Unauthorized entity introduced ("socks") -> USAR > 0
    bad_revised = "Lord Reginald Finch looked at his socks and green slime."
    rep_bad = checker.audit_preservation(gold_facts, bad_revised)
    assert "socks" in rep_bad.unauthorized_entities
    assert rep_bad.usar_pct > 0.0


def test_transformation_benchmark_composition():
    benchmark = get_curated_12_paragraph_benchmark()
    assert len(benchmark) == 12
    hard_negatives = [b for b in benchmark if not b.is_defective]
    assert len(hard_negatives) == 3
    assert all(b.defect_category == "HARD_NEGATIVE" for b in hard_negatives)

    categories = {b.defect_category for b in benchmark}
    assert categories == {"MELODRAMA", "INFLATION", "DRIFT", "HARD_NEGATIVE"}


def test_two_pass_transformer_with_mocks():
    mock_gen = MagicMock()
    # Mock Pass 1 JSON extraction
    mock_gen._generate.side_effect = [
        '{"characters": ["Reginald"], "props": ["cane"], "actions": ["twirls cane"], "stakes": ["wants to impress"], "location": null, "required_relations": []}',
        "Reginald twirled his cane with subdued dignity.",  # Condition C
        "Reginald held his cane and twirled it.",            # Condition D
    ]

    transformer = TwoPassTransformer(generator=mock_gen)
    facts = transformer.extract_structured_facts("Beneath him, a symphony of cravats swayed as he twirled his cane.")
    assert "Reginald" in facts.characters
    assert "cane" in facts.props

    prose_c = transformer.render_comic_restraint(facts)
    assert "subdued dignity" in prose_c

    prose_d = transformer.render_neutral_grounded(facts)
    assert "held his cane" in prose_d
