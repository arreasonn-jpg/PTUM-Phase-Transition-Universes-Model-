#!/usr/bin/env python3
"""Shared provenance / hashing / schema helpers for the PTUM v2.0 chain-closure phase.

This module deliberately contains NO physics. It only provides bookkeeping used by
the v2.0 audit scripts:

* ``sha256_file`` / ``sha256_bytes``   — evidence hashing,
* ``git_head`` / ``git_describe``      — repository state stamping,
* ``write_json`` / ``read_json``       — deterministic, NaN-rejecting JSON I/O,
* ``check_required``                  — minimal structural schema validation,
* ``INDEPENDENCE_CLASSES``            — the independence taxonomy of this phase,
* ``STATUS_*``                        — evidence status vocabulary.

Boundaries carried by every v2.0 artifact (see the closure report):
Gate 5 NOT MET · Stage-5 CLOSED · Gate 6 NOT MET · Gate 8 PARTIAL · PR #36 OPEN.
"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

# --- evidence status vocabulary ------------------------------------------------
STATUS_VALIDATED = "VALIDATED"
STATUS_PROVISIONAL = "PROVISIONAL"
STATUS_DIAGNOSTIC = "DIAGNOSTIC"
STATUS_MISSING = "MISSING"
STATUS_NOT_MET = "NOT_MET"

# --- independence taxonomy (never upgraded by tests alone) --------------------
INDEPENDENCE_CLASSES = {
    "IN": "independent implementation (own equations/integrator/root-finder); may "
          "share declared external constants only",
    "INDEPENDENT_ANALYTIC": "closed-form analytic identity or oracle derived without "
                            "importing the producer path under test",
    "SIMC": "reproduction / sensitivity scan using the producer itself (not independent)",
    "SAME_IMPL": "same implementation compared with itself (never counted as evidence)",
    "EXTERNAL": "input taken from outside the repository (not derived here)",
    "CROSS_IMPL_PRODUCER": "second implementation living inside the producer package "
                           "(recorded, never counted for maturity)",
}

BOUNDARIES = {
    "gate5": "NOT MET",
    "stage5": "CLOSED",
    "gate6": "NOT MET",
    "gate8": "PARTIAL",
    "pr36": "OPEN",
    "pr36_merged": False,
}


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_git_blob(rev: str, path: str, cwd: str | Path | None = None) -> str:
    """SHA256 of a file as stored in a git revision (no checkout required)."""
    proc = subprocess.run(
        ["git", "show", f"{rev}:{path}"],
        cwd=None if cwd is None else str(cwd),
        capture_output=True,
        check=True,
    )
    return sha256_bytes(proc.stdout)


def git_head(cwd: str | Path | None = None) -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=None if cwd is None else str(cwd),
        capture_output=True, text=True, check=True,
    ).stdout.strip()


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _reject_nonfinite(obj: Any, key: str = "") -> None:
    if isinstance(obj, float) and not math.isfinite(obj):
        raise ValueError(f"non-finite value at {key!r}: {obj!r}")
    if isinstance(obj, dict):
        for k, v in obj.items():
            _reject_nonfinite(v, f"{key}.{k}")
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            _reject_nonfinite(v, f"{key}[{i}]")


def write_json(path: str | Path, payload: dict, *, indent: int = 1) -> str:
    """Write JSON with NaN/Infinity rejected; return the SHA256 of the bytes."""
    _reject_nonfinite(payload)
    text = json.dumps(payload, indent=indent, ensure_ascii=False, allow_nan=False,
                      default=float, sort_keys=False)
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text + "\n", encoding="utf-8")
    return sha256_file(p)


def read_json(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def check_required(payload: dict, required: Iterable[str], *, label: str = "artifact") -> list[str]:
    """Minimal structural schema check: every key must be present and non-null."""
    missing = [k for k in required if k not in payload]
    nulls = [k for k in required if k in payload and payload[k] is None]
    if missing or nulls:
        raise ValueError(f"{label} schema violation: missing={missing} null={nulls}")
    return []


def rel_diff(a: float, b: float) -> float:
    denom = max(abs(a), abs(b), 1.0e-300)
    return abs(a - b) / denom


def independence_note(cls: str) -> str:
    return INDEPENDENCE_CLASSES[cls]


__all__ = [
    "STATUS_VALIDATED", "STATUS_PROVISIONAL", "STATUS_DIAGNOSTIC", "STATUS_MISSING",
    "STATUS_NOT_MET", "INDEPENDENCE_CLASSES", "BOUNDARIES", "sha256_bytes", "sha256_file",
    "sha256_git_blob", "git_head", "utc_now", "write_json", "read_json", "check_required",
    "rel_diff", "independence_note",
]
