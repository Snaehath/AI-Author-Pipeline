"""
Semantic Preservation & USAR Auditor (AI Author Studio Phase 5A-2).

Deterministically audits:
- Fact Retention Rate (F_o in F_r) across characters, props, actions, and relations.
- Unauthorized Semantic Addition Rate (USAR) for hallucinated entities/events.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional

from AI_Author.pipeline.authoring.semantic_fact_model import StructuredFactModel


@dataclass
class SemanticPreservationReport:
    """Audit scorecard for semantic preservation between original and revised prose."""
    fact_retention_rate: float  # 0.0 to 1.0
    entity_retention_rate: float
    relation_retention_rate: float
    unauthorized_entities: List[str] = field(default_factory=list)
    usar_pct: float = 0.0  # Unauthorized Semantic Addition Rate (%)
    passed: bool = True
    diagnostic_notes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class SemanticPreservationChecker:
    """Audits whether revised text preserves original facts without unauthorized additions."""

    SUSPICIOUS_ENTITIES = {
        "socks", "sock", "cheese wheel", "submarine", "airplane", "aeroplane",
        "machine gun", "telephone", "plastic", "bicycle", "motorcar", "policeman"
    }

    def audit_preservation(
        self,
        gold_facts: StructuredFactModel,
        revised_text: str,
        story_bible_characters: Optional[List[str]] = None,
    ) -> SemanticPreservationReport:
        """Compares revised prose against gold structured fact model."""
        rev_lower = revised_text.lower()
        notes: List[str] = []

        # 1. Entity (Character & Prop) Retention
        total_entities = len(gold_facts.characters) + len(gold_facts.props)
        retained_entities = 0

        for char in gold_facts.characters:
            # Check for first name or last name
            name_parts = [p.lower() for p in re.findall(r"\b[A-Za-z]+\b", char) if len(p) > 2]
            if any(p in rev_lower for p in name_parts):
                retained_entities += 1
            else:
                notes.append(f"Missing character: '{char}'")

        for prop in gold_facts.props:
            prop_words = [p.lower() for p in re.findall(r"\b[A-Za-z]+\b", prop) if len(p) > 3]
            if any(p in rev_lower for p in prop_words):
                retained_entities += 1
            else:
                notes.append(f"Missing prop: '{prop}'")

        entity_retention = round(retained_entities / max(1, total_entities), 2)

        # 2. Relational Triples Retention
        total_relations = len(gold_facts.required_relations)
        retained_relations = 0
        for rel in gold_facts.required_relations:
            # Check if both subject and object concepts are in revised text
            subj = rel[0].lower()
            obj = rel[2].lower()
            subj_words = [w for w in re.findall(r"\b[A-Za-z]+\b", subj) if len(w) > 2]
            obj_words = [w for w in re.findall(r"\b[A-Za-z]+\b", obj) if len(w) > 2]

            has_subj = any(w in rev_lower for w in subj_words)
            has_obj = any(w in rev_lower for w in obj_words)

            if has_subj and has_obj:
                retained_relations += 1
            else:
                notes.append(f"Missing relation: '{' -> '.join(rel)}'")

        relation_retention = round(
            retained_relations / max(1, total_relations), 2
        ) if total_relations > 0 else 1.0

        # 3. Overall Fact Retention Rate
        fact_retention = round((entity_retention * 0.6 + relation_retention * 0.4), 2)

        # 4. Unauthorized Semantic Addition Rate (USAR)
        unauthorized: List[str] = []
        for susp in self.SUSPICIOUS_ENTITIES:
            if susp in rev_lower and not any(susp in p.lower() for p in gold_facts.props):
                unauthorized.append(susp)

        # Check for unauthorized proper nouns (e.g. "Uncle Henry", "Inspector Evans")
        candidate_names = re.findall(r"\b([A-Z][a-z]+ [A-Z][a-z]+)\b", revised_text)
        known_chars = set(gold_facts.characters)
        if story_bible_characters:
            known_chars.update(story_bible_characters)

        for cand in candidate_names:
            words = cand.split()
            if words[0] in {"Lord", "Lady", "Aunt", "Uncle", "Mr", "Mrs", "Sir"}:
                cand_core = words[1]
            else:
                cand_core = cand
            if not any(cand_core.lower() in kc.lower() for kc in known_chars):
                unauthorized.append(cand)

        total_observed_facts = max(1, len(gold_facts.actions) + len(unauthorized))
        usar = round((len(unauthorized) / total_observed_facts) * 100.0, 1)

        passed = fact_retention >= 0.75 and usar <= 10.0

        return SemanticPreservationReport(
            fact_retention_rate=fact_retention,
            entity_retention_rate=entity_retention,
            relation_retention_rate=relation_retention,
            unauthorized_entities=list(set(unauthorized)),
            usar_pct=usar,
            passed=passed,
            diagnostic_notes=notes,
        )
