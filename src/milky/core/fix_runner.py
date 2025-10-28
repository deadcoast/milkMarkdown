from __future__ import annotations

import difflib
import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple

from .lint_runner import run_cli2_collect
from .models import FileReport


# A DiffResult holds file-level before/after text for the UI gutter cards
class DiffResult:
    def __init__(self, path: str, before_lines: List[str], after_lines: List[str]):
        self.path = path
        self.before_lines = before_lines
        self.after_lines = after_lines


CLI_JSONC = ".markdownlint-cli2.jsonc"


def _strip_jsonc(text: str) -> str:
    # remove // comments and trailing commas in a lax way
    text = re.sub(r"^\s*//.*?$", "", text, flags=re.MULTILINE)
    text = re.sub(r",(\s*[}\]])", r"\1", text)
    return text


def _load_globs_ignores(root: Path) -> Tuple[List[str], List[str]]:
    cfg = root / CLI_JSONC
    if not cfg.exists():
        return ["**/*.md"], ["node_modules", ".venv"]
    try:
        raw = cfg.read_text(encoding="utf-8")
        data = json.loads(_strip_jsonc(raw))
        globs = data.get("globs") or ["**/*.md"]
        ignores = data.get("ignores") or ["node_modules", ".venv"]
        return list(globs), list(ignores)
    except Exception:
        return ["**/*.md"], ["node_modules", ".venv"]


def _should_ignore(p: Path, ignores: List[str]) -> bool:
    p_str = str(p).replace("\\", "/")
    return any(ig in p_str.split("/") for ig in ignores)


def _discover_files(root: Path, globs: List[str], ignores: List[str]) -> List[Path]:
    files: List[Path] = []
    for pattern in globs:
        files.extend(
            p
            for p in root.glob(pattern)
            if p.is_file() and not _should_ignore(p, ignores)
        )
    return sorted(
        {str(p.resolve()): p for p in files}.values(),
        key=lambda x: str(x).lower(),
    )


def _find_markdownlint_exe() -> Tuple[str, bool]:
    if exe := shutil.which("markdownlint"):
        return exe, False
    if npx := shutil.which("npx"):
        return npx, True
    else:
        raise RuntimeError(
            "markdownlint not found. Install Node + markdownlint-cli globally, or ensure `npx` exists."
        )


def _snapshot(paths: List[Path]) -> Dict[str, List[str]]:
    snap: Dict[str, List[str]] = {}
    for p in paths:
        try:
            snap[str(p)] = p.read_text(encoding="utf-8").splitlines()
        except Exception:
            snap[str(p)] = []
    return snap


def _compute_diffs(
    before: Dict[str, List[str]], after: Dict[str, List[str]]
) -> List[DiffResult]:
    diffs: List[DiffResult] = []
    for k, before_lines in before.items():
        after_lines = after.get(k, [])
        if before_lines != after_lines:
            diffs.append(DiffResult(k, before_lines, after_lines))
    return diffs


def run_markdownlint_fix(root: Path) -> Tuple[List[FileReport], List[DiffResult], str]:
    """
    1) Discover markdown files from CLI2 jsonc (globs/ignores)
    2) Snapshot BEFORE
    3) Run `markdownlint --fix` (or `npx markdownlint --fix`)
    4) Snapshot AFTER and compute DiffResult list
    5) Re-run CLI2 collect to get fresh FileReports
    """
    root = root.resolve()
    globs, ignores = _load_globs_ignores(root)
    files = _discover_files(root, globs, ignores)

    before = _snapshot(files)

    exe, use_npx = _find_markdownlint_exe()
    cmd = [exe]
    if use_npx:
        cmd += ["markdownlint"]
    # Build command: markdownlint "**/*.md" --fix (let CLI read a .markdownlint* config if present)
    # On Windows, shell=True for glob expansion via the shell
    cmd_str = " ".join(cmd + ['"--fix"'] + [f'"{g}"' for g in globs])
    proc = subprocess.run(
        cmd_str, cwd=str(root), shell=True, capture_output=True, text=True
    )
    diag = proc.stdout + ("\n" + proc.stderr if proc.stderr else "")

    after = _snapshot(files)
    diffs = _compute_diffs(before, after)

    # Fresh lint view after fixing
    reports, lint_diag, _code = run_cli2_collect(root)
    diag = (diag + "\n" + lint_diag).strip()
    return reports, diffs, diag
