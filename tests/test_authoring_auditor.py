"""
Unit tests for Two-Layer Comedy Auditor and Beat Reviser.
"""

from unittest.mock import MagicMock
import pytest

from AI_Author.pipeline.authoring.comic_blueprint import ComedicBeat, CharacterSpec
from AI_Author.pipeline.authoring.authoring_state import AuthoringState, StoryBible
from AI_Author.pipeline.authoring.comedy_auditor import ComedyAuditor, CompleteAuditResult
from AI_Author.pipeline.authoring.beat_reviser import BeatReviser


def test_craft_auditor_dialogue_contrast_detection():
    auditor = ComedyAuditor()

    # Good contrast dialogue: Speaker 1 verbose, Speaker 2 monosyllabic
    contrasting_dialogue = (
        'Lord Reginald puffed his chest. "My good man, are you suggesting that a gentleman of my pedigree '
        'is incapable of navigating the social intricacies of Lady Beatrice\'s drawing room without creating '
        'an unmitigated disaster?"\n\n'
        'Barnaby blinked. "Yes, my Lord."\n\n'
        '"Preposterous! Absolutely unthinkable! I demand an immediate retraction!"\n\n'
        '"No, my Lord."'
    )

    report = auditor.audit_craft(contrasting_dialogue)
    assert report.is_dialogue is True
    assert report.turn_count == 4
    assert report.voice_contrast_ratio > 2.0
    assert report.has_escalation_markers is True
    assert report.has_payoff_markers is True


def test_craft_auditor_catches_bloat_and_echoes():
    auditor = ComedyAuditor()

    # Repetitive dialogue with rambling turns
    bad_dialogue = (
        '"By Jove, old boy, this is an absolute dashed disaster, a truly absolute dashed disaster of the highest order, '
        'and I cannot begin to tell you how dreadful this absolute dashed disaster really is for all of us here today '
        'in this dreadful country house!"\n\n'
        '"Indeed, old top, it is an absolute dashed disaster, and we must do something about this absolute dashed disaster right away!"'
    )

    report = auditor.audit_craft(bad_dialogue)
    assert any("Repetitive phrasing" in n for n in report.actionable_craft_notes)
    assert report.passed_craft_checks is False


def test_literary_scorecard_and_revision_trigger():
    auditor = ComedyAuditor()
    beat = ComedicBeat(
        beat_id="b1",
        mechanism="STATUS_REVERSAL",
        beat_type="NARRATIVE_BEAT",
        objective="Reginald attempts to look majestic.",
        setup="He stood proudly on the terrace.",
        escalation_trigger="His monocle falls into the soup.",
        payoff="He looked down in solemn silence.",
    )

    prose = (
        "Lord Reginald assumed what he took to be the posture of a Roman emperor surveying the forum. "
        "Unfortunately, an unexpected sneeze propelled his monocle into the Duchess's cream soup with a dreadful splash. "
        "The Duchess stared in icy silence."
    )

    result = auditor.audit(prose, beat=beat)
    assert isinstance(result, CompleteAuditResult)
    assert result.literary_scorecard.overall_composite >= 7.0
    assert result.literary_scorecard.prose_quality >= 7.0


def test_beat_reviser_flow():
    mock_generator = MagicMock()
    mock_generator.generate_beat.return_value = 'Lord Reginald shouted. "By Jove! By Jove! By Jove!"'
    mock_generator._generate.return_value = 'Lord Reginald gasped. "Good heavens!" Barnaby merely nodded.'

    auditor = ComedyAuditor()
    reviser = BeatReviser(generator=mock_generator, auditor=auditor)

    beat = ComedicBeat(
        beat_id="beat_test",
        mechanism="VERBAL_WIT",
        beat_type="DIALOGUE_EXCHANGE",
        objective="Reginald learns bad news.",
        setup="Reginald is having tea.",
        escalation_trigger="A telegram arrives.",
        payoff="Barnaby hands him a bill.",
    )
    state = AuthoringState()
    bible = StoryBible(title="Test", premise="Test", setting="Test", timeline="Test")

    outcome = reviser.run_iterative_generation(beat, state, bible, max_revision_passes=1)
    assert outcome["beat_id"] == "beat_test"
    assert len(outcome["history"]) == 2  # Pass 0 and Pass 1
    assert "score_delta" in outcome
