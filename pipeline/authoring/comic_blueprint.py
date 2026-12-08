"""
Comic Blueprint Schemas for Hierarchical Generation.

Defines structured blueprints for:
- CharacterSpec: Comic archetypes, speech cadences, vulnerabilities, status levels.
- ComedicBeat: Single narrative beat or dialogue exchange with designated mechanism.
- SceneBlueprint: Flexible sequence of beats directed by scene objective and comic opportunity.
- ChapterBlueprint: Multi-scene chapter structure with dramatic irony secrets and callbacks.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional

# The ten comic mechanisms a beat can use (see docs/STORY_FILES.md).
CANONICAL_MECHANISMS = [
    "ESCALATION",
    "MISUNDERSTANDING",
    "VERBAL_WIT",
    "DEADPAN_REACTION",
    "PHYSICAL_COMPLICATION",
    "STATUS_REVERSAL",
    "SOCIAL_EMBARRASSMENT",
    "DIALOGUE_SUBTEXT",
    "DRAMATIC_IRONY",
    "CALLBACK",
]


@dataclass
class CharacterSpec:
    """Character archetype and comic voice contract."""
    name: str
    archetype: str
    voice_cadence: str
    core_vulnerability: str
    status_level: int = 5  # 1 (low, servant/clerk) to 10 (high, duke/magnate)
    max_words_per_turn: int = 25
    catchphrases: List[str] = field(default_factory=list)
    behavioral_contradiction: str = ""

    def to_prompt_guidance(
        self,
        suppressed_phrases: Optional[List[str]] = None,
        callback_phrases: Optional[List[str]] = None,
    ) -> str:
        """Compact instruction for model prompting, supporting 3-state catchphrase gating."""
        active_phrases = [
            p for p in self.catchphrases
            if not (suppressed_phrases and p in suppressed_phrases) or (callback_phrases and p in callback_phrases)
        ]
        phrases_part = f" Catchphrases: {', '.join(active_phrases)}." if active_phrases else ""
        
        suppressed_part = ""
        if suppressed_phrases:
            suppressed_part = (
                f" RECENT PHRASES — DO NOT REPEAT: {', '.join(suppressed_phrases)}. "
                "(Maintain the character's vocal mannerisms without mechanically repeating these specific phrases)."
            )

        return (
            f"• {self.name} ({self.archetype}, Status: {self.status_level}/10): {self.voice_cadence} "
            f"Max {self.max_words_per_turn} words/turn. Vulnerability: {self.core_vulnerability}. "
            f"Contradiction: {self.behavioral_contradiction}.{phrases_part}{suppressed_part}"
        )

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> CharacterSpec:
        return cls(**data)


@dataclass
class ComedicBeat:
    """Represents a single atomic comic unit (paragraph or dialogue exchange)."""
    beat_id: str
    mechanism: str
    beat_type: str  # "NARRATIVE_BEAT" or "DIALOGUE_EXCHANGE"
    objective: str
    setup: str
    escalation_trigger: str
    payoff: str
    target_tokens: int = 180
    dialogue_participants: List[str] = field(default_factory=list)
    character_reactions: Dict[str, str] = field(default_factory=dict)
    required_callback: Optional[str] = None

    def __post_init__(self):
        if self.mechanism not in CANONICAL_MECHANISMS:
            raise ValueError(
                f"Mechanism '{self.mechanism}' not in canonical taxonomy: {CANONICAL_MECHANISMS}"
            )
        valid_types = {"NARRATIVE_BEAT", "DIALOGUE_EXCHANGE"}
        if self.beat_type not in valid_types:
            raise ValueError(f"beat_type '{self.beat_type}' must be one of {valid_types}")

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> ComedicBeat:
        return cls(**data)


@dataclass
class SceneBlueprint:
    """Flexible sequence of beats driven by an objective, dramatic opposition, and comedic opportunity."""
    scene_id: str
    scene_number: int
    title: str
    setting: str
    characters_present: List[str]
    scene_objective: str
    comedic_opportunity: str
    beats: List[ComedicBeat] = field(default_factory=list)
    props: List[str] = field(default_factory=list)
    expected_payoff: str = ""
    # Dramatic functions
    opposition: str = ""
    character_choice: str = ""
    emotional_movement: str = ""
    information_asymmetry: str = ""
    thematic_function: str = ""
    irreversible_consequence: str = ""
    setup_payoff_relationship: str = ""

    def to_dramatic_context(self) -> str:
        """Formats the dramatic blueprint for injection into the writer prompt."""
        lines = [f"=== SCENE DRAMATIC FUNCTION: {self.title} ==="]
        lines.append(f"• Objective: {self.scene_objective}")
        if self.opposition:
            lines.append(f"• Opposition: {self.opposition}")
        if self.character_choice:
            lines.append(f"• Character Choice: {self.character_choice}")
        if self.emotional_movement:
            lines.append(f"• Emotional Movement: {self.emotional_movement}")
        if self.information_asymmetry:
            lines.append(f"• Information Asymmetry: {self.information_asymmetry}")
        if self.thematic_function:
            lines.append(f"• Thematic Function: {self.thematic_function}")
        if self.irreversible_consequence:
            lines.append(f"• Irreversible Consequence: {self.irreversible_consequence}")
        if self.setup_payoff_relationship:
            lines.append(f"• Setup / Payoff Role: {self.setup_payoff_relationship}")
        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> SceneBlueprint:
        data = dict(data)
        beats_raw = data.pop("beats", [])
        beats = [ComedicBeat.from_dict(b) if isinstance(b, dict) else b for b in beats_raw]
        return cls(beats=beats, **data)


@dataclass
class ChapterBlueprint:
    """Orchestrates multi-scene chapter progression, dramatic irony, and callbacks."""
    chapter_num: int
    title: str
    chapter_premise: str
    dramatic_irony_secrets: List[str] = field(default_factory=list)
    callbacks_planned: List[str] = field(default_factory=list)
    scenes: List[SceneBlueprint] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> ChapterBlueprint:
        data = dict(data)
        scenes_raw = data.pop("scenes", [])
        scenes = [SceneBlueprint.from_dict(s) if isinstance(s, dict) else s for s in scenes_raw]
        return cls(scenes=scenes, **data)
