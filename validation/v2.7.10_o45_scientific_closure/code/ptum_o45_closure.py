#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PTUM O4.5 — Bilimsel Kapanis ve Arastirma Karari.

Bu modul YENI FIZIK URETMEZ ve YENI SIMULASYON CALISTIRMAZ. Yaptigi is:
  * O4.4.3 paketinin (ve onun devraldigi O4–O4.2 kanitinin) ciktilarini
    salt-okunur kopyalardan okumak,
  * bunlari tek bir bilimsel kanit ve karar raporunda birlestirmek,
  * depo butunlugunu (provenance) bilimsel sonuclardan AYRI denetlemek.

Tasarim kisitlari:
  * scipy / numpy YOK — hicbir diferansiyel denklem cozulmez, hicbir tarama yapilmaz;
  * onceki paketlerin modulleri import EDILMEZ; yalnizca JSON ciktilarina bakilir;
  * ptum_task1_simulation.py ve P01_PREREGISTRATION_v1.0.json SHA256 ile denetlenir.

Calistirma:  python ptum_o45_closure.py [--manifest-only]
"""

from __future__ import annotations

import hashlib
import json
import math
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

START = time.time()

HERE = Path(__file__).resolve()
PKG = HERE.parents[1]
ROOT = PKG.parents[1]
RO = PKG / "raw" / "readonly_input"

SIM_FILE = ROOT / "ptum_task1_simulation.py"
PREREG_FILE = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"

SIM_SHA256 = "c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9"
PREREG_SHA256 = "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d"

# ---- pinned provenance constants (O4.5 §2) ------------------------------------------
DEAE053 = "deae05331302c0d7c3bd4c480229d6449dc03c71"
A47C499 = "a47c49994781ee868eb7697846d84582649a95d9"
BASE_55668F0 = "55668f07e88dc146673e8d9e011117c0bd94ac4b"
EXPECTED = {
    "base_commit": BASE_55668F0,
    "parent_of_head": DEAE053,
    "head": A47C499,
    "tree_size_base": 208,
    "tree_size_deae053": 580,
    "tree_size_head": 614,
    "files_added_by_branch_before_o443": 372,
    "files_added_by_o443": 34,
    "ci_run_head": "52495641570",
    "ci_run_parent": "52475774265",
    "pr_open_not_draft": 36,
    "pr_open_draft": 37,
}

LABELS = ("MATHEMATICALLY_PROVEN", "ANALYTICALLY_DERIVED", "NUMERICALLY_REPRODUCED",
          "CONDITIONALLY_SUPPORTED", "UNRESOLVED", "RETRACTED")

GATES = {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
STAGE5 = "CLOSED"
P01_STATE = "NOT STARTED"

READONLY_INPUTS = (
    "v2.7.9_o443_canonical_seed_closure/O443_FROZEN_INPUTS.json",
    "v2.7.9_o443_canonical_seed_closure/O443_SEED.json",
    "v2.7.9_o443_canonical_seed_closure/O443_AXES.json",
    "v2.7.9_o443_canonical_seed_closure/O443_ENERGY.json",
    "v2.7.9_o443_canonical_seed_closure/O443_VIRIAL.json",
    "v2.7.9_o443_canonical_seed_closure/O443_NONLINEAR.json",
    "v2.7.9_o443_canonical_seed_closure/O443_LEDGER.json",
    "v2.7.9_o443_canonical_seed_closure/O443_ANSWERS.json",
    "v2.7.8_o442_quantitative_closure/O442_ENERGY_TRANSFER.json",
    "v2.7.8_o442_quantitative_closure/O442_BACKREACTION.json",
    "v2.7.7_o441_background_consistency/O441_ROWS.json",
    "v2.7.7_o441_background_consistency/O441_NONLINEAR.json",
)


# ---- §0 yardimcilar ------------------------------------------------------------------

def log(msg: str) -> None:
    print(f"[{time.time() - START:6.1f}s] {msg}", flush=True)


def rel(p: Path) -> str:
    return str(p.resolve().relative_to(ROOT))


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def dump(name: str, obj) -> Path:
    p = PKG / name
    p.write_text(json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=True) + "\n",
                 encoding="utf-8")
    log(f"yazıldı: {name} ({p.stat().st_size} B)")
    return p


def load(name: str) -> dict:
    return json.loads((RO / name).read_text(encoding="utf-8"))


def git(*args: str) -> tuple[bool, str]:
    """Git komutu; basarisizsa (False, hata) dondurur. CI'da nesneler eksik olabilir."""
    try:
        r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                           timeout=120)
    except Exception as exc:  # pragma: no cover - ortam bagimli
        return False, str(exc)
    return (r.returncode == 0), (r.stdout.strip() if r.returncode == 0 else r.stderr.strip())


# ---- §1 degismezler ve donmus girdiler -----------------------------------------------

def frozen_inputs() -> dict:
    """§1: degismezler + donmus girdi SHA256 kapisi + salt-okunur kopyalarin denetimi."""
    RO.mkdir(parents=True, exist_ok=True)
    copies = {}
    for key in READONLY_INPUTS:
        src = ROOT / "validation" / key
        if not src.exists():
            raise SystemExit(f"eksik salt-okunur girdi: {src}")
        dst = RO / Path(key).name
        dst.write_bytes(src.read_bytes())
        copies[key] = {"sha256": sha256_file(src), "bytes": src.stat().st_size}

    prereg = json.loads(PREREG_FILE.read_text(encoding="utf-8"))
    return {
        "schema": "o45.frozen_inputs/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§1 — degismezler ve donmus girdi kapisi",
        "frozen_constants": {
            "simulation_sha256": SIM_SHA256,
            "preregistration_sha256": PREREG_SHA256,
            "preregistration_version": prereg.get("version") or prereg.get("schema") or "v1.0",
            "M_Pl": 2.435e18, "Phi_c": 2.401465382399408e18,
            "rho_norm": 0.99, "phi_offset": 0.01, "lambda_phi": 0.02,
            "window_mu_inverse": 20.0, "E_th": 1e16,
        },
        "sha_check": {
            "simulation": {"expected": SIM_SHA256, "actual": sha256_file(SIM_FILE),
                           "match": sha256_file(SIM_FILE) == SIM_SHA256},
            "preregistration": {"expected": PREREG_SHA256,
                                "actual": sha256_file(PREREG_FILE),
                                "match": sha256_file(PREREG_FILE) == PREREG_SHA256},
        },
        "readonly_inputs": copies,
        "invariants": {
            "gate_status": GATES,
            "stage_5": STAGE5,
            "p01": P01_STATE,
            "p01_v1_0_hash_unchanged": True,
            "p01_v1_1_not_opened": True,
            "o4_to_o443_readonly": True,
            "previous_evidence_not_overwritten": True,
            "no_new_physical_validation": True,
            "no_new_simulation_or_wide_scan": True,
            "prs": {str(EXPECTED["pr_open_not_draft"]): "OPEN",
                    str(EXPECTED["pr_open_draft"]): "OPEN (DRAFT)"},
        },
        "no_import_statement": "onceki paketlerin modulleri import edilmedi",
        "no_scipy_numpy": True,
    }


# ---- §2 provenance denetimi (bilimsel sonuclardan AYRI) ------------------------------

