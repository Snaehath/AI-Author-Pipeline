# AI-Author-Pipeline

An end-to-end framework for training small language models (1.5B) into **creative comedy specialists** and orchestrating multi-chapter story generation with deterministic state continuity compilers, pre-prose contracts, and compiler-guided Best-of-N search.

---

## Using AI Author

AI Author turns a one-paragraph premise into a planned comic novel, then writes it chapter by chapter
with a local model, using cast locks, grounding checks, a chapter critic and targeted revision.

```bash
pip install -e .                 # the `ai-author` command; add [train] for fine-tuning, [gguf] for llama.cpp
ollama pull <model>              # any Ollama model; set it in config/author.yaml
ai-author doctor                 # check Ollama, models, GPU and data
```

The workflow:

```bash
# 1. Plan: premise -> stories/<title>.yaml (cast, theme, chapters, scenes, comic beats)
ai-author plan "A pompous mayor enters his wife's sourdough starter in a national science fair..." --chapters 6

# 2. Read and edit the YAML (it is the story; change anything), then validate it
ai-author check stories/the_sourdough_affair.yaml
ai-author outline stories/the_sourdough_affair.yaml --detail

# 3. Write. Finished chapters are kept, so re-running continues where it stopped.
ai-author write stories/the_sourdough_affair.yaml --chapters 1-3
ai-author write stories/the_sourdough_affair.yaml --chapters 2 --force     # redo one chapter

# 4. Export
ai-author export runs/the_sourdough_affair --format docx pdf
```

`ai-author example` saves the built-in example novel (*The Hampshire Horticultural Conspiracy*) to
`stories/hampshire_marrow.yaml`. The story-file format is documented at the top of
[pipeline/authoring/story_spec.py](pipeline/authoring/story_spec.py).

**Settings** (`config/author.yaml`): the writer backend (`ollama`, `gguf` or a trained LoRA `adapter`), the
model name, the planner model, and default chapter, scene and beat counts. Flags override the file:
`ai-author write story.yaml --backend adapter --model models/comedy_story_adapter`.

**Training your own comic writer**: `ai-author train` and `ai-author eval`. See
[docs/STORY_MODEL_TRAINING.md](docs/STORY_MODEL_TRAINING.md).

| Command | What it does |
| --- | --- |
| `doctor` | Checks Ollama, the configured models, the GPU, the base model and the training data |
| `plan PREMISE` | Plans a story (concept, then chapter arc, then scenes and beats per chapter) and saves YAML |
| `check FILE` | Validates a story file: cast consistency, speakers, mechanisms, numbering, chapter length |
| `outline FILE` | Prints the chapter outline (`--detail` adds scenes and beats) |
| `write FILE` | Writes chapters into `runs/<story>/` (resumable; `--force` rewrites) |
| `export RUN` | Exports `manuscript.md` to DOCX and/or PDF |
| `train` / `eval` | Fine-tunes the comic writer and scores it on a held-out book |

The rest of this README documents the research phases behind the engine.

---

## Overview: The Three Pillars

Generating long-form creative fiction with small language models (e.g. 1.5B parameters) frequently suffers from two competing failure modes: **continuity collapse** (hallucinated locations, epistemic leaks, object teleportation) and **prose superficiality** (imitating period vocabulary rather than understanding comedic craft).

This repository solves both through three cleanly decoupled architectural pillars:

