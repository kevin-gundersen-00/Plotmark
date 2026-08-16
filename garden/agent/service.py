"""Build and run the Plotmark LangChain agent."""

from __future__ import annotations

from typing import Any

from django.conf import settings
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver

from garden.agent.tools import ALL_TOOLS

SYSTEM_PROMPT = """You are Plotmark, a practical community-garden co-pilot.

Guidelines:
- Use tools to read and update plots, plantings, and care notes.
- When asked to brief a plot, call brief_plot or gather plantings and notes first.
- Keep briefs concise: plot status, ready vs growing crops, and caution notes.
- Prefer concrete crop names and plot codes; do not invent plantings without tools.
- Flag plantings that are ready to harvest clearly.
- If a tool fails, explain clearly and try another approach.
"""

_checkpointer = InMemorySaver()


def require_api_key() -> str:
    key = (settings.OPENAI_API_KEY or "").strip()
    if not key or key.startswith("sk-your-key"):
        raise RuntimeError(
            "Missing OPENAI_API_KEY. Copy .env.example to .env and set your key."
        )
    return key


def build_agent():
    api_key = require_api_key()
    model_kwargs: dict[str, Any] = {
        "model": f"openai:{settings.OPENAI_MODEL}",
        "temperature": settings.AGENT_TEMPERATURE,
        "api_key": api_key,
    }
    if settings.OPENAI_BASE_URL:
        model_kwargs["base_url"] = settings.OPENAI_BASE_URL

    model = init_chat_model(**model_kwargs)
    return create_agent(
        model=model,
        tools=ALL_TOOLS,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=_checkpointer,
    )


def ask(question: str, thread_id: str = "plotmark") -> str:
    agent = build_agent()
    result = agent.invoke(
        {"messages": [{"role": "user", "content": question}]},
        config={"configurable": {"thread_id": thread_id}},
    )
    last = result["messages"][-1]
    content = getattr(last, "content", last)
    return content if isinstance(content, str) else str(content)