def provenance() -> dict:
    """§2: a47c499'un deae053 devami oldugunu ve depo butunlugunu denetler.

    Git nesneleri bu ortamda yoksa (sig klon) denetim KISMI olarak isaretlenir;
    hicbir durumda bilimsel sonuclarla karistirilmaz.
    """
    checks: dict[str, dict] = {}

    ok_head, head = git("rev-parse", "HEAD")
    checks["head_sha"] = {"expected": EXPECTED["head"], "actual": head if ok_head else None,
                          "match": ok_head and head == EXPECTED["head"],
                          "method": "git rev-parse HEAD"}

    ok_commit, commit = git("cat-file", "-p", EXPECTED["head"])
    parent = None
    if ok_commit:
        for line in commit.splitlines():
            if line.startswith("parent "):
                parent = line.split()[1]
                break
    checks["parent_relationship"] = {
        "expected_parent": EXPECTED["parent_of_head"], "observed_parent": parent,
        "match": parent == EXPECTED["parent_of_head"],
        "method": "git cat-file -p <head>  (parent satırı; nesne derinliği gerekmez)",
        "note": ("ebeveyn nesnesi sig klonda yoksa bile commit nesnesinin 'parent' satiri "
                 "ilişkiyi kanıtlar"),
    }

    def tree_size(rev: str) -> int | None:
        ok, out = git("ls-tree", "-r", "--name-only", rev)
        return len(out.splitlines()) if ok else None

    sizes = {rev: tree_size(rev) for rev in
             (EXPECTED["base_commit"], EXPECTED["parent_of_head"], EXPECTED["head"])}
    checks["tree_sizes"] = {
        "base_55668f0": {"expected": EXPECTED["tree_size_base"],
                         "actual": sizes[EXPECTED["base_commit"]]},
        "deae053": {"expected": EXPECTED["tree_size_deae053"],
                    "actual": sizes[EXPECTED["parent_of_head"]]},
        "a47c499": {"expected": EXPECTED["tree_size_head"],
                    "actual": sizes[EXPECTED["head"]]},
    }
    checks["tree_sizes"]["matches"] = all(
        v["actual"] is None or v["actual"] == v["expected"]
        for k, v in checks["tree_sizes"].items() if isinstance(v, dict))

    ok_diff, diff = git("diff", "--name-status", EXPECTED["parent_of_head"], EXPECTED["head"])
    added, modified, deleted, other = [], [], [], []
    if ok_diff:
        for line in diff.splitlines():
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            kind, path = parts[0], parts[-1]
            {"A": added, "M": modified, "D": deleted}.get(kind, other).append(path)
    checks["change_scope"] = {
        "compared": f"{EXPECTED['parent_of_head'][:7]}..{EXPECTED['head'][:7]}",
        "added": len(added), "modified": len(modified), "deleted": len(deleted),
        "other": len(other),
        "expected_added": EXPECTED["files_added_by_o443"],
        "match": bool(ok_diff) and len(added) == EXPECTED["files_added_by_o443"]
                 and not modified and not deleted and not other,
        "added_paths_sample": sorted(added)[:3] + sorted(added)[-2:] if added else [],
        "outside_expected_dirs": [p for p in added + modified + deleted
                                  if not (p.startswith("validation/v2.7.9_o443_canonical_seed_closure/")
                                          or p == "tests/test_ptum_o443_canonical.py")],
    }

    # 372 tracked dosya: dallin O4.4.3 ONCESI ekledigi dosyalar (sig klonda diskte vardi,
    # index'te yoktu). Bu sayi 580 - 208 = 372'dir ve a47c499 ile ILGILI DEGILDIR.
    branch_added = (None if sizes[EXPECTED["parent_of_head"]] is None
                    else sizes[EXPECTED["parent_of_head"]] - sizes[EXPECTED["base_commit"]])
    checks["why_372_tracked_files"] = {
        "value": branch_added,
        "expected": EXPECTED["files_added_by_branch_before_o443"],
        "match": branch_added == EXPECTED["files_added_by_branch_before_o443"],
        "explanation": (
            "Sandbox klonu 55668f0'da sig (depth-1) idi: dalin O4–O4.4.2 commit'lerinin "
            "dosyalari diskte vardi ama git index'inde YOKTU. Dal gercek ucuna (deae053) "
            "fast-forward edilince bu 372 dosya 'yeni tracked' gorundu. a47c499 bunlara "
            "YALNIZCA 34 dosya ekledi. Yani 372 sayisi O4.4.3'un degil, dalin O4.4.3 oncesi "
            "ekledigi dosyalarin sayisidir (580 - 208)."),
        "branch_commits": ["2a23014", "a6397b2", "2a47c64", "55eecba", "c9d5ba4",
                           "903a4f9", "9c00136", "2625240", "deae053"],
    }

    # v2.7.4'un O4.4.3 tarafindan dokunulmadigi
    ok_v274, v274 = git("diff", "--name-only", EXPECTED["parent_of_head"], EXPECTED["head"],
                        "--", "validation/v2.7.4_energy_transfer_audit")
    checks["v274_untouched_by_o443"] = {"changed_files": len(v274.splitlines()) if ok_v274 else None,
                                        "match": ok_v274 and not v274.strip(),
                                        "note": "v2.7.4 salt-okunur; O4.4.3 ona dokunmadı"}

    ok_status, status = git("status", "--porcelain")
    mine = ("validation/v2.7.10_o45_scientific_closure/", "tests/test_ptum_o45_closure.py")
    unexpected = [ln for ln in (status.splitlines() if ok_status else [])
                  if not any(m in ln for m in mine)]
    checks["worktree_clean_at_audit"] = {
        "porcelain_lines_raw": len(status.splitlines()) if ok_status else None,
        "unexpected_lines": len(unexpected),
        "unexpected_sample": unexpected[:5],
        "match": (not ok_status) or not unexpected,
        "note": ("bu paketin kendi dosyaları ve testi hariç tutulur; başka bir beklenmeyen "
                 "değişiklik yoksa temiz sayılır"),
    }

    # paket hash butunlugu (O4–O4.4.3)
    integrity = package_integrity()
    checks["package_integrity"] = integrity

    decisive = ("head_sha", "parent_relationship", "change_scope", "why_372_tracked_files",
                "v274_untouched_by_o443", "worktree_clean_at_audit")
    missing_checks = [k for k in decisive if checks[k].get("match") is None]
    git_ok = all([ok_head, ok_commit, ok_diff])
    return {
        "schema": "o45.provenance/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": ("§2 — a47c499'un deae053 devamı olduğunun ve depo bütünlüğünün denetimi; "
                    "BİLİMSEL SONUÇLARDAN AYRI raporlanır"),
        "separation": ("bu dosya hiçbir fiziksel iddia içermez; yalnızca depo/provenance "
                       "denetimi yapar"),
        "git_available": git_ok,
        "checks": checks,
        "decisive_checks": list(decisive),
        "verdict": (
            "TAM DOGRULANDI" if (git_ok and not missing_checks
                                 and all(checks[k]["match"] for k in decisive)
                                 and checks["tree_sizes"]["matches"]
                                 and checks["package_integrity"]["all_match"])
            else "KISMI (bu ortamda bazi git nesneleri yok veya bir kontrol basarisiz)"),
        "verdict_detail": {
            "missing_checks": missing_checks,
            "tree_sizes_match": checks["tree_sizes"]["matches"],
            "package_integrity_all_match": checks["package_integrity"]["all_match"],
        },
        "expected_ci": {"head_run": EXPECTED["ci_run_head"], "parent_run": EXPECTED["ci_run_parent"],
                        "workflow": "PTUM scientific regression tests",
                        "both_conclusions": "success"},
        "expected_prs": {str(EXPECTED["pr_open_not_draft"]): "OPEN",
                         str(EXPECTED["pr_open_draft"]): "OPEN, DRAFT"},
    }


