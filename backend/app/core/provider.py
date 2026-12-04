import logging
from contextlib import contextmanager

import httpx
from google import genai
from google.genai import types
from google.genai.errors import APIError

from app.core.config import settings

logger = logging.getLogger(__name__)

RETRYABLE_STATUS_CODES = (
    500,
    502,
    503,
    504,
)

FALLBACK_STATUS_CODES = (
    429,
    *RETRYABLE_STATUS_CODES,
)

REQUEST_TIMEOUT_MS = 15000
MAX_REQUEST_ATTEMPTS = 2


def build_http_options() -> types.HttpOptions:

    return types.HttpOptions(
        timeout=REQUEST_TIMEOUT_MS,
        retry_options=types.HttpRetryOptions(
            attempts=MAX_REQUEST_ATTEMPTS,
            initial_delay=1.0,
            max_delay=4.0,
            exp_base=2.0,
            jitter=1.0,
            http_status_codes=list(RETRYABLE_STATUS_CODES),
        ),
    )


@contextmanager
def provider_client(
    operation: str,
    model: str | None = None,
):

    try:
        with genai.Client(
            api_key=(settings.gemini_api_key.get_secret_value()),
            http_options=build_http_options(),
        ) as client:
            yield client

    except APIError as exc:
        message = str(exc).lower()

        if "location is not supported" in message:
            reason = "UNSUPPORTED_LOCATION"
        elif "api key" in message and (
            "not valid" in message
            or "invalid" in message
            or "expired" in message
        ):
            reason = "INVALID_API_KEY"
        elif "billing" in message:
            reason = "BILLING_REQUIRED"
        elif "quota" in message:
            reason = "QUOTA_EXCEEDED"
        elif "permission" in message:
            reason = "PERMISSION_DENIED"
        elif "failed_precondition" in message:
            reason = "FAILED_PRECONDITION"
        elif "invalid_argument" in message:
            reason = "INVALID_ARGUMENT"
        else:
            reason = "UNCLASSIFIED"

        logger.warning(
            "Provider API failure: operation=%s model=%s status=%s reason=%s",
            operation,
            model,
            exc.code,
            reason,
        )

        raise

    except httpx.TransportError as exc:
        logger.warning(
            "Provider transport failure: operation=%s model=%s error=%s",
            operation,
            model,
            type(exc).__name__,
        )

        raise
