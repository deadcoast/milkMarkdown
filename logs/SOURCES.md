# SOURCES AND LINKS

> Document: SOURCES.md - External References and Links
> Version: 0.0.1
> Status: Reference
> Related: [MOC](../../MOC.md) | [Design Plan 0.0.1](../design_plans/0.0.1.md) | [Design Plan 0.0.2](../design_plans/0.0.2.md)
> Tags: #reference #external #sources #documentation

## NAVIGATION

- [Primary Technology Stack](#primary-technology-stack)
- [Documentation References](#documentation-references)
- [Implementation References](#implementation-references)
- [Cross-Document Links](#cross-document-links)
- [Version-Specific Sources](#version-specific-sources)

---

## PRIMARY TECHNOLOGY STACK

### Core Framework References
1. Frame + Layout (Rich) with resize-safe Live paint - [rich.readthedocs.io](https://rich.readthedocs.io/en/latest/layout.html)
2. Typer commands that all render inside the same frame - [typer.tiangolo.com](https://typer.tiangolo.com/)
3. Markdownlint Repository - [GitHub - markdownlint](https://github.com/DavidAnson/markdownlint)
4. Lint runner that shells to `markdownlint-cli2` with `npx` fallback - [GitHub - markdownlint-cli2](https://github.com/igorshubovych/markdownlint-cli2)
    - [markdownlint-cli2 README](../../assets/markdownlintcli2/README.md)
    - [markdownlint-cli2 documentation](../../assets/markdownlintcli2/markdownlintcli2.md)
    - [markdownlint-cli2 rules](../../assets/markdownlint/.markdownlint_rules.md)
5. Interactive menu (prompt_toolkit) that simply calls those commands - [python-prompt-toolkit.readthedocs.io](https://python-prompt-toolkit.readthedocs.io/)

---

## DOCUMENTATION REFERENCES

### Architecture Documentation
- [Design Plan 0.0.1: Core Architecture](../design_plans/0.0.1.md) - Foundation architecture and CLI design
- [Design Plan 0.0.2: Visual-First CLI Blueprint](../design_plans/0.0.2.md) - Rich core implementation and visual design
- [Design Plan 0.0.3: Visual Patterns](../design_plans/0.0.3.md) - Specific visual patterns and UI components

### Project Documentation
- [MOC - Master Navigation](../../MOC.md) - Central navigation hub
- [Version 0.0.0 Changelog](../../checkpoints/changelogs/0.0.0/0.0.0.md) - Current version changelog
- [Version 0.0.0 Revisions](../../checkpoints/revisions/0.0.0/0.0.0.md) - Current version revisions

---

## IMPLEMENTATION REFERENCES

### Architecture Stack (from Design Plan 0.0.2)
- Typer → clean command routing for `milky` subcommands - [typer.tiangolo.com](https://typer.tiangolo.com/)
- Rich → layout, panels, tables, colors, "ASCII window" borders, live resize-safe rendering - [rich.readthedocs.io](https://rich.readthedocs.io/)
- prompt_toolkit (optional, still terminal-native) → *interactive menu surface* with keybindings, fuzzy search, and cursor/mouse - [python-prompt-toolkit.readthedocs.io](https://python-prompt-toolkit.readthedocs.io/)
- asciimatics (single, skippable flourish) → ultra-fast intro/outro scene or a one-time "success pulse" - [asciimatics.readthedocs.io](https://asciimatics.readthedocs.io/)
- `markdownlint-cli2` (Node tool) → linter/formatter engine you call via `subprocess`/`npx` on Windows - [GitHub - markdownlint-cli2](https://github.com/igorshubovych/markdownlint-cli2)

### Dynamic "windowed" UI with Rich (resize-safe)
References: Rich Layout + Live docs - [rich.readthedocs.io](https://rich.readthedocs.io/en/latest/layout.html)

### Two operating modes (your spec) — direct & interactive
- Direct mode: Each command emits the same "windowed" frame: header (project + theme), body (results), footer (key hints even in direct mode—press `i` to jump to interactive) - [typer.tiangolo.com](https://typer.tiangolo.com/)
- Interactive menu: Use prompt_toolkit to render a menu with arrow navigation, typing to filter, Enter to run, `?` to show command docs, and Esc to return - [python-prompt-toolkit.readthedocs.io](https://python-prompt-toolkit.readthedocs.io/)

### Visual language (the part that sets you above 99%)
Rich supports all of this directly - [rich.readthedocs.io](https://rich.readthedocs.io/)

### `markdownlint-cli2` integration on Windows (robust + pretty)
Sources: official repo + background post - [GitHub - markdownlint-cli2](https://github.com/igorshubovych/markdownlint-cli2)

### Commands (wired to your spec), with UX additions
- B) Resize-safe live repaint (micro-motion & reflow)
    - Docs: Rich Live & Layout - [rich.readthedocs.io](https://rich.readthedocs.io/en/latest/live.html)
- C) Interactive menu (prompt_toolkit)
    - Docs: prompt_toolkit full-screen apps & keybindings - [python-prompt-toolkit.readthedocs.io](https://python-prompt-toolkit.readthedocs.io/)
- D) Calling `markdownlint-cli2` on Windows (with `npx` fallback)
    - Sources: official repo + background post - [GitHub - markdownlint-cli2](https://github.com/igorshubovych/markdownlint-cli2)

### Micro-interactions (terminal-native)
- Success pulse: after `fix`, re-render footer border in accent for ~300ms (Rich `Live`) - [rich.readthedocs.io](https://rich.readthedocs.io/en/latest/live.html)
- Animated counter: while lint runs, a subtle spinner + file count in the header (still Rich)
- ASCII confetti: *optional* 300ms celebratory burst via asciimatics only when 0 diagnostics—skip with `--no-anim` - [asciimatics.readthedocs.io](https://asciimatics.readthedocs.io/)

---

## CROSS-DOCUMENT LINKS

### Design Plan Cross-References
- [Design Plan 0.0.1](0.0.1.md) ↔ [Design Plan 0.0.2](0.0.2.md) - Architecture foundation to visual implementation
- [Design Plan 0.0.2](0.0.2.md) ↔ [Design Plan 0.0.3](0.0.3.md) - Visual blueprint to specific patterns
- [Design Plan 0.0.1](0.0.1.md) ↔ [Design Plan 0.0.3](0.0.3.md) - Core architecture to pattern implementation

### Project Documentation Links
- [MOC](../../MOC.md) - Central navigation hub linking all documents
- [CHANGELOG.md](../../CHANGELOG.md) - Main project changelog
- [REVISION.md](../../REVISION.md) - Main project revision notes
- [TODO.md](../../TODO.md) - Main project task list

---

## VERSION-SPECIFIC SOURCES

### Version 0.0.0 Sources
- Changelog: [checkpoints/changelogs/0.0.0/0.0.0.md](../../checkpoints/changelogs/0.0.0/0.0.0.md)
- Revisions: [checkpoints/revisions/0.0.0/0.0.0.md](../../checkpoints/revisions/0.0.0/0.0.0.md)
- TODOs: [checkpoints/TODO/0.0.0/](../../checkpoints/TODO/0.0.0/)

### Future Version Sources (Planned)
- Version 0.1.0: [checkpoints/changelogs/0.1.0/](../../checkpoints/changelogs/0.1.0/)
- Version 0.2.0: [checkpoints/changelogs/0.2.0/](../../checkpoints/changelogs/0.2.0/)

---

## EXTERNAL REFERENCE LINKS

### Primary Technologies
- [Typer](https://typer.tiangolo.com/) - Command routing framework
- [Rich](https://rich.readthedocs.io/) - Terminal UI library
- [prompt_toolkit](https://python-prompt-toolkit.readthedocs.io/) - Interactive terminal applications
- [asciimatics](https://asciimatics.readthedocs.io/) - ASCII art and animations
- [markdownlint-cli2](https://github.com/igorshubovych/markdownlint-cli2) - Linter/formatter engine

### Documentation References
- [Rich Layout + Live docs](https://rich.readthedocs.io/en/latest/layout.html) - Layout and live display documentation
- [Rich Live Display docs](https://rich.readthedocs.io/en/latest/live.html) - Live display functionality
- [prompt_toolkit full-screen apps](https://python-prompt-toolkit.readthedocs.io/en/stable/pages/full_screen_apps.html) - Full-screen application development

---

*This document serves as the central repository for all external references and cross-document links within the milkyMarkdown project ecosystem.*