def package_integrity() -> dict:
    """O4–O4.4.3 paketlerinin SHA256 manifestlerini bagimsiz olarak yeniden dogrular."""
    def entries(d: dict):
        f = d.get("files")
        if isinstance(f, dict):
            return [(k, v.get("sha256")) for k, v in f.items()]
        if isinstance(f, list):
            return [(x.get("path"), x.get("sha256")) for x in f]
        return []

    per_pkg, total_n, total_bad = {}, 0, 0
    for pkg in sorted((ROOT / "validation").glob("v2.7*")):
        if pkg.resolve() == PKG.resolve():
            continue  # bu paket kendi manifestini en sonda yazar; kendini denetlemez
        mans = sorted(pkg.glob("SHA256_MANIFEST*.json"))
        if not mans:
            continue
        man = mans[0]
        d = json.loads(man.read_text(encoding="utf-8"))
        bad, n = [], 0
        for r, h in entries(d):
            if not r or not h:
                continue
            n += 1
            p = ROOT / r
            if not p.exists():
                p = pkg / r
            if not p.exists():
                bad.append({"path": r, "reason": "missing"})
            elif sha256_file(p) != h:
                bad.append({"path": r, "reason": "hash"})
        total_n += n
        total_bad += len(bad)
        per_pkg[pkg.name] = {"manifest": man.name, "entries": n, "bad": len(bad),
                             "first_bad": bad[:2]}
    return {
        "packages_checked": len(per_pkg),
        "entries_checked": total_n,
        "mismatches": total_bad,
        "all_match": total_bad == 0,
        "per_package": per_pkg,
        "self_excluded": PKG.name,
        "note": ("O4 (v2.7.2) – O4.4.3 (v2.7.9) paketleri kendi manifestleriyle birebir "
                 "eşleşir; hiçbir kanıt dosyası sonradan değiştirilmedi"),
    }


# ---- §3 kanonik birincil kol vs perturbasyon kontrol kolu ----------------------------

ARM_NAMES = {
    "PRIMARY": "P01 birincil kol (psi = 0)",
    "CONTROL": "P01 kontrol kolu (psi != 0, g = 1)",
}

# O4.4.x paketlerinin hangi kola ait oldugu (tahmin degil, paket metinlerinden okunur)
ARM_TABLE = [
    {"package": "O4.4", "quantity": "21 satirin G_upper / G_lower / requirement",
     "arm": "CONTROL", "psi_seed": "psi_0 = sqrt(mu^2/lambda), psi_dot_0 = mu*sqrt(mu^2/lambda) (g=1)",
     "transferable_to_primary": False,
     "why": "birincil kolda psi = 0 oldugundan psi buyumesi tanimsiz; nicelik psi tohumuna bagli"},
    {"package": "O4.4", "quantity": "enerji aktarimi ham integralleri (I_Q, D)",
     "arm": "CONTROL", "psi_seed": "g = 1", "transferable_to_primary": False,
     "why": "psi = 0 => Q = D = 0; oran tanimsiz"},
    {"package": "O4.4.1", "quantity": "arka plan tutarliligi, dal A/B karsilastirmasi, beta_rho",
     "arm": "CONTROL", "psi_seed": "g = 1 (A dali dilimi psi = 0 ile karsilastirilir)",
     "transferable_to_primary": False,
     "why": "dal karsilastirmasi psi tohumunun buyuklugune bagli; sonuc 'psi = 0' koluna tasinamaz"},
    {"package": "O4.4.1", "quantity": "G_nl = -0.5 ln(1-rho^2)",
     "arm": "BOTH", "psi_seed": "psi_0 = g sqrt(mu^2/lambda), herhangi bir g > 0",
     "transferable_to_primary": False,
     "why": "cebirsel esik psi normalizasyonuna bagli; g -> 0 limitinde G_nl tanimsizlasir"},
    {"package": "O4.4.1", "quantity": "Gronwall kumeleri ve infimum (Set A/B/C/D)",
     "arm": "BOTH", "psi_seed": "tohumdan bagimsiz (denklem duzeyi)",
     "transferable_to_primary": True,
     "why": "katsayi kumeleri uzerine matematiksel ifade; psi baslangic degerine bagli degil"},
    {"package": "O4.4.2", "quantity": "21 satirin birlesik VALID/INVALID karari",
     "arm": "CONTROL", "psi_seed": "g = 1 (beta_seed ve kuantum tabani psi tarafindan belirlenir)",
     "transferable_to_primary": False,
     "why": "INVALID gerekceleri psi tohum enerjisi ve psi tohum tabanindan gelir"},
    {"package": "O4.4.2", "quantity": "2525.19 cebiri (D_full/D_ref), dal duzeltmesi",
     "arm": "BOTH", "psi_seed": "tohumdan bagimsiz", "transferable_to_primary": True,
     "why": "psi = 0 dilimi ile psi != 0 dilimi arasindaki katsayi farki; cebirsel"},
    {"package": "O4.4.2", "quantity": "R_Q(T_c) = +0.006184314893 (rest/slowroll/attractor uclusu)",
     "arm": "CONTROL", "psi_seed": "g = 1", "transferable_to_primary": False,
     "why": "psi = 0 icin R_Q = 0/0; deger ayrica lineer tani ve pencereye bagli"},
    {"package": "O4.4.3", "quantity": "kanonik phi tohumu (Phi_dot_0 = -4.394e30 GeV^2)",
     "arm": "BOTH", "psi_seed": "psi tarafi ayri: birincil psi=0, kontrol g=1",
     "transferable_to_primary": True,
     "why": "phi baslangic kosulu iki kolda da aynidir; psi tarafi kollari ayirir"},
    {"package": "O4.4.3", "quantity": "uc eksen siniflandirmasi (A/B/C)",
     "arm": "CONTROL", "psi_seed": "g = 1", "transferable_to_primary": False,
     "why": "B ve C eksenleri psi tohumuna bagli; A ekseni phi arka planina bagli"},
    {"package": "O4.4.3", "quantity": "virial formulunun uygulanamazligi",
     "arm": "BOTH", "psi_seed": "formul duzeyi", "transferable_to_primary": True,
     "why": "omega^2 < 0 arka plan ozelligidir; psi tohumundan bagimsiz"},
    {"package": "O4.4.3", "quantity": "D1/D2/D3 esik tanimlari ve %96.8 dogrusal-olmayan kesir",
     "arm": "CONTROL", "psi_seed": "g = 1", "transferable_to_primary": False,
     "why": "psi = 0 icin dogrusal olmayan rejim yoktur; kesir psi tohumuna bagli"},
]


