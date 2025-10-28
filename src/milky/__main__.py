from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Set

from rich import box
from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .core.config import ensure_cfg, read_cfg, write_cfg
from .core.fix_runner import DiffResult, run_markdownlint_fix
from .core.lint_runner import run_cli2_collect
from .core.models import FileReport
from .themes.registry import get_palette, list_themes
from .ui.chrome import desk_window
from .ui.diffview import diff_gutter_card_from_unified
from .ui.heatmap import build_rule_matrix
from .ui.inspector import files_table, inspector_split
from .ui.overlay import dimmer, theme_overlay

console = Console()


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------
def _resolve_root(path: str) -> Path:
    return Path(path).expanduser().resolve()


def _resolve_palette(root: Path) -> dict:
    cfg = read_cfg(root)
    theme = cfg.get("theme", "noir")
    return get_palette(theme)


def _ensure_reports(reports: Sequence[FileReport]) -> List[FileReport]:
    if reports:
        return list(reports)
    return [FileReport(path="(no markdown files found)", issues=[])]


# ---------------------------------------------------------------------------
# Interactive application
# ---------------------------------------------------------------------------
class App:
    def __init__(
        self,
        root: Path,
        reports: Sequence[FileReport],
        diagnostics_text: str,
        palette: dict,
        diff: Optional[DiffResult] = None,
    ) -> None:
        self.root = root
        self.reports: List[FileReport] = _ensure_reports(reports)
        self.diag = diagnostics_text or ""
        self.palette = palette
        self.diff = diff

        self.index = 0
        self.running = True
        self.mode: str = "inspector"  # inspector | heatmap | overlay
        self.sev_filter: Set[str] = set()

        self._theme_names = list_themes()
        cfg = read_cfg(root)
        active = cfg.get("theme", "noir")
        self._theme_active = active if active in self._theme_names else "noir"
        self._theme_focus_idx = (
            self._theme_names.index(self._theme_active)
            if self._theme_active in self._theme_names
            else 0
        )

    # ----- computed helpers -------------------------------------------------
    def _current_report(self) -> FileReport:
        if not self.reports:
            return FileReport(path="(empty)", issues=[])
        self.index = max(0, min(self.index, len(self.reports) - 1))
        return self.reports[self.index]

    def _counts_summary(self) -> str:
        err = sum(fr.counts[0] for fr in self.reports)
        warn = sum(fr.counts[1] for fr in self.reports)
        info = sum(fr.counts[2] for fr in self.reports)
        return f"Err {err} · Warn {warn} · Info {info}"

    def _hint_text(self) -> str:
        if self.mode == "overlay":
            return "Enter apply · ↑/↓ focus · T close · q quit"
        if self.mode == "heatmap":
            return "M inspector · T themes · q quit"
        return "↑/↓ navigate · 1/2/3 filter · 0 reset · M heatmap · T themes · q quit"

    def _diag_panel(self) -> Panel:
        diag = self.diag.strip()
        if not diag:
            diag = "markdownlint-cli2 completed without stdout/stderr."
        truncated = diag if len(diag) <= 800 else diag[:800] + " …"
        text = Text(truncated, style=self.palette.get("muted", "grey58"))
        return Panel(
            text,
            title="Diagnostics",
            border_style=self.palette.get("border", "grey35"),
            box=box.ROUNDED,
        )

    # ----- body renderers ---------------------------------------------------
    def _body_inspector(self) -> Layout:
        left = files_table(
            self.reports,
            self.index,
            self.palette,
            severity_filter=self.sev_filter or None,
        )
        _, height = console.size
        right = inspector_split(
            self._current_report(),
            right_height=max(12, int(height * 0.5)),
            palette=self.palette,
            severity_filter=self.sev_filter or None,
        )

        info_layout = Layout(name="info")
        children: List[Layout] = [Layout(right, name="details", ratio=3)]
        if self.diff:
            diff_panel = diff_gutter_card_from_unified(
                self.diff.before_lines,
                self.diff.after_lines,
                self.palette,
            )
            children.append(Layout(diff_panel, name="diff", ratio=2))
        children.append(Layout(self._diag_panel(), name="diag", size=6))
        info_layout.split(*children)

        root = Layout(name="inspector")
        root.split_row(Layout(left, name="files", ratio=1), info_layout)
        return root

    def _body_heatmap(self):
        width, height = console.size
        return build_rule_matrix(self.reports, self.palette, width=width, height=height)

    def _body_overlay(self):
        base = self._body_inspector()
        overlay = theme_overlay(
            self._theme_names, self._theme_active, self.palette, self._theme_focus_idx
        )
        grid = Table.grid(expand=True)
        grid.add_row(dimmer(base, self.palette))
        grid.add_row(overlay)
        return grid

    def _body(self):
        if self.mode == "heatmap":
            return self._body_heatmap()
        if self.mode == "overlay":
            return self._body_overlay()
        return self._body_inspector()

    def render(self):
        title = {
            "inspector": "Inspector",
            "heatmap": "Rule Heatmap",
            "overlay": "Theme Selector",
        }[self.mode]
        footer = f"{self._counts_summary()} · {self._hint_text()}"
        return desk_window(title, self._body(), footer, self.palette)

    # ----- state mutation helpers -------------------------------------------
    def _toggle_severity(self, bucket: str) -> None:
        if self.sev_filter == {bucket}:
            self.sev_filter.clear()
        else:
            self.sev_filter = {bucket}

    def _apply_theme(self, name: str) -> None:
        if name not in self._theme_names:
            return
        cfg = read_cfg(self.root)
        cfg["theme"] = name
        write_cfg(self.root, cfg)
        self._theme_active = name
        self._theme_focus_idx = self._theme_names.index(name)
        self.palette = get_palette(name)

    def _move_index(self, delta: int) -> None:
        self.index = max(0, min(self.index + delta, len(self.reports) - 1))

    def _move_theme_focus(self, delta: int) -> None:
        if not self._theme_names:
            return
        self._theme_focus_idx = max(
            0, min(self._theme_focus_idx + delta, len(self._theme_names) - 1)
        )

    # ----- event loop -------------------------------------------------------
    def run(self) -> None:
        try:
            import msvcrt  # type: ignore
        except ImportError:
            console.print(self.render())
            console.print(
                Text(
                    "Interactive controls require Windows (msvcrt unavailable).",
                    style="yellow",
                )
            )
            return

        with Live(
            self.render(),
            console=console,
            refresh_per_second=20,
            screen=True,
        ) as live:
            while self.running:
                if msvcrt.kbhit():  # pragma: no cover - Windows-specific
                    self._handle_key(msvcrt.getch(), msvcrt)
                live.update(self.render())
                time.sleep(0.04)

    def _handle_key(self, ch: bytes, msvcrt_module) -> None:  # pragma: no cover
        if ch in (b"\x1b", b"q"):
            self.running = False
            return
        if ch == b"\xe0":
            nxt = msvcrt_module.getch()
            if nxt == b"H":  # Up
                if self.mode == "overlay":
                    self._move_theme_focus(-1)
                else:
                    self._move_index(-1)
            elif nxt == b"P":  # Down
                if self.mode == "overlay":
                    self._move_theme_focus(1)
                else:
                    self._move_index(1)
            return

        key = ch.decode(errors="ignore").lower()
        if key == "m":
            self.mode = "inspector" if self.mode == "heatmap" else "heatmap"
        elif key == "t":
            self.mode = "overlay" if self.mode != "overlay" else "inspector"
        elif key == "0":
            self.sev_filter.clear()
        elif key == "1":
            self._toggle_severity("err")
        elif key == "2":
            self._toggle_severity("warn")
        elif key == "3":
            self._toggle_severity("info")
        elif key in ("\r", "\n"):
            if self.mode == "overlay" and self._theme_names:
                chosen = self._theme_names[self._theme_focus_idx]
                self._apply_theme(chosen)
        elif key == "h" and self.mode != "overlay":
            self.mode = "heatmap"
        elif key == "i" and self.mode != "overlay":
            self.mode = "inspector"


