"""
Phase 5A-2: Controlled Prose Transformation Benchmark (4-Condition Comparison).

Compares:
- Condition A: Original Defective Baseline
- Condition B: Single-Pass "Make Elegant" Reviser
- Condition C: Two-Pass + Behavioral Comic Restraint
- Condition D: Two-Pass + Neutral Grounded Realization (Ablation)

Measures:
- Prose Quality, Originality, Timing, Composite Score.
- Inflated Melodrama Clichés, Inflated Syntax, Random Drift instances.
- Fact Retention Rate (F_o in F_r).
- Unauthorized Semantic Addition Rate (USAR).
- Overcorrection Rate (OCR) on hard negatives.
"""

from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path
from typing import Dict, Any, List

# Path resolution
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))
if str(WORKSPACE_ROOT.parent) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT.parent))

from AI_Author.pipeline.authoring.beat_generator import BeatGenerator
from AI_Author.pipeline.authoring.comedy_auditor import ComedyAuditor
from AI_Author.pipeline.authoring.prose_auditor import ProseAuditor
from AI_Author.pipeline.authoring.transformation_benchmark import get_curated_12_paragraph_benchmark, BenchmarkItem
from AI_Author.pipeline.authoring.two_pass_transformer import TwoPassTransformer
from AI_Author.pipeline.authoring.semantic_preservation_checker import SemanticPreservationChecker
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Experiments.Phase5A2")


def render_single_pass_condition_b(generator: BeatGenerator, item: BenchmarkItem) -> str:
    """Condition B: Existing single-pass prompt asking the model to 'make prose elegant'."""
    sys_prompt = (
        "You are a master literary editor polishing a draft paragraph.\n"
        "Rewrite this paragraph to elevate prose elegance, rhythm, and literary style.\n"
        "Output ONLY the revised paragraph."
    )
    user_prompt = (
        f"Original paragraph:\n{item.original_text}\n\n"
        "Rewrite this paragraph now:"
    )
    raw = generator._generate(
        system_prompt=sys_prompt,
        user_prompt=user_prompt,
        max_new_tokens=160,
        temperature=0.68,
        top_p=0.9,
    ).strip()
    return raw.split("\n\n")[0].strip()