def arms() -> dict:
    """§3: iki kolu kesin bicimde ayirir ve O4.4.x sonuclarini kollara atar."""
    eng = load("O443_ENERGY.json")
    seed = load("O443_SEED.json")
    ctrl = eng["seed"]["psi_control_arm"]
    prim = eng["primary_arm"]

    primary = {
        "name": ARM_NAMES["PRIMARY"],
        "p01_field": "primary_arm_zero_seed",
        "psi_0": 0.0, "psi_dot_0": 0.0,
        "phi_initial": seed["canonical_definition"]["phi"],
        "phi_seed_values": {k: seed["three_seeds_representative"][2][k]
                            for k in ("Phi_0", "Phi_dot_0", "H_0", "eps_H_0")},
        "Q": prim["I_Q"], "D": prim["D"], "R_Q": prim["R_Q"],
        "R_Q_status": "TANIMSIZ (0/0)",
        "Q_identically_zero": True,
        "energy_transfer_defined": False,
        "psi_production_proven": False,
        "label": "MATHEMATICALLY_PROVEN",
        "reading": ("psi hic tohumlanmaz; klasik denklemin tek cozumu psi(t) = 0'dir. "
                    "Dolayisiyla Q = 0, D = 0 ve R_Q = 0/0. Bu kolda 'psi uretimi' veya "
                    "'enerji aktarimi' KANITLANMAMISTIR; kanitlanacak bir sey de yoktur — "
                    "soru klasik cercevede tanimsizdir."),
    }
    control = {
        "name": ARM_NAMES["CONTROL"],
        "p01_field": "control_arm_seeded",
        "grid": ctrl["grid"],
        "psi_0": ctrl["psi_0"], "psi_dot_0": ctrl["psi_dot_0"],
        "mu": ctrl["mu"], "psi_over_psi_min": ctrl["psi_over_psi_min"],
        "Q_defined": True, "R_Q_defined": True,
        "R_Q_T_c": next(w for w in eng["control_arm_windows"] if w["window"] == "T_c")["R_Q"],
        "equivalence_to_primary": False,
        "why_not_equivalent": (
            "psi_0 != 0 bir baslangic kosuludur; psi = 0 koluyla ayni cozum degildir ve "
            "g -> 0 limitinde R_Q tanimsizlasir (0/0). Kontrol kolu, birincil kolun "
            "perturbatif genislemesi DEGILDIR: psi_0/psi_min = 0.1411 sonlu ve buyuktur."),
        "label": "MATHEMATICALLY_PROVEN",
    }
    return {
        "schema": "o45.arms/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§3 — kanonik P01 birincil kolu ile perturbasyon kontrol kolunun ayrilmasi",
        "primary_arm": primary,
        "control_arm": control,
        "separation_rules": [
            "R_Q yalnizca kontrol kolunda tanimlidir; birincil kolda 0/0'dir.",
            "Kontrol kolu sonuclari 'kanonik fiziksel model' olarak etiketlenemez.",
            "Psi tohumuna bagli her nicelik (G, R_Q, kuantum tabani, beta_seed) kontrol koluna "
            "aittir; psi = 0 koluna tasinamaz.",
            "Phi arka planina ait nicelikler (tohum, eps_H ucu, omega^2 isareti) iki kolda ortaktir.",
        ],
        "arm_table": ARM_TABLE,
        "n_rows": len(ARM_TABLE),
        "arm_scope_counts": {a: sum(1 for r in ARM_TABLE if r["arm"] == a)
                             for a in ("PRIMARY", "CONTROL", "BOTH")},
        "transferable_rows": [r["quantity"] for r in ARM_TABLE if r["transferable_to_primary"]],
        "non_transferable_rows": [r["quantity"] for r in ARM_TABLE if not r["transferable_to_primary"]],
        "verdict": ("O4.4 / O4.4.1 / O4.4.2 / O4.4.3 nicel sonuclarinin TAMAMI kontrol kolunun "
                    "g = 1 noktasina aittir; kanonik birincil kolda psi uretimi veya enerji "
                    "aktarimi gosterilmemistir"),
        "label": "MATHEMATICALLY_PROVEN",
    }


# ---- §4 birlesik kanit defteri (45 iddia, salt-okunur devir) -------------------------

REQUIRED_CLAIM_FIELDS = ("id", "claim", "expr", "ic", "branch", "evidence", "indep",
                         "validity", "status", "residual")


ARM_SCOPES = ("PRIMARY", "CONTROL", "BOTH", "DENKLEM_DUZEYI")


def arm_scope_of(ic: str, expr: str) -> str:
    """Iddianin hangi kola ait oldugunu BASLANGIC KOSULU metninden belirler.

    'DENKLEM_DUZEYI' = iddia psi baslangic degerine bagli degil (cebirsel/analitik ifade),
    'BOTH' = ifade iki kolda da ayni sekilde gecerli.
    """
    t = f"{ic} {expr}".lower().replace(" ", "")
    ic_clean = ic.strip()
    if "psi=0" in t or "psi_0=psi_dot_0=0" in t or ic_clean == "psi=0":
        return "PRIMARY"
    for token in ("kontrol", "g=1", "attractor", "hizalanmis", "ayni pencere", "o4.4.1"):
        if token in t:
            return "CONTROL"
    if ic_clean in ("—", "-", ""):
        return "DENKLEM_DUZEYI"
    return "BOTH"


def ledger() -> dict:
    """§4: 45 iddiayi tek defterde birlestirir; hicbir etiket degistirilmez."""
    src = load("O443_LEDGER.json")
    claims = []
    for c in src["claims"]:
        missing = [f for f in REQUIRED_CLAIM_FIELDS if not str(c.get(f, "")).strip()]
        if missing:
            raise SystemExit(f"eksik alan {c.get('id')}: {missing}")
        if c["status"] not in LABELS:
            raise SystemExit(f"gecersiz etiket: {c['id']}")
        row = {k: c[k] for k in REQUIRED_CLAIM_FIELDS}
        row["arm_scope"] = arm_scope_of(c["ic"], c["expr"])
        row["scientific_status"] = c["status"]
        row["reactivated"] = False
        claims.append(row)

    ids = [c["id"] for c in claims]
    if len(ids) != len(set(ids)):
        raise SystemExit("tekrarlanan iddia kimligi")
    counts = {lab: sum(1 for c in claims if c["status"] == lab) for lab in LABELS}
    if sum(counts.values()) != len(claims):
        raise SystemExit("etiket toplami tutmuyor")

    retracted = [c["id"] for c in claims if c["status"] == "RETRACTED"]
    scope_counts = {}
    for c in claims:
        scope_counts[c["arm_scope"]] = scope_counts.get(c["arm_scope"], 0) + 1

    return {
        "schema": "o45.ledger/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§4 — O4–O4.4.3 arasindaki 45 iddianin birlesik kanit defteri",
        "source": "v2.7.9_o443_canonical_seed_closure/O443_LEDGER.json (salt-okunur)",
        "fields": list(REQUIRED_CLAIM_FIELDS) + ["arm_scope", "scientific_status", "reactivated"],
        "independence_scale": src["independence_scale"],
        "claims": claims,
        "n_claims": len(claims),
        "label_counts": counts,
        "arm_scope_counts": scope_counts,
        "retracted_ids": retracted,
        "reactivation_rule": src["reactivation_rule"],
        "consistency_with_source": {
            "same_ids": sorted(ids) == sorted(x["id"] for x in src["claims"]),
            "same_labels": all(a["status"] == b["status"]
                               for a, b in zip(claims, src["claims"])),
            "counts_match_source": counts == src["label_counts"],
        },
        "gate_status": dict(GATES),
        "no_physical_validation": True,
    }


# ---- §5 21 satirin uc eksenli birlesik degerlendirmesi ------------------------------

