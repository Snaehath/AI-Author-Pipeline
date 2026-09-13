"""
Unit and Integration Tests for Phase 6 Multi-Chapter Continuity.

Validates the three core diagnostic questions:
1. Question A: State Commit & Checkpoint Serialization
2. Question B: State Handover & Mechanical Context Isolation (0 bytes Ch 1 text leaked)
3. Question C: Cross-Chapter Continuity Checker (Catches knowledge leaks & prop regressions)
"""

import json
import tempfile
from pathlib import Path
import pytest

from AI_Author.pipeline.authoring.authoring_state import StoryBible
from AI_Author.pipeline.authoring.comic_blueprint import CharacterSpec
from AI_Author.pipeline.authoring.continuity_contract import get_chapter_1_to_2_contract
from AI_Author.pipeline.authoring.continuity_manager import ContinuityManager, ChapterStateCheckpoint
from AI_Author.pipeline.authoring.cross_chapter_continuity_checker import CrossChapterContinuityChecker
from AI_Author.pipeline.authoring.chapter_02_blueprint import build_chapter_2_blueprint


@pytest.fixture
def sample_story_bible():
    bible = StoryBible(
        title="The Affair of the Prize Marrow",
        premise="Lord Reginald Finch must hide the ruined prize marrow before Aunt Agatha discovers it.",
        setting="Hampshire Country Estate, 1926",
        timeline="Late Morning to Afternoon",
    )
    bible.add_character(CharacterSpec(name="Lord Reginald Finch", archetype="Dandy", voice_cadence="Pompous", core_vulnerability="Shame"))
    bible.add_character(CharacterSpec(name="Barnaby", archetype="Valet", voice_cadence="Deadpan", core_vulnerability="Decorum"))
    bible.add_character(CharacterSpec(name="Aunt Agatha", archetype="Matriarch", voice_cadence="Imperious", core_vulnerability="Propriety"))
    bible.add_character(CharacterSpec(name="Countess of Dumbleton", archetype="Countess", voice_cadence="Haughty", core_vulnerability="Taste"))
    return bible


@pytest.fixture
def chapter_1_sample_text():
    return (
        "# Chapter 1: The Curse of the Marrow\n\n"
        "Lord Reginald Finch leaned back against the French windows, gazing out at the tranquil springtime air. "
        "His shoe was covered in verdant ooze from the crushed marrow.\n\n"
        'Barnaby nodded calmly. "Tea is served, my Lord."\n\n'
        'Aunt Agatha sniffed the air: "Why does this hallway smell of boiled squash?"\n\n'
        'Reginald stammered: "Oh heavens, it is merely vital spiritual fumigating!"'
    )


def test_question_a_state_commit_and_serialization(sample_story_bible, chapter_1_sample_text):
    """Question A: Verify Chapter 1 state commits into ChapterStateCheckpoint accurately."""
    manager = ContinuityManager()
    contract = get_chapter_1_to_2_contract()

    checkpoint = manager.commit_chapter_state(
        chapter_num=1,
        chapter_text=chapter_1_sample_text,
        contract=contract,
        story_bible=sample_story_bible,
    )

    assert checkpoint.chapter_num == 1
    assert "prize marrow" in checkpoint.prop_states
    assert checkpoint.prop_states["prize marrow"] == "ruined / punctured / concealed"
    assert "Lord Reginald Finch" in checkpoint.character_knowledge
    assert "Aunt Agatha" in checkpoint.character_knowledge
    assert len(checkpoint.unresolved_secrets) == 1
    assert checkpoint.unresolved_secrets[0]["secret_id"] == "ruined_prize_marrow"

    # Test roundtrip serialization to JSON
    with tempfile.TemporaryDirectory() as tmp_dir:
        json_path = Path(tmp_dir) / "checkpoint_ch1.json"
        checkpoint.save_json(json_path)
        loaded = ChapterStateCheckpoint.load_json(json_path)

        assert loaded.chapter_num == checkpoint.chapter_num
        assert loaded.prop_states == checkpoint.prop_states
        assert loaded.character_knowledge == checkpoint.character_knowledge
        assert loaded.events_summary == checkpoint.events_summary


def test_question_b_state_handover_and_context_isolation(sample_story_bible, chapter_1_sample_text):
    """Question B: Verify Chapter 2 AuthoringState is prepared WITHOUT Chapter 1 raw manuscript."""
    manager = ContinuityManager()
    contract = get_chapter_1_to_2_contract()
    ch2_blueprint = build_chapter_2_blueprint()

    checkpoint = manager.commit_chapter_state(
        chapter_num=1,
        chapter_text=chapter_1_sample_text,
        contract=contract,
        story_bible=sample_story_bible,
    )

    ch2_state = manager.prepare_next_chapter_state(
        checkpoint=checkpoint,
        contract=contract,
        next_blueprint=ch2_blueprint,
        story_bible=sample_story_bible,
    )

    assert ch2_state.current_chapter == 2
    assert any("prize marrow" in p for p in ch2_state.props)
    assert len(ch2_state.hidden_facts) == 1
    assert any(
        cb == "vital spiritual fumigating" or (isinstance(cb, dict) and cb.get("phrase_or_concept") == "vital spiritual fumigating")
        for cb in ch2_state.pending_callbacks
    )

    # Mechanical context isolation check:
    # A valid prompt constructed from AuthoringState should NOT contain verbatim paragraphs of Chapter 1
    valid_prompt = ch2_state.get_relevant_context_slice(ch2_blueprint.scenes[0].beats[0], sample_story_bible)
    passed, leaks = ContinuityManager.verify_context_isolation(valid_prompt, [chapter_1_sample_text])
    assert passed is True
    assert len(leaks) == 0

    # Adversarial check: Inject a verbatim Chapter 1 paragraph into prompt -> must fail!
    leaky_prompt = valid_prompt + "\nLord Reginald Finch leaned back against the French windows, gazing out at the tranquil springtime air."
    passed_leak, leaks_detected = ContinuityManager.verify_context_isolation(leaky_prompt, [chapter_1_sample_text])
    assert passed_leak is False
    assert len(leaks_detected) >= 1
    assert "leaked" in leaks_detected[0].lower()


