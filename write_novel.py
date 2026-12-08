"""
Write the comic novel chapter by chapter with the full authoring pipeline
(planner -> scene composer -> beat generator with cast lock / grounding gate -> critic -> targeted reviser
-> live canon and continuity checkpoints).

Writer backends:
    python write_novel.py --ollama huihui_ai/gemma-4-abliterated:E2b-qat --chapters 1
    python write_novel.py --gguf D:/models/gemma-3-4b-null-space-abliterated-writer-q4_k_m.gguf
    python write_novel.py --adapter models/comedy_story_adapter          # your fine-tuned Qwen 1.5B

The story (bible, characters, chapter blueprints) is the built-in one from NovelPlanner and
pipeline/authoring/chapter_*_blueprint*.py. To write a different story, change those.
"""

from __future__ import annotations

import sys

try:
    import pyarrow  # noqa: F401  (must load before transformers on some Windows installs)
except (OSError, ImportError):
    sys.modules["pyarrow"] = None

import argparse
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for _p in (ROOT, ROOT.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from AI_Author.pipeline.authoring.authoring_state import AuthoringState  # noqa: E402
from AI_Author.pipeline.authoring.beat_generator import BeatGenerator  # noqa: E402
from AI_Author.pipeline.authoring.chapter_01_blueprint import build_chapter_1_blueprint  # noqa: E402
from AI_Author.pipeline.authoring.chapter_02_blueprint import build_chapter_2_blueprint  # noqa: E402
from AI_Author.pipeline.authoring.chapter_03_blueprint import build_chapter_3_blueprint  # noqa: E402
from AI_Author.pipeline.authoring.chapter_critic import ChapterCritic  # noqa: E402
from AI_Author.pipeline.authoring.chapter_orchestrator import ChapterOrchestrator  # noqa: E402
from AI_Author.pipeline.authoring.chapters_04_to_10_blueprints import CHAPTER_BLUEPRINTS  # noqa: E402
from AI_Author.pipeline.authoring.live_canon import LiveCanonManager  # noqa: E402
from AI_Author.pipeline.authoring.novel_planner import NovelPlanner  # noqa: E402
from AI_Author.pipeline.authoring.scene_composer import SceneComposer  # noqa: E402
from AI_Author.pipeline.authoring.story_director import StoryDirector  # noqa: E402
from AI_Author.pipeline.authoring.targeted_chapter_reviser import TargetedChapterReviser  # noqa: E402
from AI_Author.pipeline.authoring.theme_engine import ThematicArchitecture, ThematicPolarity  # noqa: E402


def parse_chapters(spec: str, total: int) -> list[int]:
    if spec == "all":
        return list(range(1, total + 1))
    if "-" in spec:
        a, b = spec.split("-")
        return list(range(int(a), int(b) + 1))
    return [int(spec)]


def build_backend(args):
    if args.ollama:
        from AI_Author.pipeline.inference.ollama_writer import OllamaWriter
        return BeatGenerator(writer_backend=OllamaWriter(args.ollama, n_ctx=args.n_ctx)), args.ollama
    if args.gguf:
        from AI_Author.pipeline.inference.gguf_writer import GGUFWriter
        return BeatGenerator(writer_backend=GGUFWriter(model_path=args.gguf, n_ctx=args.n_ctx)), Path(args.gguf).name
    if args.adapter:
        return BeatGenerator(adapter_path=args.adapter), f"Qwen2.5-1.5B + {Path(args.adapter).name}"
    raise SystemExit("Choose a writer: --ollama MODEL, --gguf PATH or --adapter PATH")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ollama", help="Ollama model name, e.g. huihui_ai/gemma-4-abliterated:E2b-qat")
    ap.add_argument("--gguf", help="path to a local GGUF model (llama-cpp-python)")
    ap.add_argument("--adapter", help="path to a LoRA adapter for the Qwen2.5-1.5B base")
    ap.add_argument("--chapters", default="1", help='"1", "1-3" or "all" (default: 1)')
    ap.add_argument("--n-ctx", type=int, default=4096)
    ap.add_argument("--out-dir", type=Path, default=ROOT / "reports" / "novel_runs")
    args = ap.parse_args()

    beat_gen, writer_name = build_backend(args)

    planner = NovelPlanner()
    bible = planner.get_bible()
    blueprints = [build_chapter_1_blueprint(), build_chapter_2_blueprint(), build_chapter_3_blueprint()]
    blueprints += [CHAPTER_BLUEPRINTS[n] for n in sorted(CHAPTER_BLUEPRINTS)]
    blueprints = [planner.enrich_blueprint_with_dramatic_functions(bp) for bp in blueprints]
    wanted = set(parse_chapters(args.chapters, len(blueprints)))

    orchestrator = ChapterOrchestrator(
        composer=SceneComposer(generator=beat_gen),
        director=StoryDirector(),
        critic=ChapterCritic(),
        targeted_reviser=TargetedChapterReviser(generator=beat_gen),
        live_canon=LiveCanonManager(),
        theme=ThematicArchitecture(
            central_question="Does maintaining a polished facade of aristocratic dignity justify any degree of manic deceit?",
            polarity=ThematicPolarity(
                thesis="Polished Pretense & Absurd Deception", antithesis="Radical Truth & Authentic Ruin"
            ),
            primary_motif="An oversized prize marrow that looks majestic outside while rotting into mush beneath.",
        ),
    )

    run_dir = args.out_dir / time.strftime("%Y%m%d_%H%M%S")
    chapters_dir = run_dir / "chapters"
    chapters_dir.mkdir(parents=True, exist_ok=True)

    texts, report, state = [], [], None
    for bp in blueprints:
        if bp.chapter_num > max(wanted):
            break
        if bp.chapter_num not in wanted and bp.chapter_num < min(wanted):
            continue  # chapters before the requested range are skipped; state starts fresh
        t0 = time.time()
        print(f"\n=== Chapter {bp.chapter_num}: {bp.title} ({writer_name}) ===", flush=True)
        ch = orchestrator.generate_chapter(blueprint=bp, bible=bible, output_dir=chapters_dir, initial_state=state)
        texts.append(ch.full_text)
        report.append({
            "chapter": bp.chapter_num,
            "title": bp.title,
            "words": ch.total_words,
            "critic_score_initial": ch.initial_score,
            "critic_score_final": ch.final_score,
            "minutes": round((time.time() - t0) / 60, 1),
        })
        print(json.dumps(report[-1]), flush=True)

        last = ch.scenes[-1].final_state
        state = AuthoringState(
            current_chapter=bp.chapter_num + 1,
            hidden_facts=list(last.get("hidden_facts", [])),
            pending_callbacks=list(bp.callbacks_planned),
            embarrassment_level=last.get("embarrassment_level", 0),
            escalation_level=last.get("escalation_level", 0),
            props=list(last.get("props", [])),
            phrase_usage_counts=dict(last.get("phrase_usage_counts", {})),
            phrase_last_seen_beat=dict(last.get("phrase_last_seen_beat", {})),
            phrase_cooldown_beats=last.get("phrase_cooldown_beats", 3),
        )

    manuscript = run_dir / "manuscript.md"
    manuscript.write_text(f"# {bible.title}\n\n" + "\n\n---\n\n".join(texts), encoding="utf-8")
    (run_dir / "run_report.json").write_text(json.dumps({
        "writer": writer_name,
        "chapters": report,
        "grounding": getattr(beat_gen, "grounding_stats", {}),
    }, indent=2), encoding="utf-8")
    print(f"\nManuscript: {manuscript}")


if __name__ == "__main__":
    main()