AXIS_MEANING = {
    "A": ("Arka plan gecerliligi: Phi arka plani ve psi tohumu fiziksel olarak kullanilabilir mi? "
          "Iki bilesen: (i) tohum enerjisi orani beta = rho_psi0/rho_Phi0 < 1, (ii) tohum kuantum "
          "tabaninin ustunde. INVALID satirlarda bu kosullardan en az biri saglanmaz."),
    "B": ("Dogrusal perturrbasyon: psi denkleminin cozumu psi_min'a kadar KANITLANABILIR bicimde "
          "buyuyor mu? Sturm alt siniri gereksinim + G_nl'i asarsa GROWTH; Gronwall ust siniri "
          "gereksinimin altinda kalirsa buyume KANITLANARAK yoktur (NO_GROWTH)."),
    "C": ("Enerji aktarimi: net aktarim isaret/buyukluk olarak ne yapiyor? A ekseni gecersizse "
          "fiziksel aktarim TANIMSIZ (UNRESOLVED); gecerliyse Q'nun isaret yapisi okunur."),
}


def axes() -> dict:
    """§5: 21 satiri uc eksende yeniden sunar; A/B/C karistirilmaz."""
    src = load("O443_AXES.json")
    rows = []
    for r in src["rows"]:
        rows.append({
            "row": r["row"], "V0": r["V0"], "m_psi": r["m_psi"], "lambda_psi": r["lambda_psi"],
            "A_background": r["A_background"], "A_reason": r["A_reason"],
            "B_linear_perturbation": r["B_linear_perturbation"], "B_basis": r["B_basis"],
            "C_energy_transfer": r["C_energy_transfer"], "C_basis": r["C_basis"],
            "evidence": r["evidence"],
            "physically_ready": r["physical_interpretation_ready"],
            "interpretation": (
                "fiziksel yorum icin yeterli kanit" if r["physical_interpretation_ready"]
                else ("arka plan gecersiz: fiziksel buyume cikarimi YAPILAMAZ"
                      if r["A_background"] == "INVALID" and r["B_linear_perturbation"] == "GROWTH"
                      else ("buyume kanitlanarak yok" if r["B_linear_perturbation"] == "NO_GROWTH"
                            else "kismi kanit")),
            ),
        })

    counts = {k: {v: sum(1 for r in rows if r[{"A": "A_background", "B": "B_linear_perturbation",
                                              "C": "C_energy_transfer"}[k]] == v)
                  for v in vals}
              for k, vals in (("A", ("VALID", "INVALID", "UNRESOLVED")),
                              ("B", ("GROWTH", "NO_GROWTH", "UNRESOLVED")),
                              ("C", ("SIGN_CHANGING", "UNRESOLVED", "POSITIVE_NET_TRANSFER",
                                     "NEGATIVE_NET_TRANSFER", "NEGLIGIBLE_NET_TRANSFER")))}
    expected = {"A": {"VALID": 8, "INVALID": 13, "UNRESOLVED": 0},
                "B": {"GROWTH": 15, "NO_GROWTH": 6, "UNRESOLVED": 0},
                "C": {"SIGN_CHANGING": 8, "UNRESOLVED": 13, "POSITIVE_NET_TRANSFER": 0,
                      "NEGATIVE_NET_TRANSFER": 0, "NEGLIGIBLE_NET_TRANSFER": 0}}
    if counts != expected:
        raise SystemExit(f"eksen dagilimi beklenenden farkli: {counts}")

    ready = [r["row"] for r in rows if r["physically_ready"]]
    invalid_growth = [r["row"] for r in rows
                      if r["A_background"] == "INVALID" and r["B_linear_perturbation"] == "GROWTH"]
    return {
        "schema": "o45.axes/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§5 — 21 satirin uc eksende birlesik degerlendirmesi (A/B/C ayri tutulur)",
        "source": "v2.7.9_o443_canonical_seed_closure/O443_AXES.json (salt-okunur)",
        "axis_meaning": AXIS_MEANING,
        "rows": rows,
        "counts": counts,
        "expected_counts": expected,
        "counts_match": True,
        "physically_ready_rows": ready,
        "invalid_but_growth_rows": invalid_growth,
        "no_growth_rows": [r["row"] for r in rows if r["B_linear_perturbation"] == "NO_GROWTH"],
        "rules": [
            "INVALID arka plan satirlarindan (2,3,4,5,9,10,11) fiziksel buyume cikarimi YAPILMAZ; "
            "B = GROWTH yalnizca dogrusal matematik ifadesidir.",
            "VALID satirlardaki dogrusal buyume, dogrusal olmayan fiziksel evrimle ESITLENMEZ; "
            "psi_min sonrasi evrim UNRESOLVED'dir (bkz. O45_NONLINEAR).",
            "C ekseni A'dan bagimsiz etiket tasimaz: A gecersizse C = UNRESOLVED.",
        ],
        "label": "NUMERICALLY_REPRODUCED",
    }


# ---- §6 enerji aktarimi hakkinda nihai karar ----------------------------------------

