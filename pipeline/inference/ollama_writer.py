"""
Ollama writer backend.

Drop-in replacement for GGUFWriter: any model served by a local Ollama instance
(e.g. `huihui_ai/gemma-4-abliterated:E2b-qat`, `qwen3.5:4b`) can write beats for BeatGenerator,
and generate_json() gives the story planner schema-constrained output.

    BeatGenerator(writer_backend=OllamaWriter("huihui_ai/gemma-4-abliterated:E2b-qat"))
"""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional

from AI_Author.utils.logger import setup_logger

logger = setup_logger("AI_Author.Inference.OllamaWriter")

_META_TAIL_RE = re.compile(
    r"\n+(?:VERSE WORD COUNT|SHARPER PAYLOAD|EXPLANATION|WORD COUNT|NOTE|NOTES):.*$", re.DOTALL | re.IGNORECASE
)


def list_ollama_models(host: str = "http://localhost:11434", timeout: float = 10) -> List[str]:
    """Names of the models installed in Ollama. Raises ConnectionError if Ollama is not running."""
    try:
        with urllib.request.urlopen(host.rstrip("/") + "/api/tags", timeout=timeout) as r:
            return sorted(m["name"] for m in json.load(r).get("models", []))
    except (urllib.error.URLError, OSError) as e:
        raise ConnectionError(f"Ollama is not reachable at {host} (is `ollama serve` running?): {e}") from e


class OllamaWriter:
    """Calls Ollama's /api/chat. Same generate() signature as GGUFWriter."""

    def __init__(
        self,
        model: str,
        host: str = "http://localhost:11434",
        n_ctx: int = 4096,
        timeout: float = 600.0,
        keep_alive: str = "30m",
        retries: int = 2,
    ):
        self.model = model
        self.host = host.rstrip("/")
        self.url = self.host + "/api/chat"
        self.n_ctx = n_ctx
        self.timeout = timeout
        self.keep_alive = keep_alive
        self.retries = retries
        names = set(list_ollama_models(self.host))
        if model not in names and f"{model}:latest" not in names:
            raise ValueError(f"Ollama model '{model}' is not installed. Installed: {sorted(names)}")
        logger.info(f"Using Ollama model '{model}' (num_ctx={n_ctx}).")

    def _chat(self, system_prompt: str, user_prompt: str, options: Dict[str, Any], fmt: Optional[dict] = None) -> str:
        payload: Dict[str, Any] = {
            "model": self.model,
            "stream": False,
            "think": False,
            "keep_alive": self.keep_alive,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "options": {"num_ctx": self.n_ctx, **options},
        }
        if fmt is not None:
            payload["format"] = fmt
        body = json.dumps(payload).encode("utf-8")
        last_err: Optional[Exception] = None
        for attempt in range(1, self.retries + 2):
            req = urllib.request.Request(self.url, data=body, headers={"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    return (json.load(r).get("message") or {}).get("content", "")
            except (urllib.error.URLError, OSError, json.JSONDecodeError) as e:
                last_err = e
                if attempt <= self.retries:
                    wait = min(30, 5 * attempt)
                    logger.warning(f"Ollama request failed ({e}); retry {attempt}/{self.retries} in {wait}s.")
                    time.sleep(wait)
        raise ConnectionError(f"Ollama request to '{self.model}' failed after {self.retries + 1} attempts: {last_err}")

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 300,
        temperature: float = 0.7,
        top_p: float = 0.9,
        repeat_penalty: float = 1.15,
    ) -> str:
        text = self._chat(system_prompt, user_prompt, {
            "num_predict": max_tokens,
            "temperature": temperature,
            "top_p": top_p,
            "repeat_penalty": repeat_penalty,
        })
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
        return _META_TAIL_RE.sub("", text).strip()

    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema: dict,
        max_tokens: int = 3000,
        temperature: float = 0.7,
        attempts: int = 3,
    ) -> dict:
        """Structured output: Ollama constrains the reply to `schema` (JSON Schema); the result is parsed."""
        last = ""
        for attempt in range(1, attempts + 1):
            last = self._chat(system_prompt, user_prompt, {"num_predict": max_tokens, "temperature": temperature}, schema)
            try:
                return json.loads(last)
            except json.JSONDecodeError:
                logger.warning(f"Model returned invalid or truncated JSON (attempt {attempt}/{attempts}).")
        raise ValueError(f"Model '{self.model}' gave no valid JSON after {attempts} attempts. Last reply: {last[:300]}")