def test_question_c_continuity_checker_clean_vs_adversarial(chapter_1_sample_text):
    """Question C: Verify CrossChapterContinuityChecker detects knowledge leaks and prop regressions."""
    checker = CrossChapterContinuityChecker()
    contract = get_chapter_1_to_2_contract()
    checkpoint = ChapterStateCheckpoint(
        chapter_num=1,
        events_summary="Ch 1 summary",
        character_knowledge={"Aunt Agatha": ["smelled squash"]},
        prop_states={"prize marrow": "ruined", "cucumber frame": "shattered"},
        unresolved_secrets=[{"content": "marrow ruined"}],
        callbacks=["vital spiritual fumigating", "boiled squash"],
    )

    # 1. Clean Chapter 2 -> Passes
    clean_ch2 = (
        "# Chapter 2: The Perilous Substitution\n\n"
        "Reginald stared grimly at the shattered cucumber frame in the conservatory. "
        "The ruined vegetable remained hidden beneath the sack.\n\n"
        'Aunt Agatha called out: "Do not forget our vital spiritual fumigating!"'
    )
    res_clean = checker.audit_chapter_continuity(
        chapter_text=clean_ch2,
        checkpoint=checkpoint,
        contract=contract,
        prior_chapter_text=chapter_1_sample_text,
        generation_prompts=["Prompt with no prior chapter text."],
    )
    assert res_clean.passed is True
    assert len(res_clean.violations) == 0
    assert "vital spiritual fumigating" in res_clean.callbacks_found

    # 2. Adversarial Knowledge Leak -> Aunt Agatha reveals forbidden secret
    leak_ch2 = (
        "# Chapter 2: The Perilous Substitution\n\n"
        'Aunt Agatha glared at Reginald: "I knows the marrow was crushed, you scoundrel!"'
    )
    res_leak = checker.audit_chapter_continuity(
        chapter_text=leak_ch2,
        checkpoint=checkpoint,
        contract=contract,
    )
    assert res_leak.passed is False
    assert len(res_leak.knowledge_leaks) >= 1
    assert any("KNOWLEDGE_LEAK" in v for v in res_leak.violations)

    # 3. Adversarial Prop Contradiction -> Broken cucumber frame magically pristine
    prop_ch2 = (
        "# Chapter 2: The Perilous Substitution\n\n"
        "Reginald smiled at the pristine prize marrow resting safely in the sturdy pristine frame."
    )
    res_prop = checker.audit_chapter_continuity(
        chapter_text=prop_ch2,
        checkpoint=checkpoint,
        contract=contract,
    )
    assert res_prop.passed is False
    assert len(res_prop.prop_contradictions) >= 1
    assert any("PROP_CONTRADICTION" in v for v in res_prop.violations)


def test_question_d_narrative_callback_fulfillment():
    """Verify NarrativeCallback schema evaluation and fulfillment calculation."""
    checker = CrossChapterContinuityChecker()
    contract = get_chapter_1_to_2_contract()
    checkpoint = ChapterStateCheckpoint(
        chapter_num=1,
        events_summary="Ch 1 summary",
        character_knowledge={},
        prop_states={},
        unresolved_secrets=[],
        callbacks=[cb.to_dict() for cb in contract.callbacks],
    )

    # 1. Chapter fulfilling all 3 callbacks
    all_ch2 = (
        "Reginald stared at the shattered cucumber frame in despair. "
        "He shuddered as the odor of boiled squash lingered near the door, "
        'stammering that it was merely vital spiritual fumigating.'
    )
    res = checker.audit_chapter_continuity(
        chapter_text=all_ch2,
        checkpoint=checkpoint,
        contract=contract,
    )
    assert res.callback_fulfillment_pct == 100.0
    assert len(res.callbacks_found) == 3
    assert all(cr["status"] == "fulfilled" for cr in res.callback_results)

    # 2. Chapter fulfilling 2 of 3 callbacks
    partial_ch2 = (
        "Reginald stared at the shattered cucumber frame and stammered that it was merely vital spiritual fumigating. No mention of squash."
    )
    res_partial = checker.audit_chapter_continuity(
        chapter_text=partial_ch2,
        checkpoint=checkpoint,
        contract=contract,
    )
    assert res_partial.callback_fulfillment_pct == 66.7
    assert len(res_partial.callbacks_found) == 2
    statuses = {cr["phrase_or_concept"]: cr["status"] for cr in res_partial.callback_results}
    assert statuses["shattered cucumber frame"] == "fulfilled"
    assert statuses["vital spiritual fumigating"] == "fulfilled"
    assert statuses["boiled squash"] == "missed"
