"""Email auth for LLC accounts.

Import these from the rest of the backend:

    from auth import signup, login, logout, current_user, llc_account

Run:
    uv run auth.py --check
    uv run auth.py signup owner@example.com secret1 "Acme LLC" Texas
    uv run auth.py login owner@example.com secret1
"""

from __future__ import annotations

import os
import sys
from typing import Any

from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv()


def valid_signup(email: str, password: str, legal_name: str) -> bool:
    return "@" in email and len(password) >= 6 and bool(legal_name.strip())


def client() -> Client:
    url = os.getenv("SUPABASE_URL", "").strip()
    key = os.getenv("SUPABASE_PUBLISHABLE_KEY", "").strip()
    if not url or not key:
        raise RuntimeError("Set SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY in .env")
    return create_client(url, key)


def _session_payload(response: Any) -> dict[str, Any]:
    user = response.user
    session = response.session
    return {
        "user_id": getattr(user, "id", None),
        "email": getattr(user, "email", None),
        "needs_confirmation": session is None,
        "access_token": getattr(session, "access_token", None),
        "refresh_token": getattr(session, "refresh_token", None),
    }


def signup(
    email: str,
    password: str,
    legal_name: str,
    formation_state: str | None = None,
) -> dict[str, Any]:
    email = email.strip()
    legal_name = legal_name.strip()
    if not valid_signup(email, password, legal_name):
        raise ValueError("Need an email, a password of at least 6 characters, and an LLC legal name")
    response = client().auth.sign_up(
        {
            "email": email,
            "password": password,
            "options": {
                "data": {
                    "legal_name": legal_name,
                    "formation_state": (formation_state or "").strip(),
                }
            },
        }
    )
    return _session_payload(response)


def login(email: str, password: str) -> dict[str, Any]:
    response = client().auth.sign_in_with_password(
        {"email": email.strip(), "password": password}
    )
    payload = _session_payload(response)
    if payload["access_token"] and payload["refresh_token"]:
        payload["account"] = llc_account(payload["access_token"], payload["refresh_token"])
    return payload


def llc_account(access_token: str, refresh_token: str) -> dict[str, Any] | None:
    sb = client()
    sb.auth.set_session(access_token, refresh_token)
    user = sb.auth.get_user(access_token)
    if user is None or user.user is None:
        return None
    result = (
        sb.table("llc_accounts")
        .select("id, email, legal_name, formation_state, created_at")
        .eq("id", user.user.id)
        .maybe_single()
        .execute()
    )
    return result.data if result else None


def current_user(access_token: str) -> dict[str, Any] | None:
    user = client().auth.get_user(access_token)
    if user is None or user.user is None:
        return None
    return {"user_id": user.user.id, "email": user.user.email}


def logout(access_token: str, refresh_token: str) -> None:
    sb = client()
    sb.auth.set_session(access_token, refresh_token)
    sb.auth.sign_out()


def check() -> None:
    assert valid_signup("owner@example.com", "secret1", "Acme LLC")
    assert not valid_signup("owner", "secret1", "Acme LLC")
    assert not valid_signup("owner@example.com", "123", "Acme LLC")
    assert not valid_signup("owner@example.com", "secret1", "  ")
    print("ok")


def main() -> None:
    if len(sys.argv) == 2 and sys.argv[1] == "--check":
        check()
        return
    if len(sys.argv) < 2:
        print("usage: auth.py signup|login ...")
        sys.exit(1)
    cmd = sys.argv[1]
    if cmd == "signup" and len(sys.argv) >= 5:
        state = sys.argv[5] if len(sys.argv) > 5 else None
        result = signup(sys.argv[2], sys.argv[3], sys.argv[4], state)
        print({k: v for k, v in result.items() if k not in {"access_token", "refresh_token"}})
        return
    if cmd == "login" and len(sys.argv) == 4:
        result = login(sys.argv[2], sys.argv[3])
        print({k: v for k, v in result.items() if k not in {"access_token", "refresh_token"}})
        return
    print("usage: auth.py signup EMAIL PASSWORD LEGAL_NAME [STATE]")
    print("       auth.py login EMAIL PASSWORD")
    sys.exit(1)


if __name__ == "__main__":
    main()
