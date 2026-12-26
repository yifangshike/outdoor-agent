"""LLM client wrapper (OpenAI-compatible API).

Day 1 core idea:
- The model has no memory. Every request must carry the full `messages` history.
- Roles: system (rules/persona), user (human), assistant (model replies).
- Mock mode lets you learn the code flow before you have an API key.
"""
from __future__ import annotations

from dataclasses import dataclass

from app.config import settings


@dataclass
class ChatResult:
    text: str
    model: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None


class MockLLM:
    """Fake model for offline learning. Echoes context size so you can
    *see* that history is passed in every time."""

    def chat(self, messages: list[dict[str, str]]) -> ChatResult:
        last_user = next(
            (m["content"] for m in reversed(messages) if m["role"] == "user"), ""
        )
        text = (
            f"[Mock 回复] 我收到了 {len(messages)} 条历史消息。"
            f"你刚才说的是：「{last_user}」。"
            "配置真实 API Key 并把 LLM_MOCK 改为 0 后，这里会变成真模型回答。"
        )
        return ChatResult(text=text, model="mock")


class OpenAICompatibleLLM:
    """Works with DeepSeek / Qwen / OpenAI style endpoints.

    Switching provider = changing base_url + model + api_key in .env.
    """

    def __init__(self) -> None:
        if not settings.api_key:
            raise RuntimeError(
                "LLM_API_KEY is empty. Copy .env.example to .env, fill in your key, "
                "or set LLM_MOCK=1 to run offline."
            )
        from openai import OpenAI

        self.client = OpenAI(api_key=settings.api_key, base_url=settings.base_url)

    def chat(self, messages: list[dict[str, str]]) -> ChatResult:
        response = self.client.chat.completions.create(
            model=settings.model,
            messages=messages,
            temperature=settings.temperature,
        )
        usage = response.usage
        return ChatResult(
            text=response.choices[0].message.content or "",
            model=settings.model,
            prompt_tokens=usage.prompt_tokens if usage else None,
            completion_tokens=usage.completion_tokens if usage else None,
        )


def build_llm():
    return MockLLM() if settings.mock else OpenAICompatibleLLM()
