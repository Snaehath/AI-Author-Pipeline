"""
Entity Grounding Gate.

Checks a generated beat for named people the StoryBible does not know about.
Small models fill gaps with names memorized from their training corpus
(e.g. "Lord Emsworth" from Wodehouse): that is both a continuity hallucination
and a source leak. This gate runs on every first draft, not only on revisions.

Detection is deliberately conservative to keep false positives low:
- a capitalized name preceded by an honorific ("Lord Emsworth", "Mrs Pooter") is always a candidate;
- bare capitalized words are not flagged (too often places, objects or sentence starts);
- names from the source corpus listed in SOURCE_CORPUS_NAMES are always flagged unless the
  StoryBible itself defines them.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterable, List, Optional, Set

from AI_Author.pipeline.authoring.authoring_state import StoryBible

HONORIFICS = (
    "Lord", "Lady", "Sir", "Dame", "Aunt", "Uncle", "Mr", "Mrs", "Miss", "Ms", "Dr", "Colonel",
    "Captain", "Major", "General", "Reverend", "Inspector", "Sergeant", "Professor", "Duke",
    "Duchess", "Earl", "Countess", "Baron", "Baroness", "Father", "Mother", "Cousin",
)

# Characters and places from the public-domain training books. Seeing them in generated
# prose means the model is reciting its corpus instead of writing this story.
SOURCE_CORPUS_NAMES = {
    "Jeeves", "Wooster", "Bertie", "Emsworth", "Blandings", "Psmith", "Ukridge", "Mulliner",
    "Gussie", "Fink-Nottle", "Tuppy", "Glossop", "Bingo", "Dahlia", "Anatole", "Madeline",
    "Bassett", "Spode", "Galahad", "Threepwood", "Baxter", "Montmorency",
    "Pooter", "Lupin", "Cummings", "Gowing", "Wodehouse",
}

# Capitalized words that are not people even mid-sentence.
NON_PERSON_WORDS = {
    "I", "God", "Heaven", "Heavens", "English", "England", "London", "French", "Persian",
    "Victorian", "Edwardian", "Church", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday",
    "Friday", "Saturday", "January", "February", "March", "April", "May", "June", "July",
    "August", "September", "October", "November", "December", "Christmas", "Charleston",
    "Royal", "Society", "Gala", "Hall", "Manor", "Jove", "Lordship", "Ladyship", "Grace",
    "Madam", "Sir", "OK", "Mister",
}

_ABBREVIATED_HONORIFICS = ("Mr", "Mrs", "Ms", "Dr")
# A period is only allowed after true abbreviations: in "my Lord. Would you..." the
# honorific ends a sentence rather than titling a name.
_HONORIFIC_NAME_RE = re.compile(
    r"\b(?:(?:" + "|".join(_ABBREVIATED_HONORIFICS) + r")\.?"
    r"|(?:" + "|".join(h for h in HONORIFICS if h not in _ABBREVIATED_HONORIFICS) + r"))"
    r"\s+([A-Z][a-z\-]+(?:\s+[A-Z][a-z\-]+)?)"
)
_WORD_RE = re.compile(r"[A-Z][a-z\-]+")


@dataclass
class GroundingResult:
    passed: bool
    ungrounded_names: List[str] = field(default_factory=list)
    source_leaks: List[str] = field(default_factory=list)

    @property
    def violation_count(self) -> int:
        return len(self.ungrounded_names) + len(self.source_leaks)


class EntityGroundingGate:
    """Flags named entities in prose that are absent from the StoryBible."""

    def __init__(self, extra_allowed: Optional[Iterable[str]] = None):
        self.extra_allowed = set(extra_allowed or [])

    @staticmethod
    def _tokens(names: Iterable[str]) -> Set[str]:
        out: Set[str] = set()
        for n in names:
            for tok in re.split(r"[\s,]+", n):
                tok = tok.strip(".'\"")
                if tok:
                    out.add(tok)
        return out

    def allowed_tokens(self, bible: Optional[StoryBible]) -> Set[str]:
        names: Set[str] = set(self.extra_allowed)
        if bible is not None:
            names.update(bible.characters.keys())
            names.update(bible.important_objects.keys())
            names.add(bible.setting)
            names.add(bible.title)
        return self._tokens(names) - set(HONORIFICS)

    def check(self, text: str, bible: Optional[StoryBible] = None) -> GroundingResult:
        allowed = self.allowed_tokens(bible)
        ungrounded: Set[str] = set()
        leaks: Set[str] = set()

        def consider(name: str) -> None:
            parts = [p for p in name.split() if p]
            if not parts or any(p in allowed for p in parts):
                return
            if any(p in SOURCE_CORPUS_NAMES for p in parts):
                leaks.add(name)
            elif not all(p in NON_PERSON_WORDS for p in parts):
                ungrounded.add(name)

        # 1. Honorific + Name ("Lord Emsworth") anywhere in the text.
        for m in _HONORIFIC_NAME_RE.finditer(text):
            consider(m.group(1))

        # 2. Bare corpus names in any position ("Jeeves entered."). Unknown bare capitalized
        # words are not flagged: they are too often places, objects or sentence starts.
        for word in set(_WORD_RE.findall(text)):
            if word in SOURCE_CORPUS_NAMES and word not in allowed:
                leaks.add(word)

        return GroundingResult(
            passed=not ungrounded and not leaks,
            ungrounded_names=sorted(ungrounded),
            source_leaks=sorted(leaks),
        )
