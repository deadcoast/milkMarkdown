from __future__ import annotations

from typing import List

from rich import box
from rich.panel import Panel
from rich.table import Table
from rich.text import Text


def theme_overlay(theme_names: List[str], active: str, palette: dict, focus_index: int) -> Panel:
    """
    Render a modal 'theme picker' grid. Caller manages focus_index & selection.
    - theme_names: available theme ids
    - active: currently selected theme id (for check mark)
    - focus_index: which swatch is focused (0..len-1)
    """
    grid = Table.grid(padding=(0, 1), expand=True)
    # 2 columns by default; adapt for ≥ 6 themes to 3 columns
    cols = 3 if len(theme_names) >= 6 else 2
    for _ in range(cols):
        grid.add_column(ratio=1)

    rows = []
    for i, name in enumerate(theme_names):
        is_active = (name == active)
        is_focus  = (i == focus_index)
        title = f" {name} {'✓' if is_active else ''} "
        border_style = palette["accent"] if is_focus else palette["border"]
        body = Text(" ", style=f"on {palette['bg2']}")
        cell = Panel(
            body, title=title, border_style=border_style, box=box.ROUNDED,
            padding=(1, 6)
        )
        rows.append(cell)

    # pack cells row-wise
    row = []
    for i, cell in enumerate(rows):
        row.append(cell)
        if (i + 1) % cols == 0:
            grid.add_row(*row)
            row = []
    if row:
        # pad remaining with empty cells
        for _ in range(cols - len(row)):
            row.append(Panel("", box=box.ROUNDED, border_style=palette["border"]))
        grid.add_row(*row)

    return Panel(
        grid,
        title=" Select Theme (Enter) — Esc to close ",
        border_style=palette["accent"],
        box=box.SQUARE,
        padding=1,
    )

def dimmer(background, palette: dict) -> Panel:
    """A simple 'dimmer' panel used behind the modal to imply translucency."""
    return Panel(
        background,
        box=box.SQUARE,
        border_style=palette["border"],
        style=f"on {palette['bg2']}"
    )
