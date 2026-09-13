"""
GGUF Model Writer Wrapper (AI Author Studio Phase 7A).

Provides hardware-accelerated local inference for quantized GGUF models
(e.g., Gemma 3 4B Writer) using llama-cpp-python with CUDA offloading.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Optional, Dict, Any

from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Inference.GGUFWriter")


class GGUFWriter:
    """Wrapper for running local GGUF models with CUDA acceleration."""

    def __init__(
        self,
        model_path: str = r"D:\models\gemma-3-4b-null-space-abliterated-writer-q4_k_m.gguf",
        n_ctx: int = 4096,
        n_gpu_layers: int = -1,  # Offload all layers to GPU
        verbose: bool = False,
    ):
        self.model_path = Path(model_path)
        if not self.model_path.exists():
            raise FileNotFoundError(f"GGUF model not found at: {self.model_path}")

        # On Windows Python 3.8+, explicitly add DLL directories for CUDA and llama.cpp
        import os
        if sys.platform == "win32":
            torch_lib = Path(sys.prefix) / "Lib" / "site-packages" / "torch" / "lib"
            llama_lib = Path(sys.prefix) / "Lib" / "site-packages" / "llama_cpp" / "lib"
            if torch_lib.exists():
                try:
                    os.add_dll_directory(str(torch_lib))
                except Exception:
                    pass
            if llama_lib.exists():
                try:
                    os.add_dll_directory(str(llama_lib))
                except Exception:
                    pass
                import ctypes
                for dll_name in ["ggml-base.dll", "ggml-cpu.dll", "ggml.dll", "ggml-cuda.dll", "llama.dll"]:
                    dll_file = llama_lib / dll_name
                    if dll_file.exists():
                        try:
                            ctypes.CDLL(str(dll_file))
                        except Exception:
                            pass

        logger.info(f"Loading GGUF model: {self.model_path.name} (n_ctx={n_ctx}, n_gpu_layers={n_gpu_layers})...")
        from llama_cpp import Llama

        self.llm = Llama(
            model_path=str(self.model_path),
            n_ctx=n_ctx,
            n_gpu_layers=n_gpu_layers,
            verbose=verbose,
        )
        logger.info("GGUF model loaded successfully on GPU!")

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 300,
        temperature: float = 0.7,
        top_p: float = 0.9,
        repeat_penalty: float = 1.15,
    ) -> str:
        """Generates text using Gemma 3 / ChatML formatting."""
        # Gemma 3 chat format
        prompt = (
            f"<start_of_turn>system\n{system_prompt}<end_of_turn>\n"
            f"<start_of_turn>user\n{user_prompt}<end_of_turn>\n"
            f"<start_of_turn>model\n"
        )

        response = self.llm(
            prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
            repeat_penalty=repeat_penalty,
            stop=["<end_of_turn>", "<start_of_turn>", "<|im_end|>"],
        )

        output_text = response["choices"][0]["text"].strip()

        # Clean any trailing meta commentary
        output_text = re.sub(
            r"\n+(?:VERSE WORD COUNT|SHARPER PAYLOAD|EXPLANATION|WORD COUNT):.*$",
            "",
            output_text,
            flags=re.DOTALL | re.IGNORECASE,
        ).strip()

        return output_text