```text
                    ┌─────────────────────────┐
                    │  1.5B BASE LANGUAGE LM  │
                    └────────────┬────────────┘
                                 │
                     Learns comedic machinery
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│ 1. COMEDY CRAFT SPECIALIST (SFT + DPO)                          │
│    • Learns how to CREATE COMEDY (Mechanisms & Structural Beats)│
│    • 10 Comedic Mechanisms decoupled from surface slang         │
│    • Contrast-purity validated DPO for comedic restraint/subtext│
│    • GENERATE_FROM_STRUCTURE for transferable original comedy   │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│ 2. STATE ENGINE & CONTINUITY COMPILER                           │
│    • Enforces that the model CANNOT BREAK THE STORY             │
│    • Pure state transition: State_n + Contract + CandidateDiff  │
│    • Spatial, possession, vitality, and epistemic invariants    │
│    • Atomic checkpoint manifests with rollback/replay           │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│ 3. COMPILER-GUIDED BEST-OF-N SEARCH                             │
│    • Finds the STRONGEST VALID ATTEMPT                          │
│    • 3-Stage Gating Hierarchy: World -> Contract -> Quality/E(c)│
│    • Contract-Relevance State Efficiency Metric E(c)            │
│    • Dominant-pattern targeted repair                           │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
                          CANONICAL STORY
```

1. **Training** makes the model better at **creating comedy**.
2. **The Compiler** makes the model better at **not breaking the story**.
3. **Best-of-N Search** makes the system better at **finding the strongest valid attempt**.

---

## Empirical Verification: Experiment 001

In a controlled ablation across 20 multi-constraint benchmark scenes testing movement, inventory transfer, and character interaction:

| Metric | System A (Baseline 1.5B) | System B (Stateful Compiler) | System C (Compiler BoN) | Delta (C vs A) |
| :--- | :---: | :---: | :---: | :---: |
| **Valid Scene Rate (VSR)** | **20.0%** (4/20) | **75.0%** (15/20) | **80.0%** (16/20) | **+60.0%** |
| **Cumulative Anomaly Violations (CAV)** | **10.15** | **6.69** | **2.02** | **-80.1%** |
| **Contract Fulfillment Rate** | 63.3% | 76.7% | **83.3%** | **+20.0%** |
| **Epistemic Leaks** | 1 detected | 0 | **0** | **100% eliminated** |

---

## Phase 3 — Comedy Craft Framework & Human Calibration

Rather than training the 1.5B model to mimic surface slang (*"By Jove!"*, *"old chap"*), Phase 3 extracts transferable **comedic principles** from classic British comic fiction / social farce (Wodehouse, Jerome, Grossmith).

### 1. Four-Tier Unified Record Schema
Every annotation is irrevocably bound to its original unabridged source passage:
$$\text{SOURCE} \longrightarrow \text{FACTS} \longrightarrow \text{CRAFT} \longrightarrow \text{OPERATIONS / DPO}$$

- **Source:** Source book, chapter index, unique source ID, and raw text.
- **Objective Facts:** Speaking characters, honorifics, vocatives, locations, physical objects, dialogue ratio, and turn counts.
- **Craft Annotation:** Primary and secondary mechanisms, 4-stage structural arc (Setup $\to$ Escalation $\to$ Reversal $\to$ Payoff), tone, and isolated surface slang features.
- **Craft Operations & DPO:**
  - `IDENTIFY_MECHANISM`: Identifies dominant comic mechanism and supporting dynamics.
  - `EXTRACT_STRUCTURE`: Deconstructs 4-beat comedic structure.
  - `REWRITE_RESTRAINT`: Rewrites scene with deadpan restraint, stripping over-explanation.
  - **Controlled Contrast DPO Pairs:** Audited by `ContrastPurityValidator` (requiring $\ge 0.85$ purity and verified preference strength).

### 2. Comedic Mechanism Taxonomy
1. `MISUNDERSTANDING`: Two characters operate under incompatible premises.
2. `STATUS_REVERSAL`: Sudden shift in social superiority or competence (e.g. valet over master).
3. `ESCALATION`: Compounding complications from a simple initial issue.
4. `DEADPAN_REACTION`: Emotional under-reaction or stoic understatement during catastrophe.
5. `SOCIAL_EMBARRASSMENT`: Desperate attempts to maintain decorum or hide awkward truths.
6. `VERBAL_WIT`: Subtextual barbs, irony, register collision, and semantic incongruity.
7. `DRAMATIC_IRONY`: The reader possesses critical knowledge concealed from characters.
8. `DIALOGUE_SUBTEXT`: Saying polite trivialities while intensely negotiating conflict.
9. `CALLBACK`: Reintroducing an earlier throwaway detail with compounded payoff.
10. `PHYSICAL_COMPLICATION`: Farce elements, timing obstacles, and physical entanglements.

