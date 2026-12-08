# Training the comic story writer

Goal: fine-tune Qwen2.5-1.5B-Instruct (QLoRA, fits a 4 GB GPU) to continue a story in
joke-dense comic prose, using only the characters it is given.

## What the dataset teaches

Each example is one task: given **STORY SO FAR** (up to 220 words), a **CAST** list and,
optionally, **WHAT HAPPENS NEXT** (a one-line brief), write the next 250-450 words and end
on a complete sentence. The loss is computed on the story text only, not on the prompt.

Source: 17 public-domain comic novels from Project Gutenberg (Wodehouse, Jerome K. Jerome,
the Grossmiths), about 1.25M words in total.

To stop the model memorising those books:

- **Every character is renamed in every example**, using fresh name pools that respect
  gender and surname position. The model can't learn "Jeeves" or "Bertie". It learns to
  use whichever names the CAST gives it.
- **The splits don't leak.** *The Clicking of Cuthbert* is never trained on; it is the TEST
  book. VAL is about 6% of the chapters from the other books, chosen by hash.
- **Exact duplicates are removed, and every example ends on a complete sentence**, so the
  model learns to stop cleanly.

Current build: train 3230 / val 212 / test 154 examples. Prompt plus answer is about 705
tokens on average and never more than 1024.

## Steps

All commands run from the repo root.

```bash
# 1. Download and verify the 17 books (re-downloads any file whose title doesn't match)
python setup_project.py

# 2. Build the dataset -> datasets/story_sft/{train,val,test}.jsonl + manifest.json
python -m dataset_generator.build_story_sft

# 3. (optional, about 6 h on the GPU) Add "what happens next" briefs using a local Ollama model.
#    This lets you steer the plot at inference time. It is resumable: Ctrl-C and rerun.
python -m dataset_generator.label_story_briefs
python -m dataset_generator.build_story_sft --briefs datasets/story_sft/briefs.jsonl
#    (30% of examples keep no brief, so the model also works without one.)

# 4. Free the GPU. Ollama and training can't share 4 GB.
curl http://localhost:11434/api/generate -d "{\"model\":\"qwen3.5:4b\",\"keep_alive\":0}"

# 5. Baseline: score the untrained model on the held-out book
python evaluate_story_model.py --n 30

# 6. Train (about 4-5 h on an RTX 3050 4 GB; peak about 3.2 GB VRAM)
python train_story_model.py
#    A checkpoint is saved every 50 steps in models/comedy_story_adapter/checkpoint-*.
#    To resume after an interruption, add
#      "resume_from_checkpoint": "models/comedy_story_adapter/checkpoint-150"
#    to config/train_story_config.json and rerun.

# 7. Evaluate the trained adapter on the same prompts and compare
python evaluate_story_model.py --n 30 --adapter models/comedy_story_adapter
```

`evaluate_story_model.py` writes `reports/story_model_eval/<model>.json` and
`<model>_samples.md`. It measures:

| metric | what a good result looks like |
| --- | --- |
| clean_ending_rate | ≥ 0.9 |
| samples_with_invented_names | 0 (no people outside the CAST) |
| samples_with_source_leaks | 0 (no Jeeves, Psmith, etc.) |
| mean_repeated_4grams | < 0.03 (no loops) |
| mean_copied_8grams | < 0.02 (not reciting the training books) |
| mean_length_ratio | 0.8-1.3 |

**Nothing measures humour automatically.** Read the samples files. For a fair test, shuffle
the base and adapter outputs, hide which model wrote each one, and score them 1-5 on "made
me smile". If the adapter doesn't clearly win, see "If results are weak" below.

## Watching training

`models/comedy_story_adapter/training_metrics.json` contains the full `log_history`.
For orientation, the 3-step smoke test started at eval_loss ≈ 3.1.

- If eval_loss stops falling while train_loss keeps dropping, the model is overfitting. Use
  the checkpoint with the lowest eval_loss.
- If eval_loss rises after epoch 1, keep the epoch-1 checkpoint or set `num_train_epochs: 1`.

## Writing chapters with the pipeline (any writer model)

You don't need to train anything to write chapters. `ai-author write` runs the full authoring
pipeline on any story file with any of three writers:

```bash
ai-author write stories/my_story.yaml --chapters 1                       # writer from config/author.yaml
ai-author write stories/my_story.yaml --backend gguf --model D:/models/gemma-3-4b-null-space-abliterated-writer-q4_k_m.gguf
ai-author write stories/my_story.yaml --backend adapter --model models/comedy_story_adapter   # your trained model
```

Output goes to `runs/<story>/`: `chapters/`, `manuscript.md` and `run_report.json` (words per
chapter, critic scores, grounding stats). See the README's "Using AI Author" section for
planning a new story with `ai-author plan`.

To compare your trained adapter with the base writer fairly, write the same chapters of the
same story file into two run folders (`--run runs/base` and `--run runs/adapter`) and read
them blind.

Or use the adapter directly in code:

```python
BeatGenerator(adapter_path="models/comedy_story_adapter")
```

`BeatGenerator` already contains the hallucination guards: the cast lock, the entity
grounding gate with retry, and a boundary fix for clean endings. Fine-tuning improves the
voice. The guards keep the facts straight.

## If results are weak

1. **More comic data.** Add more public-domain humour to `GUTENBERG_BOOKS` in
   `setup_project.py`, for example Stephen Leacock, Saki, more Jerome, George Ade or Mark
   Twain's sketches, then rebuild. Variety beats volume: if every source sounds like
   Wodehouse, the model will sound like Wodehouse.
2. **Steerability.** Run step 3 (briefs) so you can direct each scene.
3. **Preference tuning (DPO).** Generate 2-4 continuations per prompt with the SFT adapter,
   have a human pick the funnier one, and train DPO on those real pairs. A few hundred
   honest pairs are worth more than thousands of synthetic ones. Don't train on copies of
   synthetic pairs.
4. **A bigger base model.** A 1.5B model can hold a voice for a few paragraphs, but it
   struggles to carry a plot across a chapter. The pipeline's planner, canon and continuity
   checks exist for exactly that reason. Keep them in the loop.

## Known limitations of the data

- Nicknames aren't linked to full names. "Gussie" and "Augustus" may be given different
  new names in the same example.
- A few source place names remain (for example "Brinkley" and "Wrykyn"). This is harmless,
  but you'll see them.
- The humour ratings from a 4B labeller barely discriminate (almost everything scores 4),
  so `--min-humor` filtering is weak.
