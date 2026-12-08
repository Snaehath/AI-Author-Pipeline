"""
Story planner: one-paragraph premise -> complete StorySpec (cast, theme, chapters, scenes, beats).

Planning runs in three passes so a small local model only has to make one kind of decision at a time:

  1. concept  - title, setting, theme, cast with distinct voices, important objects
  2. arc      - one line per chapter: title, what happens, secrets the reader is in on, callbacks
  3. chapters - for each chapter, scenes and their comic beats (mechanism, setup, escalation, payoff)

Every pass uses a JSON schema (Ollama structured output), so replies always parse; names are constrained
to the planned cast. The result is validated by spec_from_dict / check_story and saved as editable YAML.
"""

from __future__ import annotations

import re
from typing import Any, Callable, Dict, List, Optional

from AI_Author.pipeline.authoring.story_spec import MECHANISMS, StorySpec, spec_from_dict

SYSTEM = (
    "You are the story architect for a comic novel in the tradition of P. G. Wodehouse, Jerome K. Jerome "
    "and modern farce. You plan stories that are funny because of character, escalating situations, "
    "secrets, misunderstandings and payoffs, not random absurdity. Be specific and concrete; avoid cliche. "
    "Every name you use must belong to the planned cast."
)

MECHANISM_GUIDE = {
    "ESCALATION": "each step makes the problem worse",
    "MISUNDERSTANDING": "characters act on different beliefs",
    "VERBAL_WIT": "wordplay, sharp lines, comic similes",
    "DEADPAN_REACTION": "an understated reply to something outrageous",
    "PHYSICAL_COMPLICATION": "objects and bodies misbehave",
    "STATUS_REVERSAL": "the high are brought low or the low gain the upper hand",
    "SOCIAL_EMBARRASSMENT": "a public humiliation that must be smoothed over",
    "DIALOGUE_SUBTEXT": "what is said is not what is meant",
    "DRAMATIC_IRONY": "the reader knows what a character does not",
    "CALLBACK": "an earlier joke, phrase or object returns with a twist",
}


def _s(max_len: int = 1200) -> Dict[str, Any]:
    return {"type": "string", "maxLength": max_len}


def _list(item: Dict[str, Any], lo: int, hi: int) -> Dict[str, Any]:
    return {"type": "array", "items": item, "minItems": lo, "maxItems": hi}


def _obj(props: Dict[str, Any], required: Optional[List[str]] = None) -> Dict[str, Any]:
    return {"type": "object", "properties": props, "required": required or list(props)}


def concept_schema(cast_min: int, cast_max: int) -> Dict[str, Any]:
    return _obj({
        "title": _s(240),
        "setting": _s(600),
        "timeline": _s(360),
        "theme": _obj({
            "central_question": _s(600),
            "thesis": _s(360),
            "antithesis": _s(360),
            "motif": _s(600),
        }),
        "cast": _list(_obj({
            "name": _s(120),
            "archetype": _s(180),
            "voice": _s(480),
            "vulnerability": _s(480),
            "status": {"type": "integer", "minimum": 1, "maximum": 10},
            "catchphrases": _list(_s(180), 0, 2),
            "contradiction": _s(480),
        }), cast_min, cast_max),
        "objects": _list(_obj({"name": _s(120), "description": _s(480)}), 2, 8),
        "running_jokes": _list(_s(480), 1, 4),
    })


def arc_schema(chapters: int, cast: List[str]) -> Dict[str, Any]:
    return _obj({
        "chapters": _list(_obj({
            "title": _s(240),
            "premise": _s(1500),
            "secrets": _list(_s(600), 0, 3),
            "callbacks": _list(_s(240), 0, 3),
            "characters": _list({"type": "string", "enum": cast}, 2, len(cast)),
        }), chapters, chapters),
    })


def chapter_schema(scenes: int, beats: int, cast: List[str]) -> Dict[str, Any]:
    name = {"type": "string", "enum": cast}
    return _obj({
        "scenes": _list(_obj({
            "title": _s(240),
            "setting": _s(360),
            "characters": _list(name, 1, min(5, len(cast))),
            "objective": _s(720),
            "comic_opportunity": _s(720),
            "opposition": _s(600),
            "choice": _s(600),
            "emotional_movement": _s(360),
            "consequence": _s(600),
            "props": _list(_s(120), 0, 4),
            "beats": _list(_obj({
                "mechanism": {"type": "string", "enum": MECHANISMS},
                "type": {"type": "string", "enum": ["narrative", "dialogue"]},
                "objective": _s(600),
                "setup": _s(900),
                "escalation": _s(900),
                "payoff": _s(900),
                "participants": _list(name, 0, 4),
            }), beats, beats),
        }), scenes, scenes),
    })


