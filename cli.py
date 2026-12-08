"""
ai-author: plan, write, export, train and evaluate comic novels.

    ai-author doctor                                   check Ollama, models, GPU, data
    ai-author example -o my_copy.yaml                  copy the example story to edit
    ai-author plan "A vicar's prize pig is kidnapped..." --chapters 6
    ai-author check stories/my_story.yaml              validate a story file
    ai-author outline stories/my_story.yaml            print the chapter outline
    ai-author write stories/my_story.yaml --chapters 1-3
    ai-author export runs/my_story --format docx
    ai-author train                                    QLoRA fine-tune the comic writer
    ai-author eval --adapter models/comedy_story_adapter

Settings live in config/author.yaml (writer backend, model, paths).
"""

from __future__ import annotations

import argparse
import copy
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_CONFIG = PROJECT_ROOT / "config" / "author.yaml"
EXAMPLE_STORY = PROJECT_ROOT / "stories" / "hampshire_marrow.yaml"

FALLBACK_CONFIG: Dict[str, Any] = {
    "writer": {"backend": "ollama", "model": "", "host": "http://localhost:11434", "n_ctx": 4096},
    "planner": {"model": "", "n_ctx": 8192, "chapters": 6, "scenes_per_chapter": 3, "beats_per_scene": 4,
                "cast_size": 5},
    "paths": {"stories": "stories", "runs": "runs"},
}


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
def _merge(base: Dict[str, Any], over: Dict[str, Any]) -> Dict[str, Any]:
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load_config(path: Optional[Path] = None) -> Dict[str, Any]:
    path = path or (Path(os.environ["AI_AUTHOR_CONFIG"]) if os.environ.get("AI_AUTHOR_CONFIG") else DEFAULT_CONFIG)
    data: Dict[str, Any] = {}
    if path.exists():
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    elif path != DEFAULT_CONFIG:
        raise SystemExit(f"Config file not found: {path}")
    return _merge(FALLBACK_CONFIG, data)


def project_path(p: str | Path) -> Path:
    """Relative paths in the config are relative to the project, not the current directory."""
    p = Path(p)
    return p if p.is_absolute() else PROJECT_ROOT / p


# ---------------------------------------------------------------------------
# Backends
# ---------------------------------------------------------------------------
def make_generator(writer: Dict[str, Any]):
    """BeatGenerator for the configured writer backend, plus a display name."""
    from AI_Author.pipeline.authoring.beat_generator import BeatGenerator

    backend, model = writer["backend"], str(writer.get("model") or "")
    if not model:
        raise SystemExit("No writer model configured: set writer.model in config/author.yaml or pass --model.")
    if backend == "ollama":
        from AI_Author.pipeline.inference.ollama_writer import OllamaWriter
        return BeatGenerator(writer_backend=OllamaWriter(model, host=writer["host"], n_ctx=writer["n_ctx"])), model
    if backend == "gguf":
        from AI_Author.pipeline.inference.gguf_writer import GGUFWriter
        return BeatGenerator(writer_backend=GGUFWriter(model_path=model, n_ctx=writer["n_ctx"])), Path(model).name
    if backend == "adapter":
        return BeatGenerator(adapter_path=str(project_path(model))), f"Qwen2.5-1.5B + {Path(model).name}"
    raise SystemExit(f"Unknown writer backend '{backend}' (use ollama, gguf or adapter)")


def _writer_from_args(cfg: Dict[str, Any], args: argparse.Namespace) -> Dict[str, Any]:
    writer = dict(cfg["writer"])
    if args.backend:
        writer["backend"] = args.backend
    if args.model:
        writer["model"] = args.model
    return writer


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
def _load_checked(path: Path, strict: bool = True):
    from AI_Author.pipeline.authoring.story_spec import StorySpecError, check_story, load_story

    try:
        spec = load_story(path)
    except (StorySpecError, OSError) as e:
        raise SystemExit(f"Cannot load {path}: {e}")
    errors, warnings = check_story(spec)
    for w in warnings:
        print(f"  warning: {w}")
    for e in errors:
        print(f"  ERROR: {e}")
    if errors and strict:
        raise SystemExit(f"{path}: {len(errors)} error(s); fix them and run again.")
    return spec, errors, warnings


def cmd_check(cfg, args) -> None:
    from AI_Author.pipeline.authoring.story_planner import describe

    spec, errors, warnings = _load_checked(args.story, strict=False)
    print(describe(spec))
    print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
    if errors:
        raise SystemExit(1)


