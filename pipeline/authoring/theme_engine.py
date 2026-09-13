"""
Thematic Architecture & Emotional State Engine (AI Author Studio Phase 8).

Implements:
1. Thematic Dilemma & Moral Polarities (Thesis vs Antithesis vs Synthesis).
2. Reader Stakes Matrix (Personal, Social, Philosophical Stakes + Suspense Hook).
3. Emotional Arc Tracker (Measuring emotional change and trajectory across scenes).
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional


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


@dataclass
class EmotionalMovement:
    """Measures the emotional vector from start of scene to ending climax."""
    scene_id: str
    starting_state: str
    ending_state: str
    trigger: str
    intensity_delta: float = 0.0

    def has_significant_movement(self) -> bool:
        """Determines if the scene achieved dynamic emotional movement."""
        return self.intensity_delta >= 1.5 or (self.starting_state.lower() != self.ending_state.lower())

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class EmotionalArcTracker:
    """Audits the trajectory of emotional movement across the chapter and novel."""

    def __init__(self):
        self.transitions: List[EmotionalMovement] = []

    def record_scene_transition(
        self,
        scene_id: str,
        starting_state: str,
        ending_state: str,
        trigger: str,
        intensity_delta: float = 0.0,
    ) -> EmotionalMovement:
        movement = EmotionalMovement(
            scene_id=scene_id,
            starting_state=starting_state,
            ending_state=ending_state,
            trigger=trigger,
            intensity_delta=intensity_delta,
        )
        self.transitions.append(movement)
        return movement

    def record_movement(
        self,
        chapter_num: int,
        scene_num: int,
        movement: str,
        dominant_emotion: str = "",
        intensity_delta: float = 2.0,
    ) -> EmotionalMovement:
        """Helper to record emotional movement from chapter/scene blueprint string."""
        parts = movement.split("->")
        start = parts[0].strip() if len(parts) > 0 else "Initial"
        end = parts[1].strip() if len(parts) > 1 else (dominant_emotion or "Final")
        return self.record_scene_transition(
            scene_id=f"Ch{chapter_num:02d}_Sc{scene_num:02d}",
            starting_state=start,
            ending_state=end,
            trigger=movement,
            intensity_delta=intensity_delta,
        )

    def get_emotional_progression_summary(self) -> str:
        if not self.transitions:
            return "No emotional transitions recorded."
        parts = []
        for t in self.transitions:
            parts.append(f"{t.scene_id}: [{t.starting_state} -> {t.ending_state}] via '{t.trigger}'")
        return " | ".join(parts)