---

## Phase 3C Completed Architecture & Stratification

Following the 50-record human calibration audit (which revealed a 26% primary agreement baseline, 40% non-comic rejection rate, and 6 cross-edition duplicates), the dataset pipeline has been upgraded with four hard architectural stages:

```text
                    RAW CORPUS
                        │
                        ▼
              ┌──────────────────┐
              │ TEXT NORMALIZER  │
              └────────┬─────────┘
                       ▼
              ┌──────────────────┐
              │ DEDUPLICATOR     │
              │ exact + near     │
              └────────┬─────────┘
                       │
                 duplicate?
                  ┌────┴────┐
                 YES        NO
                  │          │
               REJECT        ▼
                     ┌─────────────────┐
                     │ COMEDY GATE     │
                     └───────┬─────────┘
                             │
                   ┌─────────┼─────────┐
                   ▼         ▼         ▼
                  NO      PARTIAL     YES
                   │         │         │
                REJECT     REVIEW      ▼
                                      │
                            ┌─────────▼─────────┐
                            │ MECHANISM DETECTOR│
                            └─────────┬─────────┘
                                      ▼
                            ┌───────────────────┐
                            │ STRATIFICATION    │
                            └─────────┬─────────┘
                                      │
                         ┌────────────┴────────────┐
                         ▼                         ▼
                  PURE_MECHANISM             COMPOSITE_CRAFT
                         │                         │
                         ▼                         ▼
                  FOUNDATION SFT              ADVANCED SFT
                                                   │
                                                   │
                         ┌─────────────────────────┘
                         ▼
                GENERATE_FROM_STRUCTURE
                         │
                         ▼
                  HELD-OUT EVAL
```

### Key Architectural Rules in Phase 3C
1. **Deduplication Precedes Classification:** Normalized SHA-256 and near-duplicate Jaccard indexing run directly on text (not source IDs) to eliminate cross-edition identical or near-identical passages.
2. **Hard Multi-Signal Comedy Gate:** Calculates $\text{COMEDIC\_SIGNAL} + \text{CHARACTER\_INTERACTION} + \text{COMIC\_STAKES} + \text{TONAL\_COMPATIBILITY} - \text{SERIOUS\_DRAMA\_SIGNAL}$. Excludes dramatic tension, murder/horror accusations, and academic citations.
3. **Strict `PARTIAL` Routing:** Ambiguous records evaluate to `PARTIAL` and route strictly to a human-review queue. They **never** enter automated SFT.
4. **Deliberately Unambiguous Foundation SFT:** Only pure, single-mechanism scenes with high confidence and distinct structural beats qualify for `FOUNDATION SFT`. Richer multi-mechanism dynamics are isolated into `ADVANCED SFT`.
5. **Permanent Regression Fixture:** The 50 calibrated examples are frozen into `tests/fixtures/comedy_craft_calibration_v1.json`, establishing a permanent regression benchmark against detector drift.

---

## Phase 3 Development Roadmap

```text
                         COMPLETE
                             │
                             ▼
┌──────────────────────────────────────────────┐
│ Phase 3A — Comedy Craft Dataset Generation   │
│ ✓ taxonomy & schemas                         │
│ ✓ factual & craft detectors                  │
│ ✓ structural extraction (4 beats)            │
│ ✓ contrast purity validator                  │
│ ✓ GENERATE_FROM_STRUCTURE operation          │
│ ✓ 50-example stratified sample               │
└──────────────────────┬───────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────┐
│ Phase 3B — Human Calibration Infrastructure  │
│ ✓ multidimensional rubric                    │
│ ✓ literary quality vs training value         │
│ ✓ mechanism confidence scoring               │
│ ✓ disagreement taxonomy                      │
│ ✓ calibration sheet & audit tooling          │
└──────────────────────┬───────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────┐
│ Phase 3C — Empirical Pipeline Upgrades       │
│ ✓ normalized text deduplication              │
│ ✓ hard multi-signal eligibility gate         │
│ ✓ refined detector disambiguation            │
│ ✓ 3-tier stratification (Foundation/Adv/Eval)│
│ ✓ permanent calibration regression fixture   │
│                                              │
│             ← CURRENT STATE                  │
└──────────────────────┬───────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────┐
│ Phase 3D — Full Corpus Expansion             │
│ ~1,000–2,000 high-quality craft records      │
└──────────────────────┬───────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────┐
│ Phase 4 — Comedy Specialist Training         │
│ SFT → structure benchmark → DPO              │
└──────────────────────────────────────────────┘
```

