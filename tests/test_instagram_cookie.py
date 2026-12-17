"""Tests for the optional Instagram session cookie sent to Information Tracer."""

from unittest.mock import MagicMock, patch

import pytest

from trust_api.scrapping_tools import information_tracer, services

FAKE_COOKIE = "123:abc"


@pytest.fixture
def post_mock(monkeypatch):
    monkeypatch.setattr(services.settings, "information_tracer_api_key", "fake-token")
    with patch.object(information_tracer.requests, "post") as mock:
        mock.return_value = MagicMock(status_code=200, json=lambda: {"id_hash256": "job"})
        yield mock


def _submit(platform: str) -> str | None:
    return services.submit_post_job("1", platform, 10, "time", "2026-11-15", "2026-12-01")


def test_instagram_request_carries_decoded_cookie(monkeypatch, post_mock):
    monkeypatch.setenv("INSTAGRAM_SESSIONID", "123%3Aabc")
    assert _submit("instagram") == "job"
    assert post_mock.call_args.kwargs["json"]["cookie"] == {"instagram": {"sessionid": FAKE_COOKIE}}


def test_twitter_request_never_carries_cookie(monkeypatch, post_mock):
    monkeypatch.setenv("INSTAGRAM_SESSIONID", FAKE_COOKIE)
    assert _submit("twitter") == "job"
    assert "cookie" not in post_mock.call_args.kwargs["json"]


def test_instagram_without_cookie_configured_is_still_submitted(monkeypatch, post_mock):
    monkeypatch.delenv("INSTAGRAM_SESSIONID", raising=False)
    assert _submit("instagram") == "job"
    assert "cookie" not in post_mock.call_args.kwargs["json"]


def test_returned_params_do_not_expose_cookie(post_mock):
    _, params = information_tracer.submit(
        "t",
        "reply:1",
        10,
        "time",
        "a",
        "b",
        "instagram",
        False,
        False,
        cookie={"instagram": {"sessionid": FAKE_COOKIE}},
    )
    assert params["cookie_used"] is True
    assert FAKE_COOKIE not in str(params)
