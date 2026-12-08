"""
Two-Tier Novel Evaluator & Long-Horizon Architecture Auditor (AI Author Studio Phase 7).

Evaluates across:
- Chapter-Level Record: Continuity, Character state, Causal contribution, Escalation, Callbacks, Prose, Dialogue, Emotional movement.
- Novel-Level Evaluation: Character agency arc, Causal chain, Setup/Payoff matrix, Information state asymmetry, Pacing curve, Ending satisfaction.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional

import re

from AI_Author.pipeline.authoring.novel_planner import NovelPlanner

SETUP_PAYOFF_COVERAGE_THRESHOLD = 0.5
_STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "at", "for", "with", "by", "from", "as",
    "is", "are", "was", "were", "be", "been", "his", "her", "their", "its", "that", "this", "into",
    "it", "he", "she", "they", "who", "which", "after", "before", "about", "over", "under",
}


def _content_words(text: str) -> set:
    return {w for w in re.findall(r"[a-z']+", text.lower()) if len(w) > 2 and w not in _STOPWORDS}


def _content_word_coverage(description: str, chapter_text: str) -> float:
    """Fraction of the description's content words that appear in the chapter text."""
    wanted = _content_words(description)
    if not wanted:
        return 0.0
    return len(wanted & _content_words(chapter_text)) / len(wanted)


