"""
Unit tests for Catchphrase Frequency Gate (AI Author Studio Phase 8B).
"""

from AI_Author.pipeline.authoring.comic_blueprint import CharacterSpec, ComedicBeat
from AI_Author.pipeline.authoring.authoring_state import AuthoringState, StoryBible


def test_catchphrase_gate_states():
    char = CharacterSpec(
        name="Lord Reginald Finch",
        archetype="Aristocratic dandy",
        voice_cadence="Pretentious and anxious.",
        core_vulnerability="Social ruin",
        catchphrases=["By Jove!", "Absolute dashed catastrophe!"],
    )
    bible = StoryBible(
        title="Test Novel",
        premise="Test Premise",
        setting="Drawing room",
        timeline="1920s",
        characters={"Lord Reginald Finch": char},
    )
    state = AuthoringState(current_characters=["Lord Reginald Finch"])

    beat1 = ComedicBeat(
        beat_id="beat_1",
        mechanism="ESCALATION",
        beat_type="NARRATIVE_BEAT",
        objective="Look dignified",
        setup="Reginald straightens tie",
        escalation_trigger="Sees squashed marrow",
        payoff="Exclaims in horror",
    )

    # 1. Initially both phrases are ACTIVE
    assert state.get_catchphrase_state("By Jove!", beat1) == "ACTIVE"
    assert state.get_catchphrase_state("Absolute dashed catastrophe!", beat1) == "ACTIVE"

    # Context slice has active catchphrases
    slice1 = state.get_relevant_context_slice(beat1, story_bible=bible)
    assert "Catchphrases: By Jove!, Absolute dashed catastrophe!" in slice1
    assert "RECENT PHRASES — DO NOT REPEAT" not in slice1

    # 2. Advance beat with "By Jove!" used in prose
    prose1 = 'Lord Reginald gasped, "By Jove! The marrow is utterly ruined!"'
    state.advance_beat(
        beat_summary="Reginald notices the squashed marrow.",
        beat_prose=prose1,
        story_bible=bible,
    )

    # Usage count incremented and timestamp updated
    assert state.phrase_usage_counts["By Jove!"] == 1
    assert state.phrase_last_seen_beat["By Jove!"] == 1

    # 3. On next beat (beat index 1), "By Jove!" must be SUPPRESSED
    beat2 = ComedicBeat(
        beat_id="beat_2",
        mechanism="STATUS_REVERSAL",
        beat_type="DIALOGUE_EXCHANGE",
        objective="Conceal marrow",
        setup="Barnaby enters",
        escalation_trigger="Aunt Agatha footsteps",
        payoff="Shove marrow under couch",
    )
    assert state.get_catchphrase_state("By Jove!", beat2) == "SUPPRESSED"
    assert state.get_catchphrase_state("Absolute dashed catastrophe!", beat2) == "ACTIVE"

    slice2 = state.get_relevant_context_slice(beat2, story_bible=bible)
    assert "Catchphrases: Absolute dashed catastrophe!" in slice2
    assert "RECENT PHRASES — DO NOT REPEAT: By Jove!" in slice2
    assert "(Maintain the character's vocal mannerisms without mechanically repeating these specific phrases)" in slice2

    # 4. Intentional CALLBACK override: If a subsequent beat requires "By Jove!", state becomes CALLBACK
    beat_cb = ComedicBeat(
        beat_id="beat_cb",
        mechanism="CALLBACK",
        beat_type="DIALOGUE_EXCHANGE",
        objective="Deliver callback",
        setup="Final confrontation",
        escalation_trigger="Marrow revealed",
        payoff="Lord Reginald's signature exclamation",
        required_callback="By Jove!",
    )
    assert state.get_catchphrase_state("By Jove!", beat_cb) == "CALLBACK"
    slice_cb = state.get_relevant_context_slice(beat_cb, story_bible=bible)
    # Under CALLBACK, it must be available again
    assert "Catchphrases: By Jove!" in slice_cb


def test_catchphrase_cooldown_expiration():
    char = CharacterSpec(
        name="Lord Reginald Finch",
        archetype="Aristocratic dandy",
        voice_cadence="Pretentious and anxious.",
        core_vulnerability="Social ruin",
        catchphrases=["By Jove!"],
    )
    bible = StoryBible(
        title="Test Novel",
        premise="Test Premise",
        setting="Drawing room",
        timeline="1920s",
        characters={"Lord Reginald Finch": char},
    )
    state = AuthoringState(phrase_cooldown_beats=3)

    # Use in beat 1
    state.advance_beat("Beat 1", beat_prose='He cried, "By Jove!"', story_bible=bible)
    assert state.get_catchphrase_state("By Jove!") == "SUPPRESSED"

    # Beat 2 (distance = 1) -> SUPPRESSED
    state.advance_beat("Beat 2", beat_prose="Barnaby nodded.", story_bible=bible)
    assert state.get_catchphrase_state("By Jove!") == "SUPPRESSED"

    # Beat 3 (distance = 2) -> SUPPRESSED
    state.advance_beat("Beat 3", beat_prose="They examined the rug.", story_bible=bible)
    assert state.get_catchphrase_state("By Jove!") == "SUPPRESSED"

    # Beat 4 (distance = 3 >= cooldown 3) -> ACTIVE again!
    state.advance_beat("Beat 4", beat_prose="Aunt Agatha arrived.", story_bible=bible)
    assert state.get_catchphrase_state("By Jove!") == "ACTIVE"
