import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx
from app.core.provider import build_http_options
from app.services.gemini import generate_text
from google import genai
from google.genai.errors import APIError


def fake_api_error(code):

    return APIError(
        code,
        {
            "error": {
                "code": code,
                "message": "Simulated provider failure",
                "status": "UNKNOWN",
            }
        },
    )


def fake_generation_response():

    return SimpleNamespace(
        text="OK",
        usage_metadata=SimpleNamespace(
            prompt_token_count=10,
            candidates_token_count=1,
            total_token_count=11,
        ),
    )


class TestProviderConfiguration(unittest.TestCase):
    def test_http_configuration(self):

        options = build_http_options()

        self.assertEqual(
            options.timeout,
            15000,
        )

        self.assertEqual(
            options.retry_options.attempts,
            2,
        )

        self.assertEqual(
            set(options.retry_options.http_status_codes),
            {500, 502, 503, 504},
        )

        self.assertNotIn(
            429,
            options.retry_options.http_status_codes,
        )

    def simulate_requests(self, statuses):

        calls = []

        def handler(request):

            index = len(calls)

            calls.append(request.method)

            status = statuses[min(index, len(statuses) - 1)]

            if status == 200:
                return httpx.Response(
                    200,
                    json={
                        "candidates": [
                            {
                                "content": {
                                    "role": "model",
                                    "parts": [{"text": "OK"}],
                                },
                                "finishReason": "STOP",
                            }
                        ],
                    },
                )

            return httpx.Response(
                status,
                json={
                    "error": {
                        "code": status,
                        "message": "Simulated failure",
                        "status": "UNKNOWN",
                    }
                },
            )

        options = build_http_options()

        options.retry_options.initial_delay = 0.01
        options.retry_options.max_delay = 0.02
        options.retry_options.jitter = 0.01

        options.client_args = {"transport": httpx.MockTransport(handler)}

        result = None
        error = None

        try:
            with genai.Client(
                api_key="local-test-key",
                http_options=options,
            ) as client:
                result = client.models.generate_content(
                    model="test-model",
                    contents="Reply OK.",
                )

        except APIError as exc:
            error = exc

        return calls, result, error

    def test_retry_after_503(self):

        calls, result, error = self.simulate_requests([503, 200])

        self.assertEqual(len(calls), 2)
        self.assertIsNone(error)
        self.assertEqual(result.text, "OK")

    def test_retry_limit(self):

        calls, _, error = self.simulate_requests([503])

        self.assertEqual(len(calls), 2)
        self.assertEqual(error.code, 503)

    def test_no_retry_on_400(self):

        calls, _, error = self.simulate_requests([400])

        self.assertEqual(len(calls), 1)
        self.assertEqual(error.code, 400)

    def test_no_retry_on_429(self):

        calls, _, error = self.simulate_requests([429])

        self.assertEqual(len(calls), 1)
        self.assertEqual(error.code, 429)


class TestGenerationFallback(unittest.TestCase):
    def setUp(self):

        self.settings_patch = patch(
            "app.services.gemini.settings",
            SimpleNamespace(
                gemini_model="primary-model",
                gemini_fallback_model="fallback-model",
            ),
        )

        self.settings_patch.start()
        self.addCleanup(self.settings_patch.stop)

    @patch("app.services.gemini.generate_for_model")
    def test_primary_success(self, generate):

        generate.return_value = fake_generation_response()

        result = generate_text("Test question")

        self.assertEqual(
            result["model"],
            "primary-model",
        )

        self.assertFalse(result["fallback_used"])
        self.assertEqual(result["total_tokens"], 11)
        self.assertEqual(generate.call_count, 1)

    @patch("app.services.gemini.generate_for_model")
    def test_fallback_after_503(self, generate):

        generate.side_effect = [
            fake_api_error(503),
            fake_generation_response(),
        ]

        result = generate_text(
            "Test question",
            allow_fallback=True,
        )

        self.assertTrue(result["fallback_used"])

        self.assertEqual(
            result["model"],
            "fallback-model",
        )

        self.assertEqual(generate.call_count, 2)

    @patch("app.services.gemini.generate_for_model")
    def test_fallback_disabled(self, generate):

        generate.side_effect = fake_api_error(503)

        with self.assertRaises(APIError):
            generate_text(
                "Test question",
                allow_fallback=False,
            )

        self.assertEqual(generate.call_count, 1)

    @patch("app.services.gemini.generate_for_model")
    def test_no_fallback_on_400(self, generate):

        generate.side_effect = fake_api_error(400)

        with self.assertRaises(APIError):
            generate_text(
                "Test question",
                allow_fallback=True,
            )

        self.assertEqual(generate.call_count, 1)


if __name__ == "__main__":
    unittest.main()