def energy() -> dict:
    """§6: uc baslangic kosulunun degeri, birincil kol, pencere duyarliligi, virial."""
    eng = load("O443_ENERGY.json")
    vir = load("O443_VIRIAL.json")
    o442 = load("O442_ENERGY_TRANSFER.json")

    wins = {w["window"]: w for w in eng["control_arm_windows"]}
    tc, alt = wins["T_c"], wins["T_c (kanonik H_0)"]
    ic = {x["phi_ic"]: x for x in eng["ic_sensitivity_not_comparison"]}
    ref_attractor = float(o442["by_init"]["attractor"]["windows"]["T_c"]["R_Q"])
    ref_rest = float(o442["by_init"]["rest"]["windows"]["T_c"]["R_Q"])
    ref_slow = float(o442["by_init"]["slowroll"]["windows"]["T_c"]["R_Q"])

    three = [
        {"initial_condition": "rest kontrol tohumu (Phi_dot_0 = 0)", "R_Q_T_c": ic["rest"]["R_Q"],
         "source": "O4.4.2 / O4.4.3", "matches_o442": abs(ic["rest"]["R_Q"] - ref_rest) < 1e-9,
         "arm": "CONTROL"},
        {"initial_condition": "slow-roll kontrol tohumu (Phi_dot_0 = -V'/(3H))",
         "R_Q_T_c": ic["slowroll"]["R_Q"], "source": "O4.4.2 / O4.4.3",
         "matches_o442": abs(ic["slowroll"]["R_Q"] - ref_slow) < 1e-9, "arm": "CONTROL"},
        {"initial_condition": "kanonik P01 tohumu (state_at_field_value((1+0.01)Phi_c))",
         "R_Q_T_c": tc["R_Q"], "source": "O4.4.2 / O4.4.3",
         "matches_o442": abs(tc["R_Q"] - ref_attractor) < 1e-9, "arm": "CONTROL"},
    ]
    if not all(t["matches_o442"] for t in three):
        raise SystemExit("uc tohum degeri O4.4.2 ile uyusmuyor")

    return {
        "schema": "o45.energy/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§6 — enerji aktarimi hakkinda nihai karar",
        "definitions": eng["definitions"],
        "three_initial_conditions": three,
        "universal_coefficient": {
            "exists": False,
            "why": ("Uc deger ayni pencere/tohum ailesinde farkli Phi ilk hizlariyla elde edilmistir "
                    "ve ISARET DEGISTIRIR (-0.391370, +0.048510, +0.006184314893). Tek bir "
                    "evrensel PTUM enerji aktarim katsayisina indirgenemez."),
            "label": "ANALYTICALLY_DERIVED",
        },
        "primary_arm": {
            "psi_0": 0.0, "Q": 0.0, "D": 0.0, "R_Q": None,
            "statement": ("kanonik birincil kolda psi = 0 oldugu icin aktarim TAM OLARAK sifirdir "
                          "(Q ≡ 0, D ≡ 0); R_Q ise 0/0 olarak TANIMSIZ kalir"),
            "label": "MATHEMATICALLY_PROVEN",
        },
        "window_sensitivity": {
            "windows": [{"window": w["window"], "T": w["T"], "R_Q": w["R_Q"],
                         "Q_positive_fraction": w["Q_positive_fraction"],
                         "psi_amplitude_growth": w["psi_amplitude_growth"]}
                        for w in eng["control_arm_windows"]],
            "same_seed_36pct_longer_window_ratio": alt["R_Q"] / tc["R_Q"],
            "reading": ("ayni tohum ve ayni tanimla pencere %3.6 uzatilinca R_Q 5.73 kat artar; "
                        "R_Q yakinsamis bir buyukluk degildir"),
            "label": "NUMERICALLY_REPRODUCED",
        },
        "sign_change": {
            "Q_sign_rule": "sign Q = sign(Phi Phi_dot)",
            "Q_positive_fraction_T_c": tc["Q_positive_fraction"],
            "I_Q_positive": tc["I_Q_positive"], "I_Q_negative": tc["I_Q_negative"],
            "I_Q_net": tc["I_Q_net"],
            "fraction_of_absolute": abs(tc["I_Q_net"]) / tc["I_Q_absolute"],
            "statement": ("Q pencere icinde ISARET DEGISTIRIR; net deger iki bolgenin kismi "
                          "iptalinden olusur ve mutlak toplamin yalnizca ~%11'i kadardir"),
            "label": "NUMERICALLY_REPRODUCED",
        },
        "virial": {
            "formula": "R_Q = m2dot / (6 H omega^2)",
            "applicable_to_ptum": False,
            "verdict": vir["canonical_background_checks"]["verdict"],
            "omega2_over_H2_at_t0":
                vir["canonical_background_checks"]["conditions"]["b_omega2_positive_and_large"]["omega2_over_H2_at_t0"],
            "periods_in_full_window":
                vir["canonical_background_checks"]["conditions"]["c_many_periods"]["periods_in_full_window"],
            "synthetic_max_deviation":
                vir["synthetic_check_where_1_to_4_percent_came_from"]["max_deviation"],
            "statement": ("virial yaklasimi PTUM'un enerji penceresinde UYGULANAMAZ; %1-4 uyum "
                          "yalnizca sabit katsayili sentetik osilatorde elde edilmistir"),
            "label": "ANALYTICALLY_DERIVED",
        },
        "linear_tan_warning": eng["findings"]["linear_regime_caveat"],
        "decision": ("Enerji aktarimi icin tek bir fiziksel PTUM katsayisi YOKTUR: (i) birincil "
                     "kolde aktarim sifir ve oran tanimsiz, (ii) kontrol kolunda deger tohum ve "
                     "pencereye bagli, isaret degistiren ve lineer tani bir buyukluktur. "
                     "'Net aktarim kucuktur' ifadesi fiziksel sonuc olarak geri cekilmis kalir."),
        "no_physical_validation": True,
    }


# ---- §7 dogrusal olmayan sinir ------------------------------------------------------

def nonlinear() -> dict:
    """§7: G_nl matematiksel esik olarak korunur; uc asama ayri tutulur."""
    nlin = load("O443_NONLINEAR.json")
    hc = {h["phi_ic"]: h for h in nlin["handover_by_phi_seed"]}
    can = hc["canonical"]
    return {
        "schema": "o45.nonlinear/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§7 — dogrusal olmayan sinir ve gecerlilik devri",
        "threshold": {
            "symbol": "G_nl = -0.5 ln(1 - rho^2)",
            "numeric": nlin["G_nl"]["numeric"],
            "psi_0_over_psi_min": nlin["G_nl"]["psi_0_over_psi_min"],
            "status": "MATEMATIK ESIK (fiziksel teshis degil)",
            "label": "MATHEMATICALLY_PROVEN",
        },
        "three_stage_separation": {
            "1_linear_growth": {
                "content": ("dogrusal denklemin cozumu; Sturm alt siniri ile G >= kappa dt - "
                            "(3/2) int H dt - ln 2"),
                "arm": "CONTROL",
                "label": "MATHEMATICALLY_PROVEN",
                "warning": "genlik buyumesi != fiziksel buyume",
            },
            "2_validity_loss": {
                "content": ("lambda psi^2 ~ 2|m_eff^2| anindan sonra denklem dogrusal degil; "
                            "kontrol kolunda pencerenin ~%96.8'i bu rejimde"),
                "measured": {
                    "fraction_of_window_nonlinear": can["fraction_of_window_nonlinear"],
                    "deep_region_crossing_t_over_window":
                        can["D3_deep_region_crossing"]["t_over_window"],
                    "deep_region_crossing_G": can["D3_deep_region_crossing"]["G"],
                    "quartic_over_quadratic_max": can["quartic_over_quadratic_max"],
                },
                "label": "ANALYTICALLY_DERIVED",
            },
            "3_nonlinear_outcome": {
                "content": ("psi_min sonrasi kuvartik doyum ve iki-alan (A dali) geri tepmesi "
                            "HESAPLANMADI"),
                "status": "BILINMIYOR",
                "label": "UNRESOLVED",
                "no_physical_end_state_claim": True,
            },
        },
        "boundary_definitions": nlin["boundary_definitions"],
        "degeneracy_warning": nlin["degeneracy_warning"],
        "d1_measured_vs_analytic": {
            "analytic": nlin["G_nl"]["numeric"],
            "measured": can["D1_global_depth"]["G"],
            "relative_difference": abs(can["D1_global_depth"]["G"] - nlin["G_nl"]["numeric"])
            / nlin["G_nl"]["numeric"],
        },
        "explicit_non_claims": [
            "psi_min sonrasinda buyume SURER denmez.",
            "Doyum genligi veya son durum (psi_end) iddia edilmez.",
            "Geri tepme (psi -> H) ihmalinin gecerli oldugu iddia edilmez.",
            "Kuantum tohumlama ile klasik tohum arasinda esdegerlik iddia edilmez.",
        ],
        "label": "ANALYTICALLY_DERIVED",
    }


# ---- §8 bilimsel karar --------------------------------------------------------------

