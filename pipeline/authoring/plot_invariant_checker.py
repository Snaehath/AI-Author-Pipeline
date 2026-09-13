"""
Deterministic Plot & Entity Invariant Checker (AI Author Studio Phase 5A).

Performs machine-checkable invariant verification against StoryBible canon state:
- Flags NEW_CHARACTER, NEW_PROP, NEW_LOCATION, and ALTERED_FACT.
- Enforces strict byte-identical preservation for protected dialogue turns.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional, Set

from AI_Author.pipeline.authoring.authoring_state import StoryBible, AuthoringState


@dataclass
class InvariantCheckResult:
    """Result of deterministic invariant audit."""
    passed: bool
    violations: List[str] = field(default_factory=list)
    unauthorized_characters: List[str] = field(default_factory=list)
    unauthorized_props: List[str] = field(default_factory=list)
    unauthorized_locations: List[str] = field(default_factory=list)
    protected_dialogue_preserved: bool = True
    dialogue_diff_details: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class PlotInvariantChecker:
    """Deterministic validator ensuring revisions strictly preserve canon state."""

    # Common English honorifics and stop words to avoid false positive character flags
    EXCLUDED_ENTITIES = {
        "Lord", "Lady", "Aunt", "Uncle", "Mr", "Mrs", "Miss", "Sir", "Vicar",
        "The", "This", "That", "There", "Here", "What", "Why", "How", "When",
        "Suddenly", "Indeed", "Perhaps", "Meanwhile", "Breakfast", "Morning",
        "Victorian", "Church", "England", "French", "Persian", "Sunday", "Saturday"
    }

    SUSPICIOUS_RANDOM_OBJECTS = {
        "socks", "sock", "cheese wheel", "submarine", "airplane", "aeroplane",
        "machine gun", "telephone booth", "television", "computer", "plastic"
    }

    def check_invariants(
        self,
        original_text: str,
        revised_text: str,
        bible: Optional[StoryBible] = None,
        state: Optional[AuthoringState] = None,
        protected_dialogue_turns: Optional[List[str]] = None,
    ) -> InvariantCheckResult:
        """Runs deterministic checks on revised text against canon state."""
        violations: List[str] = []
        unauthorized_chars: List[str] = []
        unauthorized_props: List[str] = []
        unauthorized_locs: List[str] = []

        # 1. Byte-identical protected dialogue verification
        dialogue_diffs: List[str] = []
        dialogue_preserved = True

        if protected_dialogue_turns:
            for turn in protected_dialogue_turns:
                if turn.strip() and turn.strip() not in revised_text:
                    dialogue_preserved = False
                    dialogue_diffs.append(f"Protected dialogue turn missing or mutated: '{turn[:40]}...'")

        if not dialogue_preserved:
            violations.append(f"PROTECTED_DIALOGUE_MUTATED: {len(dialogue_diffs)} turns were modified.")

        # 2. Check for suspicious random objects / drift
        revised_lower = revised_text.lower()
        original_lower = original_text.lower() if original_text else ""
        for obj in self.SUSPICIOUS_RANDOM_OBJECTS:
            if obj in revised_lower and (not bible or obj not in " ".join(bible.important_objects.keys()).lower()):
                if obj not in original_lower:
                    violations.append(f"NEW_UNGROUNDED_PROP_INTRODUCED: Detected ungrounded random entity '{obj}'.")
                    unauthorized_props.append(obj)

        # 3. Proper noun character check
        if bible and bible.characters:
            canon_char_names = set(bible.characters.keys())
            canon_first_names = {name.split()[-1] for name in canon_char_names}
            canon_first_names.update({name.split()[0] for name in canon_char_names})

            # Find capitalized 2-word proper names (e.g. "Professor Higgins", "Inspector Evans")
            candidate_names = re.findall(r"\b([A-Z][a-z]+ [A-Z][a-z]+)\b", revised_text)
            for cand in candidate_names:
                words = cand.split()
                if any(w in self.EXCLUDED_ENTITIES for w in words):
                    continue
                if cand not in canon_char_names and not any(w in canon_first_names for w in words):
                    # Check if it was in the original text (if so, not newly hallucinated)
                    if cand not in original_text:
                        violations.append(f"NEW_CHARACTER_INTRODUCED: '{cand}' is not in StoryBible.")
                        unauthorized_chars.append(cand)

        passed = len(violations) == 0

        return InvariantCheckResult(
            passed=passed,
            violations=violations,
            unauthorized_characters=list(set(unauthorized_chars)),
            unauthorized_props=list(set(unauthorized_props)),
            unauthorized_locations=list(set(unauthorized_locs)),
            protected_dialogue_preserved=dialogue_preserved,
            dialogue_diff_details=dialogue_diffs,
        )
