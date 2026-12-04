"""One-time local Google OAuth 2.0 Desktop browser login helper.

Generates the local JSON credentials file at ``YOUTUBE_OAUTH_TOKEN_PATH``
(defaulting to ``token.json``) in the exact schema expected by
``youtube_mcp.providers.live.LiveYouTubeProvider``.
"""

from __future__ import annotations

import json
import os
import secrets
import sys
import tempfile
import time
import webbrowser
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlencode, urlsplit

import httpx

from youtube_mcp.config import load_settings
from youtube_mcp.providers.live import OAUTH_TOKEN_URL

OAUTH_AUTHORIZE_URL = "https://accounts.google.com/o/oauth2/v2/auth"
OAUTH_SCOPES = (
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/youtube.force-ssl",
)
DEFAULT_TOKEN_PATH = Path("token.json")
DEFAULT_CALLBACK_TIMEOUT_SECONDS = 300.0


@dataclass
class _OAuthCallbackState:
    """Mutable result populated by the temporary loopback HTTP callback handler."""

    code: str | None = None
    error: str | None = None
    done: bool = False


def build_authorization_url(
    *,
    client_id: str,
    redirect_uri: str,
    state: str,
    scopes: tuple[str, ...] = OAUTH_SCOPES,
) -> str:
    """Build Google's OAuth 2.0 authorization URL for offline Desktop login."""
    query = urlencode(
        {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": " ".join(scopes),
            "access_type": "offline",
            "prompt": "consent",
            "state": state,
        }
    )
    return f"{OAUTH_AUTHORIZE_URL}?{query}"


