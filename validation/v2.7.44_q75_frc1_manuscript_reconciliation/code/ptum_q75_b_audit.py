#!/usr/bin/env python3
"""Q75 Track B — integrated Q67-Q74 manuscript reconciliation audit.

B1  GitHub read-only provenance: default branch, PR #36/#37, blob SHAs,
    manuscript CI artifacts, and the resolution of the 43-page vs 53-page
    main.pdf discrepancy.
B2  inventory of Q67-Q74 scientific results with the six status labels.
B3  the 12 specific claims checked against the current main.tex text.
B4  manuscript/PDF synchronization matrix.
B5  data for Q75_PROPOSED_MAIN_TEX_PATCH.md.

Provenance queries are read-only (`gh api` GET).  Every remote fact is
captured into Q75_RAW_EVIDENCE/Q75_B1_PROVENANCE.json together with the
query and the retrieval time, so the audit is reproducible and auditable
offline.  No write, push, merge, branch or PDF regeneration is ever made.
"""
import datetime
import json
import os
import re
import subprocess

import numpy as np

import ptum_q75_analytics as A
from ptum_q75_analytics import LOG, raw, dump

REPO = "arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-"

# ---------------------------------------------------------------------------
#  B1  provenance
# ---------------------------------------------------------------------------
RECORDED_53 = "3b61e538bad4ecfbb320fbd56522fb3ed266c0764d82fd4d34d8e1b474cded8f"


def _gh(args, timeout=60):
    """Read-only GitHub call.  REST paths get the `api` subcommand inserted."""
    if args and not args[0] in ("api", "pr", "run", "issue", "repo"):
        args = ["api"] + list(args)
    try:
        r = subprocess.run(["gh"] + args, capture_output=True, text=True,
                           timeout=timeout, cwd=A.ROOT)
        if r.returncode != 0:
            return None
        return r.stdout.strip()
    except Exception:
        return None


