"""
Modular LLM Provider Abstraction for VIDYA.
Supports OpenAI (and OpenAI-compatible APIs), Groq, Anthropic, and Ollama,
with transparent source-grounded extractive synthesis when no external LLM API key is configured.
"""

import logging
from typing import AsyncGenerator, Optional, Tuple

import httpx

from app.core.config import settings

logger = logging.getLogger("vidya.llm")


class LLMProviderService:
    """Unified async LLM interface supporting non-streaming and token streaming."""

    def __init__(self) -> None:
        self._unreachable_providers: set[str] = set()

    def resolve_active_provider(self, preferred: str = "auto") -> str:
        if settings.LLM_PROVIDER.lower() == "extractive":
            return "extractive"
        pref = (preferred or settings.LLM_PROVIDER or "auto").lower()
        if pref == "openai" and settings.OPENAI_API_KEY and "openai" not in self._unreachable_providers:
            return "openai"
        if pref == "groq" and settings.GROQ_API_KEY and "groq" not in self._unreachable_providers:
            return "groq"
        if pref == "anthropic" and settings.ANTHROPIC_API_KEY and "anthropic" not in self._unreachable_providers:
            return "anthropic"
        if pref == "ollama" and "ollama" not in self._unreachable_providers:
            return "ollama"
        if pref == "extractive":
            return "extractive"

        # Auto-detection priority based on configured environment credentials
        if settings.OPENAI_API_KEY and "openai" not in self._unreachable_providers:
            return "openai"
        if settings.GROQ_API_KEY and "groq" not in self._unreachable_providers:
            return "groq"
        if settings.ANTHROPIC_API_KEY and "anthropic" not in self._unreachable_providers:
            return "anthropic"
        return "extractive"

    async def generate(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        provider_override: Optional[str] = None,
        model_override: Optional[str] = None,
        temperature: float = 0.2,
    ) -> Tuple[str, str]:
        """Returns (generated_text, active_provider_label)."""
        provider = self.resolve_active_provider(provider_override or settings.LLM_PROVIDER)

        if provider == "openai":
            try:
                from openai import AsyncOpenAI

                client = AsyncOpenAI(
                    api_key=settings.OPENAI_API_KEY,
                    base_url=settings.OPENAI_BASE_URL,
                    timeout=35.0,
                    max_retries=1,
                )
                model = model_override or settings.OPENAI_MODEL
                resp = await client.chat.completions.create(
                    model=model,
                    temperature=temperature,
                    max_tokens=settings.LLM_MAX_TOKENS,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                )
                return (resp.choices[0].message.content or "").strip(), f"openai:{model}"
            except Exception as exc:
                logger.warning(f"OpenAI provider unreachable or errored ({exc}); falling back to extractive synthesis.")
                return "", "extractive"

        if provider == "groq":
            try:
                from groq import AsyncGroq

                client = AsyncGroq(api_key=settings.GROQ_API_KEY, timeout=30.0, max_retries=1)
                model = model_override or settings.GROQ_MODEL
                resp = await client.chat.completions.create(
                    model=model,
                    temperature=temperature,
                    max_tokens=settings.LLM_MAX_TOKENS,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                )
                return (resp.choices[0].message.content or "").strip(), f"groq:{model}"
            except Exception as exc:
                logger.warning(f"Groq provider unreachable or errored ({exc}); falling back to extractive synthesis.")
                return "", "extractive"

        if provider == "anthropic":
            try:
                from anthropic import AsyncAnthropic

                client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY, timeout=35.0, max_retries=1)
                model = model_override or settings.ANTHROPIC_MODEL
                resp = await client.messages.create(
                    model=model,
                    max_tokens=settings.LLM_MAX_TOKENS,
                    temperature=temperature,
                    system=system_prompt,
                    messages=[{"role": "user", "content": user_prompt}],
                )
                text_blocks = [b.text for b in resp.content if hasattr(b, "text")]
                return "\n".join(text_blocks).strip(), f"anthropic:{model}"
            except Exception as exc:
                logger.warning(f"Anthropic provider unreachable or errored ({exc}); falling back to extractive synthesis.")
                return "", "extractive"

        if provider == "ollama":
            model = model_override or settings.OLLAMA_MODEL
            try:
                async with httpx.AsyncClient(timeout=45.0) as client:
                    resp = await client.post(
                        f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/chat",
                        json={
                            "model": model,
                            "stream": False,
                            "options": {"temperature": temperature},
                            "messages": [
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": user_prompt},
                            ],
                        },
                    )
                    resp.raise_for_status()
                    data = resp.json()
                    return (data.get("message", {}).get("content", "")).strip(), f"ollama:{model}"
            except Exception as exc:
                logger.warning(f"Ollama connection unavailable ({exc}), falling back to extractive synthesis.")
                return "", "extractive"

        return "", "extractive"

    async def stream_tokens(self, full_markdown: str, chunk_words: int = 4) -> AsyncGenerator[str, None]:
        """Stream validated grounded response cleanly in word chunks for SSE progressive rendering."""
        tokens = full_markdown.split(" ")
        for i in range(0, len(tokens), chunk_words):
            piece = " ".join(tokens[i : i + chunk_words])
            if i + chunk_words < len(tokens):
                piece += " "
            yield piece


llm_provider_service = LLMProviderService()
