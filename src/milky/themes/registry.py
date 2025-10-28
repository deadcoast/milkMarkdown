from __future__ import annotations

from .maxpayne import PALETTE as MAXPAYNE
from .noir import PALETTE as NOIR

THEMES = {
    "noir": NOIR,
    "maxpayne": MAXPAYNE,
}


def get_palette(name: str) -> dict:
    return THEMES.get(name, NOIR)


def list_themes():
    return list(THEMES.keys())
