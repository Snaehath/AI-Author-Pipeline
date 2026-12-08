"""
Persistent Story Bible & Dynamic Authoring State (AI Author Studio Phase 5).

Provides externalized memory and localized state management so the 1.5B model
only ever processes a tight, relevant context slice without context overflow or drift.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional, Tuple

from AI_Author.pipeline.authoring.comic_blueprint import CharacterSpec, ComedicBeat


@dataclass
class StoryBible:
    """Persistent novel-level canon, character bible, and running joke registry."""
    title: str
    premise: str
    setting: str
    timeline: str
    characters: Dict[str, CharacterSpec] = field(default_factory=dict)
    important_objects: Dict[str, str] = field(default_factory=dict)
    secrets: List[Dict[str, Any]] = field(default_factory=list)
    unresolved_threads: List[str] = field(default_factory=list)
    running_jokes: List[str] = field(default_factory=list)
    callbacks: List[str] = field(default_factory=list)
    chapter_history: List[Dict[str, Any]] = field(default_factory=list)

    def add_character(self, spec: CharacterSpec) -> None:
        self.characters[spec.name] = spec

    def record_chapter_summary(self, chapter_num: int, summary: str, callbacks_used: List[str] = None) -> None:
        self.chapter_history.append({
            "chapter_num": chapter_num,
            "summary": summary,
            "callbacks_used": callbacks_used or [],
        })

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["characters"] = {k: v.to_dict() for k, v in self.characters.items()}
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> StoryBible:
        data = dict(data)
        chars_raw = data.pop("characters", {})
        chars = {k: CharacterSpec.from_dict(v) if isinstance(v, dict) else v for k, v in chars_raw.items()}
        return cls(characters=chars, **data)


@dataclass
class AuthoringState:
    """Dynamic, localized state tracking for the active scene and beat."""
    current_chapter: int = 1
    current_scene: str = ""
    current_beat_index: int = 0
    current_characters: List[str] = field(default_factory=list)
    character_states: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    known_facts: List[str] = field(default_factory=list)
    hidden_facts: List[str] = field(default_factory=list)
    active_conflicts: List[str] = field(default_factory=list)
    props: List[str] = field(default_factory=list)
    embarrassment_level: int = 0  # 0 to 10
    escalation_level: int = 0     # 0 to 10
    used_jokes: List[str] = field(default_factory=list)
    pending_callbacks: List[Any] = field(default_factory=list)
    previous_scene_summary: str = ""
    previous_beat_summary: str = ""
    dramatic_context: str = ""
    director_brief: str = ""

    phrase_usage_counts: Dict[str, int] = field(default_factory=dict)
    phrase_last_seen_beat: Dict[str, int] = field(default_factory=dict)
    phrase_cooldown_beats: int = 3

    def get_catchphrase_state(self, phrase: str, beat: Optional[ComedicBeat] = None) -> str:
        """Determines if a catchphrase is ACTIVE, SUPPRESSED, or CALLBACK."""
        if beat and beat.required_callback:
            norm_phrase = phrase.strip("!?. \"'").lower()
            norm_cb = beat.required_callback.strip("!?. \"'").lower()
            if norm_phrase in norm_cb or norm_cb in norm_phrase:
                return "CALLBACK"

        if phrase in self.phrase_last_seen_beat:
            distance = self.current_beat_index - self.phrase_last_seen_beat[phrase]
            if distance < self.phrase_cooldown_beats:
                return "SUPPRESSED"

        return "ACTIVE"

    def get_character_catchphrase_partition(
        self,
        char_spec: CharacterSpec,
        beat: Optional[ComedicBeat] = None,
    ) -> Tuple[List[str], List[str], List[str]]:
        """Returns (active_phrases, suppressed_phrases, callback_phrases)."""
        active: List[str] = []
        suppressed: List[str] = []
        callback: List[str] = []

        for p in char_spec.catchphrases:
            st = self.get_catchphrase_state(p, beat)
            if st == "CALLBACK":
                callback.append(p)
                active.append(p)
            elif st == "SUPPRESSED":
                suppressed.append(p)
            else:
                active.append(p)
        return active, suppressed, callback

    def advance_beat(
        self,
        beat_summary: str,
        jokes_used: Optional[List[str]] = None,
        escalation_delta: int = 1,
        embarrassment_delta: int = 0,
        beat_prose: Optional[str] = None,
        story_bible: Optional[StoryBible] = None,
    ) -> None:
        """Advance local authoring state after completing a beat."""
        self.current_beat_index += 1
        self.previous_beat_summary = beat_summary
        if jokes_used:
            self.used_jokes.extend(jokes_used)
        self.escalation_level = min(10, max(0, self.escalation_level + escalation_delta))
        self.embarrassment_level = min(10, max(0, self.embarrassment_level + embarrassment_delta))

        # Phase 8B Catchphrase Tracking
        text_to_scan = (beat_prose or beat_summary or "").lower()
        all_phrases = []
        if story_bible:
            for char in story_bible.characters.values():
                all_phrases.extend(char.catchphrases)
        for p in set(all_phrases):
            norm_p = p.strip("!?. \"'").lower()
            if norm_p and norm_p in text_to_scan:
                self.phrase_usage_counts[p] = self.phrase_usage_counts.get(p, 0) + 1
                self.phrase_last_seen_beat[p] = self.current_beat_index

    def get_relevant_context_slice(
        self,
        beat: ComedicBeat,
        story_bible: Optional[StoryBible] = None,
    ) -> str:
        """Produces a compact, dense prompt slice containing only what the 1.5B model needs."""
        lines = [
            f"=== CURRENT COMIC BEAT STATE (Beat {self.current_beat_index + 1}: {beat.mechanism}) ===",
            f"• Escalation Level: {self.escalation_level}/10 | Social Embarrassment: {self.embarrassment_level}/10",
        ]
        if self.previous_beat_summary:
            lines.append(f"• Immediately Prior: {self.previous_beat_summary}")
        if self.dramatic_context:
            lines.append(f"• Dramatic Function:\n{self.dramatic_context}")
        if self.director_brief:
            lines.append(f"• Director Guidance:\n{self.director_brief}")
        if self.props:
            lines.append(f"• Available Props: {', '.join(self.props)}")
        if self.hidden_facts:
            lines.append(f"• Dramatic Irony (Hidden from characters): {'; '.join(self.hidden_facts)}")
        if self.used_jokes:
            recent_jokes = self.used_jokes[-3:]
            lines.append(f"• DO NOT REPEAT These Jokes/Echoes: {'; '.join(recent_jokes)}")
        if beat.required_callback:
            cb_info = None
            for cb in self.pending_callbacks:
                if isinstance(cb, dict) and cb.get("phrase_or_concept") == beat.required_callback:
                    cb_info = cb
                    break
                elif isinstance(cb, str) and cb == beat.required_callback:
                    cb_info = {"phrase_or_concept": cb, "callback_type": "verbal_echo", "source_event": "Prior chapter motif"}
                    break
            if cb_info:
                cb_type = cb_info.get("callback_type", "verbal_echo")
                source_ev = cb_info.get("source_event", "Prior chapter motif")
                lines.append(
                    f"• MANDATORY CALLBACK ({cb_type}): Must naturally echo/include '{beat.required_callback}' "
                    f"(Context: {source_ev})."
                )
            else:
                lines.append(f"• MANDATORY CALLBACK: Must naturally echo/include '{beat.required_callback}'.")

        # Character guidance with Phase 8B Catchphrase Gating
        if story_bible:
            participants = beat.dialogue_participants if beat.dialogue_participants else self.current_characters
            char_lines = []
            for name in participants:
                if name in story_bible.characters:
                    char_spec = story_bible.characters[name]
                    active, suppressed, callback = self.get_character_catchphrase_partition(char_spec, beat)
                    char_lines.append(char_spec.to_prompt_guidance(suppressed_phrases=suppressed, callback_phrases=callback))
            if char_lines:
                lines.append("• Characters Present:")
                lines.extend(char_lines)

        lines.append("==================================================")
        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> AuthoringState:
        return cls(**data)