def cmd_outline(cfg, args) -> None:
    from AI_Author.pipeline.authoring.story_planner import describe
    from AI_Author.pipeline.authoring.story_spec import load_story

    spec = load_story(args.story)
    print(describe(spec))
    if args.detail:
        for ch in spec.chapters:
            print(f"\nChapter {ch.chapter_num}: {ch.title}\n  {ch.chapter_premise}")
            for s in ch.scenes:
                print(f"  Scene {s.scene_number}: {s.title} ({', '.join(s.characters_present)})")
                for b in s.beats:
                    print(f"    - [{b.mechanism.lower()}/{'dlg' if b.beat_type == 'DIALOGUE_EXCHANGE' else 'nar'}] "
                          f"{b.payoff or b.objective}")


def cmd_example(cfg, args) -> None:
    import shutil

    out = Path(args.out or project_path(cfg["paths"]["stories"]) / "hampshire_marrow.yaml")
    if out.resolve() == EXAMPLE_STORY.resolve():
        print(f"The example story is at {out}")
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(EXAMPLE_STORY, out)
    print(f"Copied the example story to {out}")


def cmd_plan(cfg, args) -> None:
    from AI_Author.pipeline.authoring.story_planner import StoryPlanner, describe
    from AI_Author.pipeline.authoring.story_spec import check_story, save_story
    from AI_Author.pipeline.authoring.novel_writer import slugify
    from AI_Author.pipeline.inference.ollama_writer import OllamaWriter

    p = cfg["planner"]
    model = args.model or p.get("model") or cfg["writer"]["model"]
    premise = args.premise
    if premise and Path(premise).is_file():
        premise = Path(premise).read_text(encoding="utf-8").strip()
    notes = args.notes.read_text(encoding="utf-8") if args.notes else ""
    llm = OllamaWriter(model, host=cfg["writer"]["host"], n_ctx=p["n_ctx"])
    spec = StoryPlanner(llm).plan(
        premise,
        chapters=args.chapters or p["chapters"],
        scenes_per_chapter=args.scenes or p["scenes_per_chapter"],
        beats_per_scene=args.beats or p["beats_per_scene"],
        cast_size=args.cast or p["cast_size"],
        notes=notes,
    )
    out = args.out or project_path(cfg["paths"]["stories"]) / f"{slugify(spec.title)}.yaml"
    if out.exists() and not args.overwrite:
        out = out.with_name(f"{out.stem}_{os.getpid()}.yaml")
    save_story(spec, out)
    errors, warnings = check_story(spec)
    print("\n" + describe(spec))
    print(f"\nSaved to {out}  ({len(errors)} error(s), {len(warnings)} warning(s))")
    print("Read and edit it, then: ai-author check / ai-author write " + str(out))


def cmd_write(cfg, args) -> None:
    from AI_Author.pipeline.authoring.novel_writer import parse_chapter_range, slugify, write_story

    spec, _, _ = _load_checked(args.story)
    chapters = parse_chapter_range(args.chapters, len(spec.chapters))
    run_dir = args.run or project_path(cfg["paths"]["runs"]) / slugify(Path(args.story).stem)
    generator, name = make_generator(_writer_from_args(cfg, args))
    print(f"Writing '{spec.title}' chapters {chapters} with {name} -> {run_dir}")
    report = write_story(spec, generator, run_dir, chapters=chapters, force=args.force, writer_name=name)
    print(f"\nDone: {report['total_words']:,} words so far. Manuscript: {Path(run_dir) / 'manuscript.md'}")


def cmd_export(cfg, args) -> None:
    from AI_Author.utils.manuscript_exporter import export_to_docx, export_to_pdf

    run = Path(args.run)
    md = run / "manuscript.md" if run.is_dir() else run
    if not md.exists():
        raise SystemExit(f"No manuscript at {md}; run `ai-author write` first.")
    for fmt in args.format:
        out = md.with_suffix(f".{fmt}")
        if fmt == "docx":
            export_to_docx(md, out)
        elif fmt == "pdf":
            export_to_pdf(md, out)
        print(f"Exported {out}")


