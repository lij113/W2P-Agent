"""LLM client — thin wrapper around OpenAI SDK for any compatible API."""

import os
from typing import AsyncIterator, List, Optional

from openai import AsyncOpenAI
from pydantic import BaseModel


class Message(BaseModel):
    role: str
    content: str


class LLMClient:
    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.base_url = base_url or os.environ.get(
            "W2P_LLM_URL",
            os.environ.get("CUSTOM_LLM_URL", "https://api.openai.com/v1"),
        )
        self.api_key = api_key or os.environ.get(
            "W2P_LLM_KEY",
            os.environ.get("CUSTOM_LLM_API_KEY", os.environ.get("OPENAI_API_KEY", "")),
        )
        self.model = model or os.environ.get(
            "W2P_LLM_MODEL",
            os.environ.get("CUSTOM_MODEL", os.environ.get("OPENAI_MODEL", "gpt-4.1")),
        )
        self.client = AsyncOpenAI(base_url=self.base_url, api_key=self.api_key)

    async def stream(
        self,
        messages: List[Message],
        max_tokens: int = 4096,
    ) -> AsyncIterator[str]:
        formatted = [{"role": m.role, "content": m.content} for m in messages]
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=formatted,
            max_tokens=max_tokens,
            stream=True,
        )
        async for chunk in response:
            delta = chunk.choices[0].delta if chunk.choices else None
            if delta and delta.content:
                yield delta.content

    async def complete(
        self,
        messages: List[Message],
        max_tokens: int = 4096,
    ) -> str:
        result = ""
        async for chunk in self.stream(messages, max_tokens):
            result += chunk
        return result
