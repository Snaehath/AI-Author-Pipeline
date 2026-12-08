"""
Story specification: a whole novel plan (cast, theme, chapter/scene/beat outline) as one YAML file.

The pipeline used to read its story from Python modules (NovelPlanner + chapter_*_blueprint*.py).
A StorySpec replaces that: write or generate a `story.yaml`, check it, then write chapters from it.

YAML layout (keys in [brackets] are optional):

    title: The Hampshire Horticultural Conspiracy
    premise: When Lord Reginald ...
    setting: Hampshire country estate, August 1926
    [timeline]: Saturday 1 PM to Sunday 5 PM
    [theme]: {central_question, thesis, antithesis, synthesis, motif}
    cast:
      - name: Barnaby
        archetype: Deadpan butler
        voice: Austere, laconic deadpan
        vulnerability: Fastidious decorum
        [status]: 3                      # 1 (servant) .. 10 (duke)
        [max_words_per_turn]: 12
        [catchphrases]: ["Indeed, my Lord."]
        [contradiction]: ""
    [objects]: {prize marrow: "The 40-pound marrow, now punctured."}
    [running_jokes]: []
    chapters:
      - number: 1
        title: The Affair of the Prize Marrow
        premise: ...
        [secrets]: []                    # dramatic irony the reader knows
        [callbacks]: []                  # phrases planned to recur
        scenes:
          - title: The Secret of the Umbrella Stand
            setting: The vestibule
            characters: [Lord Reginald Finch, Barnaby]
            objective: Hide the evidence
            comic_opportunity: ...
            [props], [payoff], [opposition], [choice], [emotional_movement], [information_asymmetry],
            [thematic_function], [consequence], [setup_payoff]
            beats:
              - mechanism: VERBAL_WIT          # see MECHANISMS
                type: narrative                # narrative | dialogue
                objective: ...
                setup: ...
                escalation: ...
                payoff: ...
                [participants]: []             # dialogue beats: who speaks
                [reactions]: {}                # name -> reaction
                [callback]: null               # exact phrase that must be spoken
                [length]: 180                  # target tokens
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Tuple

import yaml

from AI_Author.pipeline.authoring.authoring_state import StoryBible
from AI_Author.pipeline.authoring.comic_blueprint import (
    ChapterBlueprint,
    CharacterSpec,
    ComedicBeat,
    SceneBlueprint,
)
from AI_Author.pipeline.authoring.theme_engine import ThematicArchitecture, ThematicPolarity
from AI_Author.pipeline.evaluator.comedy_craft_evaluator import CANONICAL_MECHANISMS

MECHANISMS: List[str] = list(CANONICAL_MECHANISMS)
BEAT_TYPES = {"narrative": "NARRATIVE_BEAT", "dialogue": "DIALOGUE_EXCHANGE"}
_BEAT_TYPES_REV = {v: k for k, v in BEAT_TYPES.items()}

# YAML key -> dataclass field, for the optional scene fields.
_SCENE_FIELDS = {
    "props": "props",
    "payoff": "expected_payoff",
    "opposition": "opposition",
    "choice": "character_choice",
    "emotional_movement": "emotional_movement",
    "information_asymmetry": "information_asymmetry",
    "thematic_function": "thematic_function",
    "consequence": "irreversible_consequence",
    "setup_payoff": "setup_payoff_relationship",
}


class StorySpecError(ValueError):
    """Raised when a story file cannot be turned into a StorySpec."""


@dataclass
class StorySpec:
    bible: StoryBible
    theme: ThematicArchitecture
    chapters: List[ChapterBlueprint] = field(default_factory=list)

    @property
    def title(self) -> str:
        return self.bible.title

    def chapter(self, number: int) -> ChapterBlueprint:
        for ch in self.chapters:
            if ch.chapter_num == number:
                return ch
        raise KeyError(f"Story has no chapter {number}")

    def word_estimate(self) -> int:
        """Rough length of the finished novel: about 0.75 words per target token."""
        return int(sum(b.target_tokens for ch in self.chapters for s in ch.scenes for b in s.beats) * 0.75)


# ---------------------------------------------------------------------------
# dict <-> StorySpec
# ---------------------------------------------------------------------------
def _req(d: Dict[str, Any], key: str, where: str) -> Any:
    if key not in d or d[key] in (None, ""):
        raise StorySpecError(f"{where}: missing required field '{key}'")
    return d[key]


def _beat_from_dict(d: Dict[str, Any], beat_id: str, where: str) -> ComedicBeat:
    mechanism = str(_req(d, "mechanism", where)).strip().upper()
    if mechanism not in MECHANISMS:
        raise StorySpecError(f"{where}: mechanism '{mechanism}' is not one of {MECHANISMS}")
    btype = str(d.get("type", "narrative")).strip().lower()
    if btype not in BEAT_TYPES:
        raise StorySpecError(f"{where}: type '{btype}' must be 'narrative' or 'dialogue'")
    return ComedicBeat(
        beat_id=str(d.get("id") or beat_id),
        mechanism=mechanism,
        beat_type=BEAT_TYPES[btype],
        objective=str(_req(d, "objective", where)),
        setup=str(d.get("setup", "")),
        escalation_trigger=str(d.get("escalation", "")),
        payoff=str(d.get("payoff", "")),
        target_tokens=int(d.get("length", 220 if btype == "dialogue" else 180)),
        dialogue_participants=list(d.get("participants") or []),
        character_reactions=dict(d.get("reactions") or {}),
        required_callback=d.get("callback") or None,
    )


def _scene_from_dict(d: Dict[str, Any], ch_num: int, sc_num: int) -> SceneBlueprint:
    where = f"chapter {ch_num}, scene {sc_num}"
    scene_id = str(d.get("id") or f"ch{ch_num}_s{sc_num}")
    beats_raw = d.get("beats") or []
    if not beats_raw:
        raise StorySpecError(f"{where}: a scene needs at least one beat")
    beats = [
        _beat_from_dict(b, f"{scene_id}_b{i}", f"{where}, beat {i}") for i, b in enumerate(beats_raw, 1)
    ]
    scene = SceneBlueprint(
        scene_id=scene_id,
        scene_number=sc_num,
        title=str(_req(d, "title", where)),
        setting=str(d.get("setting", "")),
        characters_present=list(_req(d, "characters", where)),
        scene_objective=str(_req(d, "objective", where)),
        comedic_opportunity=str(d.get("comic_opportunity", "")),
        beats=beats,
    )
    for key, attr in _SCENE_FIELDS.items():
        if d.get(key) not in (None, ""):
            setattr(scene, attr, list(d[key]) if key == "props" else str(d[key]))
    return scene


def spec_from_dict(data: Dict[str, Any]) -> StorySpec:
    if not isinstance(data, dict):
        raise StorySpecError("A story file must be a YAML mapping")
    bible = StoryBible(
        title=str(_req(data, "title", "story")),
        premise=str(_req(data, "premise", "story")),
        setting=str(data.get("setting", "")),
        timeline=str(data.get("timeline", "")),
    )
    cast = data.get("cast") or []
    if not cast:
        raise StorySpecError("story: 'cast' needs at least one character")
    for i, c in enumerate(cast, 1):
        where = f"cast member {i}"
        bible.add_character(CharacterSpec(
            name=str(_req(c, "name", where)),
            archetype=str(c.get("archetype", "")),
            voice_cadence=str(c.get("voice", "")),
            core_vulnerability=str(c.get("vulnerability", "")),
            status_level=int(c.get("status", 5)),
            max_words_per_turn=int(c.get("max_words_per_turn", 25)),
            catchphrases=list(c.get("catchphrases") or []),
            behavioral_contradiction=str(c.get("contradiction", "")),
        ))
    bible.important_objects = {str(k): str(v) for k, v in (data.get("objects") or {}).items()}
    bible.running_jokes = list(data.get("running_jokes") or [])

    t = data.get("theme") or {}
    theme = ThematicArchitecture(
        central_question=str(t.get("central_question", "")),
        polarity=ThematicPolarity(
            thesis=str(t.get("thesis", "")),
            antithesis=str(t.get("antithesis", "")),
            synthesis=str(t.get("synthesis", "")),
        ),
        primary_motif=str(t.get("motif", "")),
    )

    chapters = []
    for i, c in enumerate(data.get("chapters") or [], 1):
        num = int(c.get("number", i))
        where = f"chapter {num}"
        scenes_raw = c.get("scenes") or []
        if not scenes_raw:
            raise StorySpecError(f"{where}: a chapter needs at least one scene")
        chapters.append(ChapterBlueprint(
            chapter_num=num,
            title=str(_req(c, "title", where)),
            chapter_premise=str(c.get("premise", "")),
            dramatic_irony_secrets=list(c.get("secrets") or []),
            callbacks_planned=list(c.get("callbacks") or []),
            scenes=[_scene_from_dict(s, num, j) for j, s in enumerate(scenes_raw, 1)],
        ))
    if not chapters:
        raise StorySpecError("story: 'chapters' needs at least one chapter")
    return StorySpec(bible=bible, theme=theme, chapters=chapters)


def _drop_empty(d: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in d.items() if v not in (None, "", [], {})}


def spec_to_dict(spec: StorySpec) -> Dict[str, Any]:
    b = spec.bible
    out: Dict[str, Any] = {
        "title": b.title,
        "premise": b.premise,
        "setting": b.setting,
        "timeline": b.timeline,
        "theme": _drop_empty({
            "central_question": spec.theme.central_question,
            "thesis": spec.theme.polarity.thesis,
            "antithesis": spec.theme.polarity.antithesis,
            "synthesis": spec.theme.polarity.synthesis,
            "motif": spec.theme.primary_motif,
        }),
        "cast": [
            _drop_empty({
                "name": c.name,
                "archetype": c.archetype,
                "voice": c.voice_cadence,
                "vulnerability": c.core_vulnerability,
                "status": c.status_level,
                "max_words_per_turn": c.max_words_per_turn,
                "catchphrases": c.catchphrases,
                "contradiction": c.behavioral_contradiction,
            })
            for c in b.characters.values()
        ],
        "objects": b.important_objects,
        "running_jokes": b.running_jokes,
        "chapters": [],
    }
    for ch in spec.chapters:
        scenes = []
        for s in ch.scenes:
            scene = {
                "title": s.title,
                "setting": s.setting,
                "characters": s.characters_present,
                "objective": s.scene_objective,
                "comic_opportunity": s.comedic_opportunity,
            }
            for key, attr in _SCENE_FIELDS.items():
                scene[key] = getattr(s, attr)
            scene["beats"] = [
                _drop_empty({
                    "mechanism": bt.mechanism,
                    "type": _BEAT_TYPES_REV[bt.beat_type],
                    "objective": bt.objective,
                    "setup": bt.setup,
                    "escalation": bt.escalation_trigger,
                    "payoff": bt.payoff,
                    "participants": bt.dialogue_participants,
                    "reactions": bt.character_reactions,
                    "callback": bt.required_callback,
                    "length": bt.target_tokens,
                })
                for bt in s.beats
            ]
            scenes.append(_drop_empty(scene))
        out["chapters"].append(_drop_empty({
            "number": ch.chapter_num,
            "title": ch.title,
            "premise": ch.chapter_premise,
            "secrets": ch.dramatic_irony_secrets,
            "callbacks": ch.callbacks_planned,
            "scenes": scenes,
        }))
    return _drop_empty(out)


# ---------------------------------------------------------------------------
# Files
# ---------------------------------------------------------------------------
def load_story(path: Path | str) -> StorySpec:
    path = Path(path)
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise StorySpecError(f"{path}: not valid YAML: {e}") from e
    return spec_from_dict(data)


def save_story(spec: StorySpec, path: Path | str) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = yaml.safe_dump(spec_to_dict(spec), sort_keys=False, allow_unicode=True, width=110)
    path.write_text(text, encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------
def check_story(spec: StorySpec) -> Tuple[List[str], List[str]]:
    """Returns (errors, warnings). Errors stop a run; warnings are worth reading."""
    errors: List[str] = []
    warnings: List[str] = []
    cast = set(spec.bible.characters)

    nums = [c.chapter_num for c in spec.chapters]
    if sorted(nums) != list(range(1, len(nums) + 1)):
        errors.append(f"Chapter numbers must run 1..{len(nums)} without gaps or repeats (got {nums}).")

    seen_ids: Dict[str, str] = {}
    for ch in spec.chapters:
        ch_beats = 0
        for s in ch.scenes:
            where = f"chapter {ch.chapter_num}, scene {s.scene_number} ('{s.title}')"
            unknown = [n for n in s.characters_present if n not in cast]
            if unknown:
                errors.append(f"{where}: characters not in the cast: {unknown}")
            has_dialogue = False
            for b in s.beats:
                ch_beats += 1
                if b.beat_id in seen_ids:
                    errors.append(f"{where}: beat id '{b.beat_id}' is also used in {seen_ids[b.beat_id]}")
                seen_ids[b.beat_id] = where
                if b.beat_type == "DIALOGUE_EXCHANGE":
                    has_dialogue = True
                    if len(b.dialogue_participants) < 2 and len(s.characters_present) < 2:
                        warnings.append(f"{where}: dialogue beat '{b.beat_id}' has fewer than two speakers.")
                    stray = [n for n in b.dialogue_participants if n not in s.characters_present]
                    if stray:
                        errors.append(f"{where}: beat '{b.beat_id}' speakers not present in the scene: {stray}")
                for name in b.character_reactions:
                    if name not in cast:
                        errors.append(f"{where}: beat '{b.beat_id}' has a reaction for unknown character '{name}'")
                if not b.payoff:
                    warnings.append(f"{where}: beat '{b.beat_id}' has no payoff; the joke has nowhere to land.")
            if not has_dialogue:
                warnings.append(f"{where}: no dialogue beats.")
        words = sum(b.target_tokens for s in ch.scenes for b in s.beats) * 0.75
        if words < 1500:
            warnings.append(
                f"chapter {ch.chapter_num}: about {int(words)} words planned ({ch_beats} beats). "
                "Add beats or raise 'length' for a fuller chapter (2,500-4,000 words is typical)."
            )

    for c in spec.bible.characters.values():
        if len(c.catchphrases) > 3:
            warnings.append(f"{c.name}: {len(c.catchphrases)} catchphrases; more than 3 tends to get repetitive.")
        if not c.voice_cadence:
            warnings.append(f"{c.name}: no 'voice' given; characters will sound alike.")
    return errors, warnings


# ---------------------------------------------------------------------------
# The built-in example story (the original hard-coded Phase 8 novel)
# ---------------------------------------------------------------------------
def builtin_story() -> StorySpec:
    """The Hampshire Horticultural Conspiracy, assembled from the legacy planner and blueprint modules."""
    from AI_Author.pipeline.authoring.chapter_01_blueprint import build_chapter_1_blueprint
    from AI_Author.pipeline.authoring.chapter_02_blueprint import build_chapter_2_blueprint
    from AI_Author.pipeline.authoring.chapter_03_blueprint import build_chapter_3_blueprint
    from AI_Author.pipeline.authoring.chapters_04_to_10_blueprints import CHAPTER_BLUEPRINTS
    from AI_Author.pipeline.authoring.novel_planner import NovelPlanner

    planner = NovelPlanner()
    blueprints = [build_chapter_1_blueprint(), build_chapter_2_blueprint(), build_chapter_3_blueprint()]
    blueprints += [CHAPTER_BLUEPRINTS[n] for n in sorted(CHAPTER_BLUEPRINTS)]
    theme = ThematicArchitecture(
        central_question="Does maintaining a polished facade of aristocratic dignity justify any degree of manic deceit?",
        polarity=ThematicPolarity(
            thesis="Polished Pretense & Absurd Deception",
            antithesis="Radical Truth & Authentic Ruin",
        ),
        primary_motif="An oversized prize marrow that looks majestic outside while rotting into mush beneath.",
    )
    return StorySpec(
        bible=planner.get_bible(),
        theme=theme,
        chapters=[planner.enrich_blueprint_with_dramatic_functions(bp) for bp in blueprints],
    )
