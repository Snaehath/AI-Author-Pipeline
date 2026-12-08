"""
Scene Composer Module for Unit 3 (AI Author Studio Phase 5).

Assembles flexible sequences of comedic beats into a coherent 500-1,000 word
scene while dynamically updating AuthoringState to prevent context drift,
repetition, and voice degradation.
"""

from __future__ import annotations

import re
import sys
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional, Any, List, Dict

# Path resolution
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))
if str(WORKSPACE_ROOT.parent) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT.parent))

from AI_Author.pipeline.authoring.comic_blueprint import SceneBlueprint
from AI_Author.pipeline.authoring.authoring_state import AuthoringState, StoryBible
from AI_Author.pipeline.authoring.beat_generator import BeatGenerator
from AI_Author.pipeline.authoring.comedy_auditor import ComedyAuditor
from AI_Author.pipeline.authoring.beat_reviser import BeatReviser
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Authoring.SceneComposer")


@dataclass
class SceneOutput:
    """Represents the compiled and audited output of a single scene."""
    scene_id: str
    scene_number: int
    title: str
    setting: str
    full_prose: str
    word_count: int
    beat_results: List[Dict[str, Any]]
    scene_audit: Dict[str, Any]
    final_state: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class SceneComposer:
    """Orchestrates flexible multi-beat scene generation and state tracking."""

    def __init__(
        self,
        generator: Optional[BeatGenerator] = None,
        auditor: Optional[ComedyAuditor] = None,
        reviser: Optional[BeatReviser] = None,
    ):
        self.generator = generator or BeatGenerator()
        self.auditor = auditor or ComedyAuditor()
        self.reviser = reviser or BeatReviser(generator=self.generator, auditor=self.auditor)

    def compose_scene(
        self,
        blueprint: SceneBlueprint,
        state: AuthoringState,
        bible: StoryBible,
        max_beat_revisions: int = 1,
    ) -> SceneOutput:
        """Composes a complete 500-1,000 word scene across the blueprint's beats."""
        logger.info(f"=== Starting Scene {blueprint.scene_number}: '{blueprint.title}' ({len(blueprint.beats)} beats) ===")
        state.current_scene = blueprint.scene_id
        state.current_characters = list(blueprint.characters_present)
        if blueprint.props:
            for p in blueprint.props:
                if p not in state.props:
                    state.props.append(p)

        beat_prose_blocks: List[str] = []
        beat_results: List[Dict[str, Any]] = []

        for i, beat in enumerate(blueprint.beats, 1):
            logger.info(f"[Scene {blueprint.scene_number} - Beat {i}/{len(blueprint.beats)}] Running '{beat.beat_id}' ({beat.mechanism})...")
            t0 = time.time()
            beat_res = self.reviser.run_iterative_generation(
                beat=beat,
                state=state,
                bible=bible,
                max_revision_passes=max_beat_revisions,
            )
            elapsed = round(time.time() - t0, 2)
            beat_res["elapsed_seconds"] = elapsed
            beat_results.append(beat_res)

            prose = beat_res["final_text"].strip()
            beat_prose_blocks.append(prose)

            # Advance state for next beat
            summary_snip = prose[:120].replace("\n", " ") + "..."
            jokes_found = beat_res.get("history", [{}])[0].get("audit", {}).get("craft_audit", {}).get("repetition_echoes", [])
            state.advance_beat(
                beat_summary=summary_snip,
                jokes_used=jokes_found,
                escalation_delta=1,
                embarrassment_delta=1 if "EMBARRASSMENT" in beat.mechanism or "REVERSAL" in beat.mechanism else 0,
                beat_prose=prose,
                story_bible=bible,
            )

        # Assemble full scene prose
        full_prose = "\n\n".join(beat_prose_blocks)
        words = re.findall(r"\b[A-Za-z0-9'-]+\b", full_prose)
        total_word_count = len(words)

        # Scene-level overall audit
        scene_audit = self.auditor.audit(full_prose, story_bible=bible)

        logger.info(
            f"[OK] Scene {blueprint.scene_number} Complete! Total Words: {total_word_count}. "
            f"Scene Literary Score: {scene_audit.literary_scorecard.overall_composite:.2f}/10"
        )

        return SceneOutput(
            scene_id=blueprint.scene_id,
            scene_number=blueprint.scene_number,
            title=blueprint.title,
            setting=blueprint.setting,
            full_prose=full_prose,
            word_count=total_word_count,
            beat_results=beat_results,
            scene_audit=scene_audit.to_dict(),
            final_state=state.to_dict(),
        )
