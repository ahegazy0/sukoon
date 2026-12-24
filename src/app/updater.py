"""Lightweight GitHub Releases update checker (offline-safe)."""

from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass

try:
    from src.app import APP_VERSION, RELEASES_API_URL, RELEASES_PAGE_URL
except ImportError:
    from app import APP_VERSION, RELEASES_API_URL, RELEASES_PAGE_URL


@dataclass(frozen=True)
class UpdateResult:
    status: str  # "up_to_date" | "update_available" | "error"
    latest_version: str = ""
    release_url: str = RELEASES_PAGE_URL


def parse_version(tag: str) -> tuple[int, ...]:
    """Parse a tag like 'v1.2.3' or '1.2.3-beta' into a comparable integer tuple."""
    clean = tag.strip().lstrip("vV").split("-", 1)[0].split("+", 1)[0]
    parts: list[int] = []
    for part in clean.split("."):
        digits = "".join(ch for ch in part if ch.isdigit())
        if not digits:
            break
        parts.append(int(digits))
    return tuple(parts)


def check_for_updates(
    current_version: str = APP_VERSION,
    timeout: float = 3.0,
) -> UpdateResult:
    """Query GitHub Releases API once with a short timeout; never raises."""
    try:
        req = urllib.request.Request(
            RELEASES_API_URL,
            headers={
                "User-Agent": f"Sukoon/{current_version}",
                "Accept": "application/vnd.github+json",
            },
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        tag = str(data.get("tag_name", "")).strip()
        if not tag:
            return UpdateResult(status="error")
        release_url = str(data.get("html_url") or RELEASES_PAGE_URL)
        latest_tuple = parse_version(tag)
        current_tuple = parse_version(current_version)
        if not latest_tuple or not current_tuple:
            return UpdateResult(status="error")
        if latest_tuple > current_tuple:
            return UpdateResult(
                status="update_available",
                latest_version=tag if tag.startswith("v") else f"v{tag}",
                release_url=release_url,
            )
        return UpdateResult(
            status="up_to_date",
            latest_version=tag if tag.startswith("v") else f"v{tag}",
            release_url=release_url,
        )
    except Exception:
        return UpdateResult(status="error")
