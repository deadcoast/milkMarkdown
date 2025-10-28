from __future__ import annotations

from typing import Iterable, List, Optional, Sequence, Set

from rich import box
from rich.panel import Panel
from rich.style import Style
from rich.table import Table
from rich.text import Text

from ..core.models import FileReport
from ..core.severity import map_rule


def _issue_severity(rule: str, declared: str) -> str:
    if declared in {"err", "warn", "info"}:
        return declared
    return map_rule(rule)


def _filter_issues(
    issues: Sequence,
    severity_filter: Optional[Set[str]],
) -> List:
    if not severity_filter:
        return list(issues)
    filtered: List = []
    for issue in issues:
        sev = _issue_severity(issue.rule, issue.severity)
        if sev in severity_filter:
            filtered.append(issue)
    return filtered


def _osc8_link(text: str, file_path: str, line: int | None = None) -> str:
    target = f"file://{file_path}"
    if line and line > 0:
        target = f"{target}#L{line}"
    return f"[link={target}]{text}[/link]"


def files_table(
    reports: Sequence[FileReport],
    index: int,
    palette: dict,
    severity_filter: Optional[Set[str]] = None,
) -> Panel:
    table = Table(
        show_header=True,
        header_style="bold " + palette["fg"],
        box=box.SIMPLE_HEAVY,
        expand=True,
        padding=(0, 1),
    )
    table.add_column("File", overflow="fold")
    table.add_column("Err", justify="right")
    table.add_column("Warn", justify="right")
    table.add_column("Info", justify="right")

    for i, report in enumerate(reports):
        filtered = _filter_issues(report.issues, severity_filter)
        err = sum(
            1 for issue in filtered if _issue_severity(issue.rule, issue.severity) == "err"
        )
        warn = sum(
            1 for issue in filtered if _issue_severity(issue.rule, issue.severity) == "warn"
        )
        info = sum(
            1 for issue in filtered if _issue_severity(issue.rule, issue.severity) == "info"
        )

        style: Style | None = None
        if i == index:
            style = Style(bgcolor=palette["bg2"], color=palette["accent"])
        elif i % 2:
            style = Style(bgcolor=palette["border"])

        display_name = _osc8_link(
            report.path,
            report.path,
            filtered[0].line if filtered else (report.issues[0].line if report.issues else None),
        )
        table.add_row(display_name, str(err), str(warn), str(info), style=style)

    return Panel(table, title=" Project Files ", border_style=palette["border"], box=box.ROUNDED)


def diagnostics_table(
    report: FileReport,
    palette: dict,
    severity_filter: Optional[Set[str]] = None,
) -> Table:
    table = Table(
        show_header=True,
        header_style="bold " + palette["fg"],
        box=box.SIMPLE_HEAVY,
        expand=True,
        padding=(0, 1),
    )
    table.add_column("Line", justify="right", width=6, no_wrap=True)
    table.add_column("Rule", width=10)
    table.add_column("Message", overflow="fold")

    filtered = _filter_issues(report.issues, severity_filter)
    if not filtered:
        table.add_row("-", "-", Text("No issues", style=palette["ok"]))
        return table

    for issue in filtered:
        sev = _issue_severity(issue.rule, issue.severity)
        color = (
            palette["err"]
            if sev == "err"
            else palette["warn"]
            if sev == "warn"
            else palette["muted"]
        )
        line_text = Text(str(issue.line or "-"), style=color)
        rule_text = Text(issue.rule or "MD?", style=color)
        message = Text.from_markup(
            _osc8_link(issue.message or "", report.path, issue.line or None)
        )
        message.stylize(color)
        table.add_row(line_text, rule_text, message)

    return table


def severity_scrollbar(
    report: FileReport,
    height: int,
    palette: dict,
    severity_filter: Optional[Set[str]] = None,
) -> Panel:
    height = max(3, height)
    filtered = _filter_issues(report.issues, severity_filter)
    if not filtered:
        empty = Text("\n".join("  " for _ in range(height)), style=Style(bgcolor=palette["border"]))
        return Panel(empty, box=box.SQUARE, border_style=palette["border"], width=2)

    max_line = max((issue.line for issue in filtered if issue.line), default=1)
    buckets: dict[int, List] = {}
    for issue in filtered:
        line = issue.line or 1
        position = int((line - 1) / max(1, max_line - 1) * (height - 1))
        buckets.setdefault(position, []).append(issue)

    rows: List[Text] = []
    rank = {"err": 3, "warn": 2, "info": 1}
    for row in range(height):
        if row not in buckets:
            rows.append(Text("  ", style=Style(bgcolor=palette["border"])))
            continue
        top = max(buckets[row], key=lambda issue: rank[_issue_severity(issue.rule, issue.severity)])
        sev = _issue_severity(top.rule, top.severity)
        color = (
            palette["err"]
            if sev == "err"
            else palette["warn"]
            if sev == "warn"
            else palette["muted"]
        )
        rows.append(Text("  ", style=Style(bgcolor=color)))

    bar = Text("\n").join(rows)
    return Panel(bar, box=box.SQUARE, border_style=palette["border"], width=2)


def inspector_split(
    report: FileReport,
    right_height: int,
    palette: dict,
    severity_filter: Optional[Set[str]] = None,
) -> Panel:
    diagnostics = diagnostics_table(report, palette, severity_filter)
    scrollbar = severity_scrollbar(report, max(3, right_height - 4), palette, severity_filter)

    grid = Table.grid(expand=True)
    grid.add_column(ratio=12)
    grid.add_column(ratio=1)
    grid.add_row(diagnostics, scrollbar)

    title = f" Details — {report.path} "
    return Panel(grid, title=title, border_style=palette["border"], box=box.ROUNDED)
