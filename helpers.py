"""Helpers for the HTTP Stream Player provider."""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from typing import TYPE_CHECKING

from .constants import DOMAIN

if TYPE_CHECKING:
    from music_assistant.mass import MusicAssistant

_PROVIDER_DIR = str(Path(__file__).parent)


async def load_translations(mass: MusicAssistant) -> None:
    """
    Register this provider's texts (strings.json + translations/<lang>.json) with MA.

    MA only reads a provider's own text files for community providers; a provider
    copied into music_assistant/providers loads as a core provider, whose texts are
    expected in MA's compiled translations/en.json. Loading them here makes the
    labels and translations work however the provider was installed. Loading again
    replaces the earlier texts, so calling this more than once is harmless.
    """
    await mass.translations.load_provider_strings(DOMAIN, _PROVIDER_DIR)


def slugify_name(value: str) -> str:
    """Return a conservative URL/player-id safe slug without extra dependencies."""
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value


def format_icy_metadata_frame(title: str, image_url: str | None = None) -> bytes:
    """Build a Shoutcast/ICY in-band metadata frame."""
    metadata = f"StreamTitle='{title}';".encode()
    if image_url:
        metadata += f"StreamURL='{image_url}';".encode()
    # the leading length byte counts 16-byte blocks, so a frame holds at most 255 of them
    metadata = metadata[: 255 * 16]
    metadata += b"\x00" * (-len(metadata) % 16)
    return bytes((len(metadata) // 16,)) + metadata
