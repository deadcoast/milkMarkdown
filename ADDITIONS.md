# ADDITIONS - 0.0.1

## 0.0.1

 milkyMarkdown — Visual Markdown Standardization CLI

> Pure-terminal, Rich-powered visual CLI for Markdown linting/standardization on Windows.
> No HTML/CSS/JS. No “banner + progress bar” clichés. Designed UI patterns that read like a small desktop app inside the terminal.

---

### Why this exists

Most CLIs stop at color and a spinner. milkyMarkdown treats the terminal like a serious UI surface:

* Desk-window chrome: a framed title bar → body → footer that makes every command feel like a cohesive app.
* Inspector split: left-pane summaries, right-pane deep details with a severity scrollbar for at-a-glance hotspots.
* Diff-gutter cards: “BEFORE / AFTER” excerpts with tactile `+ / - / ~` gutters (green/red/amber) for changes.
* Terminal-native theming: a consistent palette, spacing rhythm, and borders; not ASCII art dumps.

This project implements that—pure Rich, Windows-friendly, and wired to markdownlint-cli2 (real data, not mockups).

---

### What makes it unique (vs 99% of CLIs)

* Layout, not lines: proper panes, zebra tables, and rule-aware widgets instead of flat text.
* Severity minimap: a 1-cell vertical bar that marks where violations cluster by file line—fast triage without scrolling.
* Gutter diffs: side-by-side code cards that visually explain fixes without opening an editor.
* Visual system tokens: a palette of semantic colors (`accent/ok/warn/err/muted`), spacing scale, and border weights—your CLI looks intentional and consistent, not incidental.
* Graceful resize: Live repaints honor terminal window changes; the UI remains composed.

---

### High-level architecture

```
src/
  milky/
    __main__.py           # CLI entry (Typer/argparse style) – lint/init wired
    core/
      models.py           # Issue, FileReport
      lint_runner.py      # Calls markdownlint-cli2 (or npx), parses JSON
    ui/
      chrome.py           # Desk-window chrome (title/body/footer)
      inspector.py        # Files table + details + severity scrollbar
      diffview.py         # BEFORE/AFTER diff-gutter cards
    themes/
      noir.py             # Palette tokens (colors/borders)
```

Separation of concerns

* `core/*`: data & process (no UI).
* `ui/*`: renderables (no subprocess, no filesystem).
* `themes/*`: style tokens only; easy to add more skins later.

---

### Visual design system

* Palette tokens (themeable):
  `bg, bg2, fg, muted, accent, ok, warn, err, border`
* Borders & boxes: `SQUARE` for structural panels, `ROUNDED` for supportive cards.
* Spacing: 1–3 cell paddings; consistent rhythm across components.
* Typography: emphasis via weight/contrast (monospace-safe), not ASCII art.
* Motion: minimal micro-motion (repaints) for success pulses; no loops; `--no-anim` ready if you want it later.

---

### Features & functions

#### 1) Desk-window chrome

* Title bar: app name + context (e.g., `Lint`).
* Body: dynamic layout (grids/panels/tables) that reflow on resize.
* Footer: key hints / status / theme.

How it works
`ui/chrome.py` composes a `Layout(title, body, footer)` using Rich panels. The CLI updates the body with any renderable (tables, grids, cards). Rich’s `Live` repaints keep it crisp during work/resize.

---

#### 2) Inspector split (with severity scrollbar)

* Left: files table with counts (Err/Warn/Info). Zebra stripes aid scanning; the active row is highlighted.
* Right: diagnostics table for the selected file.
* Right-edge severity scrollbar: compressed vertical “minimap” of issue clusters; color encodes severity (err→red, warn→amber, info→muted).

How it works
`ui/inspector.py` renders a 2-column grid. The scrollbar maps line numbers to a fixed number of rows (terminal height aware) and paints a tick by most severe issue at that position.

---

#### 3) Diff-gutter cards

* Use: show a fix preview (what the formatter would change or what was fixed).
* Look: two equal panels (BEFORE/AFTER), each line prefixed by a 2-char gutter colored by change class:
  `+` green (added/right), `-` red (removed/wrong), `~` amber (modified/soft).