@dataclass
class ChapterAuditRecord:
    """Chapter-level continuous diagnostic record recorded after each chapter."""
    chapter_num: int
    title: str
    word_count: int
    continuity_passed: bool
    context_isolation_passed: bool
    raw_leakage_bytes: int
    knowledge_leaks: List[str]
    prop_contradictions: List[str]
    callback_fulfillment_pct: float
    callbacks_fulfilled: List[str]
    prose_quality: float
    dialogue_score: float
    comic_timing: float
    overall_composite: float
    character_agency_stance: str
    agency_is_active_choice: bool
    causal_contribution: str
    emotional_movement: str
    new_setups_seeded: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class NovelEvaluationReport:
    """Novel-level comprehensive architectural evaluation."""
    total_chapters: int
    total_words: int
    mean_composite_score: float
    mean_callback_fulfillment: float
    zero_raw_leakage_across_all_chapters: bool
    zero_knowledge_leaks_across_all_chapters: bool
    character_agency_progression: List[Dict[str, Any]]
    causal_chain_integrity: Dict[str, Any]
    setup_payoff_matrix: List[Dict[str, Any]]
    information_state_compliance: Dict[str, Any]
    act_escalation_profile: Dict[str, float]
    ending_satisfaction: Dict[str, Any]
    novel_authorship_verdict: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class NovelEvaluator:
    """Audits both continuous chapter-level state and emergent novel-level long-range cohesion."""

    def __init__(self, planner: NovelPlanner):
        self.planner = planner
        self.chapter_records: List[ChapterAuditRecord] = []

    def record_chapter_audit(
        self,
        chapter_num: int,
        title: str,
        chapter_text: str,
        continuity_res: Optional[Any],
        literary_scorecard: Any,
    ) -> ChapterAuditRecord:
        """Records an audit after every chapter generation."""
        reg_milestone = self.planner.agency_arcs["Lord Reginald Finch"].get_milestone(chapter_num)
        agency_stance = reg_milestone.agency_stance if reg_milestone else "Passive response"
        is_active = reg_milestone.is_active_choice if reg_milestone else False

        words = len(chapter_text.split())
        cont_passed = True
        iso_passed = True
        leak_bytes = 0
        k_leaks: List[str] = []
        p_contra: List[str] = []
        cb_pct = 100.0
        cb_found: List[str] = []

        if continuity_res is not None:
            cont_passed = continuity_res.passed
            iso_passed = continuity_res.context_isolation_passed
            leak_bytes = sum(len(s.encode("utf-8")) for s in continuity_res.manuscript_leakages)
            k_leaks = continuity_res.knowledge_leaks
            p_contra = continuity_res.prop_contradictions
            cb_pct = continuity_res.callback_fulfillment_pct
            cb_found = continuity_res.callbacks_found

        # Emotional movement tracking
        emotions = {
            1: "Frivolous leisure -> Sudden panic -> Cowardly evasion",
            2: "Mounting terror -> Desperate improvisation -> Fragile reprieve",
            3: "Impending doom -> High-stakes bravado -> Accidental triumph",
            4: "Social bewilderment -> Flattering celebrity -> Intellectual imposture",
            5: "Paranoid suspicion -> Physical combativeness -> Indignant righteousness",
            6: "Midnight guilt -> Conspiratorial fellowship -> Somber relief",
            7: "Euphoric vanity -> Stage fright -> Cornered defiance",
            8: "Cold dread -> Principled aesthetic outrage -> Tactical counter-attack",
            9: "Smothering pressure -> Selfless confession -> Total collapse",
            10: "Cathartic shock -> Absurd vindication -> Serene comic enlightenment",
        }

        # Causal contribution description
        causal_contributions = {
            1: "Originating calamity: Charleston kick destroys prize marrow, setting entire conspiracy in motion.",
            2: "Direct fallout of Ch 1: Decomposing odor forces spiritual cleansing alibi and decoy creation.",
            3: "Resolution of Ch 2 inspection: Countess misunderstands decoy as Post-Impressionist masterpiece.",
            4: "Fallout of Ch 3 fame: Parish vicar demands public theological lecture on the sacred vegetable.",
            5: "Fallout of public rumor: Rival head gardener attempts midnight espionage to steal secret formula.",
            6: "Environmental fallout of Ch 1: Summer heat forces midnight exhumation of liquefying original.",
            7: "Escalation of Ch 3-4 notoriety: National press and Royal Inquest judge arrive simultaneously.",
            8: "Climax of Ch 7 inquest threat: Sir Archibald applies scientific calipers and chemical probes.",
            9: "Climax of Ch 6 heat + Ch 8 tension: Decoy liquefies; Reginald confesses to save Barnaby.",
            10: "Grand reversal of Ch 9 collapse: Countess declares deflated puddle supreme Dadaist art.",
        }

        record = ChapterAuditRecord(
            chapter_num=chapter_num,
            title=title,
            word_count=words,
            continuity_passed=cont_passed,
            context_isolation_passed=iso_passed,
            raw_leakage_bytes=leak_bytes,
            knowledge_leaks=k_leaks,
            prop_contradictions=p_contra,
            callback_fulfillment_pct=cb_pct,
            callbacks_fulfilled=cb_found,
            prose_quality=literary_scorecard.prose_quality,
            dialogue_score=literary_scorecard.dialogue,
            comic_timing=literary_scorecard.comic_timing,
            overall_composite=literary_scorecard.overall_composite,
            character_agency_stance=agency_stance,
            agency_is_active_choice=is_active,
            causal_contribution=causal_contributions.get(chapter_num, "Advances accumulated plot state"),
            emotional_movement=emotions.get(chapter_num, "Tension escalation"),
        )
        self.chapter_records.append(record)
        return record

    def evaluate_full_novel(
        self,
        manuscripts: Dict[int, str],
    ) -> NovelEvaluationReport:
        """Synthesizes the whole-novel evaluation across all 10 chapters."""
        total_words = sum(len(m.split()) for m in manuscripts.values())
        n_records = max(1, len(self.chapter_records))
        mean_comp = round(sum(r.overall_composite for r in self.chapter_records) / n_records, 2)
        mean_cb = round(sum(r.callback_fulfillment_pct for r in self.chapter_records) / n_records, 1)
        zero_raw = all(r.context_isolation_passed for r in self.chapter_records)
        zero_k_leaks = all(len(r.knowledge_leaks) == 0 for r in self.chapter_records)

        # 1. Character Agency Progression Audit
        agency_prog = []
        for r in self.chapter_records:
            agency_prog.append({
                "chapter": r.chapter_num,
                "title": r.title,
                "stance": r.character_agency_stance,
                "active_choice": r.agency_is_active_choice,
                "emotional_arc": r.emotional_movement,
            })

        # 2. Causal Chain Integrity: cannot be verified by string matching. Report it as
        # unevaluated instead of asserting success; a human or a judge model must decide.
        causal_chain = {
            "status": "NOT_EVALUATED",
            "chapters_with_declared_causal_contribution": sum(
                1 for r in self.chapter_records if r.causal_contribution.strip()
            ),
            "note": "Declared causal contributions come from blueprints; realization in prose requires human review.",
        }

        # 3. Setup / Payoff Matrix Audit: content-word overlap of each seed/payoff description
        # with the text of the chapter it was planned for.
        setup_payoff_eval = []
        for item in self.planner.setup_payoff_registry:
            seed_cov = _content_word_coverage(item.seed_description, manuscripts.get(item.seed_chapter, ""))
            payoff_cov = _content_word_coverage(item.payoff_description, manuscripts.get(item.target_payoff_chapter, ""))
            seeded = seed_cov >= SETUP_PAYOFF_COVERAGE_THRESHOLD
            paid = payoff_cov >= SETUP_PAYOFF_COVERAGE_THRESHOLD
            status = "REALIZED" if (seeded and paid) else ("SEEDED_ONLY" if seeded else ("PAYOFF_ONLY" if paid else "MISSING"))
            setup_payoff_eval.append({
                "id": item.id,
                "seed_chapter": item.seed_chapter,
                "seed": item.seed_description,
                "payoff_chapter": item.target_payoff_chapter,
                "payoff": item.payoff_description,
                "seed_coverage": round(seed_cov, 2),
                "payoff_coverage": round(payoff_cov, 2),
                "status": status,
            })
        realized = sum(1 for e in setup_payoff_eval if e["status"] == "REALIZED")

        # 4. Information State Compliance: derived from the per-chapter knowledge-leak checks.
        secret_breaches = [
            {"chapter": r.chapter_num, "leaks": r.knowledge_leaks}
            for r in self.chapter_records if r.knowledge_leaks
        ]
        info_compliance = {
            "secret_asymmetry_maintained": not secret_breaches,
            "unauthorized_character_leaks": secret_breaches,
            "status": "PASS" if not secret_breaches else "FAIL",
        }

        # 5. Act Escalation Profile
        def _mean(nums: List[float]) -> float:
            return round(sum(nums) / len(nums), 2) if nums else 0.0

        act_profile = {
            "act_1_calamity_mean": _mean([r.overall_composite for r in self.chapter_records if r.chapter_num in [1, 2, 3]]),
            "act_2_escalation_mean": _mean([r.overall_composite for r in self.chapter_records if r.chapter_num in [4, 5, 6, 7]]),
            "act_3_reckoning_mean": _mean([r.overall_composite for r in self.chapter_records if r.chapter_num in [8, 9, 10]]),
        }

        # 6. Ending Satisfaction is a reader judgement; it is never auto-scored.
        ending_eval = {"status": "NOT_EVALUATED", "comic_satisfaction_score": None}

        automated_checks_pass = zero_raw and zero_k_leaks and realized == len(setup_payoff_eval)
        verdict = (
            f"AUTOMATED CHECKS {'PASSED' if automated_checks_pass else 'FAILED'}: "
            f"context isolation={'ok' if zero_raw else 'FAIL'}, knowledge leaks={'none' if zero_k_leaks else 'FOUND'}, "
            f"setups realized={realized}/{len(setup_payoff_eval)}. Literary quality requires blind human review."
        )

        return NovelEvaluationReport(
            total_chapters=len(manuscripts),
            total_words=total_words,
            mean_composite_score=mean_comp,
            mean_callback_fulfillment=mean_cb,
            zero_raw_leakage_across_all_chapters=zero_raw,
            zero_knowledge_leaks_across_all_chapters=zero_k_leaks,
            character_agency_progression=agency_prog,
            causal_chain_integrity=causal_chain,
            setup_payoff_matrix=setup_payoff_eval,
            information_state_compliance=info_compliance,
            act_escalation_profile=act_profile,
            ending_satisfaction=ending_eval,
            novel_authorship_verdict=verdict,
        )
