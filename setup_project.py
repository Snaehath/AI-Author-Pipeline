"""
AI Author Studio Project Initialization & Book Downloader Script.

Automatically sets up directory structures, downloads public-domain classic comedy books
from Project Gutenberg, runs ingestion/anonymization pipelines, and synthesizes datasets
so anyone can replicate this project with 1 command.
"""

import urllib.request
from pathlib import Path
import sys

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
for _p in (PROJECT_ROOT, PROJECT_ROOT.parent):  # parent makes `import AI_Author` resolvable
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Setup")

# Public-domain Project Gutenberg comedy books: local name -> (ebook id, expected title prefix).
# Every id below was verified against the live "Title:" header. The expected title is checked
# on every run so a wrong id can never silently put a non-comedy text into the corpus again.
GUTENBERG_BOOKS = {
    "right_ho": (10554, "Right Ho, Jeeves"),
    "my_man_jeeves": (8164, "My man Jeeves"),
    "three_men_in_a_boat": (308, "Three men in a boat"),
    "three_men_on_the_bummel": (2183, "Three men on the bummel"),
    "idle_thoughts": (849, "The Idle Thoughts of an Idle Fellow"),
    "a_damsel_in_distress": (2233, "A Damsel in Distress"),
    "something_fresh": (2042, "Something New"),
    "psmith_in_the_city": (6753, "Psmith in the City"),
    "the_diary_of_a_nobody": (1026, "The Diary of a Nobody"),
    "jill_the_reckless": (20533, "Jill the Reckless"),
    "love_among_the_chickens": (3829, "Love Among the Chickens"),
    "piccadilly_jim": (2005, "Piccadilly Jim"),
    "the_adventures_of_sally": (7464, "The Adventures of Sally"),
    "the_clicking_of_cuthbert": (7028, "The Clicking of Cuthbert"),
    "the_little_nugget": (6683, "The Little Nugget"),
    "the_man_upstairs": (6768, "The Man Upstairs"),
    "uneasy_money": (6684, "Uneasy Money"),
}


def gutenberg_url(ebook_id: int) -> str:
    return f"https://www.gutenberg.org/cache/epub/{ebook_id}/pg{ebook_id}.txt"


def read_gutenberg_title(text: str) -> str:
    for line in text.splitlines()[:80]:
        if line.lower().startswith("title:"):
            return line.split(":", 1)[1].strip()
    return ""


def title_matches(text: str, expected: str) -> bool:
    return read_gutenberg_title(text).lower().startswith(expected.lower())


def setup_workspace():
    """Initializes directory structure and downloads Gutenberg comedy books."""
    logger.info("==================================================")
    logger.info("Starting AI Author Studio Automated Project Setup...")
    logger.info("==================================================")

    # 1. Create required workspace directories
    dirs = [
        PROJECT_ROOT / "books",
        PROJECT_ROOT / "datasets",
        PROJECT_ROOT / "models",
        PROJECT_ROOT / "outputs",
        PROJECT_ROOT / "config",
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
        logger.info(f"✓ Directory ready: '{d.relative_to(PROJECT_ROOT)}'")

    # 2. Download Public Domain Books
    logger.info("\n--- Downloading Public Domain Comedy Books from Project Gutenberg ---")
    books_dir = PROJECT_ROOT / "books"
    downloaded_count = 0

    for book_id, (ebook_id, expected_title) in GUTENBERG_BOOKS.items():
        dest_path = books_dir / f"{book_id}.txt"
        if dest_path.exists():
            existing = dest_path.read_text(encoding="utf-8", errors="replace")
            if title_matches(existing, expected_title):
                logger.info(f"  • Found verified book: '{book_id}.txt'")
                downloaded_count += 1
                continue
            logger.error(
                f"  ! '{book_id}.txt' is actually '{read_gutenberg_title(existing)}', "
                f"expected '{expected_title}'. Re-downloading."
            )

        try:
            logger.info(f"  • Downloading '{book_id}' (Gutenberg #{ebook_id})...")
            req = urllib.request.Request(gutenberg_url(ebook_id), headers={"User-Agent": "AI-Author-Setup/1.0"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
            text = data.decode("utf-8", errors="replace")
            if not title_matches(text, expected_title):
                logger.error(
                    f"  ! Gutenberg #{ebook_id} is '{read_gutenberg_title(text)}', expected "
                    f"'{expected_title}'. Not saved."
                )
                continue
            dest_path.write_bytes(data)
            logger.info(f"  ✓ Saved '{book_id}.txt'")
            downloaded_count += 1
        except Exception as e:
            logger.warning(f"  ! Could not download '{book_id}': {e}")

    logger.info(f"\n✓ Downloaded/Verified {downloaded_count} Public Domain Comedy Books.")

    # 3. Download Base Model Weights from HuggingFace
    logger.info("\n--- Downloading Base Model Weights (Qwen2.5-1.5B-Instruct) from HuggingFace ---")
    model_dir = PROJECT_ROOT / "models" / "Qwen2.5-1.5B-Instruct"
    if model_dir.exists() and (model_dir / "config.json").exists():
        logger.info("  ✓ Base model 'Qwen2.5-1.5B-Instruct' already exists locally.")
    else:
        try:
            logger.info("  • Downloading 'Qwen/Qwen2.5-1.5B-Instruct' from HuggingFace...")
            from huggingface_hub import snapshot_download
            snapshot_download(
                repo_id="Qwen/Qwen2.5-1.5B-Instruct",
                local_dir=str(model_dir),
                local_dir_use_symlinks=False,
            )
            logger.info("  ✓ Downloaded base model weights to 'models/Qwen2.5-1.5B-Instruct'.")
        except Exception as e:
            logger.warning(f"  ! HuggingFace download note: {e}")
            logger.info("    You can also download via: huggingface-cli download Qwen/Qwen2.5-1.5B-Instruct --local-dir models/Qwen2.5-1.5B-Instruct")

    # 4. Synthesize DPO Preference Dataset
    logger.info("\n--- Synthesizing DPO Comedic Preference Alignment Dataset ---")
    try:
        from AI_Author.dataset_generator.dpo_synthesizer import DPOComedicSynthesizer
        synthesizer = DPOComedicSynthesizer()
        saved_dpo = synthesizer.save_dpo_dataset()
        logger.info(f"✓ Saved DPO Dataset to: '{saved_dpo.relative_to(PROJECT_ROOT)}'")
    except Exception as e:
        logger.warning(f"! DPO Dataset synthesis note: {e}")

    logger.info("\n==================================================")
    logger.info("✓ AI Author Studio Setup Complete!")
    logger.info("==================================================")
    logger.info("To train models and generate novels, run:")
    logger.info("  python -m pytest tests/")
    logger.info("  python run_pipeline.py --help")
    logger.info("==================================================")


if __name__ == "__main__":
    setup_workspace()