def _make_callback_handler(
    expected_state: str,
    callback_state: _OAuthCallbackState,
) -> type[BaseHTTPRequestHandler]:
    """Create a loopback HTTP request handler bound to a single OAuth ``state``."""

    class _OAuthCallbackHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            # Suppress default request logging so callback query params stay private.
            return

        def _send_html(self, status_code: int, title: str, message: str) -> None:
            body = (
                "<!doctype html><html><head><meta charset='utf-8'>"
                f"<title>{title}</title></head>"
                f"<body><h1>{title}</h1><p>{message}</p></body></html>"
            ).encode()
            self.send_response(status_code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            parsed = urlsplit(self.path)
            if parsed.path != "/callback":
                self._send_html(404, "Not Found", "Waiting for the OAuth callback.")
                return

            if callback_state.done:
                self._send_html(
                    200,
                    "Authorization Already Processed",
                    "You may close this tab and return to the terminal.",
                )
                return

            params = parse_qs(parsed.query, keep_blank_values=True)
            received_state = params.get("state", [""])[0]
            if not received_state or not secrets.compare_digest(received_state, expected_state):
                callback_state.error = "OAuth state parameter missing or invalid."
                callback_state.done = True
                self._send_html(
                    400,
                    "Authorization Failed",
                    "Invalid OAuth state parameter. Return to the terminal and retry.",
                )
                return

            oauth_error = params.get("error", [""])[0].strip()
            if oauth_error:
                callback_state.error = f"Google OAuth authorization error: {oauth_error}"
                callback_state.done = True
                self._send_html(
                    400,
                    "Authorization Denied",
                    "Google did not grant authorization. You may close this tab.",
                )
                return

            code = params.get("code", [""])[0].strip()
            if not code:
                callback_state.error = "OAuth callback did not include an authorization code."
                callback_state.done = True
                self._send_html(
                    400,
                    "Authorization Failed",
                    "Missing authorization code. Return to the terminal and retry.",
                )
                return

            callback_state.code = code
            callback_state.done = True
            self._send_html(
                200,
                "Authorization Complete",
                "You may close this browser tab and return to the terminal.",
            )

    return _OAuthCallbackHandler


def wait_for_oauth_callback(
    *,
    client_id: str,
    timeout_seconds: float = DEFAULT_CALLBACK_TIMEOUT_SECONDS,
) -> tuple[str, str]:
    """Open the browser for consent and return ``(authorization_code, redirect_uri)``."""
    state = secrets.token_urlsafe(32)
    callback_state = _OAuthCallbackState()
    handler_cls = _make_callback_handler(state, callback_state)

    server = HTTPServer(("127.0.0.1", 0), handler_cls)
    server.timeout = 1.0
    port = int(server.server_address[1])
    redirect_uri = f"http://127.0.0.1:{port}/callback"
    auth_url = build_authorization_url(
        client_id=client_id,
        redirect_uri=redirect_uri,
        state=state,
    )

    try:
        print(f"Listening on {redirect_uri} for Google OAuth callback...")
        opened = webbrowser.open(auth_url)
        if not opened:
            print("Open the following URL in your browser to authorize access:")
            print(auth_url)

        deadline = time.monotonic() + timeout_seconds
        while not callback_state.done:
            if time.monotonic() >= deadline:
                raise TimeoutError("Timed out waiting for the Google OAuth browser callback.")
            server.handle_request()
    finally:
        server.server_close()

    if callback_state.error is not None:
        raise RuntimeError(callback_state.error)
    if not callback_state.code:
        raise RuntimeError("No OAuth authorization code was received.")
    return callback_state.code, redirect_uri


def exchange_code_for_token(
    *,
    code: str,
    client_id: str,
    client_secret: str,
    redirect_uri: str,
) -> dict[str, Any]:
    """Exchange the OAuth authorization code and normalize fields for ``LiveYouTubeProvider``."""
    response = httpx.post(
        OAUTH_TOKEN_URL,
        data={
            "code": code,
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
        },
        headers={"Accept": "application/json"},
        timeout=30.0,
    )

    try:
        payload = response.json()
    except ValueError:
        payload = {}

    if response.status_code != 200 or not isinstance(payload, dict):
        error_code = payload.get("error") if isinstance(payload, dict) else None
        detail = f" ({error_code})" if isinstance(error_code, str) and error_code else ""
        raise RuntimeError(f"OAuth token exchange failed with HTTP {response.status_code}{detail}.")

    access_token = payload.get("access_token")
    if not isinstance(access_token, str) or not access_token:
        raise RuntimeError("OAuth token response did not include an access_token.")

    refresh_token = payload.get("refresh_token")
    if not isinstance(refresh_token, str) or not refresh_token:
        raise RuntimeError(
            "OAuth token response did not include a refresh_token. "
            "Ensure access_type=offline and prompt=consent were accepted."
        )

    expires_in = payload.get("expires_in")
    has_numeric_expiry = isinstance(expires_in, (int, float)) and not isinstance(expires_in, bool)
    expires_at = (
        datetime.now(UTC) + timedelta(seconds=float(expires_in))
        if has_numeric_expiry
        else datetime.now(UTC) + timedelta(hours=1)
    ).isoformat()

    scope_raw = payload.get("scope")
    scopes = (
        scope_raw.split()
        if isinstance(scope_raw, str) and scope_raw.strip()
        else list(OAUTH_SCOPES)
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "expires_at": expires_at,
        "scopes": scopes,
    }


def write_token_file(token_path: Path, token_data: dict[str, Any]) -> Path:
    """Persist token JSON atomically with ``0o600`` permissions on POSIX systems."""
    resolved_path = token_path.expanduser()
    resolved_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=resolved_path.parent,
            prefix=".youtube-oauth-",
            suffix=".tmp",
            delete=False,
        ) as temp_file:
            json.dump(token_data, temp_file, indent=2)
            temp_file.write("\n")
            temp_path = Path(temp_file.name)

        if os.name == "posix":
            os.chmod(temp_path, 0o600)
        os.replace(temp_path, resolved_path)
        temp_path = None
        if os.name == "posix":
            os.chmod(resolved_path, 0o600)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)

    return resolved_path


def main() -> int:
    """Run the interactive local OAuth 2.0 login flow."""
    settings = load_settings()
    client_id = settings.youtube_oauth_client_id
    client_secret = (
        settings.youtube_oauth_client_secret.get_secret_value()
        if settings.youtube_oauth_client_secret is not None
        else None
    )
    token_path = settings.youtube_oauth_token_path or DEFAULT_TOKEN_PATH

    if not client_id or not client_secret:
        print(
            "Error: YOUTUBE_OAUTH_CLIENT_ID and YOUTUBE_OAUTH_CLIENT_SECRET must be set "
            "in the environment or .env before running scripts/oauth_login.py.",
            file=sys.stderr,
        )
        return 1

    try:
        code, redirect_uri = wait_for_oauth_callback(client_id=client_id)
        token_data = exchange_code_for_token(
            code=code,
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri,
        )
        saved_path = write_token_file(token_path, token_data)
    except (RuntimeError, TimeoutError, OSError, httpx.HTTPError) as exc:
        print(f"OAuth login failed: {exc}", file=sys.stderr)
        return 1

    scopes_display = " ".join(str(scope) for scope in token_data.get("scopes", []))
    print(f"Saved OAuth token file to: {saved_path}")
    print(f"Granted scopes: {scopes_display}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