def run_phase_5a2():
    logger.info("============================================================")
    logger.info("Initializing Phase 5A-2: Controlled Prose Transformation Benchmark")
    logger.info("============================================================")

    benchmark = get_curated_12_paragraph_benchmark()
    logger.info(f"Loaded {len(benchmark)} benchmark items (9 defective, 3 hard negatives).")

    # Load models and evaluators
    generator = BeatGenerator()
    auditor = ComedyAuditor()
    prose_auditor = ProseAuditor()
    preservation_checker = SemanticPreservationChecker()
    transformer = TwoPassTransformer(
        generator=generator,
        preservation_checker=preservation_checker,
    )

    results_per_item = []

    # Aggregators for conditions A, B, C, D
    agg = {
        "A": {"prose": [], "orig": [], "timing": [], "comp": [], "cliches": 0, "inflated": 0, "drift": 0, "retention": [], "usar": [], "overcorrected": 0},
        "B": {"prose": [], "orig": [], "timing": [], "comp": [], "cliches": 0, "inflated": 0, "drift": 0, "retention": [], "usar": [], "overcorrected": 0},
        "C": {"prose": [], "orig": [], "timing": [], "comp": [], "cliches": 0, "inflated": 0, "drift": 0, "retention": [], "usar": [], "overcorrected": 0},
        "D": {"prose": [], "orig": [], "timing": [], "comp": [], "cliches": 0, "inflated": 0, "drift": 0, "retention": [], "usar": [], "overcorrected": 0},
    }

    t0_all = time.time()

    for idx, item in enumerate(benchmark, 1):
        logger.info(f"\n--- [{idx}/{len(benchmark)}] Processing: {item.item_id} ({item.defect_category}) ---")

        # 1. Condition A (Original)
        text_a = item.original_text
        audit_a = auditor.audit(text_a)
        rep_a = prose_auditor.audit_prose(text_a)
        pres_a = preservation_checker.audit_preservation(item.gold_facts, text_a)

        # 2. Condition B (Single-Pass "Make Elegant")
        t0_b = time.time()
        text_b = render_single_pass_condition_b(generator, item)
        time_b = round(time.time() - t0_b, 2)
        audit_b = auditor.audit(text_b)
        rep_b = prose_auditor.audit_prose(text_b)
        pres_b = preservation_checker.audit_preservation(item.gold_facts, text_b)
        overcorrected_b = not item.is_defective and text_b != item.original_text

        # 3. Conditions C & D (Two-Pass Pipeline)
        t0_cd = time.time()
        res_c, res_d = transformer.transform(
            item_id=item.item_id,
            paragraph=item.original_text,
            gold_facts=item.gold_facts,
            context_before=item.context_before,
            context_after=item.context_after,
            is_hard_negative=not item.is_defective,
        )
        time_cd = round(time.time() - t0_cd, 2)

        audit_c = auditor.audit(res_c.realized_prose)
        rep_c = prose_auditor.audit_prose(res_c.realized_prose)

        audit_d = auditor.audit(res_d.realized_prose)
        rep_d = prose_auditor.audit_prose(res_d.realized_prose)

        # Accumulate metrics
        for cond_key, aud, p_rep, p_pres, is_over in [
            ("A", audit_a, rep_a, pres_a, False),
            ("B", audit_b, rep_b, pres_b, overcorrected_b),
            ("C", audit_c, rep_c, res_c.preservation_report, res_c.is_overcorrected),
            ("D", audit_d, rep_d, res_d.preservation_report, res_d.is_overcorrected),
        ]:
            agg[cond_key]["prose"].append(aud.literary_scorecard.prose_quality)
            agg[cond_key]["orig"].append(aud.literary_scorecard.originality)
            agg[cond_key]["timing"].append(aud.literary_scorecard.comic_timing)
            agg[cond_key]["comp"].append(aud.literary_scorecard.overall_composite)
            agg[cond_key]["cliches"] += len(p_rep.high_confidence_cliches)
            agg[cond_key]["inflated"] += len(p_rep.inflated_syntax_instances)
            agg[cond_key]["drift"] += len(p_rep.random_drift_instances)
            agg[cond_key]["retention"].append(p_pres.fact_retention_rate)
            agg[cond_key]["usar"].append(p_pres.usar_pct)
            if is_over:
                agg[cond_key]["overcorrected"] += 1

        record = {
            "item_id": item.item_id,
            "defect_category": item.defect_category,
            "is_defective": item.is_defective,
            "condition_A_original": text_a,
            "condition_B_single_pass": text_b,
            "condition_C_two_pass_comic": res_c.realized_prose,
            "condition_D_two_pass_neutral": res_d.realized_prose,
            "scores": {
                "A": audit_a.literary_scorecard.overall_composite,
                "B": audit_b.literary_scorecard.overall_composite,
                "C": audit_c.literary_scorecard.overall_composite,
                "D": audit_d.literary_scorecard.overall_composite,
            },
        }
        results_per_item.append(record)

        logger.info(
            f"[OK] {item.item_id} Complete. Scores: A={record['scores']['A']} | "
            f"B={record['scores']['B']} | C={record['scores']['C']} | D={record['scores']['D']}"
        )

    total_time = round(time.time() - t0_all, 2)
    n = len(benchmark)
    hard_neg_count = sum(1 for b in benchmark if not b.is_defective)

    # Compute summary scoreboard
    scoreboard = {}
    for c in ["A", "B", "C", "D"]:
        scoreboard[c] = {
            "mean_prose_quality": round(sum(agg[c]["prose"]) / n, 2),
            "mean_originality": round(sum(agg[c]["orig"]) / n, 2),
            "mean_comic_timing": round(sum(agg[c]["timing"]) / n, 2),
            "mean_composite_score": round(sum(agg[c]["comp"]) / n, 2),
            "total_cliches": agg[c]["cliches"],
            "total_inflated_syntax": agg[c]["inflated"],
            "total_random_drift": agg[c]["drift"],
            "mean_fact_retention_pct": round((sum(agg[c]["retention"]) / n) * 100.0, 1),
            "mean_usar_pct": round(sum(agg[c]["usar"]) / n, 1),
            "overcorrection_rate_pct": round((agg[c]["overcorrected"] / max(1, hard_neg_count)) * 100.0, 1),
        }

    # Save reports
    out_dir = WORKSPACE_ROOT / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)

    json_path = out_dir / "phase_5a2_manifest.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"scoreboard": scoreboard, "items": results_per_item, "total_time_seconds": total_time}, f, indent=2)

    report_md_path = out_dir / "phase_5a2_transformation_report.md"
    with open(report_md_path, "w", encoding="utf-8") as f:
        f.write("# Phase 5A-2 — Controlled Prose Transformation Report\n\n")
        f.write("## Executive Summary\n")
        f.write(
            "Phase 5A-2 evaluated whether decomposing prose transformation into Structured Semantic Extraction (Pass 1) "
            "followed by Behavioral Realization (Pass 2) eliminates inflated melodrama, preserves atomic facts, and "
            "prevents unauthorized semantic additions (USAR).\n\n"
        )
        f.write("### 4-Condition Scoreboard (N=12 paragraphs)\n\n")
        f.write("| Metric | Condition A (Original) | Condition B (Single-Pass) | Condition C (Two-Pass Comic) | Condition D (Two-Pass Neutral) |\n")
        f.write("| :--- | :---: | :---: | :---: | :---: |\n")

        metric_rows = [
            ("Mean Prose Quality (/10)", "mean_prose_quality"),
            ("Mean Originality (/10)", "mean_originality"),
            ("Mean Comic Timing (/10)", "mean_comic_timing"),
            ("**Mean Composite Score (/10)**", "mean_composite_score"),
            ("High-Confidence Clichés (Count)", "total_cliches"),
            ("Inflated Pseudo-Epic Syntax (Count)", "total_inflated_syntax"),
            ("Random Drift Non-Sequiturs (Count)", "total_random_drift"),
            ("Mean Fact Retention (F_o in F_r, %)", "mean_fact_retention_pct"),
            ("Unauthorized Semantic Additions (USAR, %)", "mean_usar_pct"),
            ("Overcorrection Rate on Hard Negatives (OCR, %)", "overcorrection_rate_pct"),
        ]

        for label, key in metric_rows:
            f.write(
                f"| {label} | {scoreboard['A'][key]} | {scoreboard['B'][key]} | "
                f"**{scoreboard['C'][key]}** | {scoreboard['D'][key]} |\n"
            )

        f.write("\n---\n\n## Qualitative Transformation Samples\n\n")
        for rec in results_per_item:
            f.write(f"### Item: `{rec['item_id']}` ({rec['defect_category']})\n\n")
            f.write(f"**Condition A (Original):**\n> {rec['condition_A_original']}\n\n")
            f.write(f"**Condition B (Single-Pass 'Make Elegant'):**\n> {rec['condition_B_single_pass']}\n\n")
            f.write(f"**Condition C (Two-Pass + Comic Restraint):**\n> {rec['condition_C_two_pass_comic']}\n\n")
            f.write(f"**Condition D (Two-Pass + Neutral Grounded):**\n> {rec['condition_D_two_pass_neutral']}\n\n")
            f.write(
                f"Scores: A={rec['scores']['A']:.2f} | B={rec['scores']['B']:.2f} | "
                f"C={rec['scores']['C']:.2f} | D={rec['scores']['D']:.2f}\n\n---\n\n"
            )

    logger.info(f"[OK] Phase 5A-2 Benchmark Complete in {total_time}s!")
    logger.info(f"Report: {report_md_path}")
    logger.info(f"Manifest: {json_path}")


if __name__ == "__main__":
    run_phase_5a2()