> **Important Constraint:** Do **NOT** start SFT or DPO training yet. The dataset pipeline upgrades ensure high purity in `FOUNDATION SFT` and `ADVANCED SFT`. The next phase (3D) expands the corpus with these gates before initiating model training.

---

## Human Calibration Gate (Recommended Gate Before Phase 4)

The 50 stratified inspection examples in `datasets/comedy_craft_sample_50.json` are audited using [`reports/comedy_craft_calibration_sheet.md`](reports/comedy_craft_calibration_sheet.md) or [`reports/comedy_craft_calibration_sheet.json`](reports/comedy_craft_calibration_sheet.json).

### 1. Ten Post-Annotation Calibration Metrics
Following human annotation of the 50 calibration examples, calculate:
1. **Primary mechanism agreement**
2. **Secondary mechanism agreement**
3. **Setup agreement**
4. **Escalation agreement**
5. **Reversal agreement**
6. **Payoff agreement**
7. **Mean literary quality**
8. **Mean training value**
9. **Mean mechanism confidence**
10. **Disagreement-category distribution**

### 2. Calibration Decision Tree
A data-driven decision tree guides post-audit actions:

```text
                 50 human audits
                       │
                       ▼
             Is mechanism agreement
                  sufficiently high?
                 /                  \
               YES                  NO
                │                    │
                │              inspect disagreements
                │                    │
                │          ┌─────────┴─────────┐
                │          ▼                   ▼
                │    detector problem     taxonomy problem
                │          │                   │
                │       fix detector       revise taxonomy
                │
                ▼
       Is training value high?
             /          \
           YES          NO
            │            │
            ▼            ▼
       retain example   reject/downweight
            │
            ▼
     Expand dataset (~1,000–2,000)
```

### 3. Multi-Field Human Audit Record Schema
The human audit does not collapse into a simplistic boolean `approved: true/false`. It captures structured multidimensional judgment:

```json
{
  "human_verdict": "AGREE",
  "human_primary_mechanism": "MISUNDERSTANDING",
  "human_secondary_mechanisms": [
    "ESCALATION",
    "DEADPAN_REACTION"
  ],
  "human_literary_quality": 9,
  "human_training_value": 10,
  "human_mechanism_confidence": 9,
  "disagreement_category": null
}
```

### 4. Weighted Training Example Policy
This schema enables **weighted training examples** rather than treating every passage identically:

- **Training value 9–10 + confidence 9–10:** Strongest SFT examples (high sample weight).
- **Training value 7–8:** Normal SFT examples (standard weight).
- **Training value 5–6:** Potentially downweighted in SFT curriculum.
- **Training value < 5:** Excluded from training set.
- **Mechanism confidence < 5:** Excluded from comedic mechanism supervision.

*(These thresholds represent initial calibration policy and will be calibrated by the 50-example audit).*

---

## Held-Out Evaluation Benchmark (`GENERATE_FROM_STRUCTURE`)

The `GENERATE_FROM_STRUCTURE` operation is designed as a **held-out evaluation set**, not merely another training task:

```text
TRAIN
─────────────────────────────
Source passage
      ↓
Facts
      ↓
Comic mechanism
      ↓
Structural beats
      ↓
SFT / DPO


TEST (Held-Out Benchmark)
─────────────────────────────
Abstract structure
      ↓
      1.5B
      ↓
NEW characters
NEW setting
NEW situation
      ↓
Original comedy
```

