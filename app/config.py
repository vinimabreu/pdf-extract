"""Central settings. No secrets here: credentials come from the environment."""

import os

# --- OCR ---------------------------------------------------------------------

# A page is treated as "born-digital" (real text layer) when its embedded text
# has at least this many non-whitespace characters. Below the threshold the page
# is rasterized and sent through OCR instead.
TEXT_LAYER_MIN_CHARS = 20

# DPI used when rasterizing a page for OCR. 300 is the usual sweet spot for
# Tesseract: high enough for small fonts, low enough to stay fast.
OCR_RASTER_DPI = 300

# Passed to Tesseract. --psm 6 = "assume a single uniform block of text", which
# suits invoices and forms better than the default page-segmentation mode.
TESSERACT_CONFIG = "--psm 6"

# --- Cloud models ------------------------------------------------------------

# Anthropic API model. Override with --model or ANTHROPIC_MODEL; set it to a
# model your API key has access to.
DEFAULT_ANTHROPIC_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-6")

# Bedrock model id. Current Claude models on Bedrock need a cross-region
# inference profile id (the "us."/"eu."/"apac." prefix), not the bare model id,
# for on-demand Converse; the bare id raises a ValidationException. The prefix
# must match the region below. Override with --bedrock-model-id or
# BEDROCK_MODEL_ID to a profile your account and region have access to.
DEFAULT_BEDROCK_MODEL_ID = os.environ.get(
    "BEDROCK_MODEL_ID", "us.anthropic.claude-3-5-sonnet-20241022-v2:0"
)

# AWS region for Textract and Bedrock. Falls back to the standard AWS env vars.
DEFAULT_AWS_REGION = os.environ.get("AWS_REGION", os.environ.get("AWS_DEFAULT_REGION", "us-east-1"))

# Upper bound on the OCR text handed to an LLM, to keep token use predictable.
MAX_LLM_INPUT_CHARS = 60_000
