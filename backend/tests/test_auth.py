from types import SimpleNamespace
from uuid import UUID

import httpx
import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app.core.auth import get_current_user
from app.core.config import settings


def test_missing_bearer_token_returns_401():
    with pytest.raises(HTTPException) as error:
        get_current_user(None)

    assert error.value.status_code == 401


def test_valid_token_uses_supabase_verified_user(monkeypatch):
    user_id = UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")
    monkeypatch.setattr(settings, "SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setattr(settings, "SUPABASE_PUBLISHABLE_KEY", "publishable-test-key")
    calls = []

    def fake_get(url, *, headers, timeout):
        calls.append((url, headers, timeout))
        return SimpleNamespace(
            status_code=200,
            is_success=True,
            json=lambda: {"id": str(user_id), "email": "student@example.edu"},
        )

    monkeypatch.setattr("app.core.auth.httpx.get", fake_get)
    user = get_current_user(HTTPAuthorizationCredentials(scheme="Bearer", credentials="valid-token"))

    assert user.id == user_id
    assert user.email == "student@example.edu"
    assert calls[0][0] == "https://example.supabase.co/auth/v1/user"
    assert calls[0][1]["Authorization"] == "Bearer valid-token"
    assert calls[0][1]["apikey"] == "publishable-test-key"


def test_supabase_rejecting_token_returns_401(monkeypatch):
    monkeypatch.setattr(settings, "SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setattr(settings, "SUPABASE_PUBLISHABLE_KEY", "publishable-test-key")
    monkeypatch.setattr(
        "app.core.auth.httpx.get",
        lambda *args, **kwargs: SimpleNamespace(status_code=401, is_success=False),
    )

    with pytest.raises(HTTPException) as error:
        get_current_user(HTTPAuthorizationCredentials(scheme="Bearer", credentials="expired-token"))

    assert error.value.status_code == 401


def test_auth_service_network_error_returns_503(monkeypatch):
    monkeypatch.setattr(settings, "SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setattr(settings, "SUPABASE_PUBLISHABLE_KEY", "publishable-test-key")

    def fail_request(*args, **kwargs):
        raise httpx.ConnectError("offline")

    monkeypatch.setattr("app.core.auth.httpx.get", fail_request)

    with pytest.raises(HTTPException) as error:
        get_current_user(HTTPAuthorizationCredentials(scheme="Bearer", credentials="token"))

    assert error.value.status_code == 503
