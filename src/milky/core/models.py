from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Tuple


@dataclass
class Issue:
    line: int
    rule: str
    message: str
    severity: str  # "err" | "warn" | "info"


@dataclass
class FileReport:
    path: str
    issues: List[Issue] = field(default_factory=list)

    @property
    def counts(self) -> Tuple[int, int, int]:
        err = sum(bool(i.severity == "err") for i in self.issues)
        warn = sum(bool(i.severity == "warn") for i in self.issues)
        info = sum(bool(i.severity == "info") for i in self.issues)
        return err, warn, info
