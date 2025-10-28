# MILKY MARKDOWN - VISUAL PATTERNS YOU CAN SHIP

> **Document**: Design Plan 0.0.3 - Visual Patterns
> **Version**: 0.0.0
> **Status**: Design Phase
> **Related**: [Design Plan 0.0.1](../../.arkive/design_plans/0.0.1../../.arkive/design_plans/0.0.2.mdDesign Plan 0.0.2](0.0.2.md) | [MOC](../../MOC.md)
> **Tags**: #visual #patterns #ui #design #current

## NAVIGATION

- [Core Visual Patterns](#core-visual-patterns)
- [Visual System Tokens](#visual-system---tokens-to-maintain-consistency)
- [Command Pattern Mapping](#where-each-pattern-slots-into-commands)
- [Related Documents](#related-documents)

---

### 1) "Desk-window" Chrome (Layered Frame)

**Look**: A compact app window inside the terminal: title bar, thin shadow, body, status bar.
**Use**: Make every command feel like a cohesive app.
**How (Rich)**: `Layout` with 3 rows; `Panel(..., box=box.SQUARE)` for title/footer; add a 1-cell dark strip behind body to simulate a drop shadow; toggle `-active` style on focus.

> **Related**: See [Design Plan 0.0.2](../../.arkive/design_plans/0.0.2.md#1-dynamic-windowed-ui-with-rich-resize-safe) for implementation details.

---

## 2) Kinetic separators (breathing rules)

Look: section dividers that subtly “breathe” (1–2 shade oscillation).
Use: chunk big outputs without scrolling walls.
How: redraw a `Rule()` every ~120ms with two alternating `Style` shades via `Live`; cap at 600ms total so it reads as polish, not motion.

---

## 3) Gradient glyph rulers

Look: horizontal rules that fade accent→muted using block glyphs (``,``, ``).
Use: headline underlines; separates summary vs details.
How: precompute a 12–24 char ramp, apply Rich `Text` spans with incremental lightness.

---

## 4) Soft “glass” panels (no images)

Look: translucent-feeling panels (implied) with light inner border and dim background.
Use: info callouts, “what changed,” “house style.”
How: nested `Panel`s: inner border uses a lighter accent; outer uses darker bg; pad by 1–2. relies on color layering, not transparency.

---

## 5) Diff-gutter lines

Look: visual gutters like IDEs: per line left stripe `+` green / `-` red / `~` yellow.
Use: `format` dry-run previews.
How: render a 2-column `Table` with fixed 2-char gutter column; map change type → background styles.

---

## 6) Tactile toggles + chips

Look: pill chips for flags (`• STRICT`, `• SOFT`, `• MAX 80`).
Use: options summary (top bar), filter crumbs in interactive mode.
How: Rich `Text` with background color + thin spaces; keep a 1-char icon dictionary for consistency.

---

## 7) Inspector split (summary ⇄ detail)

Look: left panel: file list + counts; right: currently focused file diagnostics. resizes cleanly.
Use: `lint` / `check` interactive screens.
How: `Layout` split columns; left uses `Table` with zebra striping; right uses `Panel` with diagnostics tree; bind arrow keys to update right pane.

---

## 8) “Heatline” overview (braille sparkline)

Look: per directory 1-line braille chart of violations over time or by file depth.
Use: instant birds-eye health.
How: bucket counts → 2D → map to 8-dot braille cell; color the series with severity gradient.

---

## 9) Rule solar-map (matrix)

Look: grid: rules on Y, directories on X; each cell intensity = count.
Use: spot systemic problems (e.g., headings across `/docs`).
How: `Table` with fixed cell width 3; fill with `` / `` / `` / `` based on quantiles; column headers rotate 90° (just vertical text).

---

## 10) Focus glow & ring

Look: the active panel gets a faint accent border and 1-cell halo.
Use: multi-pane layouts.
How: conditional `Panel(..., style="on #hex")` thin background; swap style on focus events.

---

## 11) Ribbon status header

Look: angled ribbon in the title bar showing current task (`LINTING`) & channel (`ALPHA`).
Use: task context, build channel, theme chip.
How: compose two `Text` segments with Unicode diagonal pieces (``,``) and inverse colors.

---

## 12) “Lined paper” background (subtle grid)

Look: barely-visible horizontal lines every 3 rows; aids scanning.
Use: long result sets.
How: interleave blank rows with a very dim `` rule spanning the container width; only when height > N.

---

## 13) Error plates with severity geometry

Look: error plates shaped by severity: warn = rounded, error = squared, info = soft.
Use: message hierarchy that reads at a glance.
How: choose `box.ROUNDED`/`box.SQUARE`/`box.HORIZONTALS` per level; consistent color tokens.

---

## 14) “Type spec” code cards

Look: tiny, consistent cards for code excerpts (pre/post).
Use: `fix` previews.
How: `Syntax` for both sides; caps title `BEFORE`/`AFTER`; keep width equal; place a vertical `Rule()` with accent.

---

## 15) Themed zebra tables (depth cues)

Look: table row stripes with low-contrast bg, hover line highlights in interactive mode.
Use: file list / rule list.
How: alternate row style; on focus index i, repaint that row with accent fg + dim bg.

---

## 16) Micro-celebrations (no fireworks)

Look: a 200–300ms footer “pulse” + checkmark bounce when a command succeeds.
Use: `lint` passes, `init` done, `fix` applied.
How: run two repaint frames via `Live`: footer border switches to accent, then returns; animate the checkmark with a one-character vertical offset once.

---

## 17) OSC-8 links (if supported)

Look: clickable file paths that open in Cursor/OS.
Use: results detail.
How: Rich supports hyperlinks via markup; wrap path segments in `link=`; gracefully degrade to plain text.

---

## 18) Palette switcher overlay

Look: quick overlay grid showing 6–8 theme swatches as live mini cards.
Use: “wow” factor + instant personalization.
How: capture current screen, dim it with a semi-transparent illusion (darker repaint), center a grid of small `Panel`s; on select, hot-swap theme tokens and repaint.

---

## 19) Status “totems”

Look: vertical icon stacks left of panels: `` running / `` idle / `` blocked.
Use: concurrent tasks or multi-step flows.
How: a fixed 1-col layout with state glyph + color; tie into task lifecycle.

---

## 20) Readability rulers & margin guides

Look: dim vertical guide at 80 cols; bolder at 120.
Use: style enforcement; shows when lines exceed house limit.
How: overlay a vertical `` at those columns inside code cards and previews, only when width permits.

---

## 21) “House style” hint rail

Look: a narrow right-side rail that rotates quick style rules (`H1s require…`, `Tables need…`).
Use: teach the standard without docs-hunting.
How: secondary `Layout` region; update text every 6–8 seconds; pause while user is typing.

---

## 22) Severity-aware scroll bars

Look: a 1-cell right-side scrollbar showing colored ticks where issues cluster.
Use: long diagnostics.
How: map issue line numbers to height; paint ticks (``) at those rows with severity colors.

---

## 23) File-system minimap

Look: slim vertical strip summarizing the directory tree you’re linting.
Use: context for big repos.
How: prewalk dirs, compress to depth levels, draw with ``,``, ``; highlight current folder.

---

## 24) “Intent cards” launcher

Look: big tappable cards for Lint / Format / Fix / Check / Init with short subscripts.
Use: the interactive home screen.
How: `Table` 2×3 of `Panel`s with equal width/height; on focus, increase border weight + brighten title.

---

## 25) Rule anatomy callouts

Look: when a rule is selected, show a tiny anatomy diagram: “what it flags,” “examples,” “auto-fixable?”.
Use: convert confusion into action.
How: 3-row `Panel` stack with icons, checkmarks, and a one-line good/bad contrast sample.

## 26) ASCIIIMATICS AND PROMPT_TOOLKIT
- asciimatics just for a 200ms “wipe-in” of the desk-window (one frame); skip with `--no-anim`.
- prompt-toolkit only for the interactive menu focus/filters; keep the rest in Rich so visuals remain consistent.
- term image not required—your brief is text-only polish. If you ever add a tiny PNG seal, *feature-detect* and degrade to text chip.

---

## Visual system - tokens to maintain consistency

- Colors: `bg`, `bg-2`, `fg`, `muted`, `accent`, `ok`, `warn`, `err`.
- Spacing: `s1=1`, `s2=2`, `s3=3` (cells of padding).
- Borders: `thin`, `normal`; boxes: `SQUARE` (structural), `ROUNDED` (supportive).
- Glyph set: decide once (checks, crosses, info, folder, file, link, star). test against JetBrains Mono / Cascadia.
- Motion rules: ≤300ms micro-motion, only on success/focus; no infinite loops; provide `--no-anim`.

---

## Where each pattern slots into commands

- `init`: ribbon header + intent cards; house-style hint rail showing initial rules; micro-celebration pulse on completion.
- `lint`: inspector split; severity scroll bar; kinetic separators; gradient rulers; OSC-8 file links.
- `format`: diff-gutter lines; type-spec code cards; 80/120 margin guides.
- `fix`: before/after code cards + success pulse; error plates for unfixed items.
- `check`: desk-window chrome + heatline overview + rule solar-map (matrix) at the top.
- `update`: totems (state), zebra table compare, subtle lined background.

---

## RELATED DOCUMENTS

### Design Plans
- **[Design Plan 0.0.1: Core Architecture](../../.arkive/design_plans/0.0.1.md)** - Foundation architecture and CLI design
- **[Design Plan 0.0.2: Visual-First CLI Blueprint](../../.arkive/design_plans/0.0.2.md)** - Rich core implementation and visual design

### Project Documentation
- **[MOC - Master Navigation](../MOC.md)** - Central navigation hub
- **[SOURCES.md](../utility_docs/SOURCES.md)** - External references and links
- **[Version 0.0.0 Changelog](../../checkpoints/changelogs/0.0.0/0.0.0.md)** - Current version changelog

### External References
- **[Rich Documentation](https://rich.readthedocs.io/)** - Terminal UI library
- **[prompt_toolkit Documentation](https://python-prompt-toolkit.readthedocs.io/)** - Interactive terminal applications
- **[asciimatics Documentation](https://asciimatics.readthedocs.io/)** - ASCII art and animations

---

*This document defines the specific visual patterns and UI components for milkyMarkdown, providing concrete implementation guidance for the visual design established in Design Plan 0.0.2.*
