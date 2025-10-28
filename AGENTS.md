# Repository Guidelines

## Project Structure & Module Organization
milkyMarkdown ships as a src-layout package. CLI entry point `src/milky/__main__.py` drives the `lint`, `check`, `fix`, `init`, and `theme` subcommands. Shared runners and config helpers live under `src/milky/core/`; extend them for new markdownlint behavior. Rich UI components sit in `src/milky/ui/` and `src/milky/themes/`. Planning docs stay in `docs/` and `.arkive/`, and `logs/` tracks changelogs, TODOs, and revision notes that should move in lockstep with feature work.

## Build, Test, and Development Commands
- `python -m pip install -e .[dev]` installs the package plus pytest/ruff/mypy extras for local work.
- `milky init` seeds `.markdownlint-cli2.jsonc` and ensures `docs/` exists.
- `milky lint` and `milky check` call `markdownlint-cli2`; `milky fix` provides a Rich diff preview of `markdownlint --fix`.
- `ruff check src` and `ruff format src` enforce the configured style (line length 100, py310 target).
- `mypy src` keeps type hints honest—tighten annotations instead of scattering `type: ignore`.
- `pytest` (after creating `tests/`) runs the Python suite; filter with `pytest -k <pattern>` for quick loops.

## Markdown Lint Workflow
Install the Node toolchain once via `npm i -g markdownlint-cli2 markdownlint-cli2-formatter-json markdownlint` to unlock the runners. `.markdownlint-cli2.jsonc` governs glob/ignore behavior; update it when adding docs and keep severity mapping centralized in `src/milky/core/severity.py` so the UI heatmap stays accurate.

## Coding Style & Naming Conventions
Use Python 3.10 syntax with four-space indentation and dataclasses for lightweight models. Keep modules and files `snake_case`, classes `PascalCase`, and CLI subcommands `kebab-case`. Rich renderables belong in `ui`/`themes`, while business logic stays in `core`. Markdown docs should satisfy markdownlint defaults—wrap near 100 characters and stick to ATX headings.

## Testing Guidelines
New features should ship with `pytest` coverage in a top-level `tests/` package using `test_<feature>.py` files. Mock filesystem paths and subprocess calls when exercising runners, and capture golden snippets for Rich renderables when practical. Aim for a sub-2s smoke target so tests fit in pre-commit hooks.

## Commit & Pull Request Guidelines
This workspace was exported without `.git`, so default to Conventional Commits (`feat:`, `fix:`, `docs:`) with imperative subjects under ~70 characters. Pull requests should link the relevant entry in `logs/` or `docs/`, list manual validation (`milky check`, `pytest`, `ruff`), and attach terminal captures whenever the Rich UI changes.
