"""
Unit tests for eigenstate_dictionary.client (Tier 2 SDK HTTP boundary).

All tests mock urllib.request.urlopen — no network calls are made.

Covers PRI-682 scope: 24 scenarios spanning init, headers, _request core,
verb shortcuts, read endpoints, write endpoints, error type, and the
auth-bypass health() branch.
"""
from __future__ import annotations

import io
import json
import urllib.error
from unittest.mock import MagicMock, patch

import pytest

from eigenstate_dictionary.client import (
    DEFAULT_API_URL,
    EigenstateDictionaryClient,
    EigenstateDictionaryError,
)


# ---------------------------------------------------------------------------
# Test helpers
# ---------------------------------------------------------------------------

def _mock_response(payload):
    """Return a MagicMock that behaves like the urlopen() context manager."""
    cm = MagicMock()
    resp = MagicMock()
    resp.read.return_value = json.dumps(payload).encode()
    cm.__enter__.return_value = resp
    cm.__exit__.return_value = False
    return cm


def _make_http_error(
    status: int,
    body,
    reason: str = "Server Error",
    url: str = "https://api.example.com/x",
) -> urllib.error.HTTPError:
    fp = io.BytesIO(body if isinstance(body, bytes) else body.encode())
    return urllib.error.HTTPError(url=url, code=status, msg=reason, hdrs={}, fp=fp)


# ---------------------------------------------------------------------------
# 1-3 Init / construction
# ---------------------------------------------------------------------------

class TestInit:
    def test_init_strips_trailing_slash_from_base_url(self):
        c = EigenstateDictionaryClient(api_key="eig_x", base_url="https://example.com/")
        assert c.base_url == "https://example.com"

    def test_init_keeps_default_timeout_when_unspecified(self):
        c = EigenstateDictionaryClient(api_key="eig_x")
        assert c.timeout == 30

    def test_init_accepts_custom_timeout(self):
        c = EigenstateDictionaryClient(api_key="eig_x", timeout=60)
        assert c.timeout == 60


# ---------------------------------------------------------------------------
# 4-5 Auth header
# ---------------------------------------------------------------------------

class TestHeaders:
    def test_headers_include_bearer_authorization(self):
        c = EigenstateDictionaryClient(api_key="eig_secret")
        h = c._headers()
        assert h["Authorization"] == "Bearer eig_secret"

    def test_headers_set_json_content_and_accept_types(self):
        c = EigenstateDictionaryClient(api_key="eig_x")
        h = c._headers()
        assert h["Content-Type"] == "application/json"
        assert h["Accept"] == "application/json"


# ---------------------------------------------------------------------------
# 6-11 _request core
# ---------------------------------------------------------------------------

class TestRequestCore:
    @patch("urllib.request.urlopen")
    def test_request_serializes_body_as_json(self, mock_urlopen):
        mock_urlopen.return_value = _mock_response({"ok": True})
        c = EigenstateDictionaryClient(api_key="eig_x", base_url="https://api.example.com")

        c._request("POST", "/x", body={"word": "ocean", "n": 1})

        req = mock_urlopen.call_args[0][0]
        assert req.data == json.dumps({"word": "ocean", "n": 1}).encode()

    @patch("urllib.request.urlopen")
    def test_request_url_encodes_query_params(self, mock_urlopen):
        mock_urlopen.return_value = _mock_response({"ok": True})
        c = EigenstateDictionaryClient(api_key="eig_x", base_url="https://api.example.com")

        c._request("GET", "/api/word", params={"word": "hello world", "lang": "en"})

        req = mock_urlopen.call_args[0][0]
        # urlencode uses quote_plus → space becomes '+'
        assert "word=hello+world" in req.full_url
        assert "lang=en" in req.full_url

    @patch("urllib.request.urlopen")
    def test_request_returns_parsed_json_on_2xx(self, mock_urlopen):
        mock_urlopen.return_value = _mock_response({"status": "ok", "n": 7})
        c = EigenstateDictionaryClient(api_key="eig_x")

        result = c._request("GET", "/x")

        assert result == {"status": "ok", "n": 7}

    @patch("urllib.request.urlopen")
    def test_request_raises_eigenstate_error_on_http_error_with_json_detail(self, mock_urlopen):
        mock_urlopen.side_effect = _make_http_error(404, '{"detail":"unknown word"}')
        c = EigenstateDictionaryClient(api_key="eig_x")

        with pytest.raises(EigenstateDictionaryError) as exc_info:
            c._request("GET", "/api/word", params={"word": "xyz"})

        err = exc_info.value
        assert err.status == 404
        assert err.detail == "unknown word"

    @patch("urllib.request.urlopen")
    def test_request_falls_back_to_reason_when_error_body_not_json(self, mock_urlopen):
        mock_urlopen.side_effect = _make_http_error(
            500, "internal server explosion", reason="Internal Server Error"
        )
        c = EigenstateDictionaryClient(api_key="eig_x")

        with pytest.raises(EigenstateDictionaryError) as exc_info:
            c._request("GET", "/x")

        assert exc_info.value.status == 500
        assert exc_info.value.detail == "Internal Server Error"

    @patch("urllib.request.urlopen")
    def test_request_passes_timeout_to_urlopen(self, mock_urlopen):
        mock_urlopen.return_value = _mock_response({"ok": True})
        c = EigenstateDictionaryClient(api_key="eig_x", timeout=42)

        c._request("GET", "/x")

        assert mock_urlopen.call_args.kwargs["timeout"] == 42


