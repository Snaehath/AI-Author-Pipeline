import copy
from pathlib import Path

import pytest

from AI_Author.pipeline.authoring.story_spec import (
    StorySpecError,
    builtin_story,
    check_story,
    load_story,
    save_story,
    spec_from_dict,
    spec_to_dict,
)

ROOT = Path(__file__).resolve().parents[1]

MINIMAL = {
    "title": "The Sourdough Affair",
    "premise": "A mayor hides a sourdough starter.",
    "cast": [
        {"name": "Mayor Pumble", "voice": "Pompous"},
        {"name": "Penelope", "voice": "Anxious"},
    ],
    "chapters": [{
        "title": "Rising Panic",
        "scenes": [{
            "title": "The Study",
            "characters": ["Mayor Pumble", "Penelope"],
            "objective": "Hide the jar",
            "beats": [
                {"mechanism": "verbal_wit", "type": "dialogue", "objective": "Bluster", "payoff": "A pun",
                 "participants": ["Mayor Pumble", "Penelope"]},
                {"mechanism": "PHYSICAL_COMPLICATION", "objective": "The jar slips", "payoff": "Jar in hat"},
            ],
        }],
    }],
}


def test_minimal_story_loads_with_defaults():
    spec = spec_from_dict(copy.deepcopy(MINIMAL))
    beat1, beat2 = spec.chapters[0].scenes[0].beats
    assert spec.chapters[0].chapter_num == 1
    assert beat1.mechanism == "VERBAL_WIT" and beat1.beat_type == "DIALOGUE_EXCHANGE"
    assert beat2.beat_type == "NARRATIVE_BEAT" and beat2.target_tokens == 180
    assert beat1.beat_id == "ch1_s1_b1"
    assert check_story(spec)[0] == []


@pytest.mark.parametrize("mutate,message", [
    (lambda d: d.pop("title"), "title"),
    (lambda d: d.update(cast=[]), "cast"),
    (lambda d: d["chapters"][0]["scenes"][0]["beats"][0].update(mechanism="SLAPSTICK"), "mechanism"),
    (lambda d: d["chapters"][0]["scenes"][0]["beats"][0].update(type="song"), "type"),
    (lambda d: d["chapters"][0]["scenes"][0].update(beats=[]), "at least one beat"),
])
def test_bad_story_files_raise_clear_errors(mutate, message):
    data = copy.deepcopy(MINIMAL)
    mutate(data)
    with pytest.raises(StorySpecError, match=message):
        spec_from_dict(data)


def test_check_flags_unknown_characters_and_speakers():
    data = copy.deepcopy(MINIMAL)
    scene = data["chapters"][0]["scenes"][0]
    scene["characters"] = ["Mayor Pumble", "Inspector Gadd"]
    scene["beats"][0]["participants"] = ["Mayor Pumble", "Penelope"]
    errors, _ = check_story(spec_from_dict(data))
    assert any("Inspector Gadd" in e for e in errors)
    assert any("speakers not present" in e and "Penelope" in e for e in errors)


def test_check_flags_chapter_numbering():
    data = copy.deepcopy(MINIMAL)
    data["chapters"][0]["number"] = 2
    errors, _ = check_story(spec_from_dict(data))
    assert any("Chapter numbers" in e for e in errors)


def test_yaml_round_trip(tmp_path):
    spec = spec_from_dict(copy.deepcopy(MINIMAL))
    path = save_story(spec, tmp_path / "story.yaml")
    assert spec_to_dict(load_story(path)) == spec_to_dict(spec)


def test_builtin_story_round_trips_and_has_no_errors(tmp_path):
    spec = builtin_story()
    again = load_story(save_story(spec, tmp_path / "builtin.yaml"))
    assert spec_to_dict(again) == spec_to_dict(spec)
    assert len(again.chapters) == 10
    assert check_story(again)[0] == []


def test_shipped_example_is_valid():
    spec = load_story(ROOT / "stories" / "hampshire_marrow.yaml")
    assert check_story(spec)[0] == []