def cmd_doctor(cfg, args) -> None:
    ok = True

    def row(good: bool, label: str, detail: str = "") -> None:
        nonlocal ok
        ok &= good
        print(f"  [{'ok' if good else '!!'}] {label}{': ' + detail if detail else ''}")

    print("AI Author doctor")
    row(sys.version_info >= (3, 10), "Python", sys.version.split()[0])
    w = cfg["writer"]
    if w["backend"] == "ollama" or cfg["planner"].get("model"):
        from AI_Author.pipeline.inference.ollama_writer import list_ollama_models
        try:
            models = list_ollama_models(w["host"])
            row(True, "Ollama", f"{len(models)} models at {w['host']}")
            for role, m in (("writer", w["model"] if w["backend"] == "ollama" else None),
                            ("planner", cfg["planner"].get("model"))):
                if m:
                    row(m in models or f"{m}:latest" in models, f"{role} model", m)
        except ConnectionError as e:
            row(False, "Ollama", str(e))
    if w["backend"] == "gguf":
        row(Path(w["model"]).exists(), "GGUF model", w["model"])
    if w["backend"] == "adapter":
        row(project_path(w["model"]).exists(), "LoRA adapter", w["model"])
    try:
        import torch
        if torch.cuda.is_available():
            free, total = torch.cuda.mem_get_info()
            row(True, "GPU", f"{torch.cuda.get_device_name(0)}, {free / 2**30:.1f}/{total / 2**30:.1f} GB free")
        else:
            row(w["backend"] == "ollama", "GPU", "CUDA not available (needed for training and gguf/adapter)")
    except ImportError:
        row(w["backend"] == "ollama", "GPU", "torch not installed")
    base = PROJECT_ROOT / "models" / "Qwen2.5-1.5B-Instruct"
    row(base.exists(), "Base model for training", str(base) if base.exists() else "missing (python setup_project.py)")
    sft = PROJECT_ROOT / "datasets" / "story_sft" / "train.jsonl"
    row(sft.exists(), "Training data", "datasets/story_sft" if sft.exists() else
        "missing (python -m dataset_generator.build_story_sft)")
    print("All good." if ok else "Some checks failed (see [!!] above).")
    if not ok:
        raise SystemExit(1)


def cmd_train(cfg, args) -> None:
    from AI_Author.train_story_model import main as train_main
    train_main(["--config", str(args.config)] if args.config else [])


def cmd_eval(cfg, args) -> None:
    from AI_Author.evaluate_story_model import main as eval_main
    argv = ["--n", str(args.n)]
    if args.adapter:
        argv += ["--adapter", str(args.adapter)]
    eval_main(argv)


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="ai-author", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", dest="config_file", type=Path, help="settings file (default: config/author.yaml)")
    sub = ap.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="check Ollama, models, GPU and data").set_defaults(func=cmd_doctor)

    p = sub.add_parser("example", help="copy the example story (stories/hampshire_marrow.yaml)")
    p.add_argument("-o", "--out", type=Path)
    p.set_defaults(func=cmd_example)

    p = sub.add_parser("plan", help="plan a new story from a premise (uses Ollama)")
    p.add_argument("premise", help="the premise text, or a path to a text file containing it")
    p.add_argument("-o", "--out", type=Path)
    p.add_argument("--notes", type=Path, help="text file with extra wishes (tone, era, must-have jokes)")
    p.add_argument("--chapters", type=int)
    p.add_argument("--scenes", type=int, help="scenes per chapter")
    p.add_argument("--beats", type=int, help="beats per scene")
    p.add_argument("--cast", type=int, help="number of characters")
    p.add_argument("--model", help="Ollama model for planning")
    p.add_argument("--overwrite", action="store_true")
    p.set_defaults(func=cmd_plan)

    p = sub.add_parser("check", help="validate a story file")
    p.add_argument("story", type=Path)
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("outline", help="print a story's outline")
    p.add_argument("story", type=Path)
    p.add_argument("--detail", action="store_true", help="include scenes and beats")
    p.set_defaults(func=cmd_outline)

    p = sub.add_parser("write", help="write chapters (resumes where it stopped)")
    p.add_argument("story", type=Path)
    p.add_argument("--chapters", default="all", help='"all", "3", "2-5" or "1,3"')
    p.add_argument("--run", type=Path, help="run folder (default: runs/<story file name>)")
    p.add_argument("--backend", choices=["ollama", "gguf", "adapter"])
    p.add_argument("--model", help="Ollama model, GGUF path or adapter folder")
    p.add_argument("--force", action="store_true", help="rewrite chapters that are already written")
    p.set_defaults(func=cmd_write)

    p = sub.add_parser("export", help="export a manuscript to DOCX/PDF")
    p.add_argument("run", type=Path, help="run folder or manuscript.md")
    p.add_argument("--format", nargs="+", choices=["docx", "pdf"], default=["docx"])
    p.set_defaults(func=cmd_export)

    p = sub.add_parser("train", help="QLoRA fine-tune the comic writer")
    p.add_argument("--config", type=Path, help="training config (default: config/train_story_config.json)")
    p.set_defaults(func=cmd_train)

    p = sub.add_parser("eval", help="score a model on the held-out test book")
    p.add_argument("--adapter", type=Path)
    p.add_argument("--n", type=int, default=30)
    p.set_defaults(func=cmd_eval)
    return ap


def main(argv: Optional[List[str]] = None) -> None:
    args = build_parser().parse_args(argv)
    cfg = load_config(args.config_file)
    try:
        args.func(cfg, args)
    except KeyboardInterrupt:
        raise SystemExit("\nStopped. Run the same command again to continue where it left off.")
    except ConnectionError as e:
        raise SystemExit(f"Error: {e}")


if __name__ == "__main__":
    main()
