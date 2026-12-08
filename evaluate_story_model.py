"""
Evaluate the comic story writer on the held-out TEST book.

Generates a continuation for N test prompts with the base model and/or a trained adapter,
then reports measurable failure modes and writes the samples for human reading:

  - clean_ending      : ends on a complete sentence with balanced quotes (BeatBoundaryValidator)
  - invented_names    : named people not in the prompt's cast (EntityGroundingGate)
  - source_leaks      : characters recalled from the training books (Jeeves, Emsworth, ...)
  - repeated_4grams   : share of 4-grams that repeat inside one sample (loops, catchphrase spam)
  - copied_8grams     : share of 8-grams found verbatim in the training books (memorisation)
  - length_ratio      : words written / words requested

Humour itself is not auto-scored: read the samples file (blind if you can).

    python evaluate_story_model.py --n 30                                   # base model only
    python evaluate_story_model.py --n 30 --adapter models/comedy_story_adapter
"""

from __future__ import annotations

import sys

try:
    import pyarrow  # noqa: F401  (must load before transformers on some Windows installs)
except (OSError, ImportError):
    sys.modules["pyarrow"] = None

import argparse
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Set

ROOT = Path(__file__).resolve().parent
for _p in (ROOT, ROOT.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from AI_Author.pipeline.authoring.authoring_state import StoryBible  # noqa: E402
from AI_Author.pipeline.authoring.beat_boundary_validator import BeatBoundaryValidator  # noqa: E402
from AI_Author.pipeline.authoring.comic_blueprint import CharacterSpec  # noqa: E402
from AI_Author.pipeline.authoring.entity_grounding import EntityGroundingGate  # noqa: E402
from AI_Author.pipeline.trainer.dataset_loader import split_chatml_prompt_completion  # noqa: E402

WORD_RE = re.compile(r"[a-z']+")


def ngrams(words: List[str], n: int) -> List[tuple]:
    return [tuple(words[i:i + n]) for i in range(len(words) - n + 1)]


def training_8grams(train_path: Path) -> Set[int]:
    grams: Set[int] = set()
    with open(train_path, encoding="utf-8") as f:
        for line in f:
            words = WORD_RE.findall(json.loads(line)["output"].lower())
            grams.update(hash(g) for g in ngrams(words, 8))
    return grams


def cast_of(instruction: str) -> List[str]:
    m = re.search(r"^CAST: (.*)$", instruction, flags=re.MULTILINE)
    if not m or m.group(1).startswith("("):
        return []
    return [c.strip() for c in m.group(1).split(",")]


def load_model(base: Path, adapter: Optional[Path]):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    tok = AutoTokenizer.from_pretrained(str(base))
    model = AutoModelForCausalLM.from_pretrained(
        str(base),
        quantization_config=BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.bfloat16,
        ),
        device_map="cuda",
    )
    if adapter:
        from peft import PeftModel
        if not adapter.exists():
            raise FileNotFoundError(f"Adapter not found: {adapter}")
        model = PeftModel.from_pretrained(model, str(adapter))
    model.eval()
    return model, tok


def generate(model, tok, prompt: str, max_new_tokens: int, seed: int) -> str:
    import torch

    torch.manual_seed(seed)
    inputs = tok(prompt, return_tensors="pt").to(model.device)
    with torch.no_grad():
        out = model.generate(
            **inputs, max_new_tokens=max_new_tokens, do_sample=True, temperature=0.8, top_p=0.92,
            repetition_penalty=1.08, pad_token_id=tok.eos_token_id,
        )
    return tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()


def score(text: str, cast: List[str], target_words: int, train_grams: Set[int]) -> Dict[str, object]:
    bible = StoryBible(title="", premise="", setting="", timeline="")
    for name in cast:
        bible.add_character(CharacterSpec(name=name, archetype="", voice_cadence="", core_vulnerability=""))
    grounding = EntityGroundingGate().check(text, bible)
    words = WORD_RE.findall(text.lower())
    g4 = ngrams(words, 4)
    g8 = ngrams(words, 8)
    return {
        "clean_ending": BeatBoundaryValidator().validate(text).is_valid,
        "invented_names": grounding.ungrounded_names,
        "source_leaks": grounding.source_leaks,
        "repeated_4grams": round(1 - len(set(g4)) / len(g4), 3) if g4 else 0.0,
        "copied_8grams": round(sum(hash(g) in train_grams for g in g8) / len(g8), 3) if g8 else 0.0,
        "length_ratio": round(len(text.split()) / max(1, target_words), 2),
    }


def summarise(rows: List[Dict[str, object]]) -> Dict[str, object]:
    n = max(1, len(rows))
    return {
        "samples": len(rows),
        "clean_ending_rate": round(sum(r["clean_ending"] for r in rows) / n, 3),
        "samples_with_invented_names": sum(1 for r in rows if r["invented_names"]),
        "samples_with_source_leaks": sum(1 for r in rows if r["source_leaks"]),
        "mean_repeated_4grams": round(sum(r["repeated_4grams"] for r in rows) / n, 3),
        "mean_copied_8grams": round(sum(r["copied_8grams"] for r in rows) / n, 3),
        "mean_length_ratio": round(sum(r["length_ratio"] for r in rows) / n, 2),
    }


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", type=Path, default=ROOT / "models" / "Qwen2.5-1.5B-Instruct")
    ap.add_argument("--adapter", type=Path, default=None)
    ap.add_argument("--data", type=Path, default=ROOT / "datasets" / "story_sft")
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--out-dir", type=Path, default=ROOT / "reports" / "story_model_eval")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)

    test = [json.loads(line) for line in open(args.data / "test.jsonl", encoding="utf-8") if line.strip()]
    step = max(1, len(test) // args.n)
    test = test[::step][: args.n]
    train_grams = training_8grams(args.data / "train.jsonl")

    label = args.adapter.name if args.adapter else "base"
    model, tok = load_model(args.base, args.adapter)

    rows, samples = [], []
    for i, ex in enumerate(test, 1):
        target = int(re.search(r"about (\d+) words", ex["instruction"]).group(1))
        prompt = split_chatml_prompt_completion(ex)["prompt"]
        text = generate(model, tok, prompt, max_new_tokens=int(target * 1.8), seed=args.seed + i)
        metrics = score(text, cast_of(ex["instruction"]), target, train_grams)
        rows.append(metrics)
        samples.append({"id": ex["id"], "prompt": ex["instruction"], "generated": text,
                        "reference": ex["output"], "metrics": metrics})
        print(f"  {i}/{len(test)} {ex['id']} {metrics}")

    summary = summarise(rows)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / f"{label}.json").write_text(
        json.dumps({"model": label, "summary": summary, "samples": samples}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    with open(args.out_dir / f"{label}_samples.md", "w", encoding="utf-8") as f:
        f.write(f"# Story model samples: {label}\n\n```\n{json.dumps(summary, indent=2)}\n```\n\n")
        for s in samples:
            f.write(f"## {s['id']}\n\n**Prompt**\n\n```\n{s['prompt']}\n```\n\n**Generated**\n\n{s['generated']}\n\n"
                    f"**Original passage (reference)**\n\n{s['reference']}\n\n**Metrics:** `{s['metrics']}`\n\n---\n\n")
    print(json.dumps(summary, indent=2))
    print(f"Samples written to {args.out_dir / (label + '_samples.md')}")


if __name__ == "__main__":
    main()
