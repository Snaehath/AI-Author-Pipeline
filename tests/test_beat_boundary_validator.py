"""
Unit tests for BeatBoundaryValidator (AI Author Studio Phase 8B).
"""

from AI_Author.pipeline.authoring.beat_boundary_validator import (
    BeatBoundaryValidator,
    RepairConfidence,
)


def test_valid_narrative_beat():
    validator = BeatBoundaryValidator()
    text = (
        "Lord Reginald dusted off his waistcoat and sighed with immense relief. "
        "The marrow remained concealed beneath the velvet settee."
    )
    res = validator.validate(text)
    assert res.is_valid is True
    assert res.confidence == RepairConfidence.VALID
    assert res.suggested_action == "KEEP"


def test_valid_dialogue_exchange():
    validator = BeatBoundaryValidator()
    text = (
        '"A marrow, Barnaby? In my drawing room?"\n\n'
        '"It appears to be occupying the chaise lounge, my Lord," Barnaby replied smoothly.'
    )
    res = validator.validate(text)
    assert res.is_valid is True
    assert res.confidence == RepairConfidence.VALID
    assert res.suggested_action == "KEEP"


def test_safe_repair_trailing_fragment():
    validator = BeatBoundaryValidator()
    text = (
        "Lord Reginald adjusted his monocle with trembling fingers. "
        "The clock in the hall struck quarter past four with agonizing precision. "
        "He turned toward the sideboard and began to"
    )
    res = validator.validate(text)
    assert res.is_valid is False
    assert res.confidence == RepairConfidence.REPAIR_SAFE
    assert res.suggested_action == "TRIM_SAFE"
    repaired, success = validator.repair(text, res)
    assert success is True
    assert repaired.endswith("precision.")
    assert "began to" not in repaired


def test_safe_repair_missing_closing_quote():
    validator = BeatBoundaryValidator()
    text = (
        '"The marrow has vanished without a trace, my good man.'
    )
    res = validator.validate(text)
    assert res.is_valid is False
    assert res.confidence == RepairConfidence.REPAIR_SAFE
    repaired, success = validator.repair(text, res)
    assert success is True
    assert repaired.endswith('."')
    assert repaired.count('"') == 2


def test_uncertain_repair_dialogue_cutoff():
    validator = BeatBoundaryValidator()
    # Opening dialogue cut off mid-sentence with no substantial prior text
    text = 'Aunt Agatha glared at the ruined rug and shouted, "I demand that you'
    res = validator.validate(text)
    assert res.is_valid is False
    assert res.confidence in (RepairConfidence.REPAIR_UNCERTAIN, RepairConfidence.UNREPAIRABLE)
    assert res.suggested_action == "REGENERATE"
    repaired, success = validator.repair(text, res)
    assert success is False
    assert repaired == text


def test_dangling_punctuation_cutoff():
    validator = BeatBoundaryValidator()
    text = (
        "The situation was precarious, the butler was indisposed, and the prize vegetable was—"
    )
    res = validator.validate(text)
    assert res.is_valid is False
    assert res.suggested_action == "REGENERATE"