# ---------------------------------------------------------------------------
# Command implementations
# ---------------------------------------------------------------------------
def cmd_init(args: argparse.Namespace) -> int:
    root = _resolve_root(args.path)
    ensure_cfg(root)

    cfg_path = root / ".markdownlint-cli2.jsonc"
    docs_path = root / "docs"

    if not cfg_path.exists():
        cfg_path.write_text(
            '{\n'
            '  "outputFormatters": [\n'
            '    ["markdownlint-cli2-formatter-json", {"name": "markdownlint-cli2.json"}]\n'
            '  ],\n'
            '  "globs": ["**/*.md"],\n'
            '  "ignores": ["node_modules", ".venv"]\n'
            "}\n",
            encoding="utf-8",
        )
    docs_path.mkdir(parents=True, exist_ok=True)

    cfg = read_cfg(root)
    console.print(
        Text(
            f"Initialized config at {cfg_path} (theme: {cfg.get('theme', 'noir')}).",
            style="green",
        )
    )
    return 0


def _handle_runtime_error(exc: RuntimeError) -> int:
    console.print(Text(str(exc), style="red"))
    return 1


def cmd_lint(args: argparse.Namespace) -> int:
    root = _resolve_root(args.path)
    ensure_cfg(root)
    palette = _resolve_palette(root)
    try:
        reports, diag, _ = run_cli2_collect(root)
    except RuntimeError as exc:
        return _handle_runtime_error(exc)

    App(root, reports, diag, palette).run()
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    root = _resolve_root(args.path)
    ensure_cfg(root)
    try:
        reports, diag, _ = run_cli2_collect(root)
    except RuntimeError as exc:
        return _handle_runtime_error(exc)

    reports = _ensure_reports(reports)
    err = sum(fr.counts[0] for fr in reports)
    warn = sum(fr.counts[1] for fr in reports)
    info = sum(fr.counts[2] for fr in reports)

    table = Table(
        title="markdownlint summary",
        header_style="bold",
        box=box.SIMPLE_HEAVY,
        expand=True,
    )
    table.add_column("File", overflow="fold")
    table.add_column("Err", justify="right")
    table.add_column("Warn", justify="right")
    table.add_column("Info", justify="right")

    for fr in reports:
        table.add_row(fr.path or "(unknown)", str(fr.counts[0]), str(fr.counts[1]), str(fr.counts[2]))

    console.print(table)
    if diag.strip():
        console.print(Text(diag.strip(), style="grey58"))

    console.print(Text(f"errors={err} warnings={warn} info={info}", style="bold"))
    return 1 if err else 0


