"""
Story Director Multi-Perspective Writing Room (AI Author Studio Phase 8).

Coordinates three specialist perspectives to direct the 4B Writer:
1. Character Director: Injects active internal motives, flaws, and choice requirements.
2. Plot & Theme Director: Enforces irreversible consequences and moral dilemmas.
3. Reader Director: Manages dramatic tension, suspense hooks, curiosity gaps, and sensory richness.
"""

from __future__ import annotations

from typing import Dict, List, Any, Optional

from AI_Author.pipeline.authoring.character_psychology import DeepCharacterModel
from AI_Author.pipeline.authoring.theme_engine import ThematicArchitecture, ReaderStakesMatrix
from AI_Author.pipeline.authoring.comic_blueprint import SceneBlueprint


class CharacterDirector:
    """Specialist director governing psychological agency and character choices."""

    def direct(self, scene: SceneBlueprint, characters: Dict[str, DeepCharacterModel]) -> str:
        lines = ["• CHARACTER DIRECTION (Agency & Motive):"]
        for name in scene.characters_present:
            char = characters.get(name)
            if char and char.pillars.tragic_flaw:
                lines.append(f"  - {name}: Driven by {char.pillars.tragic_flaw}; must make an active choice under pressure, not merely react.")
        if scene.character_choice:
            lines.append(f"  - Key Action Required: {scene.character_choice}")
        return "\n".join(lines)


class PlotThemeDirector:
    """Specialist director governing causal consequences, reversals, and thematic tension."""

    def direct(self, scene: SceneBlueprint, theme: Optional[ThematicArchitecture]) -> str:
        lines = ["• PLOT & THEME DIRECTION (Consequence & Dilemma):"]
        if scene.irreversible_consequence:
            lines.append(f"  - Irreversible Consequence: {scene.irreversible_consequence}")
        if scene.opposition:
            lines.append(f"  - Core Conflict: Overcoming '{scene.opposition}'")
        if theme and theme.central_question:
            lines.append(f"  - Moral Resonance: Reflect '{theme.central_question}'")
        return "\n".join(lines)


class ReaderDirector:
    """Specialist director governing suspense, curiosity gaps, pacing, and sensory vitality."""

    def direct(self, scene: SceneBlueprint, stakes: Optional[ReaderStakesMatrix]) -> str:
        lines = ["• READER ENGAGEMENT DIRECTION (Suspense & Pacing):"]
        if stakes and stakes.suspense_hook:
            lines.append(f"  - Suspense Hook: {stakes.suspense_hook}")
        if scene.information_asymmetry:
            lines.append(f"  - Dramatic Irony: Exploit '{scene.information_asymmetry}'")
        lines.append("  - Craft Mandate: Ground every beat in concrete tactile senses; avoid generic purple clichés and passive narrative summarize.")
        return "\n".join(lines)


class StoryDirector:
    """Central Writing Room coordinator synthesizing all three directorial vectors."""

    def __init__(self):
        self.char_director = CharacterDirector()
        self.plot_director = PlotThemeDirector()
        self.reader_director = ReaderDirector()

    def compose_director_brief(
        self,
        scene: Optional[SceneBlueprint] = None,
        characters: Optional[Dict[str, Any]] = None,
        theme: Optional[ThematicArchitecture] = None,
        stakes: Optional[ReaderStakesMatrix] = None,
        scene_blueprint: Optional[SceneBlueprint] = None,
        bible: Optional[Any] = None,
        current_state: Optional[Any] = None,
        chapter_num: Optional[int] = None,
        **kwargs: Any,
    ) -> str:
        """Assembles the unified Story Director's craft brief."""
        actual_scene = scene or scene_blueprint
        if actual_scene is None:
            return ""
        chars = characters or {}
        sections = [
            "=== STORY DIRECTOR'S CRAFT BRIEF ===",
            self.char_director.direct(actual_scene, chars),
            self.plot_director.direct(actual_scene, theme),
            self.reader_director.direct(actual_scene, stakes),
        ]
        return "\n".join(sections)

