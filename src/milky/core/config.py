from __future__ import annotations

import json
from pathlib import Path

_CFG_DIRNAME = ".milky"
_CFG_FILE = "config.json"

_DEFAULT = {"theme": "noir"}


def _cfg_dir(root: Path) -> Path:
    return root / _CFG_DIRNAME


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