# ---------------------------------------------------------------------------
# 12-14 Verb shortcuts
# ---------------------------------------------------------------------------

class TestVerbShortcuts:
    @patch("urllib.request.urlopen")
    def test_get_uses_GET_method(self, mock_urlopen):
        mock_urlopen.return_value = _mock_response({"ok": True})
        c = EigenstateDictionaryClient(api_key="eig_x")

        c._get("/x")

        req = mock_urlopen.call_args[0][0]
        assert req.get_method() == "GET"

    @patch("urllib.request.urlopen")
    def test_post_uses_POST_method_and_serializes_body(self, mock_urlopen):
        mock_urlopen.return_value = _mock_response({"ok": True})
        c = EigenstateDictionaryClient(api_key="eig_x")

        c._post("/x", {"a": 1})

        req = mock_urlopen.call_args[0][0]
        assert req.get_method() == "POST"
        assert req.data == json.dumps({"a": 1}).encode()

    @patch("urllib.request.urlopen")
    def test_patch_uses_PATCH_method(self, mock_urlopen):
        mock_urlopen.return_value = _mock_response({"ok": True})
        c = EigenstateDictionaryClient(api_key="eig_x")

        c._patch("/x", {"a": 1})

        req = mock_urlopen.call_args[0][0]
        assert req.get_method() == "PATCH"


# ---------------------------------------------------------------------------
# 15-18 Read endpoints
# ---------------------------------------------------------------------------

class TestReadEndpoints:
    @patch("urllib.request.urlopen")
    def test_get_word_calls_api_word_with_word_param(self, mock_urlopen):
        mock_urlopen.return_value = _mock_response({"word": "ocean"})
        c = EigenstateDictionaryClient(api_key="eig_x", base_url="https://api.example.com")

        c.get_word("ocean")

        req = mock_urlopen.call_args[0][0]
        assert req.full_url == "https://api.example.com/api/word?word=ocean"
        assert req.get_method() == "GET"

    @patch("urllib.request.urlopen")
    def test_list_words_passes_limit_and_offset(self, mock_urlopen):
        mock_urlopen.return_value = _mock_response([])
        c = EigenstateDictionaryClient(api_key="eig_x", base_url="https://api.example.com")

        c.list_words(limit=50, offset=100)

        req = mock_urlopen.call_args[0][0]
        assert req.full_url.startswith("https://api.example.com/api/words?")
        assert "limit=50" in req.full_url
        assert "offset=100" in req.full_url

    @patch("urllib.request.urlopen")
    def test_list_user_created_omits_language_when_none(self, mock_urlopen):
        mock_urlopen.return_value = _mock_response([])
        c = EigenstateDictionaryClient(api_key="eig_x", base_url="https://api.example.com")

        c.list_user_created()

        req = mock_urlopen.call_args[0][0]
        assert "language" not in req.full_url

    @patch("urllib.request.urlopen")
    def test_list_user_created_includes_language_when_provided(self, mock_urlopen):
        mock_urlopen.return_value = _mock_response([])
        c = EigenstateDictionaryClient(api_key="eig_x", base_url="https://api.example.com")

        c.list_user_created(language="eo")

        req = mock_urlopen.call_args[0][0]
        assert "language=eo" in req.full_url


