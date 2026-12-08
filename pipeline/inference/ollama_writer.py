"""
Ollama writer backend.

Drop-in replacement for GGUFWriter: any model served by a local Ollama instance
(e.g. `huihui_ai/gemma-4-abliterated:E2b-qat`, `qwen3.5:4b`) can write beats for BeatGenerator.

    BeatGenerator(writer_backend=OllamaWriter("huihui_ai/gemma-4-abliterated:E2b-qat"))
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request

from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Inference.OllamaWriter")

_META_TAIL_RE = re.compile(
    r"\n+(?:VERSE WORD COUNT|SHARPER PAYLOAD|EXPLANATION|WORD COUNT|NOTE|NOTES):.*$", re.DOTALL | re.IGNORECASE
)


class OllamaWriter:
    """Calls Ollama's /api/chat. Same generate() signature as GGUFWriter."""

    def __init__(
        self,
        model: str,
        host: str = "http://localhost:11434",
        n_ctx: int = 4096,
        timeout: float = 600.0,
        keep_alive: str = "30m",
    ):
        self.model = model
        self.url = host.rstrip("/") + "/api/chat"
        self.n_ctx = n_ctx
        self.timeout = timeout
        self.keep_alive = keep_alive
        self._check_model(host.rstrip("/"))

    def _check_model(self, host: str) -> None:
        try:
            with urllib.request.urlopen(host + "/api/tags", timeout=10) as r:
                names = {m["name"] for m in json.load(r).get("models", [])}
        except (urllib.error.URLError, OSError) as e:
            raise ConnectionError(f"Ollama is not reachable at {host} (is `ollama serve` running?): {e}") from e
        if self.model not in names and f"{self.model}:latest" not in names:
            raise ValueError(f"Ollama model '{self.model}' is not installed. Installed: {sorted(names)}")
        logger.info(f"Using Ollama model '{self.model}' (num_ctx={self.n_ctx}).")

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 300,
        temperature: float = 0.7,
        top_p: float = 0.9,
        repeat_penalty: float = 1.15,
    ) -> str:
        payload = {
            "model": self.model,
            "stream": False,
            "think": False,
            "keep_alive": self.keep_alive,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "options": {
                "num_predict": max_tokens,
                "num_ctx": self.n_ctx,
                "temperature": temperature,
                "top_p": top_p,
                "repeat_penalty": repeat_penalty,
            },
        }
        req = urllib.request.Request(
            self.url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            data = json.load(r)
        text = (data.get("message") or {}).get("content", "")
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
        return _META_TAIL_RE.sub("", text).strip()