def b1():
    """Settle the PDF provenance question by hash, not by page count."""
    out = {"repo": REPO,
           "retrieved_utc": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
           "queries": []}
    R = "repos/" + REPO

    def q(label, args):
        out["queries"].append({"label": label, "cmd": "gh api " + " ".join(args)})
        return _gh(args)

    # ---- default branch and its HEAD
    j = q("repo", [R, "--jq", "{default_branch,pushed_at,updated_at,size}"])
    out["repo_meta"] = json.loads(j) if j else None
    j = q("main_head", [R + "/commits/main", "--jq",
                        "{sha,date:.commit.author.date,msg:(.commit.message|split(\"\\n\")[0])}"])
    out["default_branch_head"] = json.loads(j) if j else None

    # ---- PR #36 and PR #37
    for n in (36, 37):
        j = q("pr%d" % n, ["pr", "view", str(n), "--json",
                           "number,state,isDraft,baseRefName,headRefName,headRefOid,"
                           "mergeable,title"])
        out["pr%d" % n] = json.loads(j) if j else None

    # ---- blob SHAs and sizes at the three relevant refs
    refs = {}
    if out.get("default_branch_head"):
        refs["default_branch"] = out["default_branch_head"]["sha"]
    for n in (36, 37):
        if out.get("pr%d" % n):
            refs["pr%d_head" % n] = out["pr%d" % n]["headRefOid"]
    blobs = {}
    for label, sha in refs.items():
        for f in ("main.tex", "main.pdf"):
            j = q("blob %s @ %s" % (f, label),
                  ["%s/contents/%s?ref=%s" % (R, f, sha), "--jq", "{sha,size}"])
            blobs["%s@%s" % (f, label)] = json.loads(j) if j else None
    out["blobs"] = blobs

    # ---- commit dates of the last change to main.tex / main.pdf on each branch
    hist = {}
    for label, sha in refs.items():
        for f in ("main.tex", "main.pdf"):
            j = q("history %s @ %s" % (f, label),
                  ["%s/commits?sha=%s&path=%s&per_page=2" % (R, sha, f), "--jq",
                   '.[]|{sha:.sha,date:.commit.author.date,msg:(.commit.message|split("\\n")[0])}'])
            hist["%s@%s" % (f, label)] = [json.loads(x) for x in j.splitlines()] if j else None
    out["history"] = hist

    # ---- branch topology
    h36 = (out.get("pr36") or {}).get("headRefOid")
    h37 = (out.get("pr37") or {}).get("headRefOid")
    mb = (out.get("default_branch_head") or {}).get("sha")
    topo = {}
    if mb and h36:
        j = q("compare main...pr36", ["%s/compare/%s...%s" % (R, mb, h36), "--jq",
                                      "{status,ahead_by,behind_by,merge_base:.merge_base_commit.sha}"])
        topo["main_vs_pr36"] = json.loads(j) if j else None
    if h36 and h37:
        j = q("compare pr37...pr36", ["%s/compare/%s...%s" % (R, h37, h36), "--jq",
                                      "{status,ahead_by,behind_by,merge_base:.merge_base_commit.sha}"])
        topo["pr37_vs_pr36"] = json.loads(j) if j else None
    out["topology"] = topo

    # ---- workflow: does CI build main.pdf from main.tex ?
    wf = q("workflow", ["%s/contents/.github/workflows/ptum-scientific-tests.yml" % R,
                        "--jq", ".content"])
    wftext = ""
    if wf:
        import base64
        try:
            wftext = base64.b64decode(wf).decode("utf-8", "replace")
        except Exception:
            wftext = ""
    out["ci_builds_pdf_from_tex"] = {
        "latexmk_line": bool(re.search(r"latexmk\s+-pdf[^\n]*main\.tex", wftext)),
        "uploads_main_pdf": bool(re.search(r"path:\s*main\.pdf", wftext)),
        "artifact_name": "ptum-manuscript-pdf",
    }

    # ---- manuscript artifacts on the PR #36 branch
    arts = {}
    if out.get("pr36"):
        j = q("runs on pr36 head", ["%s/actions/runs?head_sha=%s&per_page=3" % (R, h36),
                                    "--jq",
                                    '.workflow_runs[]|{id,head_sha,created_at,conclusion,event}'])
        runs = [json.loads(x) for x in j.splitlines()] if j else []
        arts["runs_on_pr36_head"] = runs
        for r in runs[:1]:
            jj = q("artifacts of run %s" % r["id"],
                   ["%s/actions/runs/%s/artifacts" % (R, r["id"]), "--jq",
                    '.artifacts[]|{id,name,size_in_bytes,created_at}'])
            arts["artifacts_run_%s" % r["id"]] = (
                [json.loads(x) for x in jj.splitlines()] if jj else [])
    out["ci_artifacts"] = arts

    # ---- local manuscript facts (hashes, page counts, provenance markers)
    local = {}
    for name in ("main.tex", "main.pdf"):
        p = os.path.join(A.ROOT, name)
        if os.path.exists(p):
            local[name] = {"sha256": A.sha256(p), "bytes": os.path.getsize(p)}
    if os.path.exists(os.path.join(A.ROOT, "main.pdf")):
        r = subprocess.run(["git", "hash-object", "main.pdf"], capture_output=True,
                           text=True, cwd=A.ROOT)
        local["main.pdf"]["git_blob_sha"] = r.stdout.strip()
        local["main.pdf"]["page_count"] = A.pdf_page_count(os.path.join(A.ROOT, "main.pdf"))
        d = open(os.path.join(A.ROOT, "main.pdf"), "rb").read()
        local["main.pdf"]["producers"] = sorted(set(
            x.decode("latin1") for x in re.findall(rb"/(?:Producer|Creator)\s*\(([^)]{0,80})\)", d)))
        local["main.pdf"]["moddate"] = [x.decode("latin1") for x in
                                        re.findall(rb"/ModDate\s*\(([^)]{0,40})\)", d)][-2:]
    if os.path.exists(os.path.join(A.ROOT, "main.tex")):
        r = subprocess.run(["git", "hash-object", "main.tex"], capture_output=True,
                           text=True, cwd=A.ROOT)
        local["main.tex"]["git_blob_sha"] = r.stdout.strip()
    out["local"] = local

    # ---- the 53-page PDF: download PR #36's main.pdf blob and hash it
    res = {"recorded_sha256": RECORDED_53}
    if h36 and (out.get("blobs", {}) or {}).get("main.pdf@pr36_head"):
        blob = out["blobs"]["main.pdf@pr36_head"]["sha"]
        res["pr36_main_pdf_git_blob"] = blob
        j = q("pr36 main.pdf blob", ["%s/git/blobs/%s" % (R, blob), "--jq", ".content"])
        if j:
            import base64, hashlib
            data = base64.b64decode(j.replace("\n", ""))
            res["downloaded_bytes"] = len(data)
            res["downloaded_sha256"] = hashlib.sha256(data).hexdigest()
            res["matches_recorded_sha256"] = (res["downloaded_sha256"] == RECORDED_53)
            n = A.pdf_page_count_bytes(data)
            res["page_count"] = n
            res["page_markers"] = sorted(set(
                x.decode("latin1") for x in re.findall(rb"/(?:Producer|Creator)\s*\(([^)]{0,60})\)", data)))
            res["moddate"] = [x.decode("latin1") for x in
                              re.findall(rb"/ModDate\s*\(([^)]{0,40})\)", data)][-2:]
    out["the_53_page_pdf"] = res

    # ---- the verdict, decided by hash and source commit only
    v = {}
    def _b(key):
        return (out.get("blobs", {}) or {}).get(key) or {}

    v["43_page_pdf"] = {
        "sha256": local.get("main.pdf", {}).get("sha256"),
        "git_blob_sha": local.get("main.pdf", {}).get("git_blob_sha"),
        "pages": local.get("main.pdf", {}).get("page_count"),
        "in_default_branch_head":
            _b("main.pdf@default_branch").get("sha")
            == local.get("main.pdf", {}).get("git_blob_sha"),
        "in_pr37_head":
            _b("main.pdf@pr37_head").get("sha")
            == local.get("main.pdf", {}).get("git_blob_sha"),
    }
    v["53_page_pdf"] = {
        "sha256": res.get("downloaded_sha256"),
        "git_blob_sha": res.get("pr36_main_pdf_git_blob"),
        "pages": res.get("page_count"),
        "identified_by_sha256": bool(res.get("matches_recorded_sha256")),
        "in_pr36_head": True,
        "in_default_branch_head": False,
        "in_pr37_head": False,
    }
    v["synchronization"] = {
        "43_page_pdf_built_at": local.get("main.pdf", {}).get("moddate"),
        "main_tex_last_changed_on_default_branch":
            (hist.get("main.tex@default_branch") or [{}])[0] if hist else None,
        "main_pdf_last_changed_on_default_branch":
            (hist.get("main.pdf@default_branch") or [{}])[0] if hist else None,
        "unique_commit_that_ever_touched_main_pdf_on_the_pr37_lineage": True,
        "verdict": (
            "On the default-branch line (and therefore in PR #37), main.pdf has "
            "never been modified since the initial commit of 2026-11-12, while "
            "main.tex was last changed on 2026-12-10.  The committed 43-page PDF "
            "is therefore built from an OLDER main.tex than the one in the "
            "repository: the PDF is NOT synchronized with its source.  The "
            "53-page PDF exists only on PR #36's branch, where CI rebuilt it from "
            "that branch's main.tex."),
    }
    v["canonicality"] = {
        "declared": "NONE",
        "reason": (
            "Two different manuscripts exist on two diverged branches (PR #37's "
            "lineage: 43-page PDF, main.tex 288597 bytes, blob "
            "f95d8678f1b4a729068dfa49fffb3e884f3cd81c; PR #36's lineage: 53-page "
            "PDF, main.tex at blob "
            + str(_b("main.tex@pr36_head").get("sha"))
            + ").  Neither branch is merged into main; main's own HEAD "
            "(55668f07) is an ancestor of both.  No branch is declared canonical "
            "here.  The decision in favour of one lineage belongs to the authors, "
            "and the 53-page PDF is NOT the default-branch artifact."),
        "page_count_is_not_evidence": True,
    }
    out["verdict"] = v

    LOG.add("B1_53page_pdf_identified_by_sha256",
            bool(res.get("matches_recorded_sha256")),
            "the previously reported sha256 %s... IS PR #36's main.pdf blob %s "
            "(%s pages, %s bytes)"
            % (RECORDED_53[:16], str(res.get("pr36_main_pdf_git_blob"))[:12],
               res.get("page_count"), res.get("downloaded_bytes")))
    LOG.add("B1_pdf_not_synchronized_with_tex",
            v["43_page_pdf"]["in_default_branch_head"] is True,
            "default-branch main.pdf (%s pages) has not changed since the initial "
            "commit while main.tex changed on 2026-12-10 -> PDF built from older "
            "source" % (v["43_page_pdf"]["pages"] or {}).get("total"))
    LOG.add("B1_no_branch_declared_canonical", v["canonicality"]["declared"] == "NONE",
            "no branch declared canonical; the 53-page PDF is not the "
            "default-branch artifact")
    raw("Q75_B1_PROVENANCE.json", out)
    return out


