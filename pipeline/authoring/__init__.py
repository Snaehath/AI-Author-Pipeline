"""
AI Authoring System (Phase 5).

Modular, hierarchical comic novel authoring architecture designed for
small language models (1.5B parameter regime).
"""

from AI_Author.pipeline.authoring.comic_blueprint import (
    CharacterSpec,
    ComedicBeat,
    SceneBlueprint,
    ChapterBlueprint,
)
from AI_Author.pipeline.authoring.authoring_state import (
    StoryBible,
    AuthoringState,
)

__all__ = [
    "CharacterSpec",
    "ComedicBeat",
    "SceneBlueprint",
    "ChapterBlueprint",
    "StoryBible",
    "AuthoringState",
]
