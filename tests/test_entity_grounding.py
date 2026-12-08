from AI_Author.pipeline.authoring.authoring_state import StoryBible
from AI_Author.pipeline.authoring.comic_blueprint import CharacterSpec
from AI_Author.pipeline.authoring.entity_grounding import EntityGroundingGate


def _bible() -> StoryBible:
    bible = StoryBible(title="The Hampshire Horticultural Conspiracy", premise="", setting="Finch Hall", timeline="1920s")
    for name in ["Lord Reginald Finch", "Barnaby", "Aunt Agatha"]:
        bible.add_character(CharacterSpec(name=name, archetype="", voice_cadence="", core_vulnerability=""))
    return bible


def test_flags_corpus_leak_observed_in_phase_8a_chapter_1():
    # Verbatim line from reports/phase_8a_masterpiece chapter 1.
    text = "Barnaby: It is not. This concerns Lord Emsworth's prize pig."
    res = EntityGroundingGate().check(text, _bible())
    assert not res.passed
    assert res.source_leaks == ["Emsworth"]


def test_flags_sentence_initial_corpus_name():
    res = EntityGroundingGate().check("Jeeves shimmered into the room.", _bible())
    assert res.source_leaks == ["Jeeves"]


def test_flags_unknown_titled_character():
    res = EntityGroundingGate().check("Reginald bowed to Colonel Mustard and fled.", _bible())
    assert res.ungrounded_names == ["Mustard"]
    assert not res.passed


def test_canon_characters_and_ordinary_capitals_pass():
    text = (
        "Lord Reginald Finch adjusted his cravat. \"By Jove, Barnaby!\" he cried. "
        "Aunt Agatha swept in from London on Sunday, and Reginald hid behind the Persian rug."
    )
    res = EntityGroundingGate().check(text, _bible())
    assert res.passed, res


def test_story_bible_can_override_corpus_name():
    bible = _bible()
    bible.add_character(CharacterSpec(name="Bingo", archetype="", voice_cadence="", core_vulnerability=""))
    assert EntityGroundingGate().check("Bingo laughed.", bible).passed
