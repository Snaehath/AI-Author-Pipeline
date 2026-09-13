"""
Comic Beat Generator for Unit 1 (Micro-Beat) and Unit 2 (Dialogue Exchange).

Compiles tight, targeted prompt contexts for the 1.5B model to generate
single comic narrative beats and snappy contrasting dialogue exchanges.
"""

from __future__ import annotations

import re
import sys
import time
from pathlib import Path
from typing import Optional, Any, Dict, List

# Path resolution
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))
if str(WORKSPACE_ROOT.parent) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT.parent))

from AI_Author.pipeline.authoring.comic_blueprint import ComedicBeat, CharacterSpec
from AI_Author.pipeline.authoring.authoring_state import AuthoringState, StoryBible
from AI_Author.pipeline.inference.model_loader import load_inference_model_and_tokenizer
from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Authoring.BeatGenerator")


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
                if ad_p.exists():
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
            return self.writer_backend.generate(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                max_tokens=max_new_tokens,
                temperature=temperature,
                top_p=top_p,
                repeat_penalty=repetition_penalty,
            )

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
        return text

    def generate_narrative_beat(
        self,
        beat: ComedicBeat,
        state: AuthoringState,
        bible: StoryBible,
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
            f"{callback_directive}\n"
            "Write the narrative beat now:"
        )

        return self._generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_new_tokens=beat.target_tokens,
            temperature=0.7,
        )

    def generate_dialogue_exchange(
        self,
        beat: ComedicBeat,
        state: AuthoringState,
        bible: StoryBible,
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
            "5. Output ONLY the dialogue exchange with minimal, crisp action beats (approx 120-220 words)."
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
            f"{callback_directive}\n"
            "Write the crisp dialogue exchange now:"
        )

        return self._generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            max_new_tokens=max(250, beat.target_tokens),
            temperature=0.72,
        )

    def generate_beat(
        self,
        beat: ComedicBeat,
        state: AuthoringState,
        bible: StoryBible,
    ) -> str:
        """Dispatches to narrative or dialogue generator based on beat type."""
        if beat.beat_type == "DIALOGUE_EXCHANGE":
            return self.generate_dialogue_exchange(beat, state, bible)
        return self.generate_narrative_beat(beat, state, bible)