> **Critical Evaluation Invariant:** Never expose the test structures verbatim during SFT. Holding out evaluation structures ensures we verify whether the 1.5B model has acquired transferable comedic machinery rather than memorized structural templates.

---

## Quickstart

### Installation

```bash
git clone https://github.com/Snaehath/AI-Author-Pipeline.git
cd AI-Author-Pipeline
pip install -e ".[train,dev]"      # or: pip install -r requirements.txt
```

The package is imported as `AI_Author` whatever the checkout folder is called.

### Automated Workspace Setup

Download Project Gutenberg reference books and base model weights (`Qwen2.5-1.5B-Instruct`):

```powershell
python setup_project.py
```

### Run Tests

Run the full automated test suite (state engine, invariants, compiler, search, deduplication, comedy craft gate, entity grounding, and calibration regression benchmark):

```powershell
python -m pytest tests/
```

### Build & Stratify Comedy Craft Dataset

```powershell
# Extract stratified dataset and export Foundation SFT, Advanced SFT, and Eval Benchmark
python -m dataset_generator.build_comedy_dataset --sample-size 50 --export-dir datasets/

# Generated artifact files:
# - datasets/comedy_craft_foundation_sft.jsonl  (PURE_MECHANISM only)
# - datasets/comedy_craft_advanced_sft.jsonl    (COMPOSITE_CRAFT)
# - datasets/comedy_craft_eval_benchmark.jsonl  (GENERATE_FROM_STRUCTURE)

# Generate human calibration review sheet and JSON audit template
python -m dataset_generator.annotation_calibration_report

# Calculate 10 agreement & quality metrics from completed human audit
python -m dataset_generator.annotation_calibration_report --audit-file reports/comedy_craft_calibration_sheet.json
```

### Write a Novel

See [Using AI Author](#using-ai-author) above. The research-phase runners (Experiment 001, Phases 5-8)
are kept for reference in `archive/experiments/` and are no longer maintained.

---

## Repository Structure

```
├── cli.py              # `ai-author` command (plan, check, outline, write, export, train, eval, doctor)
├── config/author.yaml  # Writer/planner backend and model settings
├── stories/            # Story files (YAML); hampshire_marrow.yaml is the built-in example
├── runs/               # Written manuscripts, one folder per story (git-ignored)
├── pipeline/authoring/ # Story spec, planner, novel writer, beat generator, critic, revisers
├── archive/            # Retired research-phase experiment runners
├── story_engine/       # Stateful narrative engine & Narrative Type System
│   ├── state/          # Pure WorldState snapshots, characters, objects, spatial graph, checkpoints
│   ├── epistemic/      # Ground truth, character knowledge isolation, reader knowledge
│   ├── events/         # Atomic StoryEvents, StateDelta, immutable EventLedger
│   ├── contracts/      # SceneContract schemas & Narrative Invariant predicates
│   ├── context/        # Knapsack ContextBudgeter enforcing epistemic isolation
│   └── scene_runner.py # Stateful scene execution orchestrator
├── compiler/           # Continuity compiler, symbolic invariant checker, event extractor, repair engine
├── dataset_generator/  # Comedy craft pipeline, factual analyzer, craft annotator, contrast purity, calibration
├── experiments/        # Controlled ablation harness (Experiment 001: Baseline vs Stateful vs BoN)
├── trainer/            # QLoRA fine-tuning & DPO alignment scripts
├── inference/          # Blueprint planner, Story Bible DB, Fiction RAG, Best-of-N selector
├── evaluator/          # Stylometric evaluation suite & composite reward model
├── utils/              # Token sanitizer & manuscript exporter (.docx, .pdf)
├── docs/               # Technical documentation (comedy_craft_taxonomy.md)
├── reports/            # Audit reports & human calibration sheets
├── tests/              # Pytest test suite
├── setup_project.py    # Automated book downloader & workspace setup
└── requirements.txt    # Python dependencies
```

