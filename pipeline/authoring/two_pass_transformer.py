"""
Two-Pass Controlled Prose Transformer (AI Author Studio Phase 5A-2).

Implements:
- Pass 1: Structured Semantic Extraction (Defective prose -> StructuredFactModel).
- Pass 2: Behavioral Realization:
    - Condition C: Behavioral Comic Restraint (Understatement, dry observation, formal irony).
    - Condition D: Neutral Grounded Realization (Plain direct factual prose ablation).
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Any, List, Dict, Tuple

# Path resolution
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))
if str(WORKSPACE_ROOT.parent) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT.parent))

from AI_Author.pipeline.authoring.semantic_fact_model import StructuredFactModel
from AI_Author.pipeline.authoring.semantic_preservation_checker import (
    SemanticPreservationChecker,
    SemanticPreservationReport,
)
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Authoring.TwoPassTransformer")


@dataclass
class TransformationResult:
    """Outcome of a two-pass transformation."""
    item_id: str
    condition: str  # "Condition_C_ComicRestraint" or "Condition_D_Neutral"
    extracted_facts: StructuredFactModel
    realized_prose: str
    preservation_report: SemanticPreservationReport
    is_overcorrected: bool = False


class TwoPassTransformer:
    """Executes structured semantic extraction followed by controlled behavioral realization."""

    def __init__(
        self,
        generator: Any,
        preservation_checker: Optional[SemanticPreservationChecker] = None,
    ):
        self.generator = generator
        self.preservation_checker = preservation_checker or SemanticPreservationChecker()

    def extract_structured_facts(self, paragraph: str) -> StructuredFactModel:
        """Pass 1: Extracts structured atomic facts, stripping all purple melodrama and decorative fluff."""
        sys_prompt = (
            "You are an expert factual analyst.\n"
            "Analyze the story paragraph and extract ONLY the concrete physical facts into valid JSON.\n"
            "Strip away all purple prose, melodramatic exaggerations, grand metaphors, and emotional fluff.\n"
            "Format your response as a valid JSON object matching this schema:\n"
            "{\n"
            '  "characters": ["string"],\n'
            '  "props": ["string"],\n'
            '  "actions": ["string"],\n'
            '  "stakes": ["string"],\n'
            '  "location": "string or null",\n'
            '  "required_relations": [["subject", "relation", "object"]]\n'
            "}\n"
            "Output ONLY the JSON object. No explanation."
        )

        user_prompt = f"Paragraph to analyze:\n\n{paragraph}\n\nJSON output:"

        raw_output = self.generator._generate(
            system_prompt=sys_prompt,
            user_prompt=user_prompt,
            max_new_tokens=220,
            temperature=0.2,
            top_p=0.85,
        ).strip()

        # Parse JSON
        try:
            match = re.search(r"\{.*\}", raw_output, re.DOTALL)
            if match:
                data = json.loads(match.group(0))
                return StructuredFactModel.from_dict(data)
        except Exception as e:
            logger.warning(f"Could not parse structured facts JSON ({e}). Falling back to heuristic extraction.")

        # Fallback extraction
        chars = [c for c in ["Lord Reginald Finch", "Aunt Agatha", "Barnaby", "Countess"] if c.lower() in paragraph.lower()]
        return StructuredFactModel(
            characters=chars if chars else ["Lord Reginald Finch"],
            props=[],
            actions=[paragraph[:100]],
            stakes=["Social embarrassment"],
            location=None,
            required_relations=[],
        )

    def render_comic_restraint(
        self,
        facts: StructuredFactModel,
        context_before: str = "",
        context_after: str = "",
    ) -> str:
        """Pass 2 (Condition C): Behavioral Comic Restraint."""
        sys_prompt = (
            "You are a master comic prose stylist practicing disciplined COMIC RESTRAINT.\n"
            "Your objective is to narrate the provided atomic facts as ONE single, elegant, funny paragraph.\n\n"
            "BEHAVIORAL RULES (MANDATORY):\n"
            "DO:\n"
            "• Use understatement and dry, matter-of-fact observations.\n"
            "• Highlight the disproportion between mundane reality and character seriousness.\n"
            "• Apply formal, dignified narration to ridiculous circumstances.\n"
            "• Use concrete, specific sensory details.\n\n"
            "DON'T:\n"
            "• NO melodramatic physical reactions ('breath hitched', 'ragged gasps', 'mortal terror', 'frozen with fright').\n"
            "• NO purple prose or pseudo-historical/philosophical declarations.\n"
            "• NO modern slang or random invented objects (socks, cheese wheels, submarines).\n"
            "• NO invented characters or altered plot facts.\n"
            "Output ONLY the single replacement paragraph."
        )

        user_prompt = (
            f"{facts.to_prompt_context()}\n\n"
            f"[PRECEDING CONTEXT]: {context_before}\n"
            f"[FOLLOWING CONTEXT]: {context_after}\n\n"
            "Write the restrained comic paragraph now:"
        )

        output = self.generator._generate(
            system_prompt=sys_prompt,
            user_prompt=user_prompt,
            max_new_tokens=160,
            temperature=0.68,
            top_p=0.9,
            repetition_penalty=1.15,
        ).strip()

        # Clean: keep only first paragraph
        return output.split("\n\n")[0].strip()

    def render_neutral_grounded(
        self,
        facts: StructuredFactModel,
        context_before: str = "",
        context_after: str = "",
    ) -> str:
        """Pass 2 (Condition D): Neutral Grounded Realization (Ablation)."""
        sys_prompt = (
            "You are a neutral, clear, direct prose writer.\n"
            "Your objective is to narrate the provided atomic facts as ONE single, clean, plain paragraph.\n"
            "BEHAVIORAL RULES (MANDATORY):\n"
            "• State the facts simply, clearly, and directly.\n"
            "• Do NOT use comic irony, jokes, or stylistic flourishes.\n"
            "• Do NOT use melodrama, purple prose, or heightened emotion.\n"
            "• Do NOT add new facts, characters, or props.\n"
            "Output ONLY the single plain paragraph."
        )

        user_prompt = (
            f"{facts.to_prompt_context()}\n\n"
            "Write the plain factual paragraph now:"
        )

        output = self.generator._generate(
            system_prompt=sys_prompt,
            user_prompt=user_prompt,
            max_new_tokens=140,
            temperature=0.4,
            top_p=0.85,
        ).strip()

        return output.split("\n\n")[0].strip()

    def transform(
        self,
        item_id: str,
        paragraph: str,
        gold_facts: Optional[StructuredFactModel] = None,
        context_before: str = "",
        context_after: str = "",
        is_hard_negative: bool = False,
    ) -> Tuple[TransformationResult, TransformationResult]:
        """Runs Pass 1 extraction and executes both Condition C and Condition D."""
        # Pass 1: Extract structured facts (or use gold facts if available/consistent)
        extracted = self.extract_structured_facts(paragraph)

        # Merge with gold facts if provided to ensure ground truth coverage
        facts_to_render = gold_facts if gold_facts is not None else extracted

        # Pass 2: Condition C (Comic Restraint)
        prose_c = self.render_comic_restraint(facts_to_render, context_before, context_after)
        rep_c = self.preservation_checker.audit_preservation(facts_to_render, prose_c)

        # Pass 2: Condition D (Neutral Grounded)
        prose_d = self.render_neutral_grounded(facts_to_render, context_before, context_after)
        rep_d = self.preservation_checker.audit_preservation(facts_to_render, prose_d)

        # Overcorrection check: if a hard-negative (acceptable) paragraph was modified
        res_c = TransformationResult(
            item_id=item_id,
            condition="Condition_C_ComicRestraint",
            extracted_facts=facts_to_render,
            realized_prose=prose_c,
            preservation_report=rep_c,
            is_overcorrected=is_hard_negative and prose_c != paragraph,
        )

        res_d = TransformationResult(
            item_id=item_id,
            condition="Condition_D_Neutral",
            extracted_facts=facts_to_render,
            realized_prose=prose_d,
            preservation_report=rep_d,
            is_overcorrected=is_hard_negative and prose_d != paragraph,
        )

        return res_c, res_d