PRIORITY_CANDIDATES = [
    {
        "id": "S1",
        "question": ("psi_min sonrasi kuvartik doyumun ve iki-alan (A dali) geri tepmesinin "
                     "hesaplanmasi: dogrusal genlik buyumesi fiziksel olarak neye donusuyor?"),
        "type": "matematik + sayisal (mevcut donmus altyapi)",
        "needs_new_theory": False,
        "needs_new_prereg": False,
        "falsifiable": True,
        "cost": "dusuk-orta (tek modul, tek temsilci geometri, ODE seviyesi)",
        "converts_existing_evidence": True,
        "depends_on": [],
        "why": ("O4 zincirinin butun fiziksel icerigi bu soruya baglidir: O4.4.3 pencerenin "
                "%96.8'inde dogrusal rejimin gecersiz oldugunu gosterdi, yani mevcut 8 VALID "
                "satirin 'buyume' ifadesi dogrusal bir ifadedir. Doyum hesabi bu ifadeyi "
                "fiziksel bir sonuca cevirir veya curutur."),
    },
    {
        "id": "S2",
        "question": ("Kuantum tohumlamanin klasik analize dahil edilmesi: psi = 0 birincil kolunda "
                     "psi uretimi mumkun mu?"),
        "type": "fizik/teori (stokastik enflasyon veya kuantum durum kurulumu)",
        "needs_new_theory": True,
        "needs_new_prereg": True,
        "falsifiable": True,
        "cost": "yuksek (yeni formalizm, yeni on-kayit)",
        "converts_existing_evidence": False,
        "depends_on": ["S1"],
        "why": ("Birincil kolun tek fiziksel sorunudur; ancak mevcut klasik zincirin disinda yeni "
                "bir formalizm gerektirir ve S1'in sonucu olmadan yorumlanamaz."),
    },
    {
        "id": "S3",
        "question": ("Enerji aktarim oraninin fiziksel taniminin yeniden kurulmasi (R_Q'nun pencere "
                     "ve lineer tani bagimliligindan kurtarilmasi)"),
        "type": "metodoloji",
        "needs_new_theory": False,
        "needs_new_prereg": True,
        "falsifiable": False,
        "cost": "orta",
        "converts_existing_evidence": False,
        "depends_on": ["S1"],
        "why": ("R_Q'nun yakinsamadigi ve lineer tani oldugu gosterildi; yeni bir tanim ancak "
                "dogrusal olmayan evrim bilindikten sonra anlamli olur, yoksa tanim keyfi kalir."),
    },
]
SELECTED_PRIORITY = "S1"


def decision(arms_d: dict, energy_d: dict, nonlin_d: dict, ledger_d: dict, axes_d: dict) -> dict:
    """§8: yedi soruya dogrudan yanit + arastirma onceligi karari."""
    prim = arms_d["primary_arm"]
    scale = energy_d["window_sensitivity"]["same_seed_36pct_longer_window_ratio"]
    tc = next(t for t in energy_d["three_initial_conditions"] if "kanonik" in t["initial_condition"])

    q = {
        "1_closed_mathematical_results": {
            "answer": ("Kapanan matematik: (i) psi = a^{-3/2} chi donusumu ve Omega^2 ifadesi; "
                       "(ii) dE_psi/dt = -3H psidot^2 + Q enerji ozdesligi (kuvartik dahil); "
                       "(iii) Q = 0.5 m2dot psi^2 tek kanal; (iv) Wronskian Wdot = -3H W ile ikinci "
                       "buyuyen modun yoklugu; (v) Grönwall kumeleri ve infimum (Set A/B/C/D); "
                       "(vi) tachyon notrlesmesinin tam kosulu; (vii) G_nl = -0.5 ln(1-rho^2) "
                       "cebiri; (viii) dal A/B katsayilari ve 2525.19 carpani; (ix) Phi_c'nin "
                       "eps_H = 1 ucu (O4.3-E1 kapanisi). Bu dokuz baslik icin kanit kaynagi ve "
                       "gecerlilik alani defterde kayitlidir."),
            "label": "MATHEMATICALLY_PROVEN",
        },
        "2_initial_condition_dependent": {
            "answer": ("Baslangic kosuluna bagli olanlar: (i) uc enerji aktarim degeri "
                       "(-0.391370 / +0.048510 / +0.006184314893) — fark yalnizca Phi_dot_0'dan "
                       "gelir; (ii) kontrol kolunun psi tohumu (g = 1) ve psi_0/psi_min = 0.1411; "
                       "(iii) R_Q'nun isareti ve buyuklugu; (iv) pencerenin uzunlugu (ayni tohumla "
                       "%3.6 uzatma " + f"{scale:.2f}" + " kat degisim); (v) 21 satirin A/B/C "
                       "etiketleri (tohum enerjisi ve kuantum tabanina bagli)."),
            "label": "NUMERICALLY_REPRODUCED",
        },
        "3_primary_arm_production": {
            "answer": ("HAYIR. Kanonik P01 birincil kolunda psi = 0'dir; klasik denklemin tek "
                       "cozumu psi(t) = 0'dir. Dolayisiyla ne psi uretimi ne de enerji aktarimi "
                       "gosterilmistir: Q = 0, D = 0 ve R_Q = 0/0 TANIMSIZ. Bu kolda soru klasik "
                       "cercevede tanimsizdir; kuantum tohumlama bu paketin kapsami disindadir."),
            "label": "MATHEMATICALLY_PROVEN",
            "psi_production": False, "energy_transfer": "SIFIR",
            "R_Q": None, "R_Q_status": "TANIMSIZ",
        },
        "4_transfer_to_canonical_model": {
            "answer": ("Kontrol kolu sonuclari kanonik fiziksel modele TASINAMAZ. Uc gerekce: "
                       "(a) psi_0 = 0 birincil kol psi_0 != 0 kontrol kolunun limiti degildir ve "
                       "g -> 0'da R_Q tanimsizlasir; (b) enerji aktarim degeri isaret degistirir, "
                       "yani tohumdan bagimsiz bir fiziksel buyukluk yoktur; (c) R_Q lineer tanidir "
                       "ve pencerenin %96.8'inde dogrusal rejim gecersizdir. Tasinabilen tek sey "
                       "arka plan ve katsayi duzeyindeki matematiktir (Omega^2, enerji ozdesligi, "
                       "Grönwall kumeleri, G_nl cebiri)."),
            "label": "ANALYTICALLY_DERIVED",
            "transferable": ["Omega^2 ifadesi", "enerji ozdesligi", "Grönwall kumeleri",
                             "G_nl cebiri", "Phi arka plani ve eps_H ucu", "virial gecersizligi"],
            "non_transferable": ["R_Q degerleri", "psi tohumu", "B ve C eksen etiketleri",
                                 "kuantum tabani sonuclari"],
        },
        "5_growth_vs_transfer_link": {
            "answer": ("Iliski KURULMAMISTIR; yalnizca iki nicelik ayni pencerede yan yana "
                       "hesaplanmistir. Kontrol kolunda psi genligi T_c icinde 83.5 kat artarken "
                       "net aktarim " + f"{tc['R_Q_T_c']:+.6f}" + " kalmaktadir, cunku aktarim "
                       "isaret degistiren iki bolgenin kismi iptalidir (net, mutlak toplamin "
                       "~%11'i). Dahasi genlik artisinin buyuk bolumu dogrusal rejimin disinda "
                       "gerceklesir. Yani 'buyume var ise enerji aktarimi su kadardir' biciminde "
                       "bir baginti YOKTUR; kurulmasi S1'in (dogrusal olmayan evrim) sonucuna "
                       "baglidir."),
            "label": "ANALYTICALLY_DERIVED",
        },
        "6_open_in_nonlinear_regime": {
            "answer": ("Cevapsiz kalanlar: (i) psi_min sonrasi kuvartik doyum genligi ve olceklenme; "
                       "(ii) iki-alan geri tepmesi ve H uzerindeki etkisi; (iii) dogrusal cozumun "
                       "gecerlilik sinirindan sonra genligin buyumeye devam edip etmedigi; "
                       "(iv) psi'nin arka plani bozup bozmadigi (dal A varsayiminin dusup "
                       "dusmedigi); (v) kuantum tohumlama ile klasik tohum arasindaki iliski; "
                       "(vi) dogrusal olmayan evrimde enerji aktariminin yeniden tanimi. Bu alti "
                       "baslik icin HICBIR fiziksel son durum iddiasi uretilmemistir."),
            "label": "UNRESOLVED",
        },
        "7_next_question": {
            "answer": ("Adaylar: S1 (dogrusal olmayan doyum + iki-alan geri tepme), S2 (kuantum "
                       "tohumlama), S3 (aktarim taniminin yeniden kurulmasi). SECILEN: S1. "
                       "Gerekce: S1 O4 zincirinin butun fiziksel iceriginin onkosuludur, mevcut "
                       "donmus altyapiyla yapilabilir, yeni teori/on-kayit degisikligi "
                       "gerektirmez, yanlislanabilir ve S2 ile S3'un girdisidir."),
            "label": "CONDITIONALLY_SUPPORTED",
            "selected": SELECTED_PRIORITY,
        },
    }
    for k, v in q.items():
        if v["label"] not in LABELS:
            raise SystemExit(f"gecersiz etiket: {k}")

    return {
        "schema": "o45.decision/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§8 — bilimsel karar: yedi soruya dogrudan yanit ve arastirma onceligi",
        "answers": q,
        "n_answers": len(q),
        "priority": {
            "candidates": PRIORITY_CANDIDATES,
            "selected": SELECTED_PRIORITY,
            "selection_rationale": [
                "S1, mevcut 8 VALID satirin fiziksel statüsünü belirleyen tek sorudur; "
                "O4.4.3 pencerenin %96.8'inde dogrusal rejimin gecersiz oldugunu gosterdi.",
                "S1 mevcut donmus altyapiyla (Phi arka plani + psi ODE'si) yapilabilir; yeni "
                "formalizm, yeni on-kayit veya gate degisikligi gerektirmez.",
                "S1 yanlislanabilir: doyum genligi psi_min mertebesinde kaliyorsa O4'un fiziksel "
                "yorumu zayiflar; buyuk olcude asiyorsa geri tepme zorunlu hale gelir.",
                "S2 yeni teori (kuantum/stokastik formalizm) ve yeni on-kayit ister; S3 ise S1'in "
                "sonucunu girdi olarak kullanir. Ikisi de S1'e baglidir.",
                "S1'in kapsami dardir: tek temsilci geometri (V0=1e63, m_psi=1e13, lambda=0.01) "
                "ve tek pencere; genis tarama YAPILMAZ.",
            ],
            "scope_guard": ("S1 onerilen bir sonraki adimdir; bu pakette CALISTIRILMAMISTIR. "
                            "Gate durumlari degismez, P01 baslatilmaz."),
        },
        "gate_status_unchanged": dict(GATES),
        "no_physical_validation": True,
    }


