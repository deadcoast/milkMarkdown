from rich import box
from rich.layout import Layout
from rich.panel import Panel
from rich.style import Style
from rich.text import Text


def desk_window(title: str, body, footer: str, palette: dict) -> Layout:
    title_bar = Panel(
        Text(f" milkyMarkdown — {title}", style=Style(bold=True, color=palette["fg"])),
        style=Style(color=palette["fg"], bgcolor=palette["accent"]),
        box=box.SQUARE,
        padding=(0, 1),
    )
    foot = Panel(
        Text(footer), box=box.SQUARE, border_style=palette["border"], padding=(0, 1)
    )
    layout = Layout(name="root")
    layout.split(
        Layout(title_bar, size=3, name="title"),
        Layout(name="body", ratio=1),
        Layout(foot, size=3, name="footer"),
    )
    layout["body"].update(body)
    return layout