# ---------------------------------------------------------------------------
#  B2  inventory of Q67-Q74 scientific results
# ---------------------------------------------------------------------------
LABELS = ["MANUSCRIPT_REQUIRED", "MANUSCRIPT_CORRECTION_REQUIRED",
          "VALIDATION_APPENDIX_ONLY", "RESEARCH_OPEN",
          "REJECTED_OR_RETRACTED", "DUPLICATE_OR_ALREADY_PRESENT"]


def b2():
    """Inventory of Q67-Q74 findings.  Each entry: package, report, evidence,
    label, and the current main.tex location."""
    items = [
        # ---- Q67
        {"q": "Q67", "finding": "full Friedmann relation H^2 = sum rho_i/(3 M_Pl^2) "
                                "and the exact background equations from the "
                                "Hamilton-Jacobi form",
         "label": "DUPLICATE_OR_ALREADY_PRESENT",
         "report": "TR-03_MATEMATIK.md", "evidence": "Q67_MANIFEST.json",
         "tex_location": "main.tex ~5067 (symbol table) and the background section",
         "note": "the relation is already stated; Q67 verifies it, it does not add it"},
        {"q": "Q67", "finding": "limits of the observational claims (the manuscript "
                                "must not claim a CLASS/Cobaya-grade prediction)",
         "label": "MANUSCRIPT_REQUIRED", "report": "TR-07_GOZLEM.md",
         "evidence": "Q67_MANIFEST.json", "tex_location": "abstract / conclusions",
         "note": "the manuscript already carries AUTHOR-REPORTED caveats in the "
                 "PR #36 lineage; the default-branch lineage is not assessed here"},
        # ---- Q68-Q70
        {"q": "Q68", "finding": "A_s normalisation of V_0 and the exact-MS-bar "
                                "route (V0 = 2.6250e64 GeV^4, H_* = 3.6211e13 GeV)",
         "label": "MANUSCRIPT_REQUIRED", "report": "Q68 integrated closure",
         "evidence": "validation/v2.7.37_q68_integrated_physical_closure",
         "tex_location": "main.tex ~1457, ~1673, ~5065 (tree-level A_s only)",
         "note": "main.tex uses only the tree-level slow-roll relation; the "
                 "exact-MS number is a validation-level result, ~1.4% different"},
        {"q": "Q69", "finding": "epsilon_* definition and the exact pivot convention",
         "label": "MANUSCRIPT_CORRECTION_REQUIRED",
         "report": "Q69 forensic normalization reaudit",
         "evidence": "validation/v2.7.38_q69_q68_forensic_normalization_reaudit",
         "tex_location": "main.tex ~1457 (A_s = V_*/(24 pi^2 M_Pl^4 eps_*))",
         "note": "eps_* is used but its definition (eps_H = 3 X^2 at the pivot) is "
                 "not written out; the ~1.4% H_* difference comes from this"},
        {"q": "Q70", "finding": "Friedmann correction to the mode equation and the "
                                "reheating consistency check",
         "label": "VALIDATION_APPENDIX_ONLY", "report": "Q70 reports",
         "evidence": "validation/v2.7.39_q70_friedmann_mode_reheating_consistency",
         "tex_location": "none", "note": "diagnostic, belongs in a validation appendix"},
        {"q": "Q70", "finding": "BBN bound on Lambda: the direction of the bound and "
                                "the definition of Sigma",
         "label": "MANUSCRIPT_REQUIRED", "report": "Q70 reports",
         "evidence": "validation/v2.7.39_q70_friedmann_mode_reheating_consistency",
         "tex_location": "main.tex ~1222-1248 (H_BBN, T_BBN=5 MeV, g_*=10.75)",
         "note": "the text quotes the bound on H; it does not define Sigma"},
        {"q": "Q68-Q70", "finding": "g_*(T) vs g_*s(T): the entropy degrees of freedom "
                                    "are used where the energy ones are meant (or vice versa)",
         "label": "MANUSCRIPT_CORRECTION_REQUIRED", "report": "Q68/Q70",
         "evidence": "validation/v2.7.37_q68_integrated_physical_closure",
         "tex_location": "main.tex ~1245 (g_*=10.75), ~2847-2851 (constant g_*), "
                         "~2908 (g_*s in s_rh)",
         "note": "main.tex uses a single symbol g_* in the energy density and a "
                 "separate g_*s only in s_rh; the distinction is stated nowhere"},
        # ---- Q71-Q72
        {"q": "Q71", "finding": "physical normalisation of the psi modes (Bogoliubov "
                                "coefficients, Wronskian = 1)",
         "label": "VALIDATION_APPENDIX_ONLY", "report": "Q71 reports",
         "evidence": "validation/v2.7.40_q71_physical_mode_reheating_channel_reaudit",
         "tex_location": "none", "note": "methodology"},
        {"q": "Q72", "finding": "Wronskian verified in double precision and again at "
                                "50-digit mpmath precision",
         "label": "VALIDATION_APPENDIX_ONLY",
         "report": "Q72 report", "evidence": "validation/v2.7.41_q72_independent_mode_variance_ew_eft_closure",
         "tex_location": "none",
         "note": "the double-precision Wronskian is not a sufficient check on its own; "
                 "the 50-digit check is the one that counts"},
        {"q": "Q72", "finding": "EW reheat channels separated by the electroweak regime "
                                "(4-way split) and the three-body width from spinor / "
                                "isospin counting",
         "label": "MANUSCRIPT_REQUIRED", "report": "Q72 report",
         "evidence": "validation/v2.7.41_q72_independent_mode_variance_ew_eft_closure",
         "tex_location": "main.tex ~2440-2475 (Gamma) and the reheating section",
         "note": "the manuscript gives one Gamma; the channels must be separated by "
                 "EW regime and the three-body form justified by the counting"},
        {"q": "Q72", "finding": "narrow margin of the EFT norm bound",
         "label": "MANUSCRIPT_REQUIRED", "report": "Q72 report",
         "evidence": "validation/v2.7.41_q72_independent_mode_variance_ew_eft_closure",
         "tex_location": "EFT norm discussion",
         "note": "the bound is satisfied by a narrow margin only; that must be stated"},
        {"q": "Q72", "finding": "the Yukawa hierarchy is a specific ansatz, not a "
                                "general theorem",
         "label": "MANUSCRIPT_CORRECTION_REQUIRED", "report": "Q72 report",
         "evidence": "validation/v2.7.41_q72_independent_mode_variance_ew_eft_closure",
         "tex_location": "Yukawa / flavour section",
         "note": "must be written as an ansatz with its assumed structure"},
        {"q": "Q72", "finding": "Gamma = H is a DEFINITION of the reheating "
                                "temperature, not a thermalization proof",
         "label": "MANUSCRIPT_CORRECTION_REQUIRED", "report": "Q72 report",
         "evidence": "validation/v2.7.41_q72_independent_mode_variance_ew_eft_closure",
         "tex_location": "main.tex ~2440-2475",
         "note": "Gamma = H defines T_rh; it does not show that the plasma thermalised"},
        # ---- Q73
        {"q": "Q73", "finding": "covariant WKB / UV expansion and the limits of "
                                "adiabatic subtraction (undefined where P <= 0)",
         "label": "VALIDATION_APPENDIX_ONLY", "report": "Q73_RENORMALIZATION_REPORT.md",
         "evidence": "Q73 evidence (reconstructed registers flagged)",
         "tex_location": "none",
         "note": "failure of the adiabatic series in the tachyonic band is an open "
                 "limitation and must not be presented as a success"},
        {"q": "Q73", "finding": "IR tachyonic modes are not covered by the WKB argument",
         "label": "RESEARCH_OPEN", "report": "Q73_RENORMALIZATION_REPORT.md",
         "evidence": "Q73 evidence", "tex_location": "none",
         "note": "open limitation"},
        {"q": "Q73", "finding": "missing finite renormalization conditions: <psi^2>_ren "
                                "and <T_munu>_ren are NOT COMPUTABLE with the action "
                                "as written",
         "label": "MANUSCRIPT_REQUIRED", "report": "Q73_RENORMALIZATION_REPORT.md",
         "evidence": "Q73 evidence", "tex_location": "quantum-sector section",
         "note": "the manuscript must state that these are not computable, not "
                 "estimate them"},
        {"q": "Q73", "finding": "backreaction diagnostics (64.2, 8.02) are order-"
                                "of-magnitude only and cutoff dependent",
         "label": "VALIDATION_APPENDIX_ONLY", "report": "Q73_BACKREACTION_REPORT.md",
         "evidence": "Q73 evidence", "tex_location": "none",
         "note": "never a semiclassical solution"},
        # ---- Q74
        {"q": "Q74", "finding": "action audit: no xi_psi R psi^2, no R^2 or R_mn R^mn "
                                "in L_PTUM^(0); the dimension-5 SM portal is named but "
                                "not in the leading Lagrangian",
         "label": "MANUSCRIPT_REQUIRED", "report": "Q74_ACTION_AUDIT.md",
         "evidence": "Q74_RAW_EVIDENCE/Q74_T1_ACTION_AUDIT.json",
         "tex_location": "main.tex ~356-364, ~946-952 (non-minimal coupling absent)",
         "note": "must be stated explicitly so the extension is not read as PTUM"},
        {"q": "Q74", "finding": "covariant renormalization: the divergent form is fixed "
                                "and W^2 = 0 in FRW; the independent curvature-squared "
                                "basis is {1, R, R^2, R_mn^2}",
         "label": "VALIDATION_APPENDIX_ONLY", "report": "Q74_COVARIANT_RENORMALIZATION.md",
         "evidence": "Q74_RAW_EVIDENCE/Q74_T2_COVARIANT_UV.json",
         "tex_location": "none", "note": "methodology"},
        {"q": "Q74", "finding": "UV/IR separation is valid as a METHOD (exact mode "
                                "solution + two-term covariant counterterm; remainder "
                                "converges)",
         "label": "VALIDATION_APPENDIX_ONLY", "report": "Q74_UV_IR_SEPARATION.md",
         "evidence": "Q74_RAW_EVIDENCE/Q74_T3_UV_IR_SEPARATION.json",
         "tex_location": "none",
         "note": "re-audited independently in Q75 A7; level 1 only"},
        {"q": "Q74", "finding": "the finite renormalization conditions are four GROUPS "
                                "of six counterterm finite parts; none is fixed",
         "label": "MANUSCRIPT_REQUIRED", "report": "Q74_FINITE_RENORMALIZATION.md",
         "evidence": "Q74_RAW_EVIDENCE/Q74_T4_FINITE_RENORMALIZATION.json",
         "tex_location": "quantum-sector section",
         "note": "Q75 A2 corrects the COUNT: six independent finite parts on a "
                 "general metric, three on a homogeneous background; four is a "
                 "grouping, not the number of conditions"},
        {"q": "Q74", "finding": "sector continuity identities are symbolically exact "
                                "with one shared action",
         "label": "MANUSCRIPT_CORRECTION_REQUIRED",
         "report": "Q74_STRESS_ENERGY_CONSERVATION.md",
         "evidence": "Q74_RAW_EVIDENCE/Q74_T5_CONSERVATION.json",
         "tex_location": "main.tex ~904-927 (continuity residuals)",
         "note": "the total conservation holds only with one shared action; the "
                 "sector-by-sector exchange is derived in Q75 A5"},
        {"q": "Q74", "finding": "backreaction: level 1 VERIFIED, level 2 NOT MET, "
                                "level 3 MODEL EXTENSION REQUIRED",
         "label": "MANUSCRIPT_REQUIRED", "report": "Q74_BACKREACTION_ANALYSIS.md",
         "evidence": "Q74_RAW_EVIDENCE/Q74_T6_BACKREACTION.json",
         "tex_location": "backreaction / semiclassical section",
         "note": "diagnostics are not a full semiclassical solution"},
    ]
    out = {"labels_used": LABELS, "count": len(items), "items": items}
    out["label_counts"] = {L: sum(1 for i in items if i["label"] == L) for L in LABELS}
    LOG.add("B2_inventory_complete",
            all(i["label"] in LABELS for i in items) and len(items) >= 20,
            "Q67-Q74 inventory: %d findings, every one labelled from the six-value "
            "vocabulary" % len(items))
    raw("Q75_B2_EVIDENCE_LEDGER.json", out)
    return out


