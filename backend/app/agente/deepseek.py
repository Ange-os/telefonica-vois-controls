from __future__ import annotations

import json
from typing import Any

import httpx

from app.config import settings


class DeepSeekClient:
    def __init__(self) -> None:
        self.api_key = settings.deepseek_api_key.strip()
        self.base_url = settings.deepseek_base_url.rstrip("/")
        self.model = settings.deepseek_model

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    async def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        if not self.enabled:
            raise RuntimeError("DeepSeek API key no configurada")

        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.2,
            # Sin razonamiento: menor latencia y no hay que reenviar reasoning_content entre tools
            "thinking": {"type": "disabled"},
        }
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.base_url}/v1/chat/completions",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        choice = data["choices"][0]["message"]
        return choice


    async def transcribir(self, audio_wav: bytes) -> str:
        """Voz a texto (DeepSeek ASR). El audio solo existe en memoria."""
        if not self.enabled:
            raise RuntimeError("DeepSeek API key no configurada")
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.base_url}/v1/tools/asr",
                headers={"Authorization": f"Bearer {self.api_key}"},
                files={"file": ("voz.wav", audio_wav, "audio/wav")},
            )
            response.raise_for_status()
            data = response.json()
        return str(data.get("text") or "").strip()


def message_content(choice: dict[str, Any]) -> str:
    content = choice.get("content") or ""
    return content if isinstance(content, str) else json.dumps(content)
