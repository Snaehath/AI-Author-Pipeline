"""
Brief & Humor Labeller for the Comic Story SFT Dataset (local, via Ollama).

For each example built by build_story_sft.py, asks a local model to:
  1. summarise WHAT HAPPENS in the target passage in 1-2 plain sentences (the "brief"), and
  2. rate how joke-dense the passage is, 1 (no humour) to 5 (a joke in nearly every line).

Results are appended to datasets/story_sft/briefs.jsonl, so the run can be stopped and
resumed. Rebuild the dataset afterwards to use them:

    python -m dataset_generator.label_story_briefs --limit 20        # smoke test
    python -m dataset_generator.label_story_briefs                   # full run (hours)
    python -m dataset_generator.build_story_sft --briefs datasets/story_sft/briefs.jsonl --min-humor 3

Nothing leaves this machine: requests go to the local Ollama server only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.request
from pathlib import Path
from typing import Dict, Iterator, List, Optional

ROOT = Path(__file__).resolve().parent.parent
for _p in (ROOT, ROOT.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from dataset_generator.build_story_sft import FEMALE_FIRST, MALE_FIRST, SURNAMES  # noqa: E402
from AI_Author.pipeline.authoring.entity_grounding import SOURCE_CORPUS_NAMES  # noqa: E402

DATA_DIR = ROOT / "datasets" / "story_sft"
# Names the summariser could plausibly invent or recall: renamed-cast pools and source characters.
KNOWN_NAMES = set(MALE_FIRST) | set(FEMALE_FIRST) | set(SURNAMES) | SOURCE_CORPUS_NAMES

LABEL_PROMPT = """Below is a passage from a comic novel.

PASSAGE:
{passage}

Task:
1. "brief": In one or two plain sentences (at most 45 words), say what happens in this passage. Use the character names exactly as they appear. Describe events only: do not quote lines, do not explain the jokes, do not mention "the passage" or "the author".
2. "humor": Rate how joke-dense the passage is, from 1 (no humour at all) to 5 (a joke or comic turn in nearly every line).

Answer as JSON."""

SCHEMA = {
    "type": "object",
    "properties": {"brief": {"type": "string"}, "humor": {"type": "integer", "minimum": 1, "maximum": 5}},
    "required": ["brief", "humor"],
}


def iter_examples(splits: List[str]) -> Iterator[dict]:
    for split in splits:
        path = DATA_DIR / f"{split}.jsonl"
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    yield json.loads(line)


def cast_of(example: dict) -> List[str]:
    m = re.search(r"^CAST: (.*)$", example["instruction"], flags=re.MULTILINE)
    if not m or m.group(1).startswith("("):
        return []
    return [c.strip() for c in m.group(1).split(",")]


def brief_is_grounded(brief: str, cast: List[str], passage: str) -> bool:
    """The brief may not name anyone absent from the passage (no invented or source-book people)."""
    for word in set(re.findall(r"\b[A-Z][a-z]{2,}\b", brief)):
        if word in KNOWN_NAMES and word not in passage and word not in cast:
            return False
    return 0 < len(brief.split()) <= 60


def ask_ollama(host: str, model: str, passage: str, timeout: float) -> Optional[Dict[str, object]]:
    body = {
        "model": model,
        "messages": [{"role": "user", "content": LABEL_PROMPT.format(passage=passage)}],
        "format": SCHEMA,
        "stream": False,
        "think": False,
        "options": {"temperature": 0.2, "num_predict": 160},
    }
    req = urllib.request.Request(
        f"{host}/api/chat", data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        content = json.loads(resp.read())["message"]["content"]
    try:
        parsed = json.loads(content)
        return {"brief": str(parsed["brief"]).strip(), "humor": int(parsed["humor"])}
    except (ValueError, KeyError, TypeError):
        return None


def main(argv: Optional[List[str]] = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default="qwen3.5:4b", help="any model pulled into Ollama")
    ap.add_argument("--host", default="http://localhost:11434")
    ap.add_argument("--splits", nargs="+", default=["train", "val", "test"])
    ap.add_argument("--out", type=Path, default=DATA_DIR / "briefs.jsonl")
    ap.add_argument("--limit", type=int, default=0, help="label at most N new examples (0 = all)")
    ap.add_argument("--timeout", type=float, default=180.0)
    args = ap.parse_args(argv)

    done = set()
    if args.out.exists():
        done = {json.loads(line)["id"] for line in args.out.read_text(encoding="utf-8").splitlines() if line.strip()}

    todo = [ex for ex in iter_examples(args.splits) if ex["id"] not in done]
    if args.limit:
        todo = todo[: args.limit]
    print(f"{len(done)} already labelled, {len(todo)} to label with {args.model}")

    stats = {"ok": 0, "ungrounded": 0, "failed": 0}
    t0 = time.time()
    with open(args.out, "a", encoding="utf-8") as out:
        for i, ex in enumerate(todo, 1):
            try:
                label = ask_ollama(args.host, args.model, ex["output"], args.timeout)
            except Exception as e:  # network/timeouts: skip, it will be retried on the next run
                print(f"  ! {ex['id']}: {e}")
                stats["failed"] += 1
                continue
            if label is None:
                stats["failed"] += 1
                continue
            grounded = brief_is_grounded(label["brief"], cast_of(ex), ex["output"])
            stats["ok" if grounded else "ungrounded"] += 1
            record = {
                "id": ex["id"],
                "brief": label["brief"] if grounded else None,  # keep the humour score either way
                "humor": max(1, min(5, label["humor"])),
                "model": args.model,
            }
            out.write(json.dumps(record, ensure_ascii=False) + "\n")
            out.flush()
            if i % 25 == 0 or i == len(todo):
                rate = (time.time() - t0) / i
                print(f"  {i}/{len(todo)}  {rate:.1f}s/example  eta {rate * (len(todo) - i) / 60:.0f} min  {stats}")
    print("done", stats)


if __name__ == "__main__":
    main()
