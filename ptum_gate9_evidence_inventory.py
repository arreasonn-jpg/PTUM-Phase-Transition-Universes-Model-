#!/usr/bin/env python3
"""Inventory the artifacts Gate 9 requires, without ever declaring it satisfied.

Gate 9 asks for observational reproducibility: a public exact CLASS patch with a
pinned upstream version, complete Cobaya configs, likelihoods, data, chains and
commands, and an *independent* rerun that reproduces the posteriors.

This script answers a narrower, checkable question: **which of those artifacts
are physically present under a given root?** It is deliberately a file
inventory, not a verdict:

* A missing artifact is decisive — the gate cannot be met without it.
* A present artifact is only necessary, never sufficient. Bundling a chain does
  not prove the posterior was reproduced independently, and no file scan can
  establish that. ``independent_rerun_demonstrated`` is therefore hard-wired to
  ``false`` and the reported status never leaves ``NOT MET``.

Run it on the machine that holds the Cobaya chains, not only on the repository::

    python ptum_gate9_evidence_inventory.py --search-root ~/ptum_runs
    python ptum_gate9_evidence_inventory.py --output gate9_inventory.json

Detection is heuristic and name-based. Every item lists the artifacts it matched
so a human can check the match rather than trust the count.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "ptum_gate9_evidence_inventory/v1"

SKIP_DIRECTORIES = {
    ".git", "__pycache__", ".pytest_cache", ".venv", "node_modules",
    ".mypy_cache", ".ruff_cache", "build", "dist",
}

# Extensions we never read as text when looking for a pinned commit.
TEXT_SUFFIXES = {
    ".md", ".txt", ".rst", ".py", ".sh", ".yml", ".yaml", ".tex",
    ".log", ".out", ".cfg", ".ini", "",""}

CHAIN_PATTERNS = ("*.covmat", "*.chains", "*.h5", "*.hdf5", "*_1.txt", "*_2.txt")


def _iter_files(root: Path):
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRECTORIES for part in path.parts):
            continue
        yield path


def _relative(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def _matches(root: Path, predicate, limit: int = 12):
    found = []
    for path in _iter_files(root):
        try:
            if predicate(path):
                found.append(_relative(path, root))
        except OSError:
            continue
        if len(found) >= limit:
            break
    return sorted(found)


def _contains_token(path: Path, tokens) -> bool:
    if path.suffix.lower() not in TEXT_SUFFIXES:
        return False
    try:
        if path.stat().st_size > 4_000_000:
            return False
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return False
    return any(token in text for token in tokens)


def _contains_all(path: Path, tokens) -> bool:
    if path.suffix.lower() not in TEXT_SUFFIXES:
        return False
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return False
    return all(token in text for token in tokens)


def build_inventory(search_root: Path) -> dict[str, object]:
    root = Path(search_root)

    items = []

    def add(item_id, requirement, artifacts, next_action):
        items.append({
            "id": item_id,
            "requirement": requirement,
            "present": bool(artifacts),
            "artifacts": list(artifacts),
            "next_action": next_action,
        })

    add(
        "class_patch_source",
        "The exact CLASS patch as a tracked, individually reviewable file.",
        _matches(root, lambda p: p.suffix in {".patch", ".diff"}),
        "Track the patch as a source file (not only inside an archive).",
    )
    add(
        "patch_checksum",
        "A cryptographic checksum for the patch.",
        _matches(root, lambda p: p.suffix == ".sha256" or p.name.endswith(".sha256")),
        "Add a sha256 file covering the patch and every patched source file.",
    )
    add(
        "upstream_version_pin",
        "The exact upstream CLASS version and commit SHA.",
        _matches(
            root,
            lambda p: _contains_token(p, ("aa92943e", "v3.2.0"))
            and p.suffix.lower() in {".md", ".txt", ".rst", ".tex", ".py"},
        ),
        "Record the upstream tag and commit SHA in a tracked document.",
    )
    add(
        "clean_tree_apply_log",
        "A reproducible log showing the patch applies without conflicts.",
        _matches(
            root,
            lambda p: p.suffix in {".log", ".txt", ".out"}
            and _contains_token(p, ("git apply", "--check", "Applying:", "patching file")),
        ),
        "Commit the captured `git apply --check` output on a clean tree.",
    )
    add(
        "build_and_test_log",
        "A build/test command and its successful output.",
        _matches(
            root,
            lambda p: p.suffix in {".log", ".txt", ".out"}
            and _contains_all(p, ("class",))
            and _contains_token(p, ("PASS", "built", "gcc", "make ", "Compiling")),
        ),
        "Commit the build log and the command that produced it.",
    )
    add(
        "cobaya_configs",
        "The exact production Cobaya YAML files (priors and sampler settings).",
        _matches(
            root,
            lambda p: p.suffix in {".yaml", ".yml"}
            and _contains_all(p, ("likelihood", "params")),
        ),
        "Publish the production YAML files, not only the read-only summaries.",
    )
    add(
        "likelihood_and_dataset_versions",
        "Likelihood and dataset version metadata.",
        _matches(
            root,
            lambda p: p.suffix in {".dataset", ".bibtex", ".bib"}
            or "likelihood" in p.name.lower() and p.suffix in {".py", ".yaml", ".yml"},
        ),
        "Bundle likelihood definitions or pin their versions and datasets.",
    )
    add(
        "mcmc_chains",
        "Full chains, or an accessible archival record with checksums.",
        _matches(root, lambda p: any(p.match(pattern) for pattern in CHAIN_PATTERNS)),
        "Publish the frozen chain archive with checksums and sampler metadata.",
    )
    # This one can never be established by a file scan, by construction.
    items.append({
        "id": "independent_posterior_rerun",
        "requirement": "An independent rerun reproduces the posteriors and model comparison.",
        "present": False,
        "artifacts": [],
        "next_action": (
            "Requires an actual third-party rerun. No file inventory can establish "
            "this, which is why the gate status below never leaves NOT MET."
        ),
    })

    present = sum(1 for item in items if item["present"])
    return {
        "schema": SCHEMA,
        "search_root": str(root.resolve()),
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "items": items,
        "present_count": present,
        "required_count": len(items),
        "gate9_status": "NOT MET",
        "status_note": (
            "Presence of artifacts is necessary but not sufficient. The independent "
            "rerun item is never inferable from files, so this inventory cannot "
            "raise Gate 9 above NOT MET."
        ),
        "independent_rerun_demonstrated": False,
        "heuristic": "name- and token-based scanning; inspect the matched artifacts",
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search-root", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--strict",
        action="store_true",
        help="exit non-zero when any artifact is missing (for future CI gating)",
    )
    args = parser.parse_args(argv)

    inventory = build_inventory(args.search_root)
    rendered = json.dumps(inventory, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
        print(f"wrote {args.output}")
    else:
        sys.stdout.write(rendered)

    for item in inventory["items"]:
        mark = "present" if item["present"] else "MISSING"
        print(f"[{mark:7s}] {item['id']}", file=sys.stderr)
    print(
        f"{inventory['present_count']}/{inventory['required_count']} artifacts present; "
        f"Gate 9 status: {inventory['gate9_status']}",
        file=sys.stderr,
    )

    if args.strict and inventory["present_count"] < inventory["required_count"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
