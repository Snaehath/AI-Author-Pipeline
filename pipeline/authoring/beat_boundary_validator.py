"""
Beat Boundary Validator for Generation Integrity (AI Author Studio Phase 8B).

Performs structural and contextual validation on generated narrative and dialogue beats:
- Checks quotation closure and dialogue state
- Detects dangling terminal punctuation (commas, colons, dashes)
- Identifies truncated sentence fragments
- Classifies repairability into REPAIR_SAFE, REPAIR_UNCERTAIN, and UNREPAIRABLE
- Performs safe surgical trimming when a valid preceding sentence exists
- Triggers regeneration when trimming would destroy dialogue or core narrative content
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Tuple


class RepairConfidence(str, Enum):
    VALID = "VALID"
    REPAIR_SAFE = "REPAIR_SAFE"
    REPAIR_UNCERTAIN = "REPAIR_UNCERTAIN"
    UNREPAIRABLE = "UNREPAIRABLE"


@dataclass
class BoundaryValidationResult:
    """Result of structural and contextual boundary validation."""
    is_valid: bool
    confidence: RepairConfidence
    issues: List[str] = field(default_factory=list)
    safe_trimmed_text: Optional[str] = None
    suggested_action: str = "KEEP"  # "KEEP", "TRIM_SAFE", "REGENERATE"

    def to_dict(self) -> dict:
        return {
            "is_valid": self.is_valid,
            "confidence": self.confidence.value,
            "issues": self.issues,
            "suggested_action": self.suggested_action,
        }


class BeatBoundaryValidator:
    """
    Validates that a generated beat has reached a clean, grammatically and structurally
    sound conclusion without mid-sentence token cutoff or dangling dialogue.
    """

    TERMINAL_PUNCTUATION = {".", "!", "?"}
    TERMINAL_QUOTES = {'"', "'", "”", "’"}
    DANGLING_PUNCTUATION = {",", ":", ";", "-", "—", "–"}
    _TERMINAL_RE = re.compile(r'[.!?]["”\']?(?=\s|$)')
    _SPEECH_RE = re.compile(r'["“]|said|whispered|cried|replied|gasped|murmured', re.IGNORECASE)

    def validate(self, text: str) -> BoundaryValidationResult:
        """Inspects text and determines validity and repair confidence."""
        cleaned = text.strip()
        if not cleaned:
            return BoundaryValidationResult(
                is_valid=False,
                confidence=RepairConfidence.UNREPAIRABLE,
                issues=["Empty beat prose"],
                suggested_action="REGENERATE",
            )

        issues: List[str] = []

        # 1. Structural Check: Quotation balance
        ascii_quotes = cleaned.count('"')
        left_curly = cleaned.count('“')
        right_curly = cleaned.count('”')
        
        has_unclosed_dialogue = False
        if ascii_quotes % 2 != 0:
            has_unclosed_dialogue = True
            issues.append(f"Odd ASCII double quotes count: {ascii_quotes}")
        if left_curly != right_curly:
            has_unclosed_dialogue = True
            issues.append(f"Mismatched curly quotes: {left_curly} open vs {right_curly} close")

        # 2. Structural Check: Terminal character
        last_char = cleaned[-1]
        
        ends_with_quote = last_char in self.TERMINAL_QUOTES
        effective_terminal = cleaned[-2] if ends_with_quote and len(cleaned) > 1 else last_char
        
        is_terminated = effective_terminal in self.TERMINAL_PUNCTUATION
        if not is_terminated:
            issues.append(f"Unterminated sentence (ends with '{last_char}')")

        # 3. Structural Check: Trailing dangling punctuation
        if last_char in self.DANGLING_PUNCTUATION:
            issues.append(f"Dangling punctuation at boundary: '{last_char}'")

        # 4. If all checks pass cleanly
        if not issues and is_terminated and not has_unclosed_dialogue:
            return BoundaryValidationResult(
                is_valid=True,
                confidence=RepairConfidence.VALID,
                issues=[],
                suggested_action="KEEP",
            )

        # 5. Contextual & Repairability Analysis
        # Find the last occurrence of terminal punctuation that is followed by a quote or space
        terminal_match = list(self._TERMINAL_RE.finditer(cleaned))
        
        if not terminal_match:
            # Not even a single sentence terminated
            return BoundaryValidationResult(
                is_valid=False,
                confidence=RepairConfidence.UNREPAIRABLE,
                issues=issues,
                suggested_action="REGENERATE",
            )

        # The last terminated position
        last_valid_end = terminal_match[-1].end()
        truncated_tail = cleaned[last_valid_end:].strip()

        # Did the text continue after the last valid terminal punctuation?
        if truncated_tail:
            # We have a candidate safe trim point
            candidate_trimmed = cleaned[:last_valid_end].strip()
            
            # Check candidate trimmed validity
            cand_ascii = candidate_trimmed.count('"')
            cand_left = candidate_trimmed.count('“')
            cand_right = candidate_trimmed.count('”')
            
            cand_quote_balanced = (cand_ascii % 2 == 0) and (cand_left == cand_right)

            # Contextual safety: Is the truncated tail opening new dialogue?
            # e.g., 'Barnaby whispered, "I am' -> truncated tail contains an opening quote or speech verb
            opens_speech = bool(self._SPEECH_RE.search(truncated_tail))
            
            # Is candidate trimmed substantial enough (at least 20 words)?
            words_in_trimmed = len(re.findall(r"\b\w+\b", candidate_trimmed))

            if cand_quote_balanced and words_in_trimmed >= 20:
                if opens_speech and words_in_trimmed < 40:
                    # Trimming would drop the primary punchline dialogue
                    return BoundaryValidationResult(
                        is_valid=False,
                        confidence=RepairConfidence.REPAIR_UNCERTAIN,
                        issues=issues + ["Truncated tail appears to contain core dialogue exchange"],
                        suggested_action="REGENERATE",
                    )
                return BoundaryValidationResult(
                    is_valid=False,
                    confidence=RepairConfidence.REPAIR_SAFE,
                    issues=issues + [f"Trailing incomplete fragment: '{truncated_tail[:40]}...'"],
                    safe_trimmed_text=candidate_trimmed,
                    suggested_action="TRIM_SAFE",
                )
            else:
                return BoundaryValidationResult(
                    is_valid=False,
                    confidence=RepairConfidence.REPAIR_UNCERTAIN,
                    issues=issues + ["Trimmed text would leave unbalanced quotes or insufficient word length"],
                    suggested_action="REGENERATE",
                )

        # If there is no truncated tail, but quotes are unbalanced (e.g. ended with period but missing closing quote)
        if has_unclosed_dialogue:
            # If it ends with period/exclamation/question and has exactly 1 unclosed quote, check if closing quote is safe
            if (ascii_quotes % 2 == 1 or left_curly == right_curly + 1) and last_char in self.TERMINAL_PUNCTUATION:
                closing_quote = '”' if left_curly > right_curly else '"'
                candidate_closed = cleaned + closing_quote
                # Verify that closing quote makes it balanced
                return BoundaryValidationResult(
                    is_valid=False,
                    confidence=RepairConfidence.REPAIR_SAFE,
                    issues=issues + ["Missing trailing closing quotation mark"],
                    safe_trimmed_text=candidate_closed,
                    suggested_action="TRIM_SAFE",
                )
            return BoundaryValidationResult(
                is_valid=False,
                confidence=RepairConfidence.REPAIR_UNCERTAIN,
                issues=issues + ["Unbalanced quotes across multiple paragraphs"],
                suggested_action="REGENERATE",
            )

        return BoundaryValidationResult(
            is_valid=False,
            confidence=RepairConfidence.UNREPAIRABLE,
            issues=issues,
            suggested_action="REGENERATE",
        )

    def repair(self, text: str, result: BoundaryValidationResult) -> Tuple[str, bool]:
        """
        Executes repair only if confidence is REPAIR_SAFE.
        Returns (repaired_text, success_boolean).
        """
        if result.confidence == RepairConfidence.REPAIR_SAFE and result.safe_trimmed_text:
            # Re-validate repaired candidate to guarantee 100% integrity
            check = self.validate(result.safe_trimmed_text)
            if check.is_valid:
                return result.safe_trimmed_text, True
        return text, False
