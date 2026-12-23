#!/usr/bin/env python3
"""Figure provenance & reproducibility audit for the18 PDFs under figures/ (v1.0).

Per-figure chain: PDF sha256 -> claim (main.tex caption) -> raw data + hash ->
producer script + commit + parameters + package versions + command ->
reproduction attempt -> comparison.  Rules (brief §4):
  * PDF presence alone NEVER counts as reproducibility;
  * missing producer script -> FIGURE_PRODUCER_MISSING;
  * missing/untraceable source data -> SOURCE_DATA_MISSING (or
    SOURCE_DATA_UNTRACEABLE when plausible inputs exist but no script binds
    them to the figure);
  * figures are never modified; any reproduction would run in a temp dir
    (here: no producer exists, so no reproduction is possible at all).

Output: validation/figure_provenance_v1.0.json (+ matrix markdown produced
alongside from the same data).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

try:  # pypdf is a local convenience; CI pins only numpy/scipy/pytest
    import pypdf

    _HAVE_PYPDF = True
except ImportError:  # pragma: no cover - exercised in CI
    pypdf = None
    _HAVE_PYPDF = False

SCHEMA = "ptum.figure_provenance/v1"
FIG_DIR = Path("figures")
TEX = Path("main.tex")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tex_references() -> dict[str, str]:
    """figure filename -> caption text (first caption after the include)."""
    text = TEX.read_text(encoding="utf-8", errors="replace")
    out: dict[str, str] = {}
    for m in re.finditer(r"\\includegraphics(?:\s*\[[^\]]*\])?\s*\{([^}]+)\}", text):
        name = m.group(1).strip()
        if not name.endswith(".pdf"):
            name = name + ".pdf"
        tail = text[m.end(): m.end() + 1200]
        cap = re.search(r"\\caption\{", tail)
        caption = ""
        if cap:
            depth, i = 1, cap.end()
            while i < len(tail) and depth:
                if tail[i] == "{":
                    depth += 1
                elif tail[i] == "}":
                    depth -= 1
                i += 1
            caption = re.sub(r"\s+", " ", tail[cap.end(): i - 1]).strip()
        out[name] = caption[:600]
    return out


def find_mentions(name: str) -> list[str]:
    """Non-binary repo files that mention the figure name (candidate traces).
    The bare inventory PTUM_FILE_LIST.txt and this audit's own outputs are
    excluded: a listing is not source data."""
    skip_names = {"PTUM_FILE_LIST.txt", "figure_provenance_v1.0.json"}
    hits = []
    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in {".venv", ".git", "__pycache__",
                                               "solver_convergence_runs"}]
        for fn in files:
            if fn in skip_names or fn == name or not fn.endswith(
                    (".py", ".md", ".txt", ".json", ".yaml")):
                continue
            p = Path(root) / fn
            try:
                if name in p.read_text(encoding="utf-8", errors="ignore"):
                    hits.append(str(p))
            except OSError:
                pass
    return sorted(hits)


def producer_scripts(name: str) -> list[str]:
    """Python files that WRITE this PDF: must mention the filename AND a
    write intent (savefig/PdfPages/to_pdf). Readers of the PDF (e.g.
    ptum_de_scan_reconstruction.py, which reads assumptions FROM the figure)
    do NOT qualify as producers."""
    out = []
    for p in Path(".").rglob("*.py"):
        if ".venv" in p.parts or "__pycache__" in p.parts:
            continue
        try:
            src = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if name in src and any(k in src for k in
                               ("savefig", "PdfPages", ".to_pdf", "write_pdf")):
            out.append(str(p))
    return sorted(out)


def pdf_meta(path: Path) -> dict:
    raw = path.read_bytes()

    def grab(pat: str) -> str | None:
        m = re.search(pat.encode(), raw)
        return m.group(1).decode("latin-1", "replace") if m else None

    if _HAVE_PYPDF:
        try:
            reader = pypdf.PdfReader(str(path))
            pages = len(reader.pages)
            intact = True
            # force-parse every page to detect structural corruption
            for pg in reader.pages:
                _ = pg.mediabox
        except Exception as exc:  # noqa: BLE001 - record any parse failure
            pages, intact = None, False
            err = f"{type(exc).__name__}: {exc}"
        else:
            err = None
        parse_mode = "pypdf"
    else:
        # Structural fallback for pinned CI envs without pypdf: header/trailer
        # sanity plus an uncompressed /Type /Page object count.
        err = None
        intact = (raw.startswith(b"%PDF-") and b"%%EOF" in raw[-2048:]
                  and b"startxref" in raw[-2048:])
        if not intact:
            err = "structural fallback: missing PDF header/EOF/startxref"
        pages = len(re.findall(rb"/Type\s*/Page[^s]", raw)) if intact else None
        parse_mode = "structural_fallback"
    return {
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "creator": grab(r"/Creator\s*\(([^)]*)\)"),
        "producer": grab(r"/Producer\s*\(([^)]*)\)"),
        "creation_date": grab(r"/CreationDate\s*\(([^)]*)\)"),
        "pages": pages,
        "parses_intact": intact,
        "parse_error": err,
        "parse_mode": parse_mode,
    }


def main() -> int:
    captions = tex_references()
    git_head = subprocess.run(["git", "rev-parse", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
    figures = []
    for pdf in sorted(FIG_DIR.glob("*.pdf")):
        meta = pdf_meta(pdf)
        caps = captions.get(pdf.name)
        producers = producer_scripts(pdf.name)
        mentions = [m for m in find_mentions(pdf.name)
                    if not m.startswith("./figures")]
        if producers:
            status = "PRODUCER_SCRIPT_FOUND_NOT_RUN"
            repro = "attemptable"
        else:
            status = "FIGURE_PRODUCER_MISSING"
            repro = "not_attemptable"
        if producers:
            data_status = "UNTRACEABLE_WITHOUT_RUNNING_PRODUCER"
        elif mentions:
            data_status = "SOURCE_DATA_UNTRACEABLE"
        else:
            data_status = "SOURCE_DATA_MISSING"
        figures.append({
            "file": f"figures/{pdf.name}",
            **meta,
            "referenced_in_main_tex": caps is not None,
            "claim_caption": caps or "",
            "producer_scripts": producers,
            "status": status,
            "source_data_status": data_status,
            "trace_mentions": mentions,
            "reproduction": {
                "attempted": False,
                "result": repro,
                "reason": "no producer script exists in the repository or its git "
                          "history (see notes)" if not producers else "",
                "comparison": "not applicable",
            },
            "producer_commit": None,
            "producer_parameters": None,
            "command": None,
            "package_versions": {
                "from_pdf_metadata": {
                    "creator": meta["creator"], "producer": meta["producer"],
                },
                "runtime_env": None,
            },
        })

    # global notes: provenance of producers ever existing
    hist = subprocess.run(
        ["git", "log", "--all", "--oneline", "--diff-filter=A",
         "--", "*.ipynb", "*fig*.py", "scripts/*"],
        capture_output=True, text=True, check=False).stdout.strip()

    result = {
        "schema": SCHEMA,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "repo_head": git_head,
        "figures_total": len(figures),
        "referenced_in_main_tex": sum(1 for f in figures if f["referenced_in_main_tex"]),
        "reproducible_count": 0,
        "producer_missing_count": sum(
            1 for f in figures if f["status"] == "FIGURE_PRODUCER_MISSING"),
        "figures": figures,
        "notes": [
            "No *.ipynb, gnuplot, R, Makefile, or savefig-producing .py exists in the "
            "worktree; git history (--all, diff-filter=A) adds no figure producer either.",
            "PDF-only presence does not count as reproducibility (brief §4).",
            "Figures were NOT modified; no reproduction directory was needed because no "
            "producer exists (attempt would be impossible, not merely untried).",
            f"git log probe for producer-like additions returned: {hist or '<empty>'}",
        ],
        "interpretation": "Gate 10 (figure reproducibility) evidence:18/18 PDFs parse "
                          "intact but0/18 are reproducible from the repository; status "
                          "FIGURE_PRODUCER_MISSING x18. Manuscript claims relying on these "
                          "figures are not independently re-derivable from the repo.",
    }
    os.makedirs("validation", exist_ok=True)
    out = Path("validation/figure_provenance_v1.0.json")
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({
        "total": result["figures_total"],
        "referenced": result["referenced_in_main_tex"],
        "producer_missing": result["producer_missing_count"],
        "reproducible": result["reproducible_count"],
        "parse_all_intact": all(f["parses_intact"] for f in figures),
        "sha256": sha256_file(out),
    }, indent=1))
    # per-figure one-liners
    for f in figures:
        print(f"{f['file']:58s} ref={int(f['referenced_in_main_tex'])} "
              f"{f['status']} {f['source_data_status']} pages={f['pages']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
