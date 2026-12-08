import copy
import json

import pytest

from AI_Author.pipeline.authoring.beat_generator import BeatGenerator
from AI_Author.pipeline.authoring.novel_writer import parse_chapter_range, slugify, write_story
from AI_Author.pipeline.authoring.story_spec import spec_from_dict

from tests.test_story_spec import MINIMAL


class FakeBackend:
    def __init__(self):
        self.calls = 0

    def generate(self, system_prompt, user_prompt, max_tokens=300, **kw):
        self.calls += 1
        if "dialogue" in system_prompt.lower():
            return '"The jar is perfectly safe," said Mayor Pumble.\n\n"It is in your hat," said Penelope.'
        return "Mayor Pumble lifted the jar with great dignity. It slipped at once, as jars do."


def two_chapter_spec():
    data = copy.deepcopy(MINIMAL)
    second = copy.deepcopy(data["chapters"][0])
    second["title"] = "Falling Flat"
    data["chapters"].append(second)
    return spec_from_dict(data)


def test_writes_chapters_then_resumes_without_rewriting(tmp_path):
    spec = two_chapter_spec()
    backend = FakeBackend()
    report = write_story(spec, BeatGenerator(writer_backend=backend), tmp_path, log=lambda *_: None)
    assert set(report["chapters"]) == {"1", "2"}
    assert (tmp_path / "chapters" / "01.md").exists() and (tmp_path / "state" / "02.json").exists()
    manuscript = (tmp_path / "manuscript.md").read_text(encoding="utf-8")
    assert manuscript.startswith("# The Sourdough Affair") and "Falling Flat" in manuscript
    assert (tmp_path / "story.yaml").exists()

    calls = backend.calls
    write_story(spec, BeatGenerator(writer_backend=backend), tmp_path, log=lambda *_: None)
    assert backend.calls == calls  # nothing rewritten

    write_story(spec, BeatGenerator(writer_backend=backend), tmp_path, chapters=[2], force=True,
                log=lambda *_: None)
    assert backend.calls > calls
    saved = json.loads((tmp_path / "run_report.json").read_text(encoding="utf-8"))
    assert saved["total_words"] == sum(c["words"] for c in saved["chapters"].values())


@pytest.mark.parametrize("spec,total,expected", [
    ("all", 3, [1, 2, 3]),
    ("2", 3, [2]),
    ("1-3", 5, [1, 2, 3]),
    ("1,3", 3, [1, 3]),
])
def test_parse_chapter_range(spec, total, expected):
    assert parse_chapter_range(spec, total) == expected


def test_parse_chapter_range_rejects_out_of_range():
    with pytest.raises(ValueError):
        parse_chapter_range("4", 3)


def test_slugify():
    assert slugify("The Cult of the Cultured Catastrophe!") == "the_cult_of_the_cultured_catastrophe"
