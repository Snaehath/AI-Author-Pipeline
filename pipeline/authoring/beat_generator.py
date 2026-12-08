"""
Comic Beat Generator for Unit 1 (Micro-Beat) and Unit 2 (Dialogue Exchange).

Compiles tight, targeted prompt contexts for the 1.5B model to generate
single comic narrative beats and snappy contrasting dialogue exchanges.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Optional, Any, Dict

# Path resolution
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))
if str(WORKSPACE_ROOT.parent) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT.parent))

from AI_Author.pipeline.authoring.comic_blueprint import ComedicBeat
from AI_Author.pipeline.authoring.authoring_state import AuthoringState, StoryBible
from AI_Author.pipeline.authoring.beat_boundary_validator import (
    BeatBoundaryValidator,
    RepairConfidence,
)
from AI_Author.pipeline.authoring.entity_grounding import EntityGroundingGate
from AI_Author.pipeline.inference.model_loader import load_inference_model_and_tokenizer
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Authoring.BeatGenerator")

# Small writer models sometimes leak drafting notes ("(Revised Version)", "Here is the scene:") or
# fall back to screenplay format ("Reginald (sweating): Line."). clean_model_prose repairs both.
_REVISION_MARKER_RE = re.compile(
    r"^\s*[(\[*]*\s*(?:revised|improved|final|rewritten|edited)(?: version| draft| text)?\s*[)\]*:]*\s*$",
    re.IGNORECASE | re.MULTILINE,
)
_META_LINE_RE = re.compile(
    r"^\s*(?:\*{3,}|-{3,}|#+ .*|(?:here is|here's|sure[,!]|certainly[,!]|okay[,!]).{0,80}:?)\s*$",
    re.IGNORECASE | re.MULTILINE,
)
_SCRIPT_LINE_RE = re.compile(
    r"^(?P<name>[A-Z][A-Za-z.'\-]*(?: [A-Z][A-Za-z.'\-]*){0,3})\s*(?:\([^)]{0,60}\))?\s*:\s+(?P<line>\S.*)$"
)


def _script_to_prose(match: "re.Match[str]") -> str:
    name, line = match.group("name"), match.group("line").strip().strip('"“”')
    if line[-1:] in "!?":
        return f'"{line}" cried {name}.' if line.endswith("!") else f'"{line}" asked {name}.'
    return f'"{line.rstrip(".")}," said {name}.'


def clean_model_prose(text: str) -> str:
    """Strips drafting meta-text and converts screenplay-style dialogue lines to prose."""
    markers = list(_REVISION_MARKER_RE.finditer(text))
    if markers:  # the model wrote a draft and then a revision: keep only the revision
        text = text[markers[-1].end():]
    text = _META_LINE_RE.sub("", text)
    lines = [_SCRIPT_LINE_RE.sub(_script_to_prose, ln.strip()) for ln in text.splitlines()]
    text = "\n".join(lines)
    return re.sub(r"\n{3,}", "\n\n", text).strip()

CLOSURE_DIRECTIVE = (
    "IMPORTANT CRAFT REQUIREMENT: Conclude cleanly with complete sentences and closed quotation marks. "
    "Do NOT end mid-sentence."
)


class BeatGenerator:
    """Generates atomic narrative beats and dialogue exchanges with strict craft control."""

    def __init__(
        self,
        model: Optional[Any] = None,
        tokenizer: Optional[Any] = None,
        base_model_path: str = "models/Qwen2.5-1.5B-Instruct",
        adapter_path: Optional[str] = "models/comedy_contrastive_adapter/checkpoint-epoch-2",
        writer_backend: Optional[Any] = None,
    ):
        self.workspace_root = WORKSPACE_ROOT
        self.writer_backend = writer_backend
        self.validator = BeatBoundaryValidator()
        self.grounding = EntityGroundingGate()
        self.boundary_stats: Dict[str, int] = {
            "total_beats": 0,
            "initial_failures": 0,
            "safe_repairs": 0,
            "regenerations": 0,
            "final_failures": 0,
        }
        self.grounding_stats: Dict[str, int] = {
            "beats_with_ungrounded_entities": 0,
            "resolved_by_regeneration": 0,
            "unresolved": 0,
        }
        if writer_backend is not None:
            self.model = None
            self.tokenizer = None
        elif model is not None and tokenizer is not None:
            self.model = model
            self.tokenizer = tokenizer
        else:
            base_full = str((self.workspace_root / base_model_path).resolve())
            adapter_full = None
            if adapter_path:
                ad_p = (self.workspace_root / adapter_path).resolve()
                if not ad_p.exists():
                    raise FileNotFoundError(
                        f"LoRA adapter not found at '{ad_p}'. Pass adapter_path=None to run the base model explicitly."
                    )
                adapter_full = str(ad_p)
            self.model, self.tokenizer = load_inference_model_and_tokenizer(
                base_full,
                adapter_full,
            )

    def _generate(
        self,
        system_prompt: str,
        user_prompt: str,
        max_new_tokens: int = 250,
        temperature: float = 0.7,
        top_p: float = 0.9,
        repetition_penalty: float = 1.15,
    ) -> str:
        """Helper to invoke model with ChatML or GGUF backend."""
        if self.writer_backend is not None:
            return clean_model_prose(self.writer_backend.generate(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                max_tokens=max_new_tokens,
                temperature=temperature,
                top_p=top_p,
                repeat_penalty=repetition_penalty,
            ))

        import torch

        chatml = (
            f"<|im_start|>system\n{system_prompt}<|im_end|>\n"
            f"<|im_start|>user\n{user_prompt}<|im_end|>\n"
            f"<|im_start|>assistant\n"
        )
        inputs = self.tokenizer(chatml, return_tensors="pt")
        if torch.cuda.is_available():
            inputs = {k: v.to("cuda") for k, v in inputs.items()}

        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_p=top_p,
                repetition_penalty=repetition_penalty,
                do_sample=True,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
            )

        # Slice generated response
        input_len = inputs["input_ids"].shape[1]
        gen_tokens = outputs[0][input_len:]
        text = self.tokenizer.decode(gen_tokens, skip_special_tokens=True).strip()

        # Clean any accidental assistant tags and meta commentary
        text = re.sub(r"<\|im_end\|>.*$", "", text, flags=re.DOTALL).strip()
        text = re.sub(r"\n+(?:VERSE WORD COUNT|SHARPER PAYLOAD|EXPLANATION|WORD COUNT):.*$", "", text, flags=re.DOTALL | re.IGNORECASE).strip()
        return clean_model_prose(text)

    def generate_narrative_beat(
        self,
        beat: ComedicBeat,
        state: AuthoringState,
        bible: StoryBible,
        extra_directive: str = "",
    ) -> str:
        """Unit 1: Generates a single comic narrative paragraph executing the designated mechanism."""
        context_slice = state.get_relevant_context_slice(beat, story_bible=bible)

        system_prompt = (
            "You are a master comic novelist in the tradition of classic British and satirical comic fiction.\n"
            "Your narrative voice combines elegant, dignified prose with escalating absurdity, rhythmic sentence balance, "
            "and sharp comic timing.\n"
            "Rules:\n"
            "1. Focus entirely on the assigned comic mechanism.\n"
            "2. Execute setup -> escalation -> comic payoff.\n"
            "3. Maintain dignified, elegant narration that deadpans the unfolding disaster.\n"
            "4. Do NOT explain why it is funny. Output ONLY story prose (1-2 paragraphs, approx 80-160 words)."
        )

        callback_directive = ""
        if beat.required_callback:
            callback_directive = (
                f"• MANDATORY CALLBACK DIRECTIVE: The prose MUST contain the exact words '{beat.required_callback}'.\n"
            )

        user_prompt = (
            f"{context_slice}\n\n"
            f"COMIC OBJECTIVE: {beat.objective}\n"
            f"COMIC MECHANISM: {beat.mechanism}\n"
            f"• Setup: {beat.setup}\n"
            f"• Escalation Spark: {beat.escalation_trigger}\n"
            f"• Comic Payoff / Punchline: {beat.payoff}\n"
            f"{callback_directive}"
            f"{extra_directive + chr(10) if extra_directive else ''}\n"
            "Write the narrative beat now:"
        )

        # 160 words is ~220 tokens; the headroom avoids mid-sentence cutoffs and the
        # boundary validator trims any overrun back to the last complete sentence.
        return self._generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_new_tokens=max(320, int(beat.target_tokens * 1.6)),
            temperature=0.7,
        )

    def generate_dialogue_exchange(
        self,
        beat: ComedicBeat,
        state: AuthoringState,
        bible: StoryBible,
        extra_directive: str = "",
    ) -> str:
        """Unit 2: Generates a 8-16 turn comic dialogue exchange with stark voice contrast."""
        context_slice = state.get_relevant_context_slice(beat, story_bible=bible)

        system_prompt = (
            "You are a master comic dramatist crafting rapid-fire, witty dialogue exchanges.\n"
            "Rules:\n"
            "1. Enforce EXTREME voice contrast between characters (e.g. florid upper-class bluster vs. monosyllabic deadpan pragmatism).\n"
            "2. Keep turns short and snappy (under 15-20 words per line). Absolutely NO long speeches or monologues.\n"
            "3. Drive the comic misunderstanding or status reversal forward with every line.\n"
            "4. End on the designated punchline/payoff.\n"
            "5. Output ONLY the dialogue exchange with minimal, crisp action beats (approx 120-220 words).\n"
            "6. Write it as novel prose: every spoken line in quotation marks with a short tag or action, "
            'e.g. "Quite impossible," said Barnaby. NEVER use screenplay format (Name: line).\n'
            "7. Write one version only. No notes, headings, alternatives or 'revised version'."
        )

        callback_directive = ""
        if beat.required_callback:
            callback_directive = (
                f"• MANDATORY CALLBACK DIRECTIVE: One character MUST speak the exact words: '{beat.required_callback}'.\n"
            )

        participants = beat.dialogue_participants if beat.dialogue_participants else state.current_characters
        user_prompt = (
            f"{context_slice}\n\n"
            f"COMIC OBJECTIVE: {beat.objective}\n"
            f"COMIC MECHANISM: {beat.mechanism}\n"
            f"PARTICIPANTS: {', '.join(participants)}\n"
            f"• Setup: {beat.setup}\n"
            f"• Escalation / Misunderstanding: {beat.escalation_trigger}\n"
            f"• Payoff / Clincher: {beat.payoff}\n"
            f"{callback_directive}"
            f"{extra_directive + chr(10) if extra_directive else ''}\n"
            "Write the crisp dialogue exchange now:"
        )

        # 220 words of dialogue is ~300 tokens; leave headroom (see generate_narrative_beat).
        return self._generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_new_tokens=max(420, int(beat.target_tokens * 1.6)),
            temperature=0.72,
        )

    def _draft(self, beat: ComedicBeat, state: AuthoringState, bible: StoryBible, extra_directive: str = "") -> str:
        if beat.beat_type == "DIALOGUE_EXCHANGE":
            return self.generate_dialogue_exchange(beat, state, bible, extra_directive)
        return self.generate_narrative_beat(beat, state, bible, extra_directive)

    def _boundary_fix(self, text: str) -> Optional[str]:
        """Returns the text if structurally complete, a safe repair of it, or None."""
        res = self.validator.validate(text)
        if res.is_valid:
            return text
        if res.confidence == RepairConfidence.REPAIR_SAFE and res.safe_trimmed_text:
            repaired, ok = self.validator.repair(text, res)
            if ok:
                self.boundary_stats["safe_repairs"] += 1
                return repaired
        return None

    def _draft_complete(
        self, beat: ComedicBeat, state: AuthoringState, bible: StoryBible, extra_directive: str = ""
    ) -> str:
        """Drafts a beat and guarantees it ends on a complete sentence where possible."""
        raw = self._draft(beat, state, bible, extra_directive)
        fixed = self._boundary_fix(raw)
        if fixed is not None:
            if fixed is not raw:
                self.boundary_stats["initial_failures"] += 1
            return fixed

        self.boundary_stats["initial_failures"] += 1
        self.boundary_stats["regenerations"] += 1
        logger.info(f"Beat '{beat.beat_id}' ended mid-structure; regenerating with closure directive.")
        directive = f"{extra_directive}\n{CLOSURE_DIRECTIVE}".strip()
        retry = self._draft(beat, state, bible, directive)
        fixed = self._boundary_fix(retry)
        if fixed is not None:
            return fixed

        self.boundary_stats["final_failures"] += 1
        return self.validator.validate(retry).safe_trimmed_text or retry

    def generate_beat(
        self,
        beat: ComedicBeat,
        state: AuthoringState,
        bible: StoryBible,
    ) -> str:
        """Generates a beat that is structurally complete and only names characters from the StoryBible."""
        self.boundary_stats["total_beats"] += 1
        text = self._draft_complete(beat, state, bible)

        grounding = self.grounding.check(text, bible)
        if grounding.passed:
            return text

        self.grounding_stats["beats_with_ungrounded_entities"] += 1
        offenders = grounding.source_leaks + grounding.ungrounded_names
        logger.info(f"Beat '{beat.beat_id}' names characters outside the StoryBible: {offenders}. Regenerating.")
        cast_lock = (
            f"CAST LOCK: The only named characters in this story are: {', '.join(bible.characters)}. "
            f"Do NOT mention {', '.join(offenders)} or invent any other named person."
        )
        retry = self._draft_complete(beat, state, bible, cast_lock)
        retry_grounding = self.grounding.check(retry, bible)
        if retry_grounding.violation_count < grounding.violation_count:
            text, grounding = retry, retry_grounding

        if grounding.passed:
            self.grounding_stats["resolved_by_regeneration"] += 1
        else:
            self.grounding_stats["unresolved"] += 1
            logger.warning(f"Beat '{beat.beat_id}' still names ungrounded characters: "
                           f"{grounding.source_leaks + grounding.ungrounded_names}")
        return text
