# MILKY MARKDOWN - MARKDOWN STANDARDIZATION SUITE

> Document: Design Plan 0.0.1 - Core Architecture
> Version: 0.0.1
> Status: Design Phase
> Related: [Design Plan 0.0.2](../../.arkive/design_plans/0.0.2../../.arkive/design_plans/0.0.3.mdDesign Plan 0.0.3](0.0.3.md) | [MOC](../../MOC.md)
> Tags: #architecture #cli #design #current

## NAVIGATION

- [Project Overview](#project-overview)
- [CLI Design](#cli_design)
- [Regular Expressions](#regular-expressions)
- [Features](#features)
- [Related Documents](#related-documents)

---

## PROJECT OVERVIEW

milkyMarkdown is an Opinionated Markdown format enforced through markdownlint-cli2 and config files. It is a CLI Standardization Suite designed for Windows OS with Python Rich CLI integration.

### Core Task
Create a markdown standardization suite (milkyMarkdown) that can be used to standardize markdown editing and linting in Cursor IDE.

### Requirements
- Windows OS - Primary target platform
- Python Rich CLI - Native installation utilizing Rich library
- markdownlint-cli2 - Installed for the milkyMarkdown CLI to utilize as its linter and formatter

---

## CLI_DESIGN

### Core Design Principles
- Python Rich CLI: ASCII `window` borders and prompts utilizing Rich preset functions
- Dynamic CLI: CLI window can be resized and moved around the screen without breaking the CLI UI
- Visually Appealing: CLI is designed to be visually appealing, including colors, fonts, and styles that should be taken into account to set this application apart from the others
- INTERACTIVE MENUS: CLI can run BOTH via terminal commands for a direct command run, or terminal commands via the interactive menu system
    - Power users will utilize the direct commands, while new users will find the interactive menu system more user friendly while they learn the commands and format of milkyMarkdown

> Related: See [Design Plan 0.0.2](../../.arkive/design_plans/0.0.2.md#2-two-operating-modes-your-spec--direct--interactive) for detailed implementation of dual operating modes.

### MILKY CLI Command Structure

ROOT CLI COMMAND: `milky` - Typing milky alone triggers a warning and the --help command is shown.

#### CLI Arguments
- `init` - Initializes the configs for a new markdown project and creates a 'docs' directory in the folder the command is run from
- `lint` - Lint the markdown files in the project
- `format` - Format the markdown files in the project
- `check` - Check the markdown files in the project
- `uninstall` - Uninstall the milkmd CLI
- `install` - Install the milkmd CLI
- `--help` - Show the help message
- `--fix` - Fix the markdown files in the project
- `--update` - Update the milkmd CLI
- `.` - Run the lint command on the current directory
- `..` - Run the lint command on the parent directory

> Related: See [Design Plan 0.0.2](../../.arkive/design_plans/0.0.2.md#6-commands-wired-to-your-spec-with-ux-additions) for detailed command implementations with UX additions.

---

## REGULAR EXPRESSIONS

### Distinguishing Between Markdown Bold and Python Glob Characters ``

#### REGULAR EXPRESSION FOR MIXED MARKDOWN AND PYTHON CODE BLOCKS
The regular expression is designed to do precisely that. It will remove the markdown bold characters `` from your regular Markdown text while leaving any `` inside the Python code blocks (```) completely untouched.

Regex Pattern: `(```[\s\S]*?```)|\*\*(.*?)\*\*`

#### How It Works
- Operates on "match this first, or if not, match that" basis because of the `|` (OR) symbol
- Prioritizes finding code blocks: The `(```[\s\S]*?```)` part of the expression matches and captures an entire code block first. When it finds one, the replacement `$1` puts that whole block back exactly as it was. The regex engine then continues searching after that code block
- Only targets `` outside of code blocks: If the text is not inside a code block, the first part of the expression fails to match. The engine then tries the second part, `\*\*(.*?)\*\*`, which finds and replaces the bold formatting as intended
- Conceptual approach: Think of it as the regex telling the editor: "First, find any code blocks and set them aside. Then, in whatever text is left, find and remove the bold markers."

---

## FEATURES

### Core Feature Set
- MODULATED, INTERCHANGABLE DESIGN - milkyMarkdown is designed to be extremely flexible and modular. It is designed to be able to be used in a variety of different contexts and environments
- OPINIONATED MARKDOWN FORMAT - milkyMarkdown is enforced through markdownlint-cli2 and config files
- CLI STANDARDIZATION SUITE - milkyMarkdown is a CLI Standardization Suite
- EASY TO USE AND CONFIGURE - milkyMarkdown is designed to be easy to use and configure
- EASY TO INTEGRATE WITH OTHER TOOLS - milkyMarkdown is designed to be easy to integrate with other tools
- EASY TO CUSTOMIZE - milkyMarkdown is designed to be easy to customize

---

## RELATED DOCUMENTS

### Design Plans
- [Design Plan 0.0.2: Visual-First CLI Blueprint](../../.arkive/design_plans/0.0.2.md) - Rich core implementation and visual design
- [Design Plan 0.0.3: Visual Patterns](../../.arkive/design_plans/0.0.3.md) - Specific visual patterns and UI components

### Project Documentation
- [MOC - Master Navigation](../MOC.md) - Central navigation hub
- [SOURCES.md](../utility_docs/SOURCES.md) - External references and links
- [Version 0.0.0 Changelog](../../checkpoints/changelogs/0.0.0/0.0.0.md) - Current version changelog

### External References
- [Typer Documentation](https://typer.tiangolo.com/) - Command routing framework
- [Rich Documentation](https://rich.readthedocs.io/) - Terminal UI library
- [markdownlint-cli2](https://github.com/igorshubovych/markdownlint-cli2) - Linter/formatter engine

---
