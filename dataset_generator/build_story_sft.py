"""
Comic Story SFT Dataset Builder.

Turns the verified public-domain comic novels in books/ into supervised examples for
teaching a small model to WRITE joke-dense comic prose:

    system  : comic-novelist persona
    prompt  : story so far (previous ~200 words) + cast + optional "what happens next" brief
              + target length
    output  : the next 250-450 words of real comic prose, ending on a paragraph boundary

Design choices (see docs/STORY_MODEL_TRAINING.md):
- Every character name is replaced, per example, by a fresh name from a neutral pool, so
  the model learns timing and voice rather than memorizing Jeeves, Emsworth, etc.
- Examples fit in ~1,024 tokens so nothing is truncated during training.
- Splits are leak-free: one whole book is held out as TEST, and VAL/TRAIN are split by
  chapter (adjacent passages share context, so a random split would leak).
- Briefs are optional: label them with dataset_generator/label_story_briefs.py, then
  rebuild with --briefs to add the "what happens next" conditioning.

Usage:
    python -m dataset_generator.build_story_sft
    python -m dataset_generator.build_story_sft --briefs datasets/story_sft/briefs.jsonl --min-humor 3
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
for _p in (ROOT, ROOT.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from setup_project import GUTENBERG_BOOKS, title_matches  # noqa: E402
from AI_Author.pipeline.authoring.entity_grounding import HONORIFICS, SOURCE_CORPUS_NAMES  # noqa: E402

SYSTEM_PROMPT = (
    "You are a comic novelist. You write original, joke-dense comic fiction: precise timing, "
    "deadpan narration, absurd escalation and sharp dialogue. Use only the characters you are given."
)

DEFAULT_TEST_BOOK = "the_clicking_of_cuthbert"
MIN_OUTPUT_WORDS = 250
MAX_OUTPUT_WORDS = 450
MAX_CONTEXT_WORDS = 220
VAL_FRACTION = 0.06

# ---------------------------------------------------------------------------
# Name pools (checked against SOURCE_CORPUS_NAMES at import time)
# ---------------------------------------------------------------------------
MALE_FIRST = (
    "Ambrose Barnaby Cedric Desmond Egbert Felix Gideon Horace Ivor Jasper Kenelm Lionel Montague "
    "Neville Oswald Percival Quentin Rupert Septimus Tobias Ulric Vernon Wilfred Alaric Benedict "
    "Clement Digby Ferdinand Gilbert Hector Inigo Julian Laurence Mortimer Nigel Orlando Piers "
    "Roderick Sebastian Thaddeus Valentine Walter Barnabas Basil Leopold Dudley Ernest Godfrey"
).split()
FEMALE_FIRST = (
    "Araminta Beatrix Cecily Dorothea Euphemia Florence Gwendolen Harriet Imogen Josephine Kitty "
    "Letitia Millicent Nerissa Octavia Philippa Rosalind Sybil Theodora Ursula Violet Winifred "
    "Adelaide Blanche Clementine Delphine Edwina Felicity Georgiana Henrietta Isadora Lavinia "
    "Marigold Ottilie Prudence Rowena Seraphina Tabitha Venetia Wilhelmina Agnes Constance"
).split()
SURNAMES = (
    "Ashcombe Blenkinsop Crabtree Dimmock Entwhistle Fotheringay Gribble Hapgood Inchbald Jessop "
    "Kettleby Loxley Mumford Nettleship Oddie Pennyfeather Quarrie Ruddock Smallwood Thistlethwaite "
    "Underhill Vavasour Whitlock Yarborough Aldous Bramley Chiswick Dorrington Elphick Fairweather "
    "Gosling Hardcastle Ingleby Juniper Kilbride Lightfoot Merriweather Nethercott Ormsby Pilbeam "
    "Rattray Sowerby Tibbs Uttley Waddington Bellamy Cartwright Pennington Fanshawe Grimshaw"
).split()

KNOWN_FEMALE = {
    "Agatha", "Dahlia", "Madeline", "Sally", "Jill", "Ann", "Anne", "Mary", "Joan", "Maud", "Carrie",
    "Elizabeth", "Aline", "Ruth", "Elsa", "Clarissa", "Bobbie", "Honoria", "Florence", "Angela",
    "Cynthia", "Bertha", "Gladys", "Muriel", "Nesta", "Lady", "Kate", "Margaret", "Dora", "Evangeline",
    "Ethel", "Gloria", "Peggy", "Rosie", "Sarah", "Betty", "Clara", "Alice", "Emily", "Mabel",
}
_POOL_WORDS = set(MALE_FIRST) | set(FEMALE_FIRST) | set(SURNAMES)
assert not (_POOL_WORDS & SOURCE_CORPUS_NAMES), _POOL_WORDS & SOURCE_CORPUS_NAMES

# Capitalized words that look like names in "said X" patterns but are not characters.
NOT_NAMES = {
    "I", "He", "She", "It", "They", "We", "You", "The", "A", "An", "This", "That", "There", "Then",
    "But", "And", "Oh", "Well", "Yes", "No", "Sir", "Madam", "Lord", "God", "Heaven", "Mr", "Mrs",
    "Miss", "What", "Why", "How", "When", "Where", "Who", "My", "His", "Her", "Our", "Your", "If",
    "So", "Now", "Here", "Not", "All", "One", "Some", "Good", "Look", "Dear", "Old", "Of", "In",
    "London", "England", "English", "America", "American", "New", "York", "Paris", "French",
    "Thames", "Oxford", "Christmas", "Sunday", "Monday", "Saturday", "Friday", "Chapter",
    "Uncle", "Aunt", "Father", "Mother", "Captain", "Colonel", "Doctor", "Professor", "Inspector",
    "Bank", "Street", "Square", "Park", "Hotel", "Club", "Hall", "Court", "Road", "Lane", "House",
    "Henley", "Maidenhead", "Windsor", "Kingston", "Marlow", "Reading", "Oxford", "Germany", "German",
    "Germans", "Berlin", "Dresden", "Broadway", "Fifth", "Avenue", "Piccadilly", "Strand", "Europe",
    "Heaven", "Providence", "Nature", "Society", "Parliament", "Church", "Bible", "Latin", "Greek",
    "January", "February", "March", "April", "June", "July", "August", "September", "October",
    "November", "December", "Tuesday", "Wednesday", "Thursday", "Mister", "Madame", "Monsieur",
    "Lordship", "Ladyship", "Majesty", "Excellency", "Esq", "Jove", "Gad", "Hullo", "Hallo",
    "Prague", "Roville", "Finchley", "Brookport", "Somerset", "Normandie", "Mayor", "King", "Priest",
    "Cupid",
}

SPEECH_VERBS = r"(?:said|asked|replied|cried|exclaimed|remarked|observed|murmured|whispered|shouted|added|went on|continued|answered|retorted|began|snapped|groaned|sighed|explained|declared)"

# ---------------------------------------------------------------------------
# Text cleaning
# ---------------------------------------------------------------------------
_START_RE = re.compile(r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG.*?\*\*\*", re.IGNORECASE)
_END_RE = re.compile(r"\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG", re.IGNORECASE)
_HEADING_RE = re.compile(
    r"^(?:CHAPTER|Chapter|BOOK|PART|STORY)\b.*$|^[IVXLC]+\.?$|^\d+\.?$|^\d+\.\s+[A-Z][^.!?]{0,80}$|^[^a-z]{2,80}$"
)
_JUNK_RE = re.compile(r"\[Illustration|\[Footnote|^\s*\[\d+\]|CONTENTS|Transcriber|^\s*\*\s*\*\s*\*")


def strip_gutenberg(text: str) -> str:
    start = _START_RE.search(text)
    if start:
        text = text[start.end():]
    end = _END_RE.search(text)
    if end:
        text = text[:end.start()]
    return text


def paragraphs(text: str) -> List[str]:
    """Reflows hard-wrapped Gutenberg paragraphs and drops markup."""
    out = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n")):
        lines = [ln.strip() for ln in block.split("\n") if ln.strip()]
        if not lines:
            continue
        para = " ".join(lines)
        para = re.sub(r"_([^_]+)_", r"\1", para)        # _italics_
        para = re.sub(r"\s+", " ", para).strip()
        out.append(para)
    return out


def split_chapters(paras: List[str]) -> List[List[str]]:
    """Splits on headings and keeps only prose paragraphs."""
    chapters: List[List[str]] = [[]]
    for p in paras:
        if _HEADING_RE.match(p) and len(p.split()) <= 12:
            if chapters[-1]:
                chapters.append([])
            continue
        if _JUNK_RE.search(p) or len(p.split()) < 3:
            continue
        chapters[-1].append(p)
    # Front matter (title page, dedication) produces short chapters: drop them.
    return [c for c in chapters if sum(len(p.split()) for p in c) >= 600]


# ---------------------------------------------------------------------------
# Character discovery and per-example renaming
# ---------------------------------------------------------------------------
SURNAME_HONORIFICS = {
    "Mr", "Mrs", "Miss", "Ms", "Dr", "Captain", "Colonel", "Major", "General", "Inspector",
    "Sergeant", "Professor", "Reverend",
}


def _looks_female(name: str, text: str) -> bool:
    """Pronoun evidence in the ~60 characters after each mention of the name."""
    she = he = 0
    for m in re.finditer(rf"\b{re.escape(name)}\b", text):
        window = text[m.end():m.end() + 60].lower()
        she += len(re.findall(r"\b(?:she|her|herself)\b", window))
        he += len(re.findall(r"\b(?:he|him|his|himself)\b", window))
    return she >= 3 and she > 1.5 * he


def discover_character_names(text: str, min_count: int = 3) -> Dict[str, str]:
    """Returns {name_token: 'first'|'surname'|'female_first'} for likely characters in a book."""
    counts: Counter = Counter()
    role: Dict[str, str] = {}
    honorific_alt = "|".join(HONORIFICS)
    for m in re.finditer(rf"\b({honorific_alt})\.?\s+([A-Z][a-z]+)", text):
        name = m.group(2)
        counts[name] += 1
        # "Mr Pett" is a surname; "Aunt Dahlia" / "Lord Reginald" are usually first names.
        if m.group(1) in SURNAME_HONORIFICS:
            role[name] = "surname"
    for pat in (rf"\b{SPEECH_VERBS}\s+([A-Z][a-z]+)\b", rf"\b([A-Z][a-z]+)\s+{SPEECH_VERBS}\b"):
        for m in re.finditer(pat, text):
            counts[m.group(1)] += 1
    # Second signal: tokens capitalized mid-sentence many times and never written in lowercase,
    # used with a possessive or after an honorific at least once (catches quiet characters
    # who are rarely next to "said").
    mid = Counter(re.findall(r"(?<=[a-z,;] )([A-Z][a-z]{2,})\b", text))
    for name, c in mid.items():
        if c >= 10 and re.search(rf"\b{name}['’]s\b", text):
            counts[name] = max(counts[name], 3)
    names = {}
    for name, c in counts.items():
        if c < min_count or name in NOT_NAMES or name in HONORIFICS or len(name) < 3:
            continue
        # Must be (almost) always capitalized in the book: filters ordinary words.
        lower_hits = len(re.findall(rf"\b{name.lower()}\b", text))
        if lower_hits > max(1, c * 0.2):
            continue
        # Gender evidence wins: "Miss Sally" is a woman's first name, not a surname.
        if name in KNOWN_FEMALE or _looks_female(name, text):
            names[name] = "female_first"
        elif role.get(name) == "surname":
            names[name] = "surname"
        else:
            names[name] = "first"
    for name in SOURCE_CORPUS_NAMES:
        names.setdefault(name, "female_first" if name in KNOWN_FEMALE else "first")
    return names


def build_renamer(
    names_in_text: Iterable[str],
    book_names: Dict[str, str],
    seed: str,
    exclude: Iterable[str] = (),
) -> Dict[str, str]:
    """Maps each source name to a fresh pool name; `exclude` keeps source-book names out of the pools."""
    rng = random.Random(seed)
    banned = set(exclude)
    pools = {
        "first": [n for n in MALE_FIRST if n not in banned],
        "female_first": [n for n in FEMALE_FIRST if n not in banned],
        "surname": [n for n in SURNAMES if n not in banned],
    }
    for pool in pools.values():
        rng.shuffle(pool)
    mapping = {}
    for name in sorted(set(names_in_text)):
        pool = pools[book_names[name]]
        mapping[name] = pool.pop() if pool else name
    return mapping


def apply_renamer(text: str, mapping: Dict[str, str]) -> str:
    if not mapping:
        return text
    full = dict(mapping)
    full.update({src.upper(): dst.upper() for src, dst in mapping.items()})
    pattern = re.compile(r"\b(" + "|".join(re.escape(n) for n in sorted(full, key=len, reverse=True)) + r")\b")
    return pattern.sub(lambda m: full[m.group(1)], text)


# ---------------------------------------------------------------------------
# Example assembly
# ---------------------------------------------------------------------------
@dataclass
class StoryExample:
    id: str
    book: str
    chapter: int
    split: str
    context: str
    output: str
    cast: List[str]
    brief: Optional[str] = None
    humor: Optional[int] = None
    meta: Dict[str, object] = field(default_factory=dict)

    def target_words(self) -> int:
        return max(50, int(round(len(self.output.split()) / 50.0)) * 50)

    def user_prompt(self) -> str:
        parts = ["STORY SO FAR:", self.context or "(This is the opening of a new scene.)", ""]
        parts.append(f"CAST: {', '.join(self.cast) if self.cast else '(narrator only)'}")
        if self.brief:
            parts.append(f"WHAT HAPPENS NEXT: {self.brief}")
        parts.append(
            f"\nContinue the story with about {self.target_words()} words of comic prose. "
            "Keep the jokes coming through character, situation and wording, and finish on a complete sentence."
        )
        return "\n".join(parts)

    def to_record(self) -> Dict[str, object]:
        return {
            "id": self.id,
            "system": SYSTEM_PROMPT,
            "instruction": self.user_prompt(),
            "input": "",
            "output": self.output,
            "book": self.book,
            "chapter": self.chapter,
            "split": self.split,
            "has_brief": self.brief is not None,
            "humor": self.humor,
        }


_CLEAN_END_RE = re.compile(r"[.!?][\"”’')]?$")


def _ends_cleanly(para: str) -> bool:
    return bool(_CLEAN_END_RE.search(para)) and not para.endswith(("--\"", "--”", "—\"", "—”"))


def chunk_chapter(paras: List[str]) -> List[Tuple[int, int]]:
    """Greedy paragraph windows of MIN..MAX output words that end on a complete sentence.
    Returns (start, end) paragraph indices."""
    spans, i = [], 0
    while i < len(paras):
        words, j = 0, i
        while j < len(paras) and words < MIN_OUTPUT_WORDS:
            words += len(paras[j].split())
            j += 1
        # Extend past paragraphs that end on ":" or an interrupted line.
        while j < len(paras) and not _ends_cleanly(paras[j - 1]) and words <= MAX_OUTPUT_WORDS:
            words += len(paras[j].split())
            j += 1
        if MIN_OUTPUT_WORDS <= words <= MAX_OUTPUT_WORDS and _ends_cleanly(paras[j - 1]):
            spans.append((i, j))
        i = j
    return spans


def context_before(paras: List[str], start: int) -> str:
    """Whole paragraphs immediately preceding `start`, up to MAX_CONTEXT_WORDS."""
    picked, words = [], 0
    for p in reversed(paras[:start]):
        n = len(p.split())
        if words + n > MAX_CONTEXT_WORDS:
            if not picked:  # a single long paragraph: keep its last sentences
                sents = re.split(r"(?<=[.!?])\s+", p)
                tail: List[str] = []
                for s in reversed(sents):
                    if sum(len(t.split()) for t in tail) + len(s.split()) > MAX_CONTEXT_WORDS:
                        break
                    tail.insert(0, s)
                if tail:
                    picked.insert(0, " ".join(tail))
            break
        picked.insert(0, p)
        words += n
    return "\n\n".join(picked)


def chapter_split(book: str, chapter: int, test_book: str) -> str:
    if book == test_book:
        return "test"
    h = int(hashlib.sha256(f"{book}:{chapter}".encode()).hexdigest(), 16) % 1000
    return "val" if h < VAL_FRACTION * 1000 else "train"


def build_examples(books_dir: Path, test_book: str) -> Tuple[List[StoryExample], Dict[str, Dict[str, int]]]:
    examples: List[StoryExample] = []
    stats: Dict[str, Dict[str, int]] = {}
    # A character name found in one book is a name in every book (George, Peter, Sally...).
    global_names: Dict[str, str] = {}
    for key in GUTENBERG_BOOKS:
        path = books_dir / f"{key}.txt"
        if path.exists():
            for name, role in discover_character_names(strip_gutenberg(path.read_text(encoding="utf-8", errors="replace"))).items():
                global_names.setdefault(name, role)
    for key, (_ebook_id, expected_title) in GUTENBERG_BOOKS.items():
        path = books_dir / f"{key}.txt"
        if not path.exists():
            print(f"  ! missing {path.name}: run `python setup_project.py`")
            continue
        raw = path.read_text(encoding="utf-8", errors="replace")
        if not title_matches(raw, expected_title):
            raise ValueError(f"{path.name} is not '{expected_title}'. Run `python setup_project.py`.")
        body = strip_gutenberg(raw)
        book_names = {**global_names, **discover_character_names(body)}
        chapters = split_chapters(paragraphs(body))
        n_before = len(examples)
        for ci, paras in enumerate(chapters, 1):
            for start, end in chunk_chapter(paras):
                output = "\n\n".join(paras[start:end])
                context = context_before(paras, start)
                window = context + " " + output
                present = {
                    n for n in book_names
                    if re.search(rf"\b{re.escape(n)}\b", window) or re.search(rf"\b{re.escape(n.upper())}\b", window)
                }
                ex_id = f"{key}_c{ci:03d}_p{start:04d}"
                mapping = build_renamer(present, book_names, seed=ex_id, exclude=global_names)
                out_r = apply_renamer(output, mapping)
                ctx_r = apply_renamer(context, mapping)
                cast = sorted({mapping[n] for n in present if re.search(rf"\b{re.escape(mapping[n])}\b", out_r + " " + ctx_r)})
                examples.append(StoryExample(
                    id=ex_id, book=key, chapter=ci, split=chapter_split(key, ci, test_book),
                    context=ctx_r, output=out_r, cast=cast,
                ))
        stats[key] = {"chapters": len(chapters), "examples": len(examples) - n_before, "names_found": len(book_names)}
    return examples, stats


def dedupe(examples: List[StoryExample]) -> List[StoryExample]:
    seen, out = set(), []
    for ex in examples:
        h = hashlib.sha256(re.sub(r"\W+", "", ex.output.lower()).encode()).hexdigest()
        if h not in seen:
            seen.add(h)
            out.append(ex)
    return out


def load_briefs(path: Optional[Path]) -> Dict[str, Dict[str, object]]:
    if not path or not path.exists():
        return {}
    briefs = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            briefs[rec["id"]] = rec
    return briefs


def main(argv: Optional[List[str]] = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--books-dir", type=Path, default=ROOT / "books")
    ap.add_argument("--out-dir", type=Path, default=ROOT / "datasets" / "story_sft")
    ap.add_argument("--test-book", default=DEFAULT_TEST_BOOK, choices=sorted(GUTENBERG_BOOKS))
    ap.add_argument("--briefs", type=Path, default=None, help="briefs.jsonl from label_story_briefs.py")
    ap.add_argument("--min-humor", type=int, default=0, help="drop labelled examples rated below this (1-5)")
    ap.add_argument("--brief-dropout", type=float, default=0.3,
                    help="fraction of briefed training examples shown without the brief")
    args = ap.parse_args(argv)

    examples, per_book = build_examples(args.books_dir, args.test_book)
    examples = dedupe(examples)

    briefs = load_briefs(args.briefs)
    rng = random.Random(1234)
    dropped_humor = 0
    kept: List[StoryExample] = []
    for ex in examples:
        b = briefs.get(ex.id)
        if b:
            ex.humor = b.get("humor")
            if args.min_humor and ex.humor is not None and ex.humor < args.min_humor:
                dropped_humor += 1
                continue
            if b.get("brief") and not (ex.split == "train" and rng.random() < args.brief_dropout):
                ex.brief = str(b["brief"])
        kept.append(ex)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    counts = Counter(ex.split for ex in kept)
    for split in ("train", "val", "test"):
        path = args.out_dir / f"{split}.jsonl"
        with open(path, "w", encoding="utf-8") as f:
            for ex in kept:
                if ex.split == split:
                    f.write(json.dumps(ex.to_record(), ensure_ascii=False) + "\n")

    out_words = sorted(len(ex.output.split()) for ex in kept)
    manifest = {
        "builder": "dataset_generator/build_story_sft.py",
        "test_book": args.test_book,
        "counts": dict(counts),
        "per_book": per_book,
        "output_words": {"min": out_words[0], "median": out_words[len(out_words) // 2], "max": out_words[-1]}
        if out_words else {},
        "briefs_applied": sum(1 for ex in kept if ex.brief),
        "dropped_low_humor": dropped_humor,
        "files": {
            s: hashlib.sha256((args.out_dir / f"{s}.jsonl").read_bytes()).hexdigest()
            for s in ("train", "val", "test")
        },
    }
    (args.out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({k: manifest[k] for k in ("counts", "output_words", "briefs_applied", "dropped_low_humor")}, indent=2))
    print(f"Wrote {args.out_dir}")


if __name__ == "__main__":
    main()
