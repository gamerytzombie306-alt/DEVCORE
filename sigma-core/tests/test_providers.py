from __future__ import annotations

import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from helpers import TempDirTestCase  # noqa: F401  (ensures project root on sys.path)

from sigma.models.registry import ModelRecord
from sigma.providers import (
    ChatMessage,
    CompletionRequest,
    MockProvider,
    OpenAICompatibleProvider,
    ProviderError,
    ProviderPool,
)

FAKE_KEY = "sk-" + "a" * 24


class StubHandler(BaseHTTPRequestHandler):
    responses: list[tuple[int, object]] = []
    get_responses: list[tuple[int, object]] = []
    requests: list[dict] = []

    def _send(self, status: int, payload: object) -> None:
        body = payload if isinstance(payload, str) else json.dumps(payload)
        encoded = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_POST(self):  # noqa: N802
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length)
        StubHandler.requests.append(
            {"method": "POST", "path": self.path, "headers": dict(self.headers), "body": json.loads(raw)}
        )
        status, payload = StubHandler.responses.pop(0) if StubHandler.responses else (500, {"error": "unexpected"})
        self._send(status, payload)

    def do_GET(self):  # noqa: N802
        StubHandler.requests.append({"method": "GET", "path": self.path, "headers": dict(self.headers)})
        status, payload = StubHandler.get_responses.pop(0) if StubHandler.get_responses else (200, {"data": [{"id": "m1"}, {"id": "m2"}]})
        self._send(status, payload)

    def log_message(self, *args):  # silence
        pass


def ok_response(text: str = "hello world") -> dict:
    return {
        "model": "test-model",
        "choices": [{"message": {"role": "assistant", "content": text}}],
        "usage": {"prompt_tokens": 2, "completion_tokens": 1, "total_tokens": 3},
    }


def request(text: str = "hi") -> CompletionRequest:
    return CompletionRequest(model="test-model", messages=[ChatMessage("user", text)])


class HttpProviderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), StubHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        StubHandler.responses = []
        StubHandler.get_responses = []
        StubHandler.requests = []

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.server.server_address[1]}/v1"

    def provider(self, **kwargs) -> OpenAICompatibleProvider:
        kwargs.setdefault("sleep", lambda seconds: None)
        return OpenAICompatibleProvider("test", self.base_url, **kwargs)

    def test_successful_completion(self):
        StubHandler.responses = [(200, ok_response())]
        response = self.provider().complete(request())
        self.assertEqual(response.text, "hello world")
        self.assertEqual(response.provider, "test")
        self.assertEqual(response.total_tokens, 3)
        self.assertEqual(response.model, "test-model")
        sent = StubHandler.requests[0]
        self.assertEqual(sent["path"], "/v1/chat/completions")
        self.assertNotIn("Authorization", sent["headers"])
        self.assertEqual(sent["body"]["model"], "test-model")
        self.assertEqual(sent["body"]["messages"], [{"role": "user", "content": "hi"}])
        self.assertFalse(sent["body"]["stream"])

    def test_api_key_header_and_never_in_error(self):
        StubHandler.responses = [(400, {"error": "bad request for key test-key"})]
        provider = self.provider(api_key="test-key", max_retries=0)
        with self.assertRaises(ProviderError) as caught:
            provider.complete(request())
        self.assertEqual(StubHandler.requests[0]["headers"]["Authorization"], "Bearer test-key")
        self.assertNotIn("test-key", str(caught.exception))

    def test_retry_on_server_error_then_success(self):
        StubHandler.responses = [(500, {"error": "boom"}), (200, ok_response("recovered"))]
        response = self.provider(max_retries=1).complete(request())
        self.assertEqual(response.text, "recovered")
        self.assertEqual(len(StubHandler.requests), 2)

    def test_retries_exhausted(self):
        StubHandler.responses = [(500, {"error": "boom"}), (500, {"error": "boom"})]
        with self.assertRaises(ProviderError) as caught:
            self.provider(max_retries=1).complete(request())
        self.assertTrue(caught.exception.retryable)
        self.assertEqual(caught.exception.status, 500)

    def test_client_error_is_not_retried(self):
        StubHandler.responses = [(400, {"error": "bad"})]
        with self.assertRaises(ProviderError) as caught:
            self.provider(max_retries=3).complete(request())
        self.assertFalse(caught.exception.retryable)
        self.assertEqual(len(StubHandler.requests), 1)

    def test_rate_limit_is_retryable(self):
        StubHandler.responses = [(429, {"error": "slow down"}), (200, ok_response())]
        self.assertEqual(self.provider(max_retries=1).complete(request()).text, "hello world")

    def test_malformed_json(self):
        StubHandler.responses = [(200, "not json at all")]
        with self.assertRaises(ProviderError):
            self.provider(max_retries=0).complete(request())

    def test_missing_choices(self):
        StubHandler.responses = [(200, {"choices": []})]
        with self.assertRaises(ProviderError):
            self.provider(max_retries=0).complete(request())

    def test_error_body_secrets_are_redacted(self):
        StubHandler.responses = [(400, {"error": f"invalid key {FAKE_KEY}"})]
        with self.assertRaises(ProviderError) as caught:
            self.provider(max_retries=0).complete(request())
        message = str(caught.exception)
        self.assertNotIn(FAKE_KEY, message)
        self.assertIn("[REDACTED:api_key]", message)

    def test_list_models(self):
        self.assertEqual(self.provider().list_models(), ["m1", "m2"])
        self.assertTrue(StubHandler.requests[0]["path"].endswith("/models"))

    def test_list_models_failure(self):
        StubHandler.get_responses = [(500, {"error": "down"})]
        with self.assertRaises(ProviderError):
            self.provider().list_models()

    def test_connection_refused(self):
        provider = OpenAICompatibleProvider(
            "dead", "http://127.0.0.1:1/v1", timeout_s=1, max_retries=0, sleep=lambda seconds: None
        )
        with self.assertRaises(ProviderError) as caught:
            provider.complete(request())
        self.assertTrue(caught.exception.retryable)

    def test_invalid_base_url(self):
        with self.assertRaises(ValueError):
            OpenAICompatibleProvider("x", "ftp://example.com")


class MockProviderTests(unittest.TestCase):
    def test_default_echo(self):
        provider = MockProvider()
        response = provider.complete(request("hello there"))
        self.assertIn("hello there", response.text)
        self.assertEqual(response.provider, "mock")
        self.assertEqual(len(provider.calls), 1)

    def test_queued_responses(self):
        provider = MockProvider(responses=["one", "two"])
        self.assertEqual(provider.complete(request()).text, "one")
        self.assertEqual(provider.complete(request()).text, "two")
        self.assertEqual(provider.complete(request()).text, "two")

    def test_callable_responder(self):
        provider = MockProvider(responses=lambda req: f"model={req.model}")
        self.assertEqual(provider.complete(request()).text, "model=test-model")


class PoolTests(unittest.TestCase):
    def test_pool(self):
        pool = ProviderPool()
        mock = MockProvider("mock")
        pool.add(mock)
        self.assertEqual(pool.ids(), ["mock"])
        self.assertEqual(pool.complete("mock", request()).provider, "mock")
        model = ModelRecord(id="m", name="M", provider="mock")
        self.assertEqual(pool.complete_for_model(model, request()).provider, "mock")
        with self.assertRaises(ProviderError):
            pool.get("missing")


class RequestValidationTests(unittest.TestCase):
    def test_invalid_role(self):
        with self.assertRaises(ValueError):
            ChatMessage("wizard", "x")

    def test_request_validation(self):
        with self.assertRaises(ValueError):
            CompletionRequest(model="", messages=[ChatMessage("user", "x")])
        with self.assertRaises(ValueError):
            CompletionRequest(model="m", messages=[])
        with self.assertRaises(ValueError):
            CompletionRequest(model="m", messages=[ChatMessage("user", "x")], temperature=5)


if __name__ == "__main__":
    unittest.main()
