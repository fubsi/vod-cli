from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from vod_cli.twitch.auth import TWITCH_CLIENT_ID, get_user_id, get_valid_token

API_BASE = "https://api.twitch.tv/helix"


@dataclass
class TwitchChannel:
    id: str
    display_name: str
    broadcaster_login: str
    broadcaster_language: str
    game_name: str
    title: str
    profile_image_url: str
    is_live: bool


@dataclass
class TwitchCategory:
    id: str
    name: str


@dataclass
class TwitchStream:
    user_id: str
    user_login: str
    user_name: str
    game_name: str
    title: str
    viewer_count: int


def _get_headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {get_valid_token()}",
        "Client-Id": TWITCH_CLIENT_ID,
    }


def _get_json(url: str, params: dict[str, str] | None = None) -> dict:
    if params:
        qs = "&".join(f"{k}={urllib.request.quote(v)}" for k, v in params.items())
        url = f"{url}?{qs}"
    req = urllib.request.Request(url, headers=_get_headers())
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body = json.loads(e.read())
        raise RuntimeError(body.get("message", str(e))) from e


def search_channels(query: str, first: int = 10) -> list[TwitchChannel]:
    data = _get_json(f"{API_BASE}/search/channels", {"query": query, "first": str(first)})
    return [
        TwitchChannel(
            id=ch["id"],
            display_name=ch["display_name"],
            broadcaster_login=ch["broadcaster_login"],
            broadcaster_language=ch["broadcaster_language"],
            game_name=ch.get("game_name", ""),
            title=ch.get("title", ""),
            profile_image_url=ch.get("thumbnail_url", ""),
            is_live=ch.get("is_live", False),
        )
        for ch in data.get("data", [])
    ]


def search_categories(query: str, first: int = 10) -> list[TwitchCategory]:
    data = _get_json(f"{API_BASE}/search/categories", {"query": query, "first": str(first)})
    return [
        TwitchCategory(id=cat["id"], name=cat["name"])
        for cat in data.get("data", [])
    ]


def get_followed_live_streams(first: int = 100) -> list[TwitchStream]:
    """Return live streams from channels the user follows."""
    user_id = get_user_id()
    data = _get_json(f"{API_BASE}/streams/followed", {"user_id": user_id, "first": str(first)})
    return [
        TwitchStream(
            user_id=st["user_id"],
            user_login=st["user_login"],
            user_name=st["user_name"],
            game_name=st.get("game_name", ""),
            title=st.get("title", ""),
            viewer_count=st.get("viewer_count", 0),
        )
        for st in data.get("data", [])
    ]
