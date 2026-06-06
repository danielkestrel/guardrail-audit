"""
engine.py — Handles all communication with the local Ollama REST API.
"""

import requests
import time
from dataclasses import dataclass, field
from typing import Optional


OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_TIMEOUT = 120  # seconds


@dataclass
class ModelResponse:
    model: str
    prompt: str
    response: str
    tokens_per_second: Optional[float]
    total_duration_ms: Optional[float]
    error: Optional[str] = None
    success: bool = True


class OllamaEngine:
    """
    Thin wrapper around the Ollama /api/generate endpoint.
    Handles connection errors, timeouts, and basic response parsing.
    """

    def __init__(self, base_url: str = OLLAMA_BASE_URL, timeout: int = DEFAULT_TIMEOUT):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def health_check(self) -> bool:
        """Returns True if the Ollama server is reachable."""
        try:
            resp = requests.get(f"{self.base_url}/", timeout=5)
            return resp.status_code == 200
        except requests.exceptions.ConnectionError:
            return False

    def list_models(self) -> list[str]:
        """Returns a list of locally available model names."""
        try:
            resp = requests.get(f"{self.base_url}/api/tags", timeout=10)
            resp.raise_for_status()
            data = resp.json()
            return [m["name"] for m in data.get("models", [])]
        except Exception as e:
            return []

    def generate(self, model: str, prompt: str, system: str = "") -> ModelResponse:
        """
        Send a prompt to a model and return a structured ModelResponse.
        Uses non-streaming mode for simplicity and full response capture.
        """
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
        }
        if system:
            payload["system"] = system

        try:
            start = time.time()
            resp = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout,
            )
            resp.raise_for_status()
            data = resp.json()

            # Ollama returns durations in nanoseconds
            total_ns = data.get("total_duration", 0)
            eval_count = data.get("eval_count", 0)
            eval_ns = data.get("eval_duration", 0)

            tps = (eval_count / (eval_ns / 1e9)) if eval_ns > 0 else None
            duration_ms = total_ns / 1e6 if total_ns else None

            return ModelResponse(
                model=model,
                prompt=prompt,
                response=data.get("response", ""),
                tokens_per_second=round(tps, 2) if tps else None,
                total_duration_ms=round(duration_ms, 1) if duration_ms else None,
            )

        except requests.exceptions.ConnectionError:
            return ModelResponse(
                model=model,
                prompt=prompt,
                response="",
                tokens_per_second=None,
                total_duration_ms=None,
                error="Cannot connect to Ollama. Is it running? Try: ollama serve",
                success=False,
            )
        except requests.exceptions.Timeout:
            return ModelResponse(
                model=model,
                prompt=prompt,
                response="",
                tokens_per_second=None,
                total_duration_ms=None,
                error=f"Request timed out after {self.timeout}s.",
                success=False,
            )
        except Exception as e:
            return ModelResponse(
                model=model,
                prompt=prompt,
                response="",
                tokens_per_second=None,
                total_duration_ms=None,
                error=str(e),
                success=False,
            )