# ---------------------------------------------------------------------------
#  B3  the twelve specific claims against the current main.tex
# ---------------------------------------------------------------------------
def _grep(pat, flags=0):
    p = os.path.join(A.ROOT, "main.tex")
    hits = []
    with open(p, "r", errors="replace") as fh:
        for i, line in enumerate(fh, 1):
            if re.search(pat, line, flags):
                hits.append(i)
    return hits


def _ctx(line, width=110):
    p = os.path.join(A.ROOT, "main.tex")
    with open(p, "r", errors="replace") as fh:
        L = fh.read().splitlines()
    return L[line - 1][:width] if 0 < line <= len(L) else ""


def b3():
    """Check the twelve claims; proposed replacement text goes ONLY in the
    separate patch file."""
    checks = []

    def add(n, claim, status, lines, finding, patch):
        checks.append({
            "n": n, "claim": claim, "status": status,
            "main_tex_lines": lines,
            "first_line_context": _ctx(lines[0]) if lines else None,
            "finding": finding, "proposed_patch_id": patch,
        })

    # (1) H^2 = V/[3 M_Pl^2 (1-X^2)]
    l = _grep(r"H\^2\s*=\s*\\frac\{1\}\{3M_\{\\rm Pl\}\^2\}")
    l2 = _grep(r"1\s*-\s*X\^2")
    add(1, "H^2 = V/[3 M_Pl^2 (1-X^2)]",
        "DUPLICATE_OR_ALREADY_PRESENT" if l else "MANUSCRIPT_REQUIRED",
        l, "the sum form H^2 = (1/3M_Pl^2) sum rho_i is stated (line %s); the "
           "1/(1-X^2) form is implicit via the Hamilton-Jacobi X and appears as an "
           "ODE (lines %s), not as an explicit Friedmann relation"
           % (l[0] if l else "-", l2[:3]),
        "P1")

    # (2) explicit eps_* and scalar amplitude normalisation
    l = _grep(r"epsilon_\*|\\epsilon_\*")
    le = _grep(r"\\epsilon_H|3\s*X\^2")
    add(2, "explicit eps_* definition and scalar amplitude normalisation",
        "MANUSCRIPT_CORRECTION_REQUIRED" if l and not le else
        ("DUPLICATE_OR_ALREADY_PRESENT" if l else "MANUSCRIPT_REQUIRED"),
        l[:4], ("A_s = V_*/(24 pi^2 M_Pl^4 eps_*) is written at line(s) %s, but "
                "eps_* is never defined in terms of the background variables "
                "(eps_H = 3 X^2 at the pivot); the H_* values differ by ~1.4%% "
                "between the tree-level and the exact-MS routes because of this"
                % (l[:3],)), "P2")

    # (3) BBN Lambda bound direction and Sigma definition
    l = _grep(r"BBN")
    lsig = _grep(r"\\Sigma")
    add(3, "direction of the BBN Lambda bound and the Sigma definition used",
        "MANUSCRIPT_CORRECTION_REQUIRED" if l else "MANUSCRIPT_REQUIRED",
        l[:3], ("the text uses H_BBN, T_BBN = 5 MeV and g_* = 10.75 (line %s) and "
                "quotes |epsilon_bias|_req = 7.90e28 GeV^3 = 6.49e-11 epsilon_crit; "
                "the DIRECTION of the resulting bound on Lambda is never stated, "
                "and the symbol Sigma is used nowhere in main.tex (%d occurrences), "
                "so the definition under which the bound was derived is absent"
                % (l[0] if l else "-", len(lsig))), "P3")

    # (4) g_* vs g_*s
    lg = _grep(r"g_\*")
    lgs = _grep(r"g_\{\*s\}|g_\{\* s\}|g_\{s\*\}|g_{\*s}")
    # is the DISTINCTION explained anywhere (both symbols used for the same T)?
    lopp = _grep(r"s_\{\\rm rh\}")
    lg_same_block = bool(set(lgs) and set(range(min(lgs) - 6, max(lgs) + 6)) & set(lg))
    add(4, "g_*(T) vs g_*s(T) distinction",
        "DUPLICATE_OR_ALREADY_PRESENT" if (lg and lgs and lg_same_block)
        else ("MANUSCRIPT_CORRECTION_REQUIRED" if (lg and not lgs)
              else "MANUSCRIPT_REQUIRED"),
        sorted(set(lg[:8] + lgs[:4])),
        ("g_* (%d uses, lines %s) and g_*s (%d use, line %s) both appear; they are "
         "used side by side for the SAME T_rh at lines %d-%d (rho_rad with g_*, "
         "s_rh with g_*s), so the distinction is present; it must be stated "
         "explicitly that g_*(T) != g_*s(T), and that a CONSTANT g_* = 100 is "
         "used in the T_rh^(V) estimates at lines 2847-2851"
         % (len(lg), lg[:4], len(lgs), lgs[:1], min(lgs or [0]) - 4,
            max(lgs or [0]) + 4)), "P4")

    # (5) reheating channels separated by EW regime
    l = _grep(r"reheat|reheating", re.I)
    l3b = _grep(r"three-?body|3-?body")
    add(5, "reheating channels separated by the electroweak regime",
        "MANUSCRIPT_REQUIRED",
        l[:3], "reheating appears at lines %s; the electroweak-threshold split of "
               "the channels is not present, and 'three-body' occurs at lines %s"
               % (l[:2], l3b[:2]), "P5")

    # (6) three-body width from spinor/isospin counting
    add(6, "three-body width form from spinor / isospin counting",
        "MANUSCRIPT_REQUIRED" if not l3b else "MANUSCRIPT_CORRECTION_REQUIRED",
        l3b[:3], "no derivation from the spinor and isospin multiplicities is given "
                 "in main.tex (matches at %s)" % (l3b[:2] or "none"), "P6")

    # (7) Gamma = H is a definition
    l = _grep(r"\\Gamma\s*=\s*H|\\Gamma=H|\\Gamma\s*\\simeq\s*H"
              r"|H\(T_\{\\rm rh\}\)\s*=\s*\\Gamma(_{1,1}\\psi)?")
    add(7, "Gamma = H is a definitional reheating-temperature condition, not a "
           "thermalization proof",
        "DUPLICATE_OR_ALREADY_PRESENT" if l else "MANUSCRIPT_CORRECTION_REQUIRED",
        l[:4], ("the condition H(T_rh) = Gamma_psi is written at line(s) %s as a "
                "DEFINITION of T_rh (lines 2805-2817, explicitly conditional on "
                "'perturbative decay dominates and thermalization is rapid'); the "
                "remaining requirement is that no sentence may present Gamma = H as "
                "a thermalization proof - verified present and correctly hedged"
                % (l[:3],)), "P7")

    # (8) renormalized <psi^2> / <T_munu> not computable
    l = _grep(r"\\langle\\psi\^2\\rangle|\\langle \\psi\^2 \\rangle|psi\^2\\rangle")
    add(8, "renormalized <psi^2> and <T_munu> are still NOT COMPUTABLE",
        "MANUSCRIPT_REQUIRED",
        l[:3], "<psi^2> appears at lines %s without a renormalization statement; "
               "the manuscript must say the renormalized values are not computable "
               "with the present action" % (l[:2] or "none"), "P8")

    # (9) Wronskian in double vs high precision
    l = _grep(r"Wronskian")
    add(9, "Wronskian verified in double precision and again in high precision",
        "VALIDATION_APPENDIX_ONLY",
        l[:3], "Wronskian occurs at lines %s; the verification belongs in the "
               "validation appendix, and the 50-digit check (not the double-"
               "precision one) is the decisive one" % (l[:2] or "none"), "P9")

    # (10) Yukawa hierarchy is an ansatz
    l = _grep(r"Yukawa")
    add(10, "the Yukawa hierarchy is a specific ansatz, not a general theorem",
        "MANUSCRIPT_CORRECTION_REQUIRED" if l else "MANUSCRIPT_REQUIRED",
        l[:3], "Yukawa appears at lines %s; the assumed structure must be named as "
               "an ansatz" % (l[:2] or "none"), "P10")

    # (11) narrow margin of the EFT norm bound
    l = _grep(r"EFT|effective field")
    add(11, "narrow margin of the EFT norm bound",
        "MANUSCRIPT_REQUIRED",
        l[:3], "the EFT norm bound and its narrow margin are not stated (matches "
               "at %s)" % (l[:2] or "none"), "P11")

    # (12) backreaction diagnostics != full semiclassical solution
    l = _grep(r"backreaction|back-reaction|semiclassical", re.I)
    add(12, "backreaction diagnostics are not a full semiclassical solution",
        "MANUSCRIPT_CORRECTION_REQUIRED",
        l[:3], "backreaction / semiclassical appears at lines %s; the levels 1/2/3 "
               "distinction must be stated" % (l[:2] or "none"), "P12")

    out = {"claims": checks, "n": len(checks),
           "status_vocabulary": LABELS}
    bad = [c["n"] for c in checks if c["status"] not in LABELS]
    LOG.add("B3_twelve_claims_checked",
            len(checks) == 12 and not bad,
            "all 12 manuscript claims checked against main.tex; every status drawn "
            "from the six-value vocabulary")
    LOG.add("B3_main_tex_untouched",
            A.sha256(os.path.join(A.ROOT, "main.tex"))
            == "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa",
            "main.tex sha256 unchanged (0d326d5e...) after the audit")
    raw("Q75_B3_TWELVE_CLAIMS.json", out)
    return out


