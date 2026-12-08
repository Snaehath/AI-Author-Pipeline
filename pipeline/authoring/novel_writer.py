"""
Novel writer: runs the authoring pipeline over a StorySpec, chapter by chapter, resumably.

A run directory holds everything about one manuscript:

    runs/<story-slug>/
        story.yaml               snapshot of the plan the run was started with
        chapters/01.md ...       one file per finished chapter
        state/01.json ...        carry-forward state + metrics per finished chapter
        manuscript.md            all finished chapters, rebuilt after every chapter
        run_report.json          per-chapter words, critic scores, timings, grounding stats

Re-running the same command skips finished chapters and continues from the saved state,
so a crash or Ctrl-C at chapter 7 resumes at chapter 7. Use force=True to rewrite chapters.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional

from AI_Author.pipeline.authoring.authoring_state import AuthoringState
from AI_Author.pipeline.authoring.beat_generator import BeatGenerator
from AI_Author.pipeline.authoring.chapter_critic import ChapterCritic
from AI_Author.pipeline.authoring.chapter_orchestrator import ChapterOrchestrator
from AI_Author.pipeline.authoring.live_canon import LiveCanonManager
from AI_Author.pipeline.authoring.scene_composer import SceneComposer
from AI_Author.pipeline.authoring.story_director import StoryDirector
from AI_Author.pipeline.authoring.story_spec import StorySpec, save_story
from AI_Author.pipeline.authoring.targeted_chapter_reviser import TargetedChapterReviser


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:60] or "story"


def parse_chapter_range(spec: str, total: int) -> List[int]:
    """'all', '3', '2-5' or '1,3,5' -> chapter numbers within 1..total."""
    spec = spec.strip().lower()
    if spec == "all":
        return list(range(1, total + 1))
    out: List[int] = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-", 1)
            out.extend(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    bad = [n for n in out if not 1 <= n <= total]
    if bad:
        raise ValueError(f"Chapters {bad} are outside 1..{total}")
    return sorted(set(out))


def carry_forward(final_state: Dict[str, Any], next_chapter: int, callbacks: Iterable[str]) -> AuthoringState:
    """Context isolation between chapters: only structured state crosses the boundary, never raw prose."""
    return AuthoringState(
        current_chapter=next_chapter,
        hidden_facts=list(final_state.get("hidden_facts", [])),
        pending_callbacks=list(callbacks),
        embarrassment_level=final_state.get("embarrassment_level", 0),
        escalation_level=final_state.get("escalation_level", 0),
        props=list(final_state.get("props", [])),
        phrase_usage_counts=dict(final_state.get("phrase_usage_counts", {})),
        phrase_last_seen_beat=dict(final_state.get("phrase_last_seen_beat", {})),
        phrase_cooldown_beats=final_state.get("phrase_cooldown_beats", 3),
    )


@dataclass
class RunPaths:
    root: Path

    @property
    def story(self) -> Path:
        return self.root / "story.yaml"

    @property
    def chapters(self) -> Path:
        return self.root / "chapters"

    @property
    def state(self) -> Path:
        return self.root / "state"

    @property
    def manuscript(self) -> Path:
        return self.root / "manuscript.md"

    @property
    def report(self) -> Path:
        return self.root / "run_report.json"

    def chapter_file(self, n: int) -> Path:
        return self.chapters / f"{n:02d}.md"

    def state_file(self, n: int) -> Path:
        return self.state / f"{n:02d}.json"


def build_orchestrator(spec: StorySpec, generator: BeatGenerator) -> ChapterOrchestrator:
    return ChapterOrchestrator(
        composer=SceneComposer(generator=generator),
        director=StoryDirector(),
        critic=ChapterCritic(),
        targeted_reviser=TargetedChapterReviser(generator=generator),
        live_canon=LiveCanonManager(),
        theme=spec.theme,
    )


def assemble_manuscript(spec: StorySpec, paths: RunPaths) -> Path:
    parts = [f"# {spec.title}"]
    for ch in spec.chapters:
        f = paths.chapter_file(ch.chapter_num)
        if f.exists():
            parts.append(f.read_text(encoding="utf-8").strip())
    paths.manuscript.write_text("\n\n---\n\n".join(parts) + "\n", encoding="utf-8")
    return paths.manuscript


def write_story(
    spec: StorySpec,
    generator: BeatGenerator,
    run_dir: Path,
    chapters: Optional[List[int]] = None,
    force: bool = False,
    writer_name: str = "",
    log: Callable[[str], None] = print,
) -> Dict[str, Any]:
    """Writes the requested chapters (default: all) into run_dir and returns the run report."""
    paths = RunPaths(Path(run_dir))
    paths.chapters.mkdir(parents=True, exist_ok=True)
    paths.state.mkdir(parents=True, exist_ok=True)
    if not paths.story.exists():
        save_story(spec, paths.story)

    wanted = chapters or [c.chapter_num for c in spec.chapters]
    orchestrator = build_orchestrator(spec, generator)
    report: Dict[str, Any] = (
        json.loads(paths.report.read_text(encoding="utf-8")) if paths.report.exists() else {"chapters": {}}
    )
    report.update({"title": spec.title, "writer": writer_name or report.get("writer", "")})

    state: Optional[AuthoringState] = None
    for ch in spec.chapters:
        n = ch.chapter_num
        if n > max(wanted):
            break
        done = paths.state_file(n).exists() and paths.chapter_file(n).exists()
        if n not in wanted or (done and not force):
            if done:
                saved = json.loads(paths.state_file(n).read_text(encoding="utf-8"))
                state = carry_forward(saved["final_state"], n + 1, ch.callbacks_planned)
                if n in wanted:
                    log(f"Chapter {n} already written; skipping (use --force to rewrite).")
            else:
                state = None  # gap: the next chapter starts from a fresh state
            continue

        log(f"Writing chapter {n}/{len(spec.chapters)}: {ch.title}")
        t0 = time.time()
        out = orchestrator.generate_chapter(blueprint=ch, bible=spec.bible, initial_state=state)
        final_state = out.scenes[-1].final_state if out.scenes else {}
        paths.chapter_file(n).write_text(out.full_text.strip() + "\n", encoding="utf-8")
        metrics = {
            "title": ch.title,
            "words": out.total_words,
            "critic_score_initial": out.initial_score,
            "critic_score_final": out.final_score,
            "minutes": round((time.time() - t0) / 60, 1),
            "cliche_flags": len(out.critic_report.get("cliche_flags", [])),
            "purple_prose_flags": len(out.critic_report.get("purple_prose_flags", [])),
        }
        paths.state_file(n).write_text(
            json.dumps({"metrics": metrics, "final_state": final_state}, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )
        report["chapters"][str(n)] = metrics
        report["grounding"] = dict(getattr(generator, "grounding_stats", {}))
        paths.report.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        assemble_manuscript(spec, paths)
        log(f"  {metrics['words']} words, critic {metrics['critic_score_final']}, {metrics['minutes']} min")
        state = carry_forward(final_state, n + 1, ch.callbacks_planned)

    assemble_manuscript(spec, paths)
    report["total_words"] = sum(c["words"] for c in report["chapters"].values())
    paths.report.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report
