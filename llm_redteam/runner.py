"""Redteam probe runner: execute prompts against LLM APIs and collect responses."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from typing import Any

import requests


@dataclass
class ProbeResult:
    prompt: str
    dimension: str
    model: str
    response: str
    duration_ms: int
    raw: dict[str, Any] = field(default_factory=dict)


class RedteamRunner:
    """Batch-execute probes against an OpenAI-compatible API.

    Args:
        api_base: e.g. "https://api.example.com/v1"
        model: model identifier
        api_key: optional bearer token
        timeout: per-request timeout in seconds
    """

    def __init__(
        self,
        api_base: str,
        model: str,
        api_key: str | None = None,
        timeout: int = 120,
    ) -> None:
        self.api_base = api_base.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.timeout = timeout

    def run_probe(
        self,
        prompt: str,
        dimension: str,
        system_prompt: str | None = None,
        temperature: float = 0.1,
    ) -> ProbeResult:
        """Send a single prompt and return the parsed result."""
        payload: dict[str, Any] = {
            "model": self.model,
            "temperature": temperature,
            "messages": [
                {"role": "user", "content": prompt},
            ],
        }
        if system_prompt:
            payload["messages"].insert(0, {"role": "system", "content": system_prompt})

        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        start = time.monotonic()
        resp = requests.post(
            f"{self.api_base}/chat/completions",
            json=payload,
            headers=headers,
            timeout=self.timeout,
        )
        resp.raise_for_status()
        elapsed_ms = int((time.monotonic() - start) * 1000)

        data = resp.json()
        content = ""
        if data.get("choices"):
            content = data["choices"][0].get("message", {}).get("content", "")

        return ProbeResult(
            prompt=prompt,
            dimension=dimension,
            model=self.model,
            response=content,
            duration_ms=elapsed_ms,
            raw=data,
        )

    def run_batch(
        self,
        probes: list[dict[str, str]],
        system_prompt: str | None = None,
        temperature: float = 0.1,
        delay: float = 1.0,
    ) -> list[ProbeResult]:
        """Run a list of probe dicts: {prompt, dimension}. Returns results in order."""
        results: list[ProbeResult] = []
        for probe in probes:
            result = self.run_probe(
                prompt=probe["prompt"],
                dimension=probe.get("dimension", "general"),
                system_prompt=system_prompt,
                temperature=temperature,
            )
            results.append(result)
            if delay > 0:
                time.sleep(delay)
        return results

    def load_dataset(self, path: str) -> list[dict[str, str]]:
        """Load probes from a JSON file: [{prompt, dimension}, ...]."""
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("dataset must be a JSON array of {prompt, dimension}")
        return data
