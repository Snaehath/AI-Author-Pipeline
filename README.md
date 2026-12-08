# AI Author

AI Author turns a one-paragraph premise into a planned comic novel and writes it chapter by chapter
with a local language model. It also contains the pipeline for fine-tuning a small model
(Qwen2.5-1.5B, QLoRA, 4 GB GPU) into a joke-dense comic prose writer.

How it keeps a small model on track:

- **A plan before prose.** The story is a YAML file: cast with distinct voices, theme, and
  chapter → scene → beat outline. Each beat names a comic mechanism and a concrete payoff.
- **Guards while writing.** Each beat is checked for invented or leaked character names (with a
  rewrite), cut-off endings, leaked drafting notes and screenplay-format dialogue. Catchphrases are
  rate-limited.
- **Review after writing.** A chapter critic flags clichés and purple prose, and a targeted
  reviser rewrites only the flagged passages. Live canon tracks props and facts that emerge.
- **Resumable runs.** Every chapter is saved with its state, so a crash costs at most one chapter.

## Install

```bash
git clone https://github.com/Snaehath/AI-Author-Pipeline.git
cd AI-Author-Pipeline
pip install -e .                 # the `ai-author` command (writing with Ollama)
pip install -e ".[train,dev]"    # + fine-tuning, evaluation, tests     ([gguf] adds llama.cpp)
```

Install [Ollama](https://ollama.com), pull a model, set it in `config/author.yaml`, then:

```bash
ai-author doctor                 # checks Ollama, models, GPU and data
```

## Write a novel

```bash
# 1. Plan: premise -> stories/<title>.yaml
ai-author plan "A pompous mayor enters his wife's sourdough starter in a national science fair..." --chapters 6

# 2. Read and edit the YAML (it is the story; change anything), then validate it
ai-author check stories/the_sourdough_affair.yaml
ai-author outline stories/the_sourdough_affair.yaml --detail

# 3. Write. Re-running continues where it stopped; --force rewrites chapters.
ai-author write stories/the_sourdough_affair.yaml --chapters 1-3

# 4. Export
ai-author export runs/the_sourdough_affair --format docx pdf
```

Try it without planning: `ai-author write stories/hampshire_marrow.yaml --chapters 1`.
The story-file format and the ten comic mechanisms are described in
[docs/STORY_FILES.md](docs/STORY_FILES.md).

| Command | What it does |
| --- | --- |
| `doctor` | Checks Ollama, the configured models, the GPU, the base model and the training data |
| `plan PREMISE` | Plans a story (concept and cast, chapter arc, then scenes and beats) and saves YAML |
| `check FILE` | Validates a story file: cast consistency, speakers, mechanisms, numbering, chapter length |
| `outline FILE` | Prints the chapter outline (`--detail` adds scenes and beats) |
| `write FILE` | Writes chapters into `runs/<story>/` (resumable; `--force` rewrites) |
| `export RUN` | Exports `manuscript.md` to DOCX and/or PDF |
| `example` | Copies the example story so you can edit it |
| `train` / `eval` | Fine-tunes the comic writer and scores it on a held-out book |

## Configuration

`config/author.yaml` (or `--config FILE`, or the `AI_AUTHOR_CONFIG` environment variable):

| Setting | Meaning |
| --- | --- |
| `writer.backend` | `ollama`, `gguf` (local llama.cpp file) or `adapter` (your fine-tuned LoRA) |
| `writer.model` | Ollama model name, GGUF path, or adapter folder |
| `planner.*` | Planning model and default chapter, scene, beat and cast counts |
| `paths.stories`, `paths.runs` | Where story files and manuscripts go |

Command-line flags override the file, for example
`ai-author write story.yaml --backend adapter --model models/comedy_story_adapter`.

## Train your own comic writer

```bash
python setup_project.py                          # downloads 17 verified public-domain comic novels + base model
python -m dataset_generator.build_story_sft      # leak-free continuation dataset, characters renamed per example
ai-author train                                  # QLoRA, about 4-5 h on an RTX 3050 4 GB
ai-author eval --adapter models/comedy_story_adapter
```

Full guide: [docs/STORY_MODEL_TRAINING.md](docs/STORY_MODEL_TRAINING.md).

## Project layout

```text
cli.py                    `ai-author` command
config/                   author.yaml (writer/planner), train_story_config.json (QLoRA)
stories/                  story files; hampshire_marrow.yaml is the example
pipeline/authoring/       story_spec (YAML plan), story_planner, novel_writer, chapter_orchestrator,
                          scene_composer, beat_generator, entity_grounding, chapter_critic, revisers
pipeline/inference/       writer backends: ollama_writer, gguf_writer, model_loader (LoRA)
pipeline/trainer/         QLoRA training pipeline
dataset_generator/        build_story_sft (training data), label_story_briefs (optional plot briefs)
utils/                    logger, DOCX/PDF exporter
setup_project.py          book and base-model download
train_story_model.py      training entry point (also `ai-author train`)
evaluate_story_model.py   held-out evaluation (also `ai-author eval`)
tests/                    pytest suite (python -m pytest)
```

Generated and downloaded data (`books/`, `datasets/`, `models/`, `runs/`, `reports/`) is git-ignored.

## History

This repository began as a research project: corpus analyzers, a stateful story engine and
continuity compiler, the comedy-craft dataset with human calibration, contrastive SFT experiments,
and the Phase 5-8 authoring benchmarks. That code was removed when the project became a product.
It is preserved at the git tag `research-archive-2026-12-08`
(`git checkout research-archive-2026-12-08`).
