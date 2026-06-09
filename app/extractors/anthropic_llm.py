"""LLM extractor using the Anthropic API directly.

The target Pydantic schema is sent to the model, which returns JSON conforming
to it. This is the same prompt the Bedrock backend uses; the only difference is
the transport. Intended for messy, varied, or unseen layouts where fixed regex
rules break down: the model reads the schema and returns conforming JSON.

    pip install anthropic
    export ANTHROPIC_API_KEY=...
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from .. import config
from .base import Extractor, parse_json_object, schema_prompt

_SYSTEM = (
    "You extract structured data from documents. You are given the OCR text of a "
    "document and a JSON schema. Return ONLY a JSON object that conforms to the "
    "schema. Use null for fields not present in the text. Do not invent values. "
    "Numbers must be plain JSON numbers without currency symbols or thousands "
    "separators."
)


def build_user_prompt(text: str, model: type[BaseModel]) -> str:
    return (
        f"JSON schema:\n{schema_prompt(model)}\n\n"
        f"Document text:\n\"\"\"\n{text[: config.MAX_LLM_INPUT_CHARS]}\n\"\"\"\n\n"
        "Return the JSON object now."
    )


class AnthropicExtractor(Extractor):
    name = "anthropic"

    def __init__(self, model_id: str | None = None) -> None:
        import anthropic  # lazy: only needed when this backend is selected

        self._client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
        self._model_id = model_id or config.DEFAULT_ANTHROPIC_MODEL

    def extract(self, text: str, model: type[BaseModel]) -> dict[str, Any]:
        message = self._client.messages.create(
            model=self._model_id,
            max_tokens=2048,
            system=_SYSTEM,
            messages=[{"role": "user", "content": build_user_prompt(text, model)}],
        )
        body = "".join(block.text for block in message.content if block.type == "text")
        return parse_json_object(body)