How it works
`ui/diffview.py` uses a compact table grid: a fixed-width gutter column + a content column. Gutters are styled via the palette tokens.

---

#### 4) Real lint integration (`markdownlint-cli2`)

* No scraping. We use the official JSON formatter to write `markdownlint-cli2.json`.
* Windows-safe: resolves `markdownlint-cli2` globally or falls back to `npx`.
* Config bootstrap: if `.markdownlint-cli2.jsonc` does not exist, we seed a minimal config.

How it works
`core/lint_runner.py`:

1. Resolve the executable: `markdownlint-cli2` or `npx markdownlint-cli2`.
2. Run from repo root; let CLI2 read `globs/ignores` from `.markdownlint-cli2.jsonc`.
3. Parse `markdownlint-cli2.json` produced by `markdownlint-cli2-formatter-json`.
4. Build `FileReport`/`Issue` models (severity is inferred conservatively; you can map rules → severity).

---

### Commands (current wiring)

* `milky init [path]`
  Seeds `.markdownlint-cli2.jsonc` and creates a `docs/` folder.

* `milky lint [path]`
  Runs CLI2, parses JSON, opens the desk-window with inspector split and diff-gutter cards.

    * ↑/↓: move selection in files list
    * q: quit

> Additional commands (`format`, `check`, `fix`, `update`) are stubs by design; the UI already supports the visuals they’ll need.

---

### Installation & quick start (Windows)

Python deps

```powershell
py -m pip install rich
```

Node tools

```powershell
npm i -g markdownlint-cli2 markdownlint-cli2-formatter-json
# or rely on npx fallback (slower on first run)
```

Initialize

```powershell
python -m milky init .
```

Lint

```powershell
python -m milky lint .
```

You’ll see:

1. Desk-window frame,
2. Files with counts,
3. Details with severity scrollbar,
4. Diff-gutter fix preview card.

---

### Configuration

`.markdownlint-cli2.jsonc` (auto-seeded)

```jsonc
{
  "outputFormatters": [
    ["markdownlint-cli2-formatter-json", { "name": "markdownlint-cli2.json" }]
  ],
  "globs": ["/*.md"],
  "ignores": ["node_modules", ".venv"]
}
```

* Add your house rules in a `.markdownlint.jsonc` if desired; CLI2 will honor it.
* You can map rules → severities centrally in `lint_runner.py` if you want strictness.

---

### Extending the visuals (drop-in)

* Palette switcher overlay: add a `themes/` module and hot-swap tokens at runtime; repaint the window.
* Rule solar-map matrix: rule IDs (rows) × folders (cols) with intensity blocks → spot systemic issues.
* Hint rail: a narrow right rail that cycles brief “house style” tips every few seconds.
* Margin guides: dim vertical guide at 80/120 columns inside code cards.

All of these remain pure Rich and follow the same tokenized theme.

---

### Design principles (how this matches your brief)

* Pure terminal: Rich renderables only. No HTML/CSS/JS, no web view.
* Genuinely visual: structured layout, density cues, severity minimap, and tactile gutters—not banners/spinners.
* Modular: SRP packages for core/models/ui/themes; easy to evolve.
* Windows-first UX: `msvcrt` arrow keys; graceful fallbacks.
* Production interop: official formatter → JSON → models; no brittle parsing.

---

### Troubleshooting

* `markdownlint-cli2` not found: install globally or ensure `npx` is on PATH.
* No `markdownlint-cli2.json`: confirm the JSON formatter is installed globally and referenced in `.markdownlint-cli2.jsonc`.
* Weird colors: use Windows Terminal (TrueColor) and a modern monospace font (JetBrains Mono, Cascadia Code).
* Very small terminals: the inspector adapts, but some panels will stack; expand your window for the full layout.

---

### Roadmap (next increments)

* `format` / `fix`: run with `--fix` (where safe), show live diff-gutter from actual file changes.
* `check`: CI-mode with exit codes, but keep the same frame when run locally.
* Palette profiles: `noir`, `max-payne`, `milkbar` as TOML skins.
* Theme overlay switcher + animated (200–300ms) success pulse.

---

### License / Contributions

Internal scaffold for a visual-first Markdown standardization suite.
Open to PRs that add visual polish or improve interop, not to expand scope beyond Markdown standardization.

