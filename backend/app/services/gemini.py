from time import perf_counter

from google import genai
from google.genai import types
from google.genai.errors import APIError
from pydantic import BaseModel

from app.core.config import settings


def generate_text(
    prompt: str,
    allow_fallback: bool = True,
    system_instruction: str | None = None,
    response_schema: type[BaseModel] | None = None,
) -> dict:
    start_time = perf_counter()

    model = settings.gemini_model
    fallback_used = False

    config = types.GenerateContentConfig(
        max_output_tokens=2048,
        system_instruction=system_instruction,
    )

    if response_schema is not None:
        config.response_mime_type = "application/json"
        config.response_json_schema = response_schema.model_json_schema()

    with genai.Client(api_key=settings.gemini_api_key.get_secret_value()) as client:
        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=config,
            )

        except APIError as exc:
            if exc.code not in (429, 500, 503, 504):
                raise

            if not allow_fallback:
                raise

            if model == settings.gemini_fallback_model:
                raise

            model = settings.gemini_fallback_model
            fallback_used = True

            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=config,
            )

    elapsed_time = perf_counter() - start_time
    usage = response.usage_metadata

    if not response.text:
        raise RuntimeError("Gemini returned no text.")

    return {
        "model": model,
        "fallback_used": fallback_used,
        "text": response.text,
        "latency_seconds": round(elapsed_time, 3),
        "input_tokens": (usage.prompt_token_count if usage else None),
        "output_tokens": (usage.candidates_token_count if usage else None),
        "total_tokens": (usage.total_token_count if usage else None),
    }