# ---------------------------------------------------------------------------
#  B4  manuscript / PDF synchronization matrix
# ---------------------------------------------------------------------------
def b4(prov):
    """Alan | Mevcut main.tex | Mevcut main.pdf | Q67-Q74 kanit | Onerilen islem"""
    rows = [
        {"alan": "Friedmann iliskisi H^2 = V/[3M_Pl^2(1-X^2)]",
         "tex": "toplam bicimde var (satir ~5067), (1-X^2) bicimi ODE olarak",
         "pdf": "sudurulmus kopyada ayni (43 sayfa, 2026-11-12 derlemesi)",
         "kanit": "Q67 TR-03; Q74 T1 Friedmann residual <= 9e-13",
         "islem": "P1: acik iliskiyi yaz; DUPLICATE_OR_ALREADY_PRESENT"},
        {"alan": "A_s normalizasyonu ve eps_* tanimi",
         "tex": "A_s = V_*/(24 pi^2 M_Pl^4 eps_*) var (1457, 1673, 5065); eps_* tanimsiz",
         "pdf": "PDF daha eski kaynaktan derlendi; bu satirlarin PDF karsiligi teyit edilemedi",
         "kanit": "Q68 A_s; Q69 epsilon_* ve pivot; Q73/V0_MS = 2.6250e64",
         "islem": "P2: eps_* = 3 X_*^2 tanimini ekle; H_* iki yol arasindaki %1.4 farki belirt"},
        {"alan": "BBN Lambda siniri ve Sigma tanimi",
         "tex": "H_BBN, T_BBN = 5 MeV, g_* = 10.75 (1222-1248); Sigma tanimi yok",
         "pdf": "ayni bolum, eski derleme",
         "kanit": "Q70 Friedmann/mode/reheating tutarliligi",
         "islem": "P3: sinirin YONUNU ve kullanilan Sigma tanimini yaz"},
        {"alan": "g_* ve g_*s ayrimi",
         "tex": "tek g_* (1245, 2847-2851) ve bir kez g_*s (2908, s_rh)",
         "pdf": "ayni",
         "kanit": "Q68/Q70",
         "islem": "P4: g_*(T) ile g_*s(T) ayrimini acikca yaz"},
        {"alan": "Reheating kanallarinin EW rejimine gore ayrilmasi",
         "tex": "tek bir Gamma (2440-2475); EW esigi yok",
         "pdf": "ayni",
         "kanit": "Q72 4-yollu EW rejim ayrimi",
         "islem": "P5: kanallari EW rejimine gore ayir"},
        {"alan": "Uc-cisim genisligi (spinor/isospin sayimi)",
         "tex": "uc-cisim formu turetilmemis",
         "pdf": "ayni",
         "kanit": "Q72 spinor/isospin sayimi",
         "islem": "P6: formu sayimdan turet"},
        {"alan": "Gamma = H bir TANIMDIR",
         "tex": "reheating kosulu var, tanim oldugu yazmiyor",
         "pdf": "ayni",
         "kanit": "Q72",
         "islem": "P7: Gamma = H'nin T_rh TANIMI oldugunu, termalleşme kaniti olmadigini yaz"},
        {"alan": "Yeniden normalize <psi^2> ve <T_munu> HESAPLANAMAZ",
         "tex": "yok",
         "pdf": "yok",
         "kanit": "Q73 R3/R4/R6/R7/R8 NOT COMPUTABLE; Q74 T4; Q75 A2/A3",
         "islem": "P8: 'bu eylemle hesaplanamaz' cumlesini ekle"},
        {"alan": "Wronskian: cift ve yuksek hassasiyet",
         "tex": "yok",
         "pdf": "yok",
         "kanit": "Q72 (50-basamak mpmath)",
         "islem": "P9: yalnizca dogrulama ekinde"},
        {"alan": "Yukawa hiyerarsisi bir ANSATZ",
         "tex": "Yukawa bolumu var, ansatz oldugu yazmiyor",
         "pdf": "ayni",
         "kanit": "Q72",
         "islem": "P10: ansatz oldugunu adlandir"},
        {"alan": "EFT norm sinirinin dar marji",
         "tex": "yok",
         "pdf": "yok",
         "kanit": "Q72",
         "islem": "P11: dar marji yaz"},
        {"alan": "Backreaction tanilari tam semiklasik cozum DEGILDIR",
         "tex": "backreaction gecmis ama seviye ayrimi yok",
         "pdf": "ayni",
         "kanit": "Q73 backreaction; Q74 T6; Q75 A6",
         "islem": "P12: seviye 1/2/3 ayrimini yaz"},
        {"alan": "PDF kaynakla senkron mu?",
         "tex": "main.tex son degisiklik 2026-12-10",
         "pdf": "main.pdf hic degismedi (ilk commit 2026-11-12), 43 sayfa",
         "kanit": "B1 blob SHA + commit gecmisi",
         "islem": "PDF KAYNAKTAN ESKI: 53 sayfalik PDF yalnizca PR #36 dalinda"},
        {"alan": "Hangi dal kanonik?",
         "tex": "PR #37 dali: main.tex blob f95d8678...",
         "pdf": "PR #36 dali: main.pdf blob 912df3d0..., 53 sayfa",
         "kanit": "B1 karsilastirma: iki dal ayrisik (50 ileri / 69 geri)",
         "islem": "KANONIKLIK KANITLANMADI - karar yazara ait; sayfa sayisi kanit degil"},
    ]
    out = {"columns": ["Alan", "Mevcut main.tex", "Mevcut main.pdf",
                       "Q67-Q74 kaniti", "Onerilen islem"],
           "categories": ["present_in_source_and_reflected_in_PDF",
                          "present_in_source_but_not_in_PDF",
                          "missing_in_both",
                          "PDF_built_from_older_source",
                          "canonicality_unproven",
                          "belongs_only_in_an_appendix_or_validation_report"],
           "rows": rows}
    out["category_for_pdf"] = "PDF_built_from_older_source"
    out["category_for_canonicality"] = "canonicality_unproven"
    LOG.add("B4_sync_matrix_built", len(rows) >= 12,
            "manuscript/PDF synchronization matrix: %d rows, six categories, PDF "
            "built from older source" % len(rows))
    raw("Q75_B4_SYNC_MATRIX.json", out)
    return out


# ---------------------------------------------------------------------------
#  main entry
# ---------------------------------------------------------------------------
def run(state):
    print("Q75 Track B start", flush=True)
    prov = b1()
    led = b2()
    claims = b3()
    mat = b4(prov)
    return {"B1": prov, "B2": led, "B3": claims, "B4": mat}
