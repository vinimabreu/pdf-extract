"""LLM extractor using Amazon Bedrock.

Same extraction prompt as the Anthropic backend, sent through the Bedrock
``Converse`` API, which gives one model-agnostic call shape across foundation
models. Pick the model with --bedrock-model-id (or BEDROCK_MODEL_ID); it must
be one your account and region have access to.

    pip install boto3   # and configure AWS credentials with Bedrock access
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from .. import config
from .anthropic_llm import _SYSTEM, build_user_prompt
from .base import Extractor, parse_json_object


class BedrockExtractor(Extractor):
    name = "bedrock"

    def __init__(self, model_id: str | None = None, region: str | None = None) -> None:
        import boto3  # lazy: only needed when this backend is selected

        self._client = boto3.client(
            "bedrock-runtime", region_name=region or config.DEFAULT_AWS_REGION
        )
        self._model_id = model_id or config.DEFAULT_BEDROCK_MODEL_ID

    def extract(self, text: str, model: type[BaseModel]) -> dict[str, Any]:
        response = self._client.converse(
            modelId=self._model_id,
            system=[{"text": _SYSTEM}],
            messages=[{"role": "user", "content": [{"text": build_user_prompt(text, model)}]}],
            inferenceConfig={"maxTokens": 2048, "temperature": 0.0},
        )
        body = response["output"]["message"]["content"][0]["text"]
        return parse_json_object(body)
