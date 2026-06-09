"""Shared helpers for extractors."""

from __future__ import annotations

import json
from typing import Any

from pydantic import BaseModel


class Extractor:
    """Interface every extractor implements."""

    name: str = "base"

    def extract(self, text: str, model: type[BaseModel]) -> dict[str, Any]:  # pragma: no cover
        raise NotImplementedError


def schema_prompt(model: type[BaseModel]) -> str:
    """A compact JSON-schema description of the target model for an LLM prompt."""
    return json.dumps(model.model_json_schema(), indent=2)


def parse_json_object(raw: str) -> dict[str, Any]:
    """Pull the first JSON object out of an LLM response.

    Models sometimes wrap the JSON in a ```json fence or surround it with a
    sentence (which may itself contain braces). Try the whole string first,
    then scan for the first position that decodes as a JSON object, so leading
    or trailing prose is ignored without relying on brace counting.
    """
    text = raw.strip()
    try:
        whole = json.loads(text)
        if isinstance(whole, dict):
            return whole
    except json.JSONDecodeError:
        pass

    decoder = json.JSONDecoder()
    for index, char in enumerate(text):
        if char != "{":
            continue
        try:
            obj, _ = decoder.raw_decode(text, index)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            return obj
    raise ValueError("no JSON object found in model response")
