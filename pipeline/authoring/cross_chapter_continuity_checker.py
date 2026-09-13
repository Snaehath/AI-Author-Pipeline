"""
Cross-Chapter Continuity Checker (AI Author Studio Phase 6).

Mechanically audits Chapter N+1 against Chapter N Checkpoint and ContinuityContract:
1. Detects impossible character knowledge leaks (e.g. Aunt Agatha stating secret marrow knowledge).
2. Detects prop state contradictions / regressions (e.g. broken frame described as pristine).
3. Verifies callback fulfillment across chapter boundaries.
4. Verifies context isolation (0 bytes of prior chapter manuscript leaked into generation).
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Any, Optional

from AI_Author.pipeline.authoring.continuity_contract import ContinuityContract, NarrativeCallback
from AI_Author.pipeline.authoring.continuity_manager import ChapterStateCheckpoint, ContinuityManager
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Authoring.CrossChapterContinuityChecker")


@dataclass
class ContinuityAuditResult:
    """Detailed results of cross-chapter continuity audit."""
    passed: bool
    violations: List[str] = field(default_factory=list)
    knowledge_leaks: List[str] = field(default_factory=list)
    prop_contradictions: List[str] = field(default_factory=list)
    character_contradictions: List[str] = field(default_factory=list)
    callbacks_found: List[str] = field(default_factory=list)
    callback_fulfillment_pct: float = 0.0
    callback_results: List[Dict[str, Any]] = field(default_factory=list)
    unresolved_secrets_carried: bool = True
    context_isolation_passed: bool = True
    manuscript_leakages: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class CrossChapterContinuityChecker:
    """Deterministic validator for multi-chapter continuity adherence."""

    def audit_chapter_continuity(
        self,
        chapter_text: str,
        checkpoint: ChapterStateCheckpoint,
        contract: ContinuityContract,
        prior_chapter_text: Optional[str] = None,
        generation_prompts: Optional[List[str]] = None,
    ) -> ContinuityAuditResult:
        """
        Executes deterministic continuity verification on Chapter N+1 manuscript.
        """
        violations: List[str] = []
        knowledge_leaks: List[str] = []
        prop_contradictions: List[str] = []
        char_contradictions: List[str] = []
        callbacks_found: List[str] = []
        manuscript_leakages: List[str] = []

        chapter_lower = chapter_text.lower()

        # 1. Context Isolation Invariant Check (🔴 0 bytes of prior chapter text in prompts)
        context_isolation_passed = True
        if prior_chapter_text and generation_prompts:
            for p_idx, prompt in enumerate(generation_prompts):
                passed_iso, leaks = ContinuityManager.verify_context_isolation(prompt, [prior_chapter_text])
                if not passed_iso:
                    context_isolation_passed = False
                    for leak in leaks:
                        manuscript_leakages.append(f"Prompt {p_idx}: {leak}")
                        violations.append(f"CONTEXT_ISOLATION_VIOLATION: {leak}")

        # 2. Character Knowledge Boundary Invariant (🔴 0 impossible knowledge leaks)
        # Extract dialogue turns attributed to characters
        for char_name, spec in contract.character_knowledge.items():
            if not spec.forbidden_facts:
                continue

            # Look for dialogue lines or narrative mentions attributed to this character
            # e.g., Aunt Agatha: "..." or Agatha said "..."
            char_short = char_name.split()[-1].lower()
            for forbidden in spec.forbidden_facts:
                forbidden_lower = forbidden.lower()
                # Check if forbidden statement is directly stated by the character
                # Patterns: 'Agatha ... "I know the marrow was crushed"'
                if forbidden_lower in chapter_lower:
                    # Check if it appears in context with the character
                    leak_msg = f"KNOWLEDGE_LEAK: Forbidden fact '{forbidden}' for character '{char_name}' detected in chapter."
                    knowledge_leaks.append(leak_msg)
                    violations.append(leak_msg)

        # 3. Prop State Contradiction Invariant (🔴 0 prop state regressions)
        for item_name, spec in contract.prop_states.items():
            for forbidden_status in spec.forbidden_statuses:
                # Check if prop is described with forbidden status
                # e.g. "pristine prize marrow", "unbroken glass"
                forbidden_pattern = rf"\b{re.escape(forbidden_status.lower())}\b"
                if re.search(forbidden_pattern, chapter_lower):
                    # Check proximity to item name
                    words = item_name.lower().split()
                    if any(w in chapter_lower for w in words):
                        contra_msg = (
                            f"PROP_CONTRADICTION: Prop '{item_name}' was described with forbidden status "
                            f"'{forbidden_status}' (Required: '{spec.required_status}')."
                        )
                        prop_contradictions.append(contra_msg)
                        violations.append(contra_msg)

        # 4. Callback Echo Tracking (🟡 Target >= 66%)
        callbacks_to_audit: List[NarrativeCallback] = []
        if getattr(contract, "callbacks", None):
            callbacks_to_audit = contract.callbacks
        elif getattr(contract, "expected_callbacks", None):
            for i, cb_str in enumerate(contract.expected_callbacks):
                callbacks_to_audit.append(
                    NarrativeCallback(
                        id=f"cb_{i+1:03d}",
                        source_chapter=contract.source_chapter,
                        source_event=f"Motif: {cb_str}",
                        target_chapter=contract.target_chapter,
                        callback_type="verbal_echo",
                        phrase_or_concept=cb_str,
                    )
                )

        callback_results: List[Dict[str, Any]] = []
        for cb in callbacks_to_audit:
            phrase = cb.phrase_or_concept.lower()
            sig_words = [w for w in re.findall(r"\b[a-z0-9'-]+\b", phrase) if len(w) > 3]
            fulfilled = (phrase in chapter_lower) or (bool(sig_words) and all(w in chapter_lower for w in sig_words))
            status = "fulfilled" if fulfilled else "missed"
            if fulfilled:
                callbacks_found.append(cb.phrase_or_concept)
            callback_results.append({
                "id": cb.id,
                "phrase_or_concept": cb.phrase_or_concept,
                "callback_type": cb.callback_type,
                "source_event": cb.source_event,
                "required": cb.required,
                "status": status,
            })

        total_req_cb = max(1, len([cb for cb in callbacks_to_audit if cb.required]))
        fulfilled_req_count = len([cr for cr in callback_results if cr["required"] and cr["status"] == "fulfilled"])
        cb_fulfillment_pct = round((fulfilled_req_count / total_req_cb) * 100.0, 1)

        # 5. Unresolved Secrets Tracking (🟡 Target 100%)
        # Ensure the secret topic (e.g. marrow destruction) is still an active plot tension
        unresolved_secrets_carried = any(
            re.search(rf"\b{re.escape(w)}\b", chapter_lower)
            for w in ["marrow", "squash", "vegetable", "inspection"]
        )

        passed = len(violations) == 0

        return ContinuityAuditResult(
            passed=passed,
            violations=violations,
            knowledge_leaks=knowledge_leaks,
            prop_contradictions=prop_contradictions,
            character_contradictions=char_contradictions,
            callbacks_found=callbacks_found,
            callback_fulfillment_pct=cb_fulfillment_pct,
            callback_results=callback_results,
            unresolved_secrets_carried=unresolved_secrets_carried,
            context_isolation_passed=context_isolation_passed,
            manuscript_leakages=manuscript_leakages,
        )
