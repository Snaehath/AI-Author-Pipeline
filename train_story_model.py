"""
Train the comic story writer (QLoRA on Qwen2.5-1.5B-Instruct).

    python train_story_model.py                                   # uses config/train_story_config.json
    python train_story_model.py --config path/to/other_config.json

Full instructions: docs/STORY_MODEL_TRAINING.md
"""

import sys
from pathlib import Path

try:
    # On some Windows installs pyarrow must load before transformers, or imports fail with WinError 6714.
    import pyarrow  # noqa: F401
except (OSError, ImportError):
    sys.modules["pyarrow"] = None

ROOT = Path(__file__).resolve().parent
for _p in (ROOT, ROOT.parent):  # parent makes `import AI_Author` resolvable
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))


def main(argv=None) -> None:
    import argparse
    import json

    from AI_Author.pipeline.trainer.train_pipeline import TrainingPipeline

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", type=Path, default=ROOT / "config" / "train_story_config.json")
    args = ap.parse_args(argv)
    result = TrainingPipeline(config_path=args.config.resolve()).run_training()
    print(json.dumps(result.to_dict(), indent=2))


if __name__ == "__main__":
    main()