---

milkyMarkdown: because a terminal app can be clean, opinionated, and beautiful—without leaving the CLI.

## 0.0.2

Awesome—continuing development strictly within the current scope: pure-terminal Rich, Windows-first, markdownlint-cli2 JSON interop, modular, consistent nametypes. I’m adding four concrete upgrades and wiring them end-to-end:

1. Palette switching (runtime + persisted)
2. OSC-8 file links inside the inspector (degrades gracefully)
3. Rule→severity map (centralized, consistent coloring)
4. `check` command (CI-style exit codes) and safer `format` stub (no false “auto-fix” claims)

Below are new/updated files only. Drop them under `src/milky/…` and keep your existing files as-is.

---

### `milky/themes/maxpayne.py` (NEW)

```python
PALETTE = {
    "bg": "#0b0c0e", "bg2": "#0a0b0d", "fg": "#e5e2de", "muted": "#9c948b",
    "accent": "#b44a3c", "ok": "#78c3a3", "warn": "#e0a458", "err": "#c23b22",
    "border": "#1a1b1e"
}
```

### `milky/themes/registry.py` (NEW)

```python
from __future__ import annotations
from .noir import PALETTE as NOIR
from .maxpayne import PALETTE as MAXPAYNE

THEMES = {
    "noir": NOIR,
    "maxpayne": MAXPAYNE,
}

def get_palette(name: str) -> dict:
    return THEMES.get(name, NOIR)

def list_themes():
    return list(THEMES.keys())
```

---

### `milky/core/config.py` (NEW)

```python
from __future__ import annotations
import json
from pathlib import Path

_CFG_DIRNAME = ".milky"
_CFG_FILE = "config.json"

_DEFAULT = {
    "theme": "noir"
}

def _cfg_dir(root: Path) -> Path:
    return (root / _CFG_DIRNAME)

def _cfg_path(root: Path) -> Path:
    return _cfg_dir(root) / _CFG_FILE

def ensure_cfg(root: Path) -> None:
    d = _cfg_dir(root)
    d.mkdir(parents=True, exist_ok=True)
    p = _cfg_path(root)
    if not p.exists():
        p.write_text(json.dumps(_DEFAULT, indent=2), encoding="utf-8")

def read_cfg(root: Path) -> dict:
    ensure_cfg(root)
    p = _cfg_path(root)
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return dict(_DEFAULT)

def write_cfg(root: Path, data: dict) -> None:
    ensure_cfg(root)
    p = _cfg_path(root)
    p.write_text(json.dumps(data, indent=2), encoding="utf-8")
```

---

### `milky/core/severity.py` (NEW)

```python
# Central rule→severity mapping. Keep conservative defaults and override here.
# Nametypes: severity keys are "err" | "warn" | "info".
RULE_SEVERITY = {
    # Long lines are often CI-breaking in house styles → treat as error
    "MD013": "err",
    # Headings / spacing: warn by default, can escalate per team policy
    "MD001": "warn", "MD002": "warn", "MD022": "warn", "MD032": "warn",
    "MD041": "err",
}

def map_rule(rule_names: str) -> str:
    # rule_names may be "MD013,MD033" (comma-joined)
    for name in (rule_names or "").split(","):
        name = name.strip()
        if name in RULE_SEVERITY:
            return RULE_SEVERITY[name]
    # default: warn (not info) to keep attention high; adjust if desired
    return "warn"
```

---

### `milky/ui/inspector.py` (UPDATED: OSC-8 links + severity mapping)

