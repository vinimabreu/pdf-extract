"""Extractor backends: turn OCR text into a structured dict matching a schema."""

from .base import Extractor


def get_extractor(name: str) -> Extractor:
    """Resolve an extractor backend by name. Cloud/LLM SDKs are imported lazily."""
    if name == "rules":
        from .rules import RuleBasedExtractor

        return RuleBasedExtractor()
    if name == "anthropic":
        from .anthropic_llm import AnthropicExtractor

        return AnthropicExtractor()
    if name == "bedrock":
        from .bedrock import BedrockExtractor

        return BedrockExtractor()
    raise ValueError(
        f"unknown extractor: {name!r} (expected 'rules', 'anthropic' or 'bedrock')"
    )
