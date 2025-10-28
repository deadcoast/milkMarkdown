from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

from rich import box
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from ..core.models import FileReport

_INTENSITY = [" ", "░", "▒", "▓", "█"]  # 0..4


def _folder_of(path: str) -> str:
    p = Path(path)
    return str(p.parent).replace("\\", "/") or "."


def _top_rules(reports: List[FileReport], k: int = 20) -> List[str]:
    count: Dict[str, int] = defaultdict(int)
    for fr in reports:
        for iss in fr.issues:
            for token in (iss.rule or "").split(","):
                if token:
                    count[token] += 1
    return [r for r, _ in sorted(count.items(), key=lambda x: x[1], reverse=True)[:k]]


def build_rule_matrix(
    reports: List[FileReport],
    palette: dict,
    width: int,
    height: int,
) -> Panel:
    """
    Rules (rows) x folders (cols) matrix with intensity blocks by count.
    Computed from current FileReport list. Renders compact, scroll-less snapshot.
    """
    # Aggregate counts
    folders = []
    by_folder_rule: Dict[Tuple[str, str], int] = defaultdict(int)
    for fr in reports:
        folder = _folder_of(fr.path)
        if folder not in folders:
            folders.append(folder)
        for iss in fr.issues:
            for token in (iss.rule or "").split(","):
                if token:
                    by_folder_rule[(folder, token)] += 1

    rules = _top_rules(reports, k=20)
    # Restrict columns so it stays readable
    max_cols = max(3, min(8, max(3, width // 18)))
    folders = folders[:max_cols]

    # Find max for intensity scaling
    maxv = 1
    for key, v in by_folder_rule.items():
        if key[0] in folders and key[1] in rules:
            maxv = max(maxv, v)

    tbl = Table(
        show_header=True,
        box=box.SIMPLE_HEAVY,
        header_style="bold " + palette["fg"],
        expand=True,
        padding=(0, 1),
    )
    tbl.add_column("Rule", width=10, no_wrap=True)
    for f in folders:
        tbl.add_column(f, justify="center", no_wrap=True)

    def intensity_cell(v: int) -> str:
        q = (
            0
            if v <= 0
            else (
                1
                if v <= maxv * 0.25
                else 2 if v <= maxv * 0.5 else 3 if v <= maxv * 0.75 else 4
            )
        )
        char = _INTENSITY[q]
        color = (
            palette["muted"]
            if q <= 1
            else (palette["warn"] if q <= 3 else palette["err"])
        )
        return f"[{color}]{char*3}[/]"

    for r in rules:
        row = [r]
        for f in folders:
            v = by_folder_rule.get((f, r), 0)
            row.append(intensity_cell(v))
        tbl.add_row(*row)

    legend = Text(
        "  Legend: ["
        f"{palette['muted']}]░[/] < ["
        f"{palette['warn']}]▓[/] < ["
        f"{palette['err']}]█[/]  (count intensity)",
        justify="left",
    )

    grid = Table.grid(expand=True)
    grid.add_row(tbl)
    grid.add_row(legend)

    return Panel(
        grid,
        title=" Rule Solar-Map (rules × folders) — press M to toggle ",
        border_style=palette["border"],
        box=box.ROUNDED,
    )