# ---------------------------------------------------------------------------
# 19-21 Write endpoints
# ---------------------------------------------------------------------------

class TestWriteEndpoints:
    @patch("urllib.request.urlopen")
    def test_submit_word_posts_full_payload_to_submit_endpoint(self, mock_urlopen):
        mock_urlopen.return_value = _mock_response({"status": "ok"})
        c = EigenstateDictionaryClient(api_key="eig_x", base_url="https://api.example.com")

        c.submit_word(
            word="sonder",
            definition="The sudden awareness that each bystander has a life as complex as one's own.",
            creator_name="Jane Doe",
            creator_email="jane@example.com",
            context="walking through a crowd",
            pos="noun",
            language="en",
            tier="pro",
        )

        req = mock_urlopen.call_args[0][0]
        assert req.full_url == "https://api.example.com/api/words/submit"
        assert req.get_method() == "POST"
        body = json.loads(req.data)
        assert body == {
            "word": "sonder",
            "oxford_definition": "The sudden awareness that each bystander has a life as complex as one's own.",
            "creator_name": "Jane Doe",
            "creator_email": "jane@example.com",
            "context": "walking through a crowd",
            "pos": "noun",
            "language": "en",
            "tier": "pro",
        }

    @patch("urllib.request.urlopen")
    def test_submit_batch_posts_to_batch_endpoint_with_words_list(self, mock_urlopen):
        mock_urlopen.return_value = _mock_response({"status": "ok"})
        c = EigenstateDictionaryClient(api_key="eig_x", base_url="https://api.example.com")
        words = [
            {"word": "a", "oxford_definition": "first letter"},
            {"word": "b", "oxford_definition": "second letter"},
        ]

        c.submit_batch(
            words=words,
            creator_name="Jane",
            creator_email="jane@example.com",
        )

        req = mock_urlopen.call_args[0][0]
        assert req.full_url == "https://api.example.com/api/words/submit/batch"
        assert req.get_method() == "POST"
        body = json.loads(req.data)
        assert body["words"] == words
        assert body["creator_name"] == "Jane"
        assert body["creator_email"] == "jane@example.com"

    @patch("urllib.request.urlopen")
    def test_flag_word_posts_to_word_specific_path(self, mock_urlopen):
        mock_urlopen.return_value = _mock_response({"status": "ok"})
        c = EigenstateDictionaryClient(api_key="eig_x", base_url="https://api.example.com")

        c.flag_word(word="sonder", reason="duplicate", reporter_email="reporter@example.com")

        req = mock_urlopen.call_args[0][0]
        assert req.full_url == "https://api.example.com/api/words/sonder/flag"
        assert req.get_method() == "POST"
        body = json.loads(req.data)
        assert body == {"reason": "duplicate", "reporter_email": "reporter@example.com"}


# ---------------------------------------------------------------------------
# 22 EigenstateDictionaryError
# ---------------------------------------------------------------------------

class TestEigenstateDictionaryErrorType:
    def test_eigenstate_error_carries_status_and_detail_attributes(self):
        err = EigenstateDictionaryError(429, "rate limit exceeded")
        assert err.status == 429
        assert err.detail == "rate limit exceeded"
        assert "HTTP 429" in str(err)
        assert "rate limit exceeded" in str(err)


# ---------------------------------------------------------------------------
# 23-24 health (auth-bypass branch)
# ---------------------------------------------------------------------------

class TestHealth:
    @patch("urllib.request.urlopen")
    def test_health_does_not_attach_authorization_header(self, mock_urlopen):
        mock_urlopen.return_value = _mock_response({"status": "ok"})
        c = EigenstateDictionaryClient(api_key="eig_secret", base_url="https://api.example.com")

        c.health()

        req = mock_urlopen.call_args[0][0]
        assert not req.has_header("Authorization")

    @patch("urllib.request.urlopen")
    def test_health_targets_api_health_endpoint(self, mock_urlopen):
        mock_urlopen.return_value = _mock_response({"status": "ok"})
        c = EigenstateDictionaryClient(api_key="eig_x", base_url="https://api.example.com")

        c.health()

        req = mock_urlopen.call_args[0][0]
        assert req.full_url == "https://api.example.com/api/health"
        assert req.get_method() == "GET"
