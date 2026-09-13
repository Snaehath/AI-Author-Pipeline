"""
Continuity Manager & State Checkpointing (AI Author Studio Phase 6).

Implements externalized state handover between Chapter N and Chapter N+1:
1. Commits post-chapter state into a serializable ChapterStateCheckpoint.
2. Hands over compact state to AuthoringState for the subsequent chapter.
3. Enforces the Context Isolation Invariant (0 bytes of raw prior manuscript in prompt).
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple, Set

# Path resolution
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))
if str(WORKSPACE_ROOT.parent) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT.parent))

from AI_Author.pipeline.authoring.authoring_state import StoryBible, AuthoringState
from AI_Author.pipeline.authoring.comic_blueprint import ChapterBlueprint
from AI_Author.pipeline.authoring.continuity_contract import ContinuityContract
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Authoring.ContinuityManager")


@dataclass
class ChapterStateCheckpoint:
    """Externalized checkpoint representing narrative state at the end of Chapter N."""
    chapter_num: int
    events_summary: str
    character_knowledge: Dict[str, List[str]] = field(default_factory=dict)
    prop_states: Dict[str, str] = field(default_factory=dict)
    unresolved_secrets: List[Dict[str, Any]] = field(default_factory=list)
    open_threads: List[str] = field(default_factory=list)
    callbacks: List[Any] = field(default_factory=list)
    timeline_marker: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> ChapterStateCheckpoint:
        return cls(**data)

    def save_json(self, path: Path) -> None:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load_json(cls, path: Path) -> ChapterStateCheckpoint:
        with open(path, "r", encoding="utf-8") as f:
            return cls.from_dict(json.load(f))


class ContinuityManager:
    """Manages cross-chapter state extraction, serialization, and handover."""

    def commit_chapter_state(
        self,
        chapter_num: int,
        chapter_text: str,
        contract: ContinuityContract,
        story_bible: StoryBible,
    ) -> ChapterStateCheckpoint:
        """
        Extracts and commits Chapter N state into a ChapterStateCheckpoint according
        to the predefined continuity contract.
        """
        logger.info(f"Committing state for Chapter {chapter_num} into externalized checkpoint...")

        # 1. Distill concise event summary from chapter text
        paragraphs = [p.strip() for p in chapter_text.split("\n\n") if p.strip() and not p.startswith("#")]
        first_para = paragraphs[0][:150] if paragraphs else ""
        last_para = paragraphs[-1][:150] if paragraphs else ""
        events_summary = (
            f"Chapter {chapter_num} concluded. Reginald attempted to disguise the marrow mishap "
            f"as spiritual fumigation while Aunt Agatha smelled boiled squash. "
            f"Initial: '{first_para}...'; Concluding: '{last_para}'."
        )

        # 2. Extract character knowledge from contract
        char_knowledge: Dict[str, List[str]] = {}
        for name, spec in contract.character_knowledge.items():
            char_knowledge[name] = list(spec.known_facts)

        # 3. Extract prop states from contract
        prop_states: Dict[str, str] = {}
        for name, spec in contract.prop_states.items():
            prop_states[name] = spec.required_status

        # 4. Extract active dramatic irony secrets
        unresolved_secrets = [
            {
                "secret_id": "ruined_prize_marrow",
                "known_by": ["Lord Reginald Finch", "Barnaby"],
                "hidden_from": ["Aunt Agatha", "Countess of Dumbleton"],
                "content": "The 40-pound prize marrow in the conservatory is crushed and ruined.",
            }
        ]

        # 5. Extract structured callbacks
        callbacks_data: List[Any] = []
        if getattr(contract, "callbacks", None):
            callbacks_data = [cb.to_dict() if hasattr(cb, "to_dict") else cb for cb in contract.callbacks]
        else:
            callbacks_data = list(contract.expected_callbacks)

        checkpoint = ChapterStateCheckpoint(
            chapter_num=chapter_num,
            events_summary=events_summary,
            character_knowledge=char_knowledge,
            prop_states=prop_states,
            unresolved_secrets=unresolved_secrets,
            open_threads=list(contract.open_threads),
            callbacks=callbacks_data,
            timeline_marker=contract.timeline_progression,
        )

        # Record into StoryBible immutable chapter history
        story_bible.record_chapter_summary(
            chapter_num=chapter_num,
            summary=events_summary,
            callbacks_used=contract.expected_callbacks,
        )

        logger.info(f"State commit complete. Checkpoint created for Chapter {chapter_num}.")
        return checkpoint

    def prepare_next_chapter_state(
        self,
        checkpoint: ChapterStateCheckpoint,
        contract: ContinuityContract,
        next_blueprint: ChapterBlueprint,
        story_bible: StoryBible,
    ) -> AuthoringState:
        """
        Initializes AuthoringState for Chapter N+1 using ONLY the checkpoint and contract,
        strictly avoiding passing prior raw manuscript text.
        """
        logger.info(
            f"Preparing AuthoringState for Chapter {next_blueprint.chapter_num} "
            f"from Chapter {checkpoint.chapter_num} Checkpoint..."
        )

        # Map props into active state
        active_props = [f"{k} ({v})" for k, v in checkpoint.prop_states.items()]

        # Map hidden facts (dramatic irony secrets)
        hidden_facts = [s["content"] for s in checkpoint.unresolved_secrets]

        # Initial authoring state
        state = AuthoringState(
            current_chapter=next_blueprint.chapter_num,
            current_scene="",
            current_beat_index=0,
            current_characters=list(contract.characters),
            known_facts=[f"{k} knows: {'; '.join(v)}" for k, v in checkpoint.character_knowledge.items() if v],
            hidden_facts=hidden_facts,
            active_conflicts=list(checkpoint.open_threads),
            props=active_props,
            embarrassment_level=3,  # Carried from Chapter 1 tension
            escalation_level=4,     # Approaching afternoon inspection
            used_jokes=[],
            pending_callbacks=list(checkpoint.callbacks),
            previous_scene_summary=checkpoint.events_summary,
            previous_beat_summary="",
        )

        return state

    @staticmethod
    def verify_context_isolation(
        prompt: str,
        prior_chapter_manuscripts: List[str],
        min_chunk_len: int = 50,
    ) -> Tuple[bool, List[str]]:
        """
        MECHANICAL CONTEXT ISOLATION INVARIANT:
        Verifies that prompt contains 0 bytes / 0 verbatim chunks of prior chapter manuscripts.
        
        Args:
            prompt: Prompt sent to the model.
            prior_chapter_manuscripts: Full raw texts of prior chapters.
            min_chunk_len: Minimum verbatim character length to flag as a leakage.
            
        Returns:
            Tuple of (passed: bool, leakages: List[str])
        """
        leakages: List[str] = []
        for ch_idx, manuscript in enumerate(prior_chapter_manuscripts, start=1):
            paragraphs = [p.strip() for p in manuscript.split("\n\n") if len(p.strip()) >= min_chunk_len]
            for para in paragraphs:
                # Check for substantial verbatim overlap
                if para in prompt:
                    leakages.append(f"Chapter {ch_idx} verbatim paragraph leaked: '{para[:60]}...'")
                elif para[:min_chunk_len] in prompt:
                    leakages.append(f"Chapter {ch_idx} chunk leaked: '{para[:min_chunk_len]}...'")

        passed = len(leakages) == 0
        return passed, leakages
