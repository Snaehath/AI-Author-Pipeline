from AI_Author.pipeline.authoring.authoring_state import AuthoringState, StoryBible
from AI_Author.pipeline.authoring.beat_generator import BeatGenerator
from AI_Author.pipeline.authoring.comic_blueprint import CharacterSpec, ComedicBeat


class ScriptedBackend:
    """Returns queued drafts and records the prompts it received."""

    def __init__(self, drafts):
        self.drafts = list(drafts)
        self.prompts = []

    def generate(self, system_prompt, user_prompt, **_):
        self.prompts.append(user_prompt)
        return self.drafts.pop(0)


def _setup():
    bible = StoryBible(title="T", premise="", setting="Finch Hall", timeline="1920s")
    for name in ["Lord Reginald Finch", "Barnaby"]:
        bible.add_character(CharacterSpec(name=name, archetype="", voice_cadence="", core_vulnerability=""))
    beat = ComedicBeat(
        beat_id="b1", mechanism="ESCALATION", beat_type="NARRATIVE_BEAT", objective="Hide the marrow",
        setup="Marrow on rug", escalation_trigger="Footsteps", payoff="Marrow under settee",
    )
    return bible, beat, AuthoringState(current_characters=["Lord Reginald Finch", "Barnaby"])


def test_corpus_leak_triggers_cast_locked_regeneration():
    bible, beat, state = _setup()
    backend = ScriptedBackend([
        "Barnaby announced that Lord Emsworth's pig had won the prize. Reginald fainted onto the settee.",
        "Barnaby announced that the vicar's pig had won the prize. Reginald fainted onto the settee.",
    ])
    gen = BeatGenerator(writer_backend=backend)
    out = gen.generate_beat(beat, state, bible)
    assert "Emsworth" not in out
    assert "CAST LOCK" in backend.prompts[1] and "Emsworth" in backend.prompts[1]
    # The retry keeps the full beat plan, not a stripped-down prompt.
    assert "Marrow on rug" in backend.prompts[1]
    assert gen.grounding_stats == {"beats_with_ungrounded_entities": 1, "resolved_by_regeneration": 1, "unresolved": 0}


def test_clean_draft_is_not_regenerated():
    bible, beat, state = _setup()
    backend = ScriptedBackend(["Reginald nudged the marrow beneath the settee with one polished shoe. Barnaby looked away."])
    gen = BeatGenerator(writer_backend=backend)
    gen.generate_beat(beat, state, bible)
    assert len(backend.prompts) == 1
    assert gen.grounding_stats["beats_with_ungrounded_entities"] == 0