def cmd_fix(args: argparse.Namespace) -> int:
    root = _resolve_root(args.path)
    ensure_cfg(root)
    palette = _resolve_palette(root)
    try:
        reports, diffs, diag = run_markdownlint_fix(root)
    except RuntimeError as exc:
        return _handle_runtime_error(exc)

    diff = diffs[0] if diffs else None
    App(root, reports, diag, palette, diff=diff).run()

    err = sum(fr.counts[0] for fr in reports)
    return 0 if err == 0 else 1


def cmd_format(args: argparse.Namespace) -> int:
    root = _resolve_root(args.path)
    ensure_cfg(root)
    palette = _resolve_palette(root)
    try:
        reports, diag, _ = run_cli2_collect(root)
    except RuntimeError as exc:
        return _handle_runtime_error(exc)

    App(root, reports, f"FORMAT PREVIEW\n{diag}", palette).run()
    return 0


def cmd_theme_list(args: argparse.Namespace) -> int:
    root = _resolve_root(args.path)
    ensure_cfg(root)
    cfg = read_cfg(root)
    active = cfg.get("theme", "noir")
    console.print(Text("Available themes:", style="bold"))
    for name in list_themes():
        marker = "•" if name == active else " "
        style = "green" if name == active else "white"
        console.print(Text(f"{marker} {name}", style=style))
    return 0


def cmd_theme_set(args: argparse.Namespace) -> int:
    root = _resolve_root(args.path)
    ensure_cfg(root)
    themes = list_themes()
    if args.name not in themes:
        console.print(
            Text(
                f"Unknown theme '{args.name}'. Available: {', '.join(themes)}",
                style="red",
            )
        )
        return 1
    cfg = read_cfg(root)
    cfg["theme"] = args.name
    write_cfg(root, cfg)
    console.print(Text(f"Theme set to {args.name}.", style="green"))
    return 0


# ---------------------------------------------------------------------------
# Parser / entrypoint
# ---------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="milky",
        description="milkyMarkdown — visual CLI for markdownlint-cli2 output",
    )
    sub = parser.add_subparsers(dest="cmd")

    p_init = sub.add_parser("init", help="Seed markdownlint config and docs folder")
    p_init.add_argument("path", nargs="?", default=".", help="Project root (default: .)")
    p_init.set_defaults(func=cmd_init)

    p_lint = sub.add_parser("lint", help="Run markdownlint-cli2 and open the inspector UI")
    p_lint.add_argument("path", nargs="?", default=".")
    p_lint.set_defaults(func=cmd_lint)

    p_check = sub.add_parser("check", help="CI-style lint check with exit status")
    p_check.add_argument("path", nargs="?", default=".")
    p_check.set_defaults(func=cmd_check)

    p_fix = sub.add_parser("fix", help="Run markdownlint --fix and review diffs")
    p_fix.add_argument("path", nargs="?", default=".")
    p_fix.set_defaults(func=cmd_fix)

    p_format = sub.add_parser("format", help="Preview lint output without changes")
    p_format.add_argument("path", nargs="?", default=".")
    p_format.set_defaults(func=cmd_format)

    p_theme = sub.add_parser("theme", help="Theme utilities")
    theme_sub = p_theme.add_subparsers(dest="theme_cmd", required=True)

    p_theme_list = theme_sub.add_parser("list", help="List available themes")
    p_theme_list.add_argument("path", nargs="?", default=".")
    p_theme_list.set_defaults(func=cmd_theme_list)

    p_theme_set = theme_sub.add_parser("set", help="Set the active theme")
    p_theme_set.add_argument("name", help="Theme name (see `milky theme list`)")
    p_theme_set.add_argument("path", nargs="?", default=".")
    p_theme_set.set_defaults(func=cmd_theme_set)

    return parser


def main(argv: Optional[Iterable[str]] = None) -> None:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    if hasattr(args, "func"):
        exit_code = args.func(args)
        sys.exit(exit_code or 0)
    parser.print_help()


if __name__ == "__main__":
    main()
