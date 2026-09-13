"""
Two-Layered Comedy Auditor and Quality Evaluator (AI Author Studio Phase 5).

Separates:
- Layer 1: Craft & Structural Audit (mechanisms, voice contrast, repetition, escalation, payoffs)
- Layer 2: Literary Quality Evaluation (10-point standardized literary rubrics: prose, timing, entertainment)
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional

from AI_Author.pipeline.authoring.comic_blueprint import ComedicBeat, CharacterSpec
from AI_Author.pipeline.authoring.authoring_state import AuthoringState, StoryBible


@dataclass
class CraftAuditReport:
    """Layer 1: Deterministic craft and structural audit."""
    word_count: int
    turn_count: int
    is_dialogue: bool
    voice_contrast_ratio: float  # For dialogue: ratio of avg words per turn
    repetition_echoes: List[str]
    has_escalation_markers: bool
    has_payoff_markers: bool
    passed_craft_checks: bool
    actionable_craft_notes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class LiteraryQualityScorecard:
    """Layer 2: Multi-dimensional literary quality scores (1-10 scale)."""
    prose_quality: float
    character_distinctiveness: float
    dialogue: float
    comic_timing: float
    escalation: float
    originality: float
    coherence: float
    payoff: float
    entertainment: float
    overall_composite: float
    qualitative_summary: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CompleteAuditResult:
    """Unified audit package with revision guidance."""
    craft_audit: CraftAuditReport
    literary_scorecard: LiteraryQualityScorecard
    needs_revision: bool
    revision_instructions: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "craft_audit": self.craft_audit.to_dict(),
            "literary_scorecard": self.literary_scorecard.to_dict(),
            "needs_revision": self.needs_revision,
            "revision_instructions": self.revision_instructions,
        }


class ComedyAuditor:
    """Audits comic prose across both craft mechanics and literary aesthetic quality."""

    ESCALATION_MARKERS = {
        "suddenly", "worse", "dreadful", "gasp", "alarm", "catastrophe", "disaster",
        "ruin", "horror", "panic", "indignation", "shriek", "tremble", "furious",
        "appalling", "unthinkable", "collapse", "crisis", "chaos"
    }

    PAYOFF_MARKERS = {
        "silent", "stared", "blinked", "murmured", "replied", "pause", "sigh",
        "indeed", "quite", "unmoved", "gravely", "solemnly", "collapsed", "fainted"
    }

    def audit_craft(
        self,
        text: str,
        beat: Optional[ComedicBeat] = None,
        story_bible: Optional[StoryBible] = None,
    ) -> CraftAuditReport:
        """Executes Layer 1 craft and structural audit."""
        words = re.findall(r"\b[A-Za-z0-9'-]+\b", text)
        word_count = len(words)
        notes: List[str] = []

        # Check dialogue structure
        dialogue_lines = re.findall(r'["“](.*?)["”]', text)
        is_dialogue = len(dialogue_lines) >= 3 or (beat and beat.beat_type == "DIALOGUE_EXCHANGE")
        turn_count = len(dialogue_lines)

        voice_contrast_ratio = 1.0
        if is_dialogue and dialogue_lines:
            lens = [len(re.findall(r"\b[A-Za-z0-9'-]+\b", line)) for line in dialogue_lines]
            even_turns = lens[0::2]
            odd_turns = lens[1::2]
            avg_even = sum(even_turns) / max(1, len(even_turns))
            avg_odd = sum(odd_turns) / max(1, len(odd_turns))
            min_avg = max(0.5, min(avg_even, avg_odd))
            max_avg = max(avg_even, avg_odd)
            voice_contrast_ratio = round(max_avg / min_avg, 2)

            # Check if any turn is bloated (>35 words)
            long_turns = [l for l in lens if l > 35]
            if long_turns:
                notes.append(f"Dialogue turn bloat detected ({len(long_turns)} turns over 35 words). Trim into snappy repartee.")

            if voice_contrast_ratio < 1.3:
                notes.append(f"Low voice contrast (ratio {voice_contrast_ratio:.2f}). Make one character significantly more concise or deadpan.")

        # Check repetition / echoes (repeated 3-grams)
        words_lower = [w.lower() for w in words]
        trigrams = [tuple(words_lower[i:i+3]) for i in range(len(words_lower) - 2)]
        tri_counts = Counter(trigrams)
        echoes = [" ".join(tri) for tri, cnt in tri_counts.items() if cnt > 1 and tri[0] not in {"in", "on", "at", "the", "a", "an", "it"}]
        if echoes:
            notes.append(f"Repetitive phrasing detected: {', '.join(echoes[:3])}. Vary vocabulary.")

        # Escalation & Payoff checks
        lower_text = text.lower()
        has_escalation = any(m in lower_text for m in self.ESCALATION_MARKERS) or "!" in text
        has_payoff = any(m in lower_text for m in self.PAYOFF_MARKERS) or "..." in text or "\u2014" in text

        if not has_escalation and beat and beat.mechanism in {"ESCALATION", "MISUNDERSTANDING", "PHYSICAL_COMPLICATION"}:
            notes.append("Lacks clear escalation markers. Heighten character urgency or absurdity.")

        if not has_payoff and beat and beat.payoff:
            notes.append("Lacks sharp punchline or deadpan deflation at the beat conclusion.")

        # Word count envelope
        if beat:
            if beat.beat_type == "NARRATIVE_BEAT" and (word_count < 40 or word_count > 250):
                notes.append(f"Narrative word count ({word_count}) is outside target window (50-200 words).")
            elif beat.beat_type == "DIALOGUE_EXCHANGE" and (word_count < 60 or word_count > 350):
                notes.append(f"Dialogue word count ({word_count}) is outside target window (80-280 words).")

        passed = len(notes) == 0

        return CraftAuditReport(
            word_count=word_count,
            turn_count=turn_count,
            is_dialogue=is_dialogue,
            voice_contrast_ratio=voice_contrast_ratio,
            repetition_echoes=echoes[:5],
            has_escalation_markers=has_escalation,
            has_payoff_markers=has_payoff,
            passed_craft_checks=passed,
            actionable_craft_notes=notes,
        )

    def evaluate_literary_quality(
        self,
        text: str,
        craft_report: CraftAuditReport,
        beat: Optional[ComedicBeat] = None,
    ) -> LiteraryQualityScorecard:
        """Executes Layer 2 multi-dimensional literary quality scoring (1-10 scale)."""
        words = re.findall(r"\b[A-Za-z0-9'-]+\b", text)
        num_words = len(words)
        unique_words = len(set(w.lower() for w in words))
        ttr = unique_words / max(1, num_words)  # Type-token ratio

        # Base scoring calibrated against literary comic benchmarks
        # 1. Prose Quality
        prose_base = 7.0
        if ttr > 0.65:
            prose_base += 1.0
        elif ttr < 0.45:
            prose_base -= 1.5
        if craft_report.repetition_echoes:
            prose_base -= min(2.0, len(craft_report.repetition_echoes) * 0.5)
        prose_quality = max(1.0, min(10.0, round(prose_base, 1)))

        # 2. Character Distinctiveness & Dialogue
        if craft_report.is_dialogue:
            v_ratio = craft_report.voice_contrast_ratio
            char_dist = 6.0 + min(3.0, (v_ratio - 1.0) * 1.5)
            dialogue_score = 7.0 + min(2.0, (v_ratio - 1.0))
            if any("bloat" in n.lower() for n in craft_report.actionable_craft_notes):
                dialogue_score -= 1.5
        else:
            char_dist = 7.0
            dialogue_score = 7.0
        char_dist = max(1.0, min(10.0, round(char_dist, 1)))
        dialogue_score = max(1.0, min(10.0, round(dialogue_score, 1)))

        # 3. Comic Timing & Escalation
        timing_score = 7.0
        if craft_report.has_payoff_markers:
            timing_score += 1.0
        else:
            timing_score -= 1.0

        escalation_score = 7.0
        if craft_report.has_escalation_markers:
            escalation_score += 1.0
        else:
            escalation_score -= 1.0

        # 4. Coherence, Originality, Payoff, Entertainment
        coherence_score = 8.0 if num_words >= 50 else 5.0
        originality_score = 7.5 if len(craft_report.repetition_echoes) == 0 else 6.0
        payoff_score = 8.0 if craft_report.has_payoff_markers else 6.0
        entertainment_score = round(
            (prose_quality * 0.25 + dialogue_score * 0.25 + timing_score * 0.25 + payoff_score * 0.25),
            1,
        )

        overall = round(
            (
                prose_quality
                + char_dist
                + dialogue_score
                + timing_score
                + escalation_score
                + originality_score
                + coherence_score
                + payoff_score
                + entertainment_score
            )
            / 9.0,
            2,
        )

        summary = (
            f"Literary Rating: {overall:.1f}/10. Prose: {prose_quality}, Dialogue: {dialogue_score}, "
            f"Timing: {timing_score}, Escalation: {escalation_score}, Payoff: {payoff_score}."
        )

        return LiteraryQualityScorecard(
            prose_quality=prose_quality,
            character_distinctiveness=char_dist,
            dialogue=dialogue_score,
            comic_timing=timing_score,
            escalation=escalation_score,
            originality=originality_score,
            coherence=coherence_score,
            payoff=payoff_score,
            entertainment=entertainment_score,
            overall_composite=overall,
            qualitative_summary=summary,
        )

    def audit(
        self,
        text: str,
        beat: Optional[ComedicBeat] = None,
        story_bible: Optional[StoryBible] = None,
    ) -> CompleteAuditResult:
        """Performs full two-layer audit and determines revision necessity."""
        craft_report = self.audit_craft(text, beat=beat, story_bible=story_bible)
        scorecard = self.evaluate_literary_quality(text, craft_report, beat=beat)

        needs_revision = not craft_report.passed_craft_checks or scorecard.overall_composite < 7.2
        instructions = list(craft_report.actionable_craft_notes)

        if scorecard.prose_quality < 7.0:
            instructions.append("Elevate prose elegance and polish sentence rhythm.")
        if scorecard.comic_timing < 7.0:
            instructions.append("Sharpen the final comic payoff / punchline timing.")
        if scorecard.dialogue < 7.0:
            instructions.append("Increase dialogue snappiness and eliminate rambling turns.")

        return CompleteAuditResult(
            craft_audit=craft_report,
            literary_scorecard=scorecard,
            needs_revision=needs_revision,
            revision_instructions=instructions,
        )