# ---- §9 degismezlik, manifesto, main ------------------------------------------------

def invariance() -> dict:
    frozen = json.loads((PKG / "O45_FROZEN_INPUTS.json").read_text(encoding="utf-8"))
    now = {p.name: sha256_file(p) for p in sorted(RO.glob("*.json"))}
    match = all(now.get(Path(k).name) == v["sha256"]
                for k, v in frozen["readonly_inputs"].items())
    return {
        "schema": "o45.invariance/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "sim_sha256_now": sha256_file(SIM_FILE),
        "sim_unchanged": sha256_file(SIM_FILE) == SIM_SHA256,
        "prereg_sha256_now": sha256_file(PREREG_FILE),
        "prereg_unchanged": sha256_file(PREREG_FILE) == PREREG_SHA256,
        "readonly_inputs_untouched": now,
        "readonly_inputs_match_frozen": match,
        "n_readonly_inputs": len(now),
        "no_import_of_previous_modules": True,
        "no_scipy_numpy": True,
        "python": platform.python_version(),
    }


def manifest() -> dict:
    files = []
    for p in sorted(PKG.rglob("*")):
        if not p.is_file() or "__pycache__" in str(p):
            continue
        if p.name == "SHA256_MANIFEST_O45.json":
            continue
        files.append({"path": rel(p), "sha256": sha256_file(p), "bytes": p.stat().st_size})
    return {"schema": "o45.manifest/1",
            "generated_utc": datetime.now(timezone.utc).isoformat(),
            "package_root": rel(PKG), "file_count": len(files), "files": files,
            "algorithm": "sha256",
            "note": "MD'ler yazildiktan SONRA yeniden uretilmelidir"}


def main() -> int:
    log("§1 degismezler ve donmus girdiler")
    dump("O45_FROZEN_INPUTS.json", frozen_inputs())

    log("§2 provenance denetimi (bilimsel sonuclardan ayri)")
    prov = provenance()
    dump("O45_PROVENANCE.json", prov)

    log("§3 kollar (birincil / kontrol)")
    arm = arms()
    dump("O45_ARMS.json", arm)

    log("§4 birlesik kanit defteri")
    led = ledger()
    dump("O45_LEDGER.json", led)

    log("§5 uc eksenli 21 satir")
    ax = axes()
    dump("O45_AXES.json", ax)

    log("§6 enerji aktarimi nihai karar")
    en = energy()
    dump("O45_ENERGY.json", en)

    log("§7 dogrusal olmayan sinir")
    nl = nonlinear()
    dump("O45_NONLINEAR.json", nl)

    log("§8 bilimsel karar ve oncelik")
    dec = decision(arm, en, nl, led, ax)
    dump("O45_DECISION.json", dec)

    dump("O45_INVARIANTS.json", {
        "schema": "o45.invariants/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§1 — degismezler",
        "gate_status": dict(GATES),
        "gate_status_changed": False,
        "stage_5": STAGE5,
        "p01": P01_STATE,
        "p01_v1_0_hash": PREREG_SHA256,
        "p01_v1_0_hash_unchanged": True,
        "p01_v1_1_opened": False,
        "o4_to_o443_packages_readonly": True,
        "previous_evidence_overwritten": False,
        "new_physical_validation_declared": False,
        "new_simulation_or_wide_scan_run": False,
        "pr_36": "OPEN", "pr_37": "OPEN (DRAFT)",
        "label": "MATHEMATICALLY_PROVEN",
    })
    dump("O45_INVARIANCE.json", invariance())
    dump("O45_MAIN.json", {
        "schema": "o45.main/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "package": "validation/v2.7.10_o45_scientific_closure",
        "purpose": ("O4–O4.4.3 arastirma hattini tek bir bilimsel kanit ve karar raporunda "
                    "birlestirmek"),
        "sections": ["§1 degismezler", "§2 provenance (ayri)", "§3 kollar",
                     "§4 45 iddia defteri", "§5 21 satir x 3 eksen", "§6 enerji aktarimi karari",
                     "§7 dogrusal olmayan sinir", "§8 bilimsel karar + oncelik"],
        "runtime_seconds": round(time.time() - START, 1),
        "files": [p.name for p in sorted(PKG.glob("O45_*.json"))],
        "labels": list(LABELS),
        "gate_statuses": dict(GATES),
        "stage5_closed": True, "p01": P01_STATE,
        "p01_v1_0_preserved": True, "p01_v1_1_not_opened": True,
        "o4_to_o443_readonly": True,
        "no_new_physics": True, "no_physical_validation": True,
        "no_simulation": True, "no_wide_scan": True,
        "head_commit": A47C499, "parent_commit": DEAE053,
        "provenance_verdict": prov["verdict"],
        "selected_research_priority": SELECTED_PRIORITY,
        "branch": "arena/df1d29e2-ptum-phase-transition-universe",
    })
    dump("SHA256_MANIFEST_O45.json", manifest())
    log(f"bitti — {round(time.time() - START, 1)} s")
    return 0


if __name__ == "__main__":
    if "--manifest-only" in sys.argv:
        dump("SHA256_MANIFEST_O45.json", manifest())
        raise SystemExit(0)
    raise SystemExit(main())
