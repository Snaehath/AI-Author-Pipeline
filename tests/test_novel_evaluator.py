"""
The novel-level evaluator must measure the manuscript, never assert success.
"""

from AI_Author.pipeline.authoring.novel_evaluator import NovelEvaluator
from AI_Author.pipeline.authoring.novel_planner import NovelPlanner, SetupPayoffItem


def _planner_with_one_setup() -> NovelPlanner:
    planner = NovelPlanner()
    planner.setup_payoff_registry = [
        SetupPayoffItem(
            id="SP1",
            seed_chapter=1,
            seed_description="Reginald hides the squashed marrow inside the umbrella stand",
            target_payoff_chapter=2,
            payoff_description="Aunt Agatha discovers the marrow inside the umbrella stand",
        )
    ]
    return planner


def test_setup_payoff_missing_when_text_lacks_it():
    evaluator = NovelEvaluator(_planner_with_one_setup())
    report = evaluator.evaluate_full_novel({1: "Tea was served.", 2: "It rained."})
    assert report.setup_payoff_matrix[0]["status"] == "MISSING"
    assert "FAILED" in report.novel_authorship_verdict


def test_setup_payoff_realized_when_both_chapters_cover_it():
    evaluator = NovelEvaluator(_planner_with_one_setup())
    report = evaluator.evaluate_full_novel({
        1: "Reginald, in a panic, hid the squashed marrow inside the umbrella stand.",
        2: "Aunt Agatha discovers the marrow wedged inside the umbrella stand.",
    })
    assert report.setup_payoff_matrix[0]["status"] == "REALIZED"


def test_subjective_dimensions_are_not_auto_scored():
    evaluator = NovelEvaluator(_planner_with_one_setup())
    report = evaluator.evaluate_full_novel({1: "x", 2: "y"})
    assert report.ending_satisfaction["status"] == "NOT_EVALUATED"
    assert report.causal_chain_integrity["status"] == "NOT_EVALUATED"
    assert "MASTERPIECE" not in report.novel_authorship_verdict
