from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

TWITCH_CLIENT_ID = "paw33f2y1n52ubbi1dbt4vvgx8uj1t"
TOKEN_DIR = Path(os.environ.get("APPDATA", Path.home() / ".config")) / "vod-cli"
TOKEN_FILE = TOKEN_DIR / "token.json"
TOKEN_SCOPES = "user:read:follows"


@dataclass
class TwitchToken:
    access_token: str
    refresh_token: str
    expires_at: float  # epoch seconds
    scopes: str = ""


def _save_token(token: TwitchToken) -> None:
    TOKEN_DIR.mkdir(parents=True, exist_ok=True)
    TOKEN_FILE.write_text(
        json.dumps({
            "access_token": token.access_token,
            "refresh_token": token.refresh_token,
            "expires_at": token.expires_at,
            "scopes": token.scopes,
        })
    )


def _load_token() -> TwitchToken | None:
    try:
        data = json.loads(TOKEN_FILE.read_text())
        return TwitchToken(**data)
    except (FileNotFoundError, json.JSONDecodeError, KeyError):
        return None


def _urlencode(data: dict[str, str]) -> bytes:
    return urllib.parse.urlencode(data).encode()


def _post(url: str, data: bytes) -> dict:
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body = json.loads(e.read())
        raise RuntimeError(body.get("message", str(e))) from e


def _device_code_flow() -> TwitchToken:
    """Start device code flow, show code, poll until user authorizes."""
    resp = _post(
        "https://id.twitch.tv/oauth2/device",
        _urlencode({"client_id": TWITCH_CLIENT_ID, "scopes": TOKEN_SCOPES}),
    )

    user_code: str = resp["user_code"]
    device_code: str = resp["device_code"]
    verification_uri: str = resp["verification_uri"]
    interval: int = resp.get("interval", 5)
    expires_in: int = resp.get("expires_in", 1800)

    print()
    print("=" * 60)
    print("  Twitch-Autorisierung erforderlich")
    print("=" * 60)
    print()
    print(f"  1. Gehe zu:  {verification_uri}")
    print(f"  2. Gib ein:  [bold yellow]{user_code}[/bold yellow]")
    print()
    print(f"  Der Code ist {expires_in} Sekunden gültig.")
    print("  Warte auf Autorisierung...")
    print()

    deadline = time.time() + expires_in
    token_data: dict | None = None

    while time.time() < deadline:
        time.sleep(interval)
        try:
            token_data = _post(
                "https://id.twitch.tv/oauth2/token",
                _urlencode({
                    "client_id": TWITCH_CLIENT_ID,
                    "device_code": device_code,
                    "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                }),
            )
            break
        except RuntimeError as e:
            msg = str(e)
            if "authorization_pending" in msg:
                continue
            if "slow_down" in msg:
                interval += 1
                continue
            raise

    if token_data is None:
        raise RuntimeError("Autorisierungszeit abgelaufen.")

    token = TwitchToken(
        access_token=token_data["access_token"],
        refresh_token=token_data["refresh_token"],
        expires_at=time.time() + token_data.get("expires_in", 14400),
        scopes=TOKEN_SCOPES,
    )
    _save_token(token)
    return token


def _refresh_token(refresh_token: str) -> TwitchToken:
    """Refresh an expired token (public client — no secret needed)."""
    data = _post(
        "https://id.twitch.tv/oauth2/token",
        _urlencode({
            "client_id": TWITCH_CLIENT_ID,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        }),
    )
    token = TwitchToken(
        access_token=data["access_token"],
        refresh_token=data.get("refresh_token", refresh_token),
        expires_at=time.time() + data.get("expires_in", 14400),
        scopes=TOKEN_SCOPES,
    )
    _save_token(token)
    return token


def _get(token: str, url: str) -> dict:
    """Simple GET request with Bearer auth."""
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def get_user_id() -> str:
    """Return the Twitch user ID of the authenticated user."""
    token = get_valid_token()
    data = _get(token, "https://id.twitch.tv/oauth2/validate")
    return data["user_id"]


def get_valid_token() -> str:
    """Return a valid access token, refreshing or re-authing if needed."""
    saved = _load_token()
    if saved and saved.scopes != TOKEN_SCOPES:
        saved = None
    if saved and time.time() < saved.expires_at - 60:
        return saved.access_token
    if saved and saved.refresh_token:
        saved = _refresh_token(saved.refresh_token)
        return saved.access_token
    saved = _device_code_flow()
    return saved.access_token