class StoryPlanner:
    """Plans a story with any client exposing generate_json(system_prompt, user_prompt, schema, ...)."""

    def __init__(self, llm: Any, log: Callable[[str], None] = print):
        self.llm = llm
        self.log = log

    # -- passes ------------------------------------------------------------
    def plan_concept(self, premise: str, cast_size: int, notes: str = "") -> Dict[str, Any]:
        user = (
            f"PREMISE:\n{premise}\n\n"
            + (f"AUTHOR NOTES:\n{notes}\n\n" if notes else "")
            + f"Design the story concept with a cast of about {cast_size} characters.\n"
            "- Every person the premise mentions (spouse, inspector, rival, ...) is a separate character.\n"
            "- 'archetype' is 2-6 words (e.g. 'Pompous small-town mayor'); 'voice' and 'vulnerability' are one "
            "sentence each.\n"
            "- Give every character a clearly different voice (rhythm, vocabulary, attitude) and a want that "
            "collides with someone else's.\n"
            "- Status 1 = servant or nobody, 10 = duke or tycoon; mix high and low status for reversals.\n"
            "- At most two short catchphrases per character, and only if they suit them; none is fine.\n"
            "- Objects should be things that can be hidden, broken, swapped or mistaken.\n"
            "- Running jokes should be able to grow across the book."
        )
        return self.llm.generate_json(SYSTEM, user, concept_schema(max(2, cast_size - 1), cast_size + 1),
                                      max_tokens=2500, temperature=0.8)

    def plan_arc(self, premise: str, concept: Dict[str, Any], chapters: int) -> Dict[str, Any]:
        cast = [c["name"] for c in concept["cast"]]
        user = (
            f"PREMISE:\n{premise}\n\nTITLE: {concept['title']}\nSETTING: {concept['setting']}\n"
            f"THEME: {concept['theme']['central_question']}\n"
            f"CAST:\n{self._cast_lines(concept)}\n\n"
            f"Plan exactly {chapters} chapters as a farce that keeps escalating:\n"
            "- Chapter 1 sets up the problem and the lie or secret; the middle chapters make it worse with "
            "each attempted fix; the second-to-last chapter is the disaster; the last chapter turns it into "
            "an unexpected comic resolution that pays off earlier setups.\n"
            "- 'premise' is 2-3 sentences of what actually happens in the chapter.\n"
            "- 'secrets' are things the reader knows but some characters do not.\n"
            "- 'callbacks' are short phrases or objects from earlier chapters to bring back.\n"
            f"- Use only these names: {', '.join(cast)}."
        )
        return self.llm.generate_json(SYSTEM, user, arc_schema(chapters, cast), max_tokens=3000, temperature=0.75)

    def plan_chapter(
        self,
        premise: str,
        concept: Dict[str, Any],
        arc: List[Dict[str, Any]],
        index: int,
        scenes: int,
        beats: int,
    ) -> Dict[str, Any]:
        ch = arc[index]
        cast = [c["name"] for c in concept["cast"]]
        story_so_far = "\n".join(f"Ch {i + 1}: {a['title']} - {a['premise']}" for i, a in enumerate(arc[:index]))
        coming = arc[index + 1]["premise"] if index + 1 < len(arc) else "This is the final chapter."
        mech = "\n".join(f"- {m}: {d}" for m, d in MECHANISM_GUIDE.items())
        user = (
            f"NOVEL: {concept['title']}\nPREMISE: {premise}\n"
            f"CAST:\n{self._cast_lines(concept)}\n\n"
            + (f"STORY SO FAR:\n{story_so_far}\n\n" if story_so_far else "")
            + f"THIS CHAPTER ({index + 1} of {len(arc)}): {ch['title']}\n{ch['premise']}\n"
            + (f"Secrets the reader knows: {'; '.join(ch['secrets'])}\n" if ch.get("secrets") else "")
            + (f"Callbacks to use: {'; '.join(ch['callbacks'])}\n" if ch.get("callbacks") else "")
            + f"NEXT CHAPTER: {coming}\n\n"
            f"Break this chapter into exactly {scenes} scenes of exactly {beats} comic beats each.\n"
            "- Each scene has one clear objective, someone opposing it, and ends changed for the worse "
            "(or absurdly better).\n"
            "- A beat is one comic unit: 'setup' plants it, 'escalation' twists it, 'payoff' is the "
            "concrete line, image or event that lands the joke. Write the payoff, don't describe it vaguely.\n"
            "- Mix narrative and dialogue beats; dialogue beats list 2-3 'participants' from the scene's "
            "characters. Narrative beats leave participants empty.\n"
            "- Vary the mechanisms:\n" + mech + "\n"
            "- Only use characters from the cast, and only those in the scene."
        )
        return self.llm.generate_json(SYSTEM, user, chapter_schema(scenes, beats, cast),
                                      max_tokens=4000, temperature=0.75)

    # -- full plan ---------------------------------------------------------
    def plan(
        self,
        premise: str,
        chapters: int = 6,
        scenes_per_chapter: int = 3,
        beats_per_scene: int = 4,
        cast_size: int = 5,
        notes: str = "",
    ) -> StorySpec:
        self.log("Planning concept and cast...")
        concept = self.plan_concept(premise, cast_size, notes)
        concept["cast"] = _dedupe_cast(concept["cast"])
        self.log(f"  '{concept['title']}' with {', '.join(c['name'] for c in concept['cast'])}")

        self.log(f"Planning the {chapters}-chapter arc...")
        arc = self.plan_arc(premise, concept, chapters)["chapters"]

        planned = []
        for i, ch in enumerate(arc):
            self.log(f"Planning chapter {i + 1}/{len(arc)}: {ch['title']}")
            detail = self.plan_chapter(premise, concept, arc, i, scenes_per_chapter, beats_per_scene)
            planned.append(_assemble_chapter(i + 1, ch, detail["scenes"]))

        data = {
            "title": concept["title"],
            "premise": premise,
            "setting": concept["setting"],
            "timeline": concept.get("timeline", ""),
            "theme": concept["theme"],
            "cast": concept["cast"],
            "objects": {o["name"]: o["description"] for o in concept.get("objects", [])},
            "running_jokes": concept.get("running_jokes", []),
            "chapters": planned,
        }
        return spec_from_dict(data)

    @staticmethod
    def _cast_lines(concept: Dict[str, Any]) -> str:
        return "\n".join(
            f"- {c['name']} ({c['archetype']}, status {c['status']}): voice: {c['voice']}; "
            f"weakness: {c['vulnerability']}"
            for c in concept["cast"]
        )


