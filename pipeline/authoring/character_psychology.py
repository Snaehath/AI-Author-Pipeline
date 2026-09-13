"""
Deep Character Psychology Engine (AI Author Studio Phase 8).

Implements the 7-Pillar Psychological Architecture for narrative agency:
1. Initial Misbelief (The lie believed about the world)
2. Core Desire (What is consciously sought)
3. Core Fear (The catastrophic outcome to evade)
4. Tragic Flaw (The defensive mechanism defaulted to under pressure)
5. Inner Contradiction (Friction between outer projection and inner state)
6. Escalating Pressure (Vise rendering the flaw unviable)
7. Transformation Arc (Step-by-step psychological movement)

Along with Scene-Level Dramatic Drive (Goal, Obstacle, Stakes) and Agency Evaluation.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional


@dataclass
class PsychologicalPillars:
    """The 6 foundational psychological anchors of character behavior."""
    initial_misbelief: str = ""
    core_desire: str = ""
    core_fear: str = ""
    tragic_flaw: str = ""
    inner_contradiction: str = ""
    escalating_pressure: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> PsychologicalPillars:
        return cls(**data)


@dataclass
class CharacterStakes:
    """Three-tier stakes tracking for dramatic consequences."""
    personal: str = ""        # Loss of love, money, self-respect
    social: str = ""          # Loss of status, reputation, freedom
    philosophical: str = ""   # Validation of cynicism vs hope, justice vs power

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> CharacterStakes:
        return cls(**data)


@dataclass
class SceneDramaticDrive:
    """Active dramatic engine operating on a character in a specific scene."""
    active_goal: str = ""
    active_obstacle: str = ""
    stakes: CharacterStakes = field(default_factory=CharacterStakes)
    chosen_action: str = ""
    is_active_choice: bool = True

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["stakes"] = self.stakes.to_dict()
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> SceneDramaticDrive:
        stakes_data = data.pop("stakes", {})
        stakes = CharacterStakes.from_dict(stakes_data) if isinstance(stakes_data, dict) else stakes_data
        return cls(stakes=stakes, **data)


@dataclass
class TransformationMilestone:
    """A distinct psychological stage across the novel's chapter arc."""
    chapter_num: int
    psychological_state: str
    dominant_defense: str
    agency_type: str  # PASSIVE_EVASION, REACTIVE_DEFENSE, ACTIVE_ASSERTION, CONFLICT_CHOICE, ACTIVE_SACRIFICE, SOVEREIGN_OWNERSHIP

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> TransformationMilestone:
        return cls(**data)


@dataclass
class DeepCharacterModel:
    """Rich psychological character representation driving causal decisions."""
    name: str
    archetype: str = ""
    pillars: PsychologicalPillars = field(default_factory=PsychologicalPillars)
    milestones: Dict[int, TransformationMilestone] = field(default_factory=dict)
    current_drive: Optional[SceneDramaticDrive] = None

    def add_milestone(self, milestone: TransformationMilestone) -> None:
        self.milestones[milestone.chapter_num] = milestone

    def get_milestone(self, chapter_num: int) -> Optional[TransformationMilestone]:
        return self.milestones.get(chapter_num)

    def evaluate_action_agency(self, action_text: str) -> Dict[str, Any]:
        """Evaluates whether an action reflects active choice or passive reaction."""
        active_verbs = [
            "decides", "chooses", "confronts", "demands", "intervenes", "declares",
            "steps between", "confesses", "takes responsibility", "defends", "executes",
            "refuses", "strikes", "insists"
        ]
        passive_verbs = [
            "whimpers", "cowers", "hopes", "prays", "fleeing", "pleads", "shrinks",
            "avoids", "trembles", "weeps", "freezes", "dragged", "forced to"
        ]

        text_lower = action_text.lower()
        active_matches = [v for v in active_verbs if v in text_lower]
        passive_matches = [v for v in passive_verbs if v in text_lower]

        is_active = len(active_matches) > len(passive_matches) or (len(active_matches) > 0 and len(passive_matches) == 0)
        
        if is_active:
            agency_level = "HIGH" if len(active_matches) >= 2 else "MEDIUM"
        else:
            agency_level = "LOW"

        return {
            "character": self.name,
            "is_active_choice": is_active,
            "agency_level": agency_level,
            "active_indicators": active_matches,
            "passive_indicators": passive_matches,
        }

    def to_prompt_context(self, chapter_num: Optional[int] = None) -> str:
        """Formats the psychological profile into a compact, high-signal prompt block."""
        lines = [f"=== PSYCHOLOGICAL PROFILE: {self.name} ({self.archetype}) ==="]
        if self.pillars.initial_misbelief:
            lines.append(f"• Misbelief: {self.pillars.initial_misbelief}")
        if self.pillars.core_desire:
            lines.append(f"• Core Desire: {self.pillars.core_desire}")
        if self.pillars.core_fear:
            lines.append(f"• Core Fear: {self.pillars.core_fear}")
        if self.pillars.tragic_flaw:
            lines.append(f"• Tragic Flaw: {self.pillars.tragic_flaw}")
        if self.pillars.inner_contradiction:
            lines.append(f"• Inner Contradiction: {self.pillars.inner_contradiction}")

        if chapter_num is not None and chapter_num in self.milestones:
            m = self.milestones[chapter_num]
            lines.append(f"• Current Psychological Stage (Ch {chapter_num}): {m.psychological_state} [{m.agency_type}]")

        if self.current_drive:
            lines.append(f"• Active Goal: {self.current_drive.active_goal}")
            lines.append(f"• Active Obstacle: {self.current_drive.active_obstacle}")
            if self.current_drive.stakes.personal:
                lines.append(f"  - Personal Stakes: {self.current_drive.stakes.personal}")
            if self.current_drive.stakes.social:
                lines.append(f"  - Social Stakes: {self.current_drive.stakes.social}")
            if self.current_drive.stakes.philosophical:
                lines.append(f"  - Philosophical Stakes: {self.current_drive.stakes.philosophical}")

        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "archetype": self.archetype,
            "pillars": self.pillars.to_dict(),
            "milestones": {k: v.to_dict() for k, v in self.milestones.items()},
            "current_drive": self.current_drive.to_dict() if self.current_drive else None,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> DeepCharacterModel:
        pillars_data = data.pop("pillars", {})
        pillars = PsychologicalPillars.from_dict(pillars_data) if isinstance(pillars_data, dict) else pillars_data

        milestones_raw = data.pop("milestones", {})
        milestones = {
            int(k): TransformationMilestone.from_dict(v) if isinstance(v, dict) else v
            for k, v in milestones_raw.items()
        }

        drive_raw = data.pop("current_drive", None)
        drive = SceneDramaticDrive.from_dict(drive_raw) if isinstance(drive_raw, dict) else drive_raw

        return cls(
            pillars=pillars,
            milestones=milestones,
            current_drive=drive,
            **data,
        )
