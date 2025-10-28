# milkyMarkdown — Visual Markdown Standardization CLI

> Pure-terminal, Rich-powered visual CLI for Markdown linting/standardization on Windows.
> No HTML/CSS/JS. No “banner + progress bar” clichés. Designed UI patterns that read like a small desktop app inside the terminal.

---

## Why this exists

Most CLIs stop at color and a spinner. milkyMarkdown treats the terminal like a serious UI surface:

* Desk-window chrome: a framed title bar → body → footer that makes every command feel like a cohesive app.
* Inspector split: left-pane summaries, right-pane deep details with a severity scrollbar for at-a-glance hotspots.
* Diff-gutter cards: “BEFORE / AFTER” excerpts with tactile `+ / - / ~` gutters (green/red/amber) for changes.
* Terminal-native theming: a consistent palette, spacing rhythm, and borders; not ASCII art dumps.

You asked for clean operations amplified by visual aesthetics, not a web app; this project implements that—pure Rich, Windows-friendly, and wired to markdownlint-cli2 (real data, not mockups).

---

## What makes it unique (vs 99% of CLIs)

* Layout, not lines: proper panes, zebra tables, and rule-aware widgets instead of flat text.
* Severity minimap: a 1-cell vertical bar that marks where violations cluster by file line—fast triage without scrolling.
* Gutter diffs: side-by-side code cards that visually explain fixes without opening an editor.
* Visual system tokens: a palette of semantic colors (`accent/ok/warn/err/muted`), spacing scale, and border weights—your CLI looks intentional and consistent, not incidental.
* Graceful resize: Live repaints honor terminal window changes; the UI remains composed.

---

## High-level architecture

```
.
  src/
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

## Visual design system

* Palette tokens (themeable):
  `bg, bg2, fg, muted, accent, ok, warn, err, border`
* Borders & boxes: `SQUARE` for structural panels, `ROUNDED` for supportive cards.
* Spacing: 1–3 cell paddings; consistent rhythm across components.
* Typography: emphasis via weight/contrast (monospace-safe), not ASCII art.
* Motion: minimal micro-motion (repaints) for success pulses; no loops; `--no-anim` ready if you want it later.

---

## Features & functions

### 1) Desk-window chrome

* Title bar: app name + context (e.g., `Lint`).
* Body: dynamic layout (grids/panels/tables) that reflow on resize.
* Footer: key hints / status / theme.

How it works
`ui/chrome.py` composes a `Layout(title, body, footer)` using Rich panels. The CLI updates the body with any renderable (tables, grids, cards). Rich’s `Live` repaints keep it crisp during work/resize.

---

### 2) Inspector split (with severity scrollbar)

* Left: files table with counts (Err/Warn/Info). Zebra stripes aid scanning; the active row is highlighted.
* Right: diagnostics table for the selected file.
* Right-edge severity scrollbar: compressed vertical “minimap” of issue clusters; color encodes severity (err→red, warn→amber, info→muted).

How it works
`ui/inspector.py` renders a 2-column grid. The scrollbar maps line numbers to a fixed number of rows (terminal height aware) and paints a tick by most severe issue at that position.

---

### 3) Diff-gutter cards

* Use: show a fix preview (what the formatter would change or what was fixed).
* Look: two equal panels (BEFORE/AFTER), each line prefixed by a 2-char gutter colored by change class:
  `+` green (added/right), `-` red (removed/wrong), `~` amber (modified/soft).

How it works
`ui/diffview.py` uses a compact table grid: a fixed-width gutter column + a content column. Gutters are styled via the palette tokens.

---

### 4) Real lint integration (`markdownlint-cli2`)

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

## Commands (current wiring)

* `milky init [path]`
  Seeds `.markdownlint-cli2.jsonc` and creates a `docs/` folder.

* `milky lint [path]`
  Runs CLI2, parses JSON, opens the desk-window with inspector split and diff-gutter cards.

    * ↑/↓: move selection in files list
    * q: quit

> Additional commands (`format`, `check`, `fix`, `update`) are stubs by design; the UI already supports the visuals they’ll need.

---

## Installation & quick start (Windows)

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

## Configuration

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

## Extending the visuals (drop-in)

* Palette switcher overlay: add a `themes/` module and hot-swap tokens at runtime; repaint the window.
* Rule solar-map matrix: rule IDs (rows) × folders (cols) with intensity blocks → spot systemic issues.
* Hint rail: a narrow right rail that cycles brief “house style” tips every few seconds.
* Margin guides: dim vertical guide at 80/120 columns inside code cards.

All of these remain pure Rich and follow the same tokenized theme.

---

## Design principles (how this matches your brief)

* Pure terminal: Rich renderables only. No HTML/CSS/JS, no web view.
* Genuinely visual: structured layout, density cues, severity minimap, and tactile gutters—not banners/spinners.
* Modular: SRP packages for core/models/ui/themes; easy to evolve.
* Windows-first UX: `msvcrt` arrow keys; graceful fallbacks.
* Production interop: official formatter → JSON → models; no brittle parsing.

---

## Troubleshooting

* `markdownlint-cli2` not found: install globally or ensure `npx` is on PATH.
* No `markdownlint-cli2.json`: confirm the JSON formatter is installed globally and referenced in `.markdownlint-cli2.jsonc`.
* Weird colors: use Windows Terminal (TrueColor) and a modern monospace font (JetBrains Mono, Cascadia Code).
* Very small terminals: the inspector adapts, but some panels will stack; expand your window for the full layout.

---

## Roadmap (next increments)

* `format` / `fix`: run with `--fix` (where safe), show live diff-gutter from actual file changes.
* `check`: CI-mode with exit codes, but keep the same frame when run locally.
* Palette profiles: `noir`, `max-payne`, `milkbar` as TOML skins.
* Theme overlay switcher + animated (200–300ms) success pulse.

---

## License / Contributions

Internal scaffold for a visual-first Markdown standardization suite.
Open to PRs that add visual polish or improve interop, not to expand scope beyond Markdown standardization.

---

milkyMarkdown~