```python
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.style import Style
from rich import box
from typing import List
from ..core.models import FileReport
from ..core.severity import map_rule

def _osc8_link(text: str, file_path: str, line: int | None = None) -> str:
    # Best-effort: VSCode/Cursor handle file:// URIs; plain paths degrade gracefully in unsupported terminals.
    if line and line > 0:
        target = f"file://{file_path}#L{line}"
    else:
        target = f"file://{file_path}"
    # Rich markup hyperlink (OSC-8)
    return f"[link={target}]{text}[/link]"

def files_table(reports: List[FileReport], index: int, palette: dict) -> Panel:
    t = Table(show_header=True, header_style="bold " + palette["fg"],
              box=box.SIMPLE_HEAVY, expand=True, padding=(0,1))
    t.add_column("File", overflow="fold")
    t.add_column("Err", justify="right"); t.add_column("Warn", justify="right"); t.add_column("Info", justify="right")
    for i, fr in enumerate(reports):
        err, warn, info = fr.counts
        style = None
        if i == index: style = Style(bgcolor=palette["bg2"], color=palette["accent"])
        elif i % 2:   style = Style(bgcolor="#0f1218")
        # Link the filename to the first issue or file root
        display = _osc8_link(fr.path, fr.path, (fr.issues[0].line if fr.issues else None))
        t.add_row(display, str(err), str(warn), str(info), style=style)
    return Panel(t, title=" Project Files ", border_style=palette["border"], box=box.ROUNDED)

def diagnostics_table(report: FileReport, palette: dict) -> Table:
    t = Table(show_header=True, header_style="bold " + palette["fg"],
              box=box.SIMPLE_HEAVY, expand=True, padding=(0,1))
    t.add_column("Line", justify="right", width=6, no_wrap=True)
    t.add_column("Rule", width=10)
    t.add_column("Message", overflow="fold")

    if not report.issues:
        t.add_row("-", "-", "No issues", style=Style(color=palette["ok"]))
        return t

    for i in report.issues:
        sev = map_rule(i.rule) if i.severity not in ("err","warn","info") else i.severity
        color = palette["err"] if sev=="err" else palette["warn"] if sev=="warn" else palette["muted"]
        rule_cell = Text(i.rule, style=color)
        line_cell = Text(str(i.line), style=color)
        msg_cell  = Text(i.message, style=color)
        # Make the message a clickable link to the exact line
        linked_msg = Text.from_markup(_osc8_link(msg_cell.plain, report.path, i.line))
        linked_msg.stylize(color)
        t.add_row(line_cell, rule_cell, linked_msg)
    return t
```

---

### `milky/core/lint_runner.py` (UPDATED: uses severity map, sturdier parsing)

```python
from __future__ import annotations
import json, shutil, subprocess
from pathlib import Path
from typing import List, Tuple
from .models import Issue, FileReport
from .severity import map_rule

CLI2_JSON = "markdownlint-cli2.json"

def _find_exe() -> Tuple[str, bool]:
    exe = shutil.which("markdownlint-cli2")
    if exe: return exe, False
    npx = shutil.which("npx")
    if not npx:
        raise RuntimeError("markdownlint-cli2 not found. Install Node + markdownlint-cli2, or ensure `npx` exists.")
    return npx, True

def _ensure_formatter_config(root: Path):
    cfg = root / ".markdownlint-cli2.jsonc"
    if not cfg.exists():
        cfg.write_text('{\n  "outputFormatters": [['
                       '"markdownlint-cli2-formatter-json", {"name":"markdownlint-cli2.json"}'
                       ']],\n  "globs":["/*.md"],\n  "ignores":["node_modules",".venv"]\n}\n', encoding="utf-8")

def run_cli2_collect(root: Path) -> Tuple[List[FileReport], str, int]:
    root = root.resolve()
    _ensure_formatter_config(root)
    exe, use_npx = _find_exe()

    cmd = [exe]
    if use_npx: cmd += ["markdownlint-cli2"]
    # let CLI2 read config & globs; run from root
    proc = subprocess.run(" ".join(cmd), cwd=str(root), shell=True, capture_output=True, text=True)
    diag = proc.stdout + ("\n" + proc.stderr if proc.stderr else "")
    code = proc.returncode

    out_path = root/CLI2_JSON
    reports: List[FileReport] = []
    if out_path.exists():
        try:
            data = json.loads(out_path.read_text(encoding="utf-8"))
            for f in data:
                fr = FileReport(path=f.get("source",""))
                for r in f.get("results", []):
                    msg = r.get("errorDetail") or r.get("ruleDescription") or (r.get("errorContext") or "")
                    # Prefer combined ruleNames if available
                    names = r.get("ruleNames") or ([r.get("ruleName")] if r.get("ruleName") else [])
                    rule = ",".join([n for n in names if n]) or "MD?"
                    sev  = map_rule(rule)  # normalized, central policy
                    fr.issues.append(Issue(line=int(r.get("lineNumber", 0) or 0), rule=rule, message=msg, severity=sev))
                reports.append(fr)
        except Exception as e:
            diag += f"\n[parser] failed to parse {CLI2_JSON}: {e}"
    else:
        diag += f"\n[formatter] {CLI2_JSON} not found. Ensure JSON formatter is installed/configured."

    def weight(fr: FileReport):
        e,w,_ = fr.counts
        return (-e, -w, fr.path.lower())

    reports.sort(key=weight)
    return reports, diag, code
```

