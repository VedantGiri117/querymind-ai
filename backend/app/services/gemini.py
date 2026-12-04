import logging
from time import perf_counter

from google.genai import types
from google.genai.errors import APIError
from pydantic import BaseModel

from app.core.config import settings
from app.core.provider import (
    FALLBACK_STATUS_CODES,
    provider_client,
)

logger = logging.getLogger(__name__)


def generate_for_model(
    model: str,
    prompt: str,
    config: types.GenerateContentConfig,
):

    with provider_client(
        operation="generation",
        model=model,
    ) as client:
        return client.models.generate_content(
            model=model,
            contents=prompt,
            config=config,
        )


def generate_text(
    prompt: str,
    allow_fallback: bool = True,
    system_instruction: str | None = None,
    response_schema: type[BaseModel] | None = None,
) -> dict:

    started_at = perf_counter()

    primary_model = settings.gemini_model
    fallback_model = settings.gemini_fallback_model

    config = types.GenerateContentConfig(
        max_output_tokens=2048,
        system_instruction=system_instruction,
    )

    if response_schema is not None:
        config.response_mime_type = "application/json"

        config.response_json_schema = response_schema.model_json_schema()

    model = primary_model
    fallback_used = False

    try:
        response = generate_for_model(
            model,
            prompt,
            config,
        )

    except APIError as exc:
        if (
            not allow_fallback
            or exc.code not in FALLBACK_STATUS_CODES
            or not fallback_model
            or fallback_model == primary_model
        ):
            raise

        logger.warning(
            "Generation fallback: primary=%s fallback=%s status=%s",
            primary_model,
            fallback_model,
            exc.code,
        )

        model = fallback_model
        fallback_used = True

        response = generate_for_model(
            model,
            prompt,
            config,
        )

    text = response.text

    if not text or not text.strip():
        raise RuntimeError("Gemini returned an empty response.")

    usage = response.usage_metadata

    return {
        "model": model,
        "fallback_used": fallback_used,
        "text": text,
        "latency_seconds": round(
            perf_counter() - started_at,
            3,
        ),
        "input_tokens": getattr(
            usage,
            "prompt_token_count",
            None,
        ),
        "output_tokens": getattr(
            usage,
            "candidates_token_count",
            None,
        ),
        "total_tokens": getattr(
            usage,
            "total_token_count",
            None,
        ),
    }
