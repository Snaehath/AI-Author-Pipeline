"""
Thematic Architecture & Emotional State Engine.

Implements:
1. Thematic Dilemma & Moral Polarities (Thesis vs Antithesis vs Synthesis).
2. Reader Stakes Matrix (Personal, Social, Philosophical Stakes + Suspense Hook).
3. Emotional Arc Tracker (Measuring emotional change and trajectory across scenes).
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Dict, Any


@dataclass
class ThematicPolarity:
    """The triad of moral perspectives colliding in the narrative."""
    thesis: str = ""        # Status quo / conventional belief (e.g. Rigid decorum)
    antithesis: str = ""    # Disruptive counter-force (e.g. Inevitable chaos)
    synthesis: str = ""     # Transcendent new understanding (e.g. Art through absurdity)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> ThematicPolarity:
        return cls(**data)


@dataclass
class ThematicArchitecture:
    """The philosophical and moral backbone answering 'Why should the reader care?'"""
    central_question: str = ""
    polarity: ThematicPolarity = field(default_factory=ThematicPolarity)
    primary_motif: str = ""

    def to_prompt_context(self, scene_focus: str = "Synthesis") -> str:
        """Formats thematic guidance into a high-signal prompt directive."""
        lines = ["=== THEMATIC UNDERPINNING ==="]
        if self.central_question:
            lines.append(f"• Central Dilemma: {self.central_question}")
        if self.primary_motif:
            lines.append(f"• Primary Motif: {self.primary_motif}")

        focus_lower = scene_focus.strip().lower()
        if focus_lower == "thesis" and self.polarity.thesis:
            lines.append(f"• Active Thematic Polarity (Thesis): {self.polarity.thesis}")
        elif focus_lower == "antithesis" and self.polarity.antithesis:
            lines.append(f"• Active Thematic Polarity (Antithesis): {self.polarity.antithesis}")
        elif self.polarity.synthesis:
            lines.append(f"• Active Thematic Polarity (Synthesis): {self.polarity.synthesis}")

        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["polarity"] = self.polarity.to_dict()
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> ThematicArchitecture:
        pol_data = data.pop("polarity", {})
        polarity = ThematicPolarity.from_dict(pol_data) if isinstance(pol_data, dict) else pol_data
        return cls(polarity=polarity, **data)


@dataclass
class ReaderStakesMatrix:
    """Three-tier stakes tracking for dramatic consequences."""
    personal_stakes: str = ""
    social_stakes: str = ""
    philosophical_stakes: str = ""
    suspense_hook: str = ""

    def to_prompt_context(self) -> str:
        lines = ["=== DRAMATIC STAKES & SUSPENSE HOOK ==="]
        if self.personal_stakes:
            lines.append(f"• Personal Stakes: {self.personal_stakes}")
        if self.social_stakes:
            lines.append(f"• Social Stakes: {self.social_stakes}")
        if self.philosophical_stakes:
            lines.append(f"• Philosophical Stakes: {self.philosophical_stakes}")
        if self.suspense_hook:
            lines.append(f"• Suspense Hook: {self.suspense_hook}")
        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> ReaderStakesMatrix:
        return cls(**data)