def _dedupe_cast(cast: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen, out = set(), []
    for c in cast:
        key = c["name"].strip().lower()
        if key and key not in seen:
            seen.add(key)
            c["name"] = c["name"].strip()
            out.append(c)
    return out


_LABEL_PREFIX_RE = re.compile(r"^\s*(?:(?:chapter|scene)\s*\d+\s*[:.\-]\s*)+", re.IGNORECASE)


def _clean_title(title: str) -> str:
    return _LABEL_PREFIX_RE.sub("", title).strip().strip('"') or title.strip()


def _assemble_chapter(num: int, arc_entry: Dict[str, Any], scenes: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Repairs small model slips so the chapter always passes validation."""
    fixed = []
    for s in scenes:
        s["title"] = _clean_title(s.get("title", ""))
        present = list(dict.fromkeys(s.get("characters") or []))
        for b in s.get("beats", []):
            parts = list(dict.fromkeys(b.get("participants") or []))
            if b.get("type") == "dialogue":
                # Speakers must be in the scene; add them rather than drop the joke.
                for p in parts:
                    if p not in present:
                        present.append(p)
                if len(parts) < 2:
                    parts = present[:3] if len(present) >= 2 else parts
                b["length"] = 300
            else:
                parts = []
                b["length"] = 240
            b["participants"] = parts
        s["characters"] = present
        fixed.append(s)
    return {
        "number": num,
        "title": _clean_title(arc_entry["title"]),
        "premise": arc_entry["premise"],
        "secrets": arc_entry.get("secrets", []),
        "callbacks": arc_entry.get("callbacks", []),
        "scenes": fixed,
    }


def describe(spec: StorySpec) -> str:
    """Short human-readable outline, for the CLI."""
    lines = [f"{spec.title}  ({len(spec.chapters)} chapters, ~{spec.word_estimate():,} words planned)"]
    lines.append("Cast: " + ", ".join(spec.bible.characters))
    for ch in spec.chapters:
        beats = sum(len(s.beats) for s in ch.scenes)
        lines.append(f"  {ch.chapter_num:>2}. {ch.title}  [{len(ch.scenes)} scenes, {beats} beats]")
    return "\n".join(lines)
