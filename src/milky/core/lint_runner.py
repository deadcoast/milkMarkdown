from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import List, Tuple

from .models import FileReport, Issue
from .severity import map_rule

CLI2_JSON = "markdownlint-cli2.json"


def _find_exe() -> Tuple[str, bool]:
    if exe := shutil.which("markdownlint-cli2"):
        return exe, False
    if npx := shutil.which("npx"):
        return npx, True
    else:
        raise RuntimeError(
            "markdownlint-cli2 not found. Install Node + markdownlint-cli2, or ensure `npx` exists."
        )


def _ensure_formatter_config(root: Path):
    cfg = root / ".markdownlint-cli2.jsonc"
    if not cfg.exists():
        cfg.write_text(
            '{\n  "outputFormatters": [['
            '"markdownlint-cli2-formatter-json", {"name":"markdownlint-cli2.json"}'
            ']],\n  "globs":["/*.md"],\n  "ignores":["node_modules",".venv"]\n}\n',
            encoding="utf-8",
        )


def run_cli2_collect(root: Path) -> Tuple[List[FileReport], str, int]:
    root = root.resolve()
    _ensure_formatter_config(root)
    exe, use_npx = _find_exe()

    cmd = [exe]
    if use_npx:
        cmd += ["markdownlint-cli2"]
    # let CLI2 read config & globs; run from root
    proc = subprocess.run(
        " ".join(cmd), cwd=str(root), shell=True, capture_output=True, text=True
    )
    diag = proc.stdout + ("\n" + proc.stderr if proc.stderr else "")
    code = proc.returncode

    out_path = root / CLI2_JSON
    reports: List[FileReport] = []
    if out_path.exists():
        try:
            data = json.loads(out_path.read_text(encoding="utf-8"))
            for f in data:
                fr = FileReport(path=f.get("source", ""))
                for r in f.get("results", []):
                    msg = (
                        r.get("errorDetail")
                        or r.get("ruleDescription")
                        or (r.get("errorContext") or "")
                    )
                    # Prefer combined ruleNames if available
                    names = r.get("ruleNames") or (
                        [r.get("ruleName")] if r.get("ruleName") else []
                    )
                    rule = ",".join([n for n in names if n]) or "MD?"
                    sev = map_rule(rule)  # normalized, central policy
                    fr.issues.append(
                        Issue(
                            line=int(r.get("lineNumber", 0) or 0),
                            rule=rule,
                            message=msg,
                            severity=sev,
                        )
                    )
                reports.append(fr)
        except Exception as e:
            diag += f"\n[parser] failed to parse {CLI2_JSON}: {e}"
    else:
        diag += f"\n[formatter] {CLI2_JSON} not found. Ensure JSON formatter is installed/configured."

    def weight(fr: FileReport):
        e, w, _ = fr.counts
        return (-e, -w, fr.path.lower())

    reports.sort(key=weight)
    return reports, diag, code
