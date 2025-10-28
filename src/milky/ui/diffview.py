# milky/ui/diffview.py
from typing import List

from rich import box
from rich.panel import Panel
from rich.style import Style
from rich.table import Table
from rich.text import Text


def diff_gutter_card(before: List[str], after: List[str], palette: dict):
    def build(lines: List[str], mode: str) -> Panel:
        t = Table.grid(expand=True)
        t.add_column(width=2, no_wrap=True)
        t.add_column(ratio=1)
        for line in lines:
            mark, style = " ", Style(bgcolor=palette["border"])
            if mode == "before":
                # heuristic: anything will render as changed only when AFTER differs; mark stays neutral here
                pass
            t.add_row(Text(f"{mark} ", style=style), Text(line, style="white"))
        return Panel(
            t,
            title=(" BEFORE " if mode == "before" else " AFTER "),
            box=box.ROUNDED,
            border_style=palette["border"],
        )

    grid = Table.grid(expand=True)
    grid.add_column(ratio=1)
    grid.add_column(ratio=1)
    grid.add_row(build(before, "before"), build(after, "after"))
    return Panel(
        grid, title=" Fix Preview ", border_style=palette["border"], box=box.ROUNDED
    )


def diff_gutter_card_from_unified(before: List[str], after: List[str], palette: dict):
    """
    Enhanced marking that tags +/- based on a simple line-level diff.
    """
    import difflib

    t_left = Table.grid(expand=True)
    t_left.add_column(width=2, no_wrap=True)
    t_left.add_column(ratio=1)
    t_right = Table.grid(expand=True)
    t_right.add_column(width=2, no_wrap=True)
    t_right.add_column(ratio=1)

    for tag, a, b, l in _opcodes(before, after):
        if tag == "delete":
            t_left.add_row(
                Text("- ", style=Style(bgcolor=palette["err"], color=palette["fg"])),
                Text(before[a], style="white"),
            )
        elif tag == "equal":
            t_left.add_row(
                Text("  ", style=Style(bgcolor=palette["border"])),
                Text(before[a], style="white"),
            )
            t_right.add_row(
                Text("  ", style=Style(bgcolor=palette["border"])),
                Text(after[b], style="white"),
            )
        elif tag == "insert":
            t_right.add_row(
                Text("+ ", style=Style(bgcolor=palette["ok"], color=palette["bg"])),
                Text(after[b], style="white"),
            )

        elif tag == "replace":
            t_left.add_row(
                Text("- ", style=Style(bgcolor=palette["err"], color=palette["fg"])),
                Text(before[a], style="white"),
            )
            t_right.add_row(
                Text("+ ", style=Style(bgcolor=palette["ok"], color=palette["bg"])),
                Text(after[b], style="white"),
            )
    left_panel = Panel(
        t_left, title=" BEFORE ", box=box.ROUNDED, border_style=palette["border"]
    )
    right_panel = Panel(
        t_right, title=" AFTER ", box=box.ROUNDED, border_style=palette["border"]
    )
    grid = Table.grid(expand=True)
    grid.add_column(ratio=1)
    grid.add_column(ratio=1)
    grid.add_row(left_panel, right_panel)
    return Panel(
        grid, title=" Fix Preview ", border_style=palette["border"], box=box.ROUNDED
    )


def _opcodes(before: List[str], after: List[str]):
    import difflib

    sm = difflib.SequenceMatcher(a=before, b=after, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        # yield token-by-token; for large hunks this can be long—OK for now
        maxlen = max(i2 - i1, j2 - j1)
        for k in range(maxlen):
            a = i1 + k if i1 + k < i2 else max(i1, i2 - 1)
            b = j1 + k if j1 + k < j2 else max(j1, j2 - 1)
            yield tag, a, b, k