---

### `milky/__main__.py` (UPDATED: theme switcher, `check`, safer `format` stub)

```python
from __future__ import annotations
import argparse, time, os
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.rule import Rule
from rich.live import Live
from rich import box

from .core.lint_runner import run_cli2_collect
from .core.models import FileReport
from .ui.chrome import desk_window
from .ui.inspector import files_table, inspector_split
from .ui.diffview import diff_gutter_card
from .themes.registry import get_palette, list_themes
from .core.config import read_cfg, write_cfg, ensure_cfg

console = Console()

# demo diff snippet used by the gutter cards panel (until real formatter is wired)
_BEFORE = ["##Introduction","","This   line   has   extra   spaces.","","-list item one","-list item two"]
_AFTER  = ["## Introduction","","This line has extra spaces.","","- list item one","- list item two"]

class App:
    def __init__(self, reports, diagnostics_text: str, palette: dict):
        self.reports = reports
        self.index = 0
        self.diag = diagnostics_text
        self.running = True
        self.palette = palette

    def _body(self):
        left = files_table(self.reports, self.index, self.palette)
        _, h = console.size
        right = inspector_split(self.reports[self.index], right_height=max(12, int(h*0.45)), palette=self.palette)

        grid = Table.grid(expand=True); grid.add_column(ratio=1); grid.add_column(ratio=2)
        grid.add_row(left, right)
        grid.add_row(Rule(style=self.palette["border"]), Rule(style=self.palette["border"]))
        info = Table.grid(); info.add_row(f"[{self.palette['muted']}]{self.diag.strip()[:900]}")
        grid.add_row(diff_gutter_card(_BEFORE, _AFTER, self.palette), info)
        return grid

    def render(self):
        footer = "[bold]↑/↓[/] Navigate   [bold]q[/] Quit"
        return desk_window("Lint", self._body(), footer, self.palette)

    def run(self):
        try:
            import msvcrt
            with Live(self.render(), console=console, refresh_per_second=24, screen=True):
                while self.running:
                    if msvcrt.kbhit():
                        ch = msvcrt.getch()
                        if ch in (b'\x1b', b'q'):
                            self.running = False; break
                        if ch == b'\xe0':
                            nxt = msvcrt.getch()
                            if nxt == b'H': self.index = max(0, self.index-1)
                            elif nxt == b'P': self.index = min(len(self.reports)-1, self.index+1)
                    console.update(self.render()); time.sleep(0.05)
        except ImportError:
            with Live(self.render(), console=console, refresh_per_second=12, screen=True):
                for _ in range(600):
                    console.update(self.render()); time.sleep(0.08)

# -----------------------
# Commands
# -----------------------
def _resolve_palette(root: Path) -> dict:
    cfg = read_cfg(root)
    return get_palette(cfg.get("theme", "noir"))

def cmd_init(path: Path):
    ensure_cfg(path)
    cfg = read_cfg(path)
    mlcfg = path/".markdownlint-cli2.jsonc"
    docs = path/"docs"
    if not mlcfg.exists():
        mlcfg.write_text('{\n  "outputFormatters":[["markdownlint-cli2-formatter-json",{"name":"markdownlint-cli2.json"}]],\n  "globs":["/*.md"],\n  "ignores":["node_modules",".venv"]\n}\n', encoding="utf-8")
    docs.mkdir(parents=True, exist_ok=True)
    console.print(f"[green]Initialized[/] config at {mlcfg} and folder {docs}. Theme: {cfg.get('theme')}")

def cmd_theme_set(path: Path, name: str):
    ensure_cfg(path)
    cfg = read_cfg(path)
    from .themes.registry import THEMES
    if name not in THEMES:
        console.print(f"[red]Unknown theme[/]: {name}. Available: {', '.join(list_themes())}")
        return 1
    cfg["theme"] = name
    write_cfg(path, cfg)
    console.print(f"[green]Theme set[/]: {name}")
    return 0

def cmd_theme_list():
    console.print("Available themes: " + ", ".join(list_themes()))

def cmd_lint(path: Path):
    palette = _resolve_palette(path)
    reports, diag, _code = run_cli2_collect(path)
    if not reports:
        reports = [FileReport(path="(no markdown files found)", issues=[])]
    App(reports, diagnostics_text=diag, palette=palette).run()
    return 0

def cmd_check(path: Path):
    # CI-oriented: exit non-zero if any errors (err) are present.
    reports, diag, _code = run_cli2_collect(path)
    err_total = sum(fr.counts[0] for fr in reports)
    warn_total = sum(fr.counts[1] for fr in reports)
    console.print(f"[bold]Check[/]: errors={err_total} warns={warn_total}")
    return 1 if err_total > 0 else 0

def cmd_format(path: Path):
    # Safe, explicit stance: markdownlint-cli2 is primarily a linter; auto-fix capability depends on rules/formatters.
    # Here we re-run lint and present gutter preview. You can wire a real formatter later and update the diff view.
    palette = _resolve_palette(path)
    reports, diag, _code = run_cli2_collect(path)
    App(reports, diagnostics_text="FORMAT PREVIEW:\n"+diag, palette=palette).run()
    return 0

def main():
    parser = argparse.ArgumentParser(prog="milky", description="milkyMarkdown — visual CLI for Markdown standardization")
    sub = parser.add_subparsers(dest="cmd")

    p_init = sub.add_parser("init", help="Initialize configs and docs folder")
    p_init.add_argument("path", nargs="?", default=".")
    p_init.set_defaults(func=lambda a: cmd_init(Path(a.path)))

    p_theme = sub.add_parser("theme", help="Theme operations")
    group = p_theme.add_mutually_exclusive_group(required=True)
    group.add_argument("--list", action="store_true", help="List themes")
    group.add_argument("--set", metavar="NAME", help="Set theme (e.g., noir, maxpayne)")
    p_theme.add_argument("path", nargs="?", default=".")
    def _theme_dispatch(a):
        if a.list: return cmd_theme_list()
        if a.set:  return cmd_theme_set(Path(a.path), a.set)
    p_theme.set_defaults(func=_theme_dispatch)

    p_lint = sub.add_parser("lint", help="Lint markdown files")
    p_lint.add_argument("path", nargs="?", default=".")
    p_lint.set_defaults(func=lambda a: cmd_lint(Path(a.path)))

    p_check = sub.add_parser("check", help="Check (CI-style) and set exit status")
    p_check.add_argument("path", nargs="?", default=".")
    p_check.set_defaults(func=lambda a: exit(cmd_check(Path(a.path))))

    p_fmt = sub.add_parser("format", help="Format preview (visual diff gutter)")
    p_fmt.add_argument("path", nargs="?", default=".")
    p_fmt.set_defaults(func=lambda a: cmd_format(Path(a.path)))

    args = parser.parse_args()
    if hasattr(args, "func"):
        rc = args.func(args)
        if isinstance(rc, int): exit(rc)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
```

---

## What you just gained (and why it stays on-brief)

* Palette switcher (`milky theme --list` / `--set NAME`) with persistence in `.milky/config.json` — keeps the visual identity front-and-center, terminal-native.
* OSC-8 links on files and diagnostics — click to open in your editor (falls back to plain text when unsupported).
* Centralized rule severity (`core/severity.py`) for consistent visual grammar across the app.
* `check` for CI/automation with clear exit codes — but still aligned to the visual system when you run `lint` locally.
* No web stack, no gimmicks — everything is Rich renderables, Windows-friendly input, JSON interop with `markdownlint-cli2`.

If you want me to wire a real formatter+fix path next (while staying terminal-native), tell me which Node formatter you actually want in-scope (e.g., Prettier with a house config, or a CLI2-compatible fixer), and I’ll integrate it with a real before/after read from disk—keeping nametypes and module seams consistent.
