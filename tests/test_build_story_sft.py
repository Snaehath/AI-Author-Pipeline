import json
from pathlib import Path

import pytest

from AI_Author.dataset_generator.build_story_sft import (
    FEMALE_FIRST,
    MALE_FIRST,
    SURNAMES,
    _ends_cleanly,
    apply_renamer,
    build_renamer,
    chapter_split,
    chunk_chapter,
    context_before,
)
from AI_Author.pipeline.authoring.entity_grounding import SOURCE_CORPUS_NAMES

DATA = Path(__file__).resolve().parents[1] / "datasets" / "story_sft"


def test_name_pools_never_contain_source_characters():
    pools = set(MALE_FIRST) | set(FEMALE_FIRST) | set(SURNAMES)
    assert not pools & set(SOURCE_CORPUS_NAMES)


def test_renamer_respects_roles_and_is_deterministic():
    roles = {"Bertie": "first", "Madeline": "female_first", "Wooster": "surname"}
    m1 = build_renamer(roles, roles, seed="x", exclude=roles)
    m2 = build_renamer(roles, roles, seed="x", exclude=roles)
    assert m1 == m2
    assert m1["Bertie"] in MALE_FIRST
    assert m1["Madeline"] in FEMALE_FIRST
    assert m1["Wooster"] in SURNAMES
    assert not set(m1.values()) & set(roles)


def test_apply_renamer_handles_case_and_word_boundaries():
    out = apply_renamer("Bertie said BERTIE! Bertieville stayed.", {"Bertie": "Hugo"})
    assert out == "Hugo said HUGO! Bertieville stayed."


@pytest.mark.parametrize("para,ok", [
    ("He left the room.", True),
    ('"Rather!" said Hugo.', True),
    ("He said:", False),
    ('"But I--"', False),
    ("and then", False),
])
def test_ends_cleanly(para, ok):
    assert _ends_cleanly(para) is ok


def test_chunk_chapter_windows_are_in_bounds_and_end_cleanly():
    paras = [("word " * 60).strip() + "." for _ in range(40)]
    spans = chunk_chapter(paras)
    assert spans
    for start, end in spans:
        words = sum(len(p.split()) for p in paras[start:end])
        assert 250 <= words <= 450
        assert _ends_cleanly(paras[end - 1])


def test_context_before_is_bounded():
    paras = [("word " * 80).strip() + "." for _ in range(10)]
    ctx = context_before(paras, 9)
    assert 0 < len(ctx.split()) <= 220


def test_test_book_is_always_test_and_others_never_are():
    assert all(chapter_split("the_clicking_of_cuthbert", c, "the_clicking_of_cuthbert") == "test" for c in range(50))
    assert all(chapter_split("right_ho", c, "the_clicking_of_cuthbert") != "test" for c in range(50))


@pytest.mark.skipif(not (DATA / "train.jsonl").exists(), reason="dataset not built")
def test_built_dataset_has_no_leakage_between_splits():
    def load(name):
        return [json.loads(line) for line in open(DATA / f"{name}.jsonl", encoding="utf-8")]

    train, val, test = load("train"), load("val"), load("test")
    assert {r["book"] for r in test} == {"the_clicking_of_cuthbert"}
    assert "the_clicking_of_cuthbert" not in {r["book"] for r in train + val}
    train_chapters = {(r["book"], r["chapter"]) for r in train}
    assert not train_chapters & {(r["book"], r["chapter"]) for r in val}
    train_outputs = {r["output"] for r in train}
    assert not train_outputs & {r["output"] for r in val + test}
