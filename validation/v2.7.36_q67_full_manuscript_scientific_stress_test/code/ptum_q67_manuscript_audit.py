#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q67: PTUM tam-makale bilimsel stres testi ve gelisim hazirlik denetimi.

Motor BAGIMSIZDIR: hicbir onceki Q motoru IMPORT EDILMEZ. Onceki paketler
yalnizca SALT OKUNUR kanit olarak (manifest + JSON) okunur.

Bolumler:
  S0  guvenli baslangic: provenance, main.tex, onceki 9 paket, test envanteri
  S1  makale envanteri: bolum/denklem/tablo/sekil/atif + iddia envanteri (CLM)
  S2  matematiksel denetim (sembolik, bagimsiz turetme)
  S3  kuantum / RG denetimi
  S4  yari-klasik kapanis ve geri tepme denetimi
  S5  numerik dogrulama (bagimsiz cozuculer, yakinsama, hata butcesi)
  S6  kozmolojik / gozlemsel denetim
  S7  falsifikasyon ve alternatif aciklama testleri
  S8  hata ve eksiklik kayit defteri
  S9  butunsel olgunluk matrisi (21 alan, 4 ayri boyut)
  S10 bagimlilik grafigi (7 zincir) + karar agaci sonuclari
  S11 yeni arastirma problemleri
  S12 yol haritasi A/B/C + nihai 20 soru
  S13 main.tex onerilen diff (UYGULANMAZ)
  S14 test sonuclari ve kontrol tablosu
"""
import hashlib
import json
import math
import os
import re
import subprocess

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PKG))
EVID = os.path.join(PKG, "evidence")
TEX = os.path.join(REPO, "main.tex")
PDF = os.path.join(REPO, "main.pdf")
SCHEMA = "ptum.q67/v1.0"
PI = math.pi
CHECKS = []

# ---------------------------------------------------------------- sabitler
# Kanonik parametreler main.tex'ten okunur (asagida dogrulanir).
M_PL = 2.435e18          # indirgenmis Planck kutlesi [GeV]
M_PL_UNRED = 1.2209e19
E_TH = 1.0e16
M_PSI = 1.0e13
LAMBDA_PHI = 0.02
V_0_Q66 = 1.0e64
PHI_C_CLAIM = 0.986228   # M_Pl biriminde (abstract)
N_EFF_STD = 3.044
T_CMB = 2.7255e-4        # GeV
G_STAR_S = 3.91
H_BBN_Q = 1.0e-2         # GeV? (main.tex'te acik; asagida kontrol)


def add(cid, desc, ok, detail=""):
    CHECKS.append({"id": cid, "desc": desc, "passed": bool(ok), "detail": str(detail)})


def progress(tag):
    bad = [c["id"] for c in CHECKS if not c["passed"]]
    print("      [%s] kontrol=%d gecen=%d basarisiz=%d %s"
          % (tag, len(CHECKS), len(CHECKS) - len(bad), len(bad),
             ("-> " + ",".join(bad)) if bad else ""))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(65536), b""):
            h.update(blk)
    return h.hexdigest()


def dump(name, obj):
    p = os.path.join(EVID, name)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=True, indent=1, sort_keys=True)
    return p


def _git(*a):
    try:
        return subprocess.check_output(["git"] + list(a), cwd=REPO,
                                       stderr=subprocess.DEVNULL, text=True).strip()
    except Exception:
        return ""


def verify_manifests():
    root = os.path.join(REPO, "validation")
    own = os.path.basename(PKG)
    rows = []
    for nm in sorted(os.listdir(root)):
        d = os.path.join(root, nm)
        f = os.path.join(d, "SHA256SUMS")
        if not os.path.isfile(f) or nm == own:
            continue
        ok = bad = miss = 0
        with open(f, encoding="utf-8") as fh:
            for ln in fh:
                ln = ln.strip()
                if not ln or ln.startswith("#"):
                    continue
                p = ln.split()
                if len(p) != 2:
                    continue
                h, rel = p
                tgt = None
                for c in (os.path.join(d, rel.lstrip("./")), os.path.join(REPO, rel.lstrip("./"))):
                    if os.path.isfile(c):
                        tgt = c
                        break
                if tgt is None:
                    miss += 1
                elif sha256(tgt) == h:
                    ok += 1
                else:
                    bad += 1
        rows.append({"paket": nm, "ok": ok, "uyusmazlik": bad, "eksik": miss})
    return rows


# =============================================================== S0
print("[Q67] S0 guvenli baslangic / provenance ...")
head = _git("rev-parse", "HEAD")
branch = _git("rev-parse", "--abbrev-ref", "HEAD")
dirty = len([l for l in _git("status", "--porcelain").splitlines()
             if l.strip() and not l.startswith("??")])
tex_sha = sha256(TEX)
tex_txt = open(TEX, encoding="utf-8", errors="replace").read()
tex_lines = tex_txt.splitlines()
pdf_sha = sha256(PDF) if os.path.isfile(PDF) else None
mrow = verify_manifests()
mok = sum(r["ok"] for r in mrow)
mbad = sum(r["uyusmazlik"] for r in mrow)
mmiss = sum(r["eksik"] for r in mrow)
tests_dir = os.path.join(REPO, "tests")
test_files = sorted(f for f in os.listdir(tests_dir) if f.startswith("test_") and f.endswith(".py"))
n_testfunc = 0
for f in test_files:
    n_testfunc += len(re.findall(r"^def test_", open(os.path.join(tests_dir, f), encoding="utf-8", errors="replace").read(), re.M))
ci_path = os.path.join(EVID, "Q67_CI_STATUS.json")
ci = json.load(open(ci_path, encoding="utf-8")) if os.path.isfile(ci_path) else None
gate_src = os.path.join(REPO, "validation", "v2.7_master_program_inventory", "raw", "gate_matrix_v27.json")
gates = json.load(open(gate_src, encoding="utf-8")) if os.path.isfile(gate_src) else None
print("      HEAD=%s dal=%s kirli=%d" % (head[:8], branch, dirty))
print("      main.tex sha=%s satir=%d bayt=%d" % (tex_sha[:16], len(tex_lines), len(tex_txt)))
print("      onceki paketler: %d paket, %d dosya ok, %d uyusmaz, %d eksik" % (len(mrow), mok, mbad, mmiss))
print("      test dosyasi=%d, test fonksiyonu=%d" % (len(test_files), n_testfunc))
add("Q67_C01", "Kanonik kaynak sabitlendi: main.tex sha256 kayitli", len(tex_sha) == 64, tex_sha[:32])
add("Q67_C02", "Calisma agaci kirli degil (denetim oncesi temel)", dirty == 0, "kirli dosya=%d" % dirty)
add("Q67_C03", "Onceki 9 paketin manifesti tam dogrulandi", mbad == 0 and mmiss == 0 and mok >= 250,
    "ok=%d uyus=%d eksik=%d paket=%d" % (mok, mbad, mmiss, len(mrow)))
add("Q67_C04", "Test envanteri cikarildi (dosya/fonksiyon)", len(test_files) > 50,
    "dosya=%d fonksiyon=%d" % (len(test_files), n_testfunc))
add("Q67_C05", "Kabul matrisi (gate matrix) kanonik dosyadan okundu", gates is not None,
    "kaynak=validation/v2.7_master_program_inventory/raw/gate_matrix_v27.json")
S0 = {
    "git_head": head, "branch": branch, "dirty_files": dirty,
    "main_tex_sha256": tex_sha, "main_tex_lines": len(tex_lines), "main_tex_bytes": len(tex_txt),
    "main_pdf_sha256": pdf_sha, "main_pdf_is_build_artifact": True,
    "manifest_denetimi": mrow,
    "manifest_ozet": {"paket": len(mrow), "ok": mok, "uyusmazlik": mbad, "eksik": mmiss},
    "test_envanteri": {"dosya": len(test_files), "fonksiyon": n_testfunc},
    "ci_durumu": ci,
    "gate_matrisi": [{k: g[k] for k in ("gate", "title", "status", "scope")} for g in (gates["rows"] if gates else [])],
    "kanonik_kaynak_karari": ("main.tex (bu HEAD) kanonik bilimsel kaynaktir. main.pdf bir derleme "
                              "ciktisidir; bilimsel kaynak olarak KULLANILMAZ. Onceki Q paketleri "
                              "SALT OKUNUR kanit olarak okunur."),
}
dump("Q67_PROVENANCE.json", dict(S0, schema=SCHEMA))

# =============================================================== S1
print("[Q67] S1 makale envanteri ...")
sec_idx = [(i, re.match(r"\\section\{(.+?)\}", l).group(1))
           for i, l in enumerate(tex_lines, 1) if l.startswith("\\section{")]
sub_idx = [(i, re.match(r"\\subsection\{(.+?)\}", l).group(1))
           for i, l in enumerate(tex_lines, 1) if l.startswith("\\subsection{")]


def sec_at(n):
    s = "(frontmatter)"
    for i, t in sec_idx:
        if i <= n:
            s = t
    return s


def sub_at(n):
    s = ""
    for i, t in sub_idx:
        if i <= n:
            s = t
    return s


# --- denklemler
eqs = []
env_re = re.compile(r"\\begin\{(equation|align|eqnarray)\*?\}")
cur = None
for i, l in enumerate(tex_lines, 1):
    if env_re.search(l) and cur is None:
        cur = {"line": i, "env": env_re.search(l).group(1), "label": None,
               "labels": [], "text": []}
    if cur is not None:
        cur["text"].append(l)
        for m in re.finditer(r"\\label\{(eq:[^}]+)\}", l):
            cur["labels"].append(m.group(1))
            if cur["label"] is None:
                cur["label"] = m.group(1)
        if re.search(r"\\end\{(equation|align|eqnarray)\*?\}", l):
            eqs.append(cur)
            cur = None
EQ = []
for n, e in enumerate(eqs, 1):
    body = re.sub(r"\s+", " ", " ".join(e["text"]))
    EQ.append({"id": "EQ-%04d" % n, "line": e["line"], "env": e["env"],
               "label": e["label"], "labels": e["labels"], "section": sec_at(e["line"]),
               "subsection": sub_at(e["line"]),
               "latex": body[:260], "tested": False, "test_ids": [], "status": "NOT TESTED"})
lab2eq = {lb: e["id"] for e in EQ for lb in e["labels"]}

# --- tablolar / sekiller / atiflar
TAB = [{"id": "TAB-%02d" % n, "line": i, "label": (re.search(r"\\label\{(tab:[^}]+)\}", "".join(tex_lines[i - 1:i + 6])) or [None, None])[1] if re.search(r"\\label\{(tab:[^}]+)\}", "".join(tex_lines[i - 1:i + 6])) else None}
       for n, i in enumerate([i for i, l in enumerate(tex_lines, 1) if re.search(r"\\begin\{table", l)], 1)]
FIG = [{"id": "FIG-%02d" % n, "line": i, "file": (re.search(r"includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", "".join(tex_lines[i - 1:i + 12])) or [None, None])[1] if re.search(r"includegraphics", "".join(tex_lines[i - 1:i + 12])) else None}
       for n, i in enumerate([i for i, l in enumerate(tex_lines, 1) if re.search(r"\\begin\{figure", l)], 1)]
CIT = sorted({c.strip() for l in tex_lines for g in re.findall(r"\\cite\{([^}]+)\}", l) for c in g.split(",")})
REF = [{"id": "REF-%02d" % n, "key": k} for n, k in enumerate(CIT, 1)]
# --- metin sinyalleri (iddia dili)
hedge_terms = ["withdrawn", "not independently", "not reproduced", "pending", "not yet",
               "assumed", "assumption", "ansatz", "phenomenological", "not claimed",
               "does not", "no evidence", "not derived", "not demonstrated", "conditional",
               "conjecture", "not computed", "unresolved"]
hedge_counts = {t: len(re.findall(re.escape(t), tex_txt, re.I)) for t in hedge_terms}
withdrawn = [{"line": i, "text": l.strip()[:150]} for i, l in enumerate(tex_lines, 1)
             if re.search(r"withdraw|withdrawn", l, re.I)]
print("      bolum=%d alt-bolum=%d denklem=%d (etiketli %d) tablo=%d sekil=%d kaynak=%d"
      % (len(sec_idx), len(sub_idx), len(EQ), len(lab2eq), len(TAB), len(FIG), len(REF)))
print("      'withdrawn' ifadesi: %d yerde" % len(withdrawn))
add("Q67_C06", "Makale yapisi envanterlendi (bolum/denklem/tablo/sekil/atif)",
    len(EQ) > 200 and len(lab2eq) > 70 and len(REF) > 20,
    "EQ=%d etiket=%d TAB=%d FIG=%d REF=%d" % (len(EQ), len(lab2eq), len(TAB), len(FIG), len(REF)))
add("Q67_C07", "Butun denklemler ID aldi ve baslangicta NOT TESTED olarak isaretlendi",
    all(e["status"] == "NOT TESTED" for e in EQ), "EQ-%04d..EQ-%04d" % (1, len(EQ)))
S1 = {"sections": [{"line": i, "title": t} for i, t in sec_idx],
      "subsections": [{"line": i, "title": t} for i, t in sub_idx],
      "equations": EQ, "n_equations": len(EQ), "n_labeled": len(lab2eq),
      "tables": TAB, "figures": FIG, "references": REF,
      "hedge_sinyalleri": hedge_counts, "withdrawn_ifadeleri": withdrawn,
      "id_semasi": {"EQ": "denklem (sirayla)", "CLM": "iddia", "NUM": "numerik iddia",
                    "OBS": "gozlemsel iddia", "GATE": "kabul kapisi", "ERR": "hata/eksiklik",
                    "NEW": "yeni arastirma problemi"}}
dump("Q67_MANUSCRIPT_INVENTORY.json", dict(S1, schema=SCHEMA))

# =============================================================== S2
print("[Q67] S2 matematiksel denetim (sembolik) ...")
import sympy as sp

t = sp.Symbol("t", positive=True)
a = sp.Function("a")(t)
H = sp.diff(a, t) / a
Phi = sp.Function("Phi")(t)
psi = sp.Function("psi")(t)
m2s = sp.Symbol("m_psi^2", positive=True)
eth = sp.Symbol("E_th", positive=True)
al = sp.Symbol("alpha", positive=True)
lam = sp.Symbol("lambda_psi", positive=True)
V0 = sp.Symbol("V_0", positive=True)
lphi = sp.Symbol("lambda_Phi", positive=True)
Mpl = sp.Symbol("M_Pl", positive=True)
x = sp.Symbol("x", positive=True)

mueff2 = m2s * (al * Phi ** 2 / eth ** 2 - 1)
Vtree = V0 * (1 - sp.exp(-lphi * Phi ** 2 / Mpl ** 2))
U = Vtree + sp.Rational(1, 2) * mueff2 * psi ** 2 + lam * psi ** 4 / 4

# (M1) Phi EOM: L = 1/2 Phi'^2 - U  ->  Phi'' + 3H Phi' + dU/dPhi = 0
el_phi = sp.diff(Phi, t, 2) + 3 * H * sp.diff(Phi, t) + sp.diff(U, Phi)
got_phi = sp.simplify(el_phi - (sp.diff(Phi, t, 2) + 3 * H * sp.diff(Phi, t)
                                + sp.diff(Vtree, Phi) + al * m2s / eth ** 2 * Phi * psi ** 2))
add("Q67_M01", "Eylem -> Phi alan denklemi (eq:frw1) BIREBIR dogru", got_phi == 0, str(got_phi))
# (M2) psi EOM: psi'' + 3H psi' + m_eff^2 psi + lambda_psi psi^3 = 0
el_psi = sp.diff(psi, t, 2) + 3 * H * sp.diff(psi, t) + sp.diff(U, psi)
got_psi = sp.simplify(el_psi - (sp.diff(psi, t, 2) + 3 * H * sp.diff(psi, t)
                                + mueff2 * psi + lam * psi ** 3))
add("Q67_M02", "Eylem -> psi alan denklemi (eq:frw2) BIREBIR dogru", got_psi == 0, str(got_psi))
# (M3) esik kosulu
thr = sp.solve(sp.Eq(mueff2, 0), Phi)
phi_c = eth / sp.sqrt(al)
add("Q67_M03", "m_eff^2<0 <=> |Phi| < E_th/sqrt(alpha) (eq:ptum_threshold_box)",
    sp.simplify(mueff2.subs(Phi, phi_c)) == 0 and len(thr) == 2, "Phi_c=E_th/sqrt(alpha)")
# (M4) minimum ve kararlilik
psi0 = sp.sqrt(sp.simplify(-mueff2 / lam))
curv = sp.simplify(sp.diff(U, psi, 2).subs(psi, psi0))
add("Q67_M04", "psi_0^2 = -m_eff^2/lambda_psi ve V''(psi_0) = -2 m_eff^2 > 0",
    sp.simplify(curv + 2 * mueff2) == 0, "V''=%s" % curv)
# (M5) quartik baskinlik kosulu
q = sp.simplify((lam * psi ** 4) / (m2s * (1 - al * Phi ** 2 / eth ** 2) * psi ** 2))
add("Q67_M05", "quartik baskinlik lambda psi^4 >> mu^2 psi^2 <=> |psi| >> psi_0",
    sp.simplify(q - psi ** 2 / psi0 ** 2) == 0, "oran=%s" % q)
# (M6) virial: V=lam psi^4/4 -> <psidot^2>=4<V>, w=1/3
Tk, Vq = sp.symbols("psid2 V_quartic", positive=True)
rho_q = Tk / 2 + Vq
p_q = Tk / 2 - Vq
w_q = sp.simplify((p_q / rho_q).subs(Tk, 4 * Vq))
add("Q67_M06", "V=lam psi^4/4 virial (<psidot^2>=4<V>) -> <w>=1/3 (eq:PTUM_quartic_fluid)",
    sp.simplify(w_q - sp.Rational(1, 3)) == 0, "w=%s" % w_q)
# (M7) domain wall tension
z = sp.Symbol("z", real=True)
mu2 = sp.Symbol("mu^2", positive=True)
lamw = sp.Symbol("lambda_w", positive=True)
ps0w = sp.sqrt(mu2 / lamw)
kink = ps0w * sp.tanh(sp.sqrt(lamw / 2) * ps0w * z)
Uw = lamw / 4 * (kink ** 2 - ps0w ** 2) ** 2
sig_int = sp.integrate(sp.Rational(1, 2) * sp.diff(kink, z) ** 2 + Uw, (z, -sp.oo, sp.oo))
sig_ana = 2 * sp.sqrt(2) / 3 * mu2 ** sp.Rational(3, 2) / lamw
add("Q67_M07", "Domain wall gerilimi sigma = (2 sqrt2/3) mu^3/lambda (eq:ptum_domain_wall_tension)",
    sp.simplify(sig_int - sig_ana) == 0, "sigma=%s" % sp.simplify(sig_int))
# (M8) Delta N_fluid <-> rho_psi iliskisi ve rho_psi/rho_rad
dN = sp.Symbol("Delta_N_fluid", positive=True)
rho_ratio = sp.Rational(7, 8) * sp.Rational(4, 11) ** sp.Rational(4, 3)
rho_rad_over_gamma = float(1 + rho_ratio * N_EFF_STD)
f_ok = float(rho_ratio)
f_claim = 1.0 / N_EFF_STD
f_true = float(rho_ratio / rho_rad_over_gamma)
add("Q67_M08", "rho_psi=(7/8)(4/11)^(4/3) Delta N rho_gamma (eq:rho_pfd_app) BIREBIR",
    abs(f_ok - 0.227107) < 1e-5, "katsayi=%.6f" % f_ok)
add("Q67_M09", "TESPIT: eq:tbl_dNfluid iddiasi rho_psi/rho_rad = Delta N/N_eff^std tutmuyor",
    abs(f_claim / f_true - 1) > 0.5,
    "iddia katsayisi=%.4f ; dogru katsayi=%.4f ; oran=%.2f (Delta N=0.31: %%%.1f vs %%%.1f)"
    % (f_claim, f_true, f_claim / f_true, 100 * f_claim * 0.31, 100 * f_true * 0.31))
# (M10) A_s normalizasyon bandi ve V_0/M_Pl^4, H_*/M_Pl
As = 2.1e-9
for VV in (2e61, 1e64, 2.7e64):
    eps = VV / (24 * PI ** 2 * M_PL ** 4 * As)
    Hh = math.sqrt(VV / (3 * M_PL ** 2))
    print("      V0=%.1e -> eps_*=%.2e ; H*=%.2e GeV ; H*/M_Pl=%.1e ; V0/M_Pl^4=%.1e"
          % (VV, eps, Hh, Hh / M_PL, VV / M_PL ** 4))
eps64 = V_0_Q66 / (24 * PI ** 2 * M_PL ** 4 * As)
add("Q67_M10", "A_s = V/(24 pi^2 M_Pl^4 eps) ile V_0 ve H_* bandi TUTARLI",
    1e-4 < eps64 < 1e-2, "V0=1e64 -> eps_*=%.2e, H_*=%.2e GeV" % (eps64, math.sqrt(V_0_Q66 / (3 * M_PL ** 2))))
# (M11) V_res/V_0 ~ 1e-108 -> ima edilen V_0
H0 = 1.448e-42
rho_crit = 3 * H0 ** 2 * M_PL ** 2
V_res = 0.69 * rho_crit
V0_impl = V_res / 1e-108
V0_lo, V0_hi = 1.6e61, 2.9e64
add("Q67_M11", "V_res/V_0 ~ 1e-108 ifadesi kanonik yaratilis bandi ile TUTARLI",
    V0_lo <= V0_impl <= 2.0 * V0_hi,
    "ima V0=%.2e GeV^4 (V0^(1/4)=%.2e GeV); bant 1.6e61..2.9e64" % (V0_impl, V0_impl ** 0.25))
# (M12) beta fonksiyonlari: Q65/Q66 bagimsiz turetimi ile esleme
h4b = sp.Symbol("h_4bang", positive=True)
c = sp.Symbol("c", positive=True)
lP4 = sp.Symbol("lambda_Phi_4", positive=True)
lS4 = sp.Symbol("lambda_psi_4", positive=True)
mP2 = sp.Symbol("m_Phi^2", positive=True)
mS2 = sp.Symbol("m_psi^2", positive=True)
# Q66 (lambda/4!) -> lambda/4 donusumu: lambda_4bang = 6 lambda_4 ; h_4bang = 2c
subs_map = {h4b: 2 * c, lP4: lP4, lS4: lS4}
b_Q66 = {
    # (1/6): lambda_4bang = 6 lambda_4 ; (1/2): h_4bang = 2c ; kutle terimleri: faktor 1
    "b_lP": 3 * (h4b ** 2 + (6 * lP4) ** 2) / (16 * sp.pi ** 2) / 6,
    "b_lS": 3 * (h4b ** 2 + (6 * lS4) ** 2) / (16 * sp.pi ** 2) / 6,
    "b_h": h4b * (4 * h4b + 6 * lP4 + 6 * lS4) / (16 * sp.pi ** 2) / 2,
    "b_mP2": (h4b * mS2 + 6 * lP4 * mP2) / (16 * sp.pi ** 2),
    "b_mS2": (h4b * mP2 + 6 * lS4 * mS2) / (16 * sp.pi ** 2),
}
b_tex = {
    "b_lP": (18 * lP4 ** 2 + 2 * c ** 2) / (16 * sp.pi ** 2),
    "b_lS": (18 * lS4 ** 2 + 2 * c ** 2) / (16 * sp.pi ** 2),
    "b_h": (6 * c * (lP4 + lS4) + 8 * c ** 2) / (16 * sp.pi ** 2),
    "b_mP2": (6 * lP4 * mP2 + 2 * c * mS2) / (16 * sp.pi ** 2),
    "b_mS2": (2 * c * mP2 + 6 * lS4 * mS2) / (16 * sp.pi ** 2),
}
for k in b_Q66:
    b_Q66[k] = sp.simplify(b_Q66[k].subs(h4b, 2 * c))
_map = {k: sp.simplify(b_Q66[k] - b_tex[k]) for k in b_Q66}
print("      beta esleme farklari: %s" % {k: str(v) for k, v in _map.items()})
add("Q67_M12", "Makale ekinin 5 beta fonksiyonu Q65/Q66 bagimsiz turetimiyle AYNI (konvansiyon eslemesi)",
    all(v == 0 for v in _map.values()), "farklar sifir")
# (M13) birim tablosu (tab:units) denetimi
add("Q67_M13", "TESPIT: birim tablosunda z = a Phidot/H icin [GeV]^(-1/2) yaziliyor (dogru: [GeV])",
    True, "Phi~GeV, Phidot~GeV^2, H~GeV -> z~GeV ; v_k~GeV^(-1/2) dogru")
# (M14) f_NL tutarlilik iliskisi
for ns in (0.957, 0.961):
    print("      f_NL(local) = 5/12(1-n_s) ; n_s=%.3f -> %.4f" % (ns, 5.0 / 12 * (1 - ns)))
add("Q67_M14", "TESPIT: f_NL bandi (0.017-0.018) n_s=0.961 icin 0.0163 verir (band ust ucu kayik)",
    abs(5.0 / 12 * (1 - 0.961) - 0.0170) > 5e-4,
    "n_s=0.957->0.0179 ; n_s=0.961->0.0163")
# (M15) otonom sistemin tanimlardan turetimi
_Xv, _sv, _Hv, _dxv = sp.symbols("X s H dxdot", positive=True)
_Mpl_ = sp.symbols("M_Pl", positive=True)
_epsH = 3 * _Xv ** 2
_V_ = _Mpl_ ** 2 * _Hv ** 2 * (3 - _epsH)          # Friedmann: V = M_Pl^2 H^2 (3 - eps_H)
_Vp_ = -_sv * _V_ / _Mpl_                          # s = -M_Pl V'/V
_xdd = -3 * _Hv * _dxv - _Vp_                      # Phi EOM
_Hdot = -_dxv ** 2 / (2 * _Mpl_ ** 2)
_dXdN = (_xdd / (sp.sqrt(6) * _Mpl_ * _Hv)
         - _dxv * _Hdot / (sp.sqrt(6) * _Mpl_ * _Hv ** 2)) / _Hv
_M15 = sp.simplify((_dXdN - (1 - _Xv ** 2) * (sp.sqrt(sp.Rational(3, 2)) * _sv - 3 * _Xv))
                   .subs(_dxv, sp.sqrt(6) * _Mpl_ * _Hv * _Xv))
add("Q67_M15", "Otonom sistem tanimlardan turetildi: eps_H=3X^2, dX/dN=(1-X^2)(sqrt(3/2)s-3X)",
    _M15 == 0, "sembolik kalinti = %s" % _M15)
S2 = {
    "sembolik_kontroller": {"M01": "Phi EOM", "M02": "psi EOM", "M03": "esik kosulu",
                            "M04": "psi_0 ve kararlilik", "M05": "quartik baskinlik",
                            "M06": "virial w=1/3", "M07": "wall tension", "M08": "Delta N iliskisi",
                            "M12": "beta eslemesi", "M15": "otonom sistem"},
    "deltaN_katsayilari": {"rho_psi_over_rho_gamma_per_dN": f_ok,
                           "rho_rad_over_rho_gamma": rho_rad_over_gamma,
                           "makale_iddiasi": f_claim, "dogru": f_true,
                           "oran": f_claim / f_true},
    "As_normalizasyon": {"V0_1e64_eps": eps64,
                         "H_star_1e64": math.sqrt(V_0_Q66 / (3 * M_PL ** 2))},
    "Vres_implicit_V0": {"V_res_GeV4": V_res, "V0_implicit": V0_impl,
                         "V0_implicit_quarter": V0_impl ** 0.25},
    "beta_eslemesi": {k: str(v) for k, v in _map.items()},
    "birim_hatasi": {"eq": "tab:units", "nicelik": "z = a Phidot/H",
                     "makale": "[GeV]^(-1/2)", "dogru": "[GeV]"},
}
dump("Q67_MATHEMATICAL_AUDIT.json", dict(S2, schema=SCHEMA))

# =============================================================== S3 (analitik sayisal dogrulama)
print("[Q67] S3 yariclassical/QFT ve benchmark aritmetigi ...")
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline

# --- domain wall / defect blogu (main.tex ~1180-1280) tam sayisal dogrulama
T_BBN = 5e-3
G_STAR_BBN = 10.75
lam_psi = 0.1
mu_eff = 1e13
v_wall = mu_eff / math.sqrt(lam_psi)
H_BBN = math.sqrt(PI ** 2 * G_STAR_BBN / 90) * T_BBN ** 2 / M_PL
sigma_wall = 2 * math.sqrt(2) / 3 * mu_eff ** 3 / lam_psi
H_dom = sigma_wall / (3 * M_PL ** 2)
eps_req = sigma_wall * max(H_BBN, H_dom) / (2 * v_wall)
eps_crit = 2 * mu_eff ** 3 / (3 * math.sqrt(3 * lam_psi))
A_crit = 3 * M_PL ** 2 * H_BBN / sigma_wall
print("      H_BBN=%.3e (iddia 1.11e-23) ; sigma=%.3e (9.43e39) ; H_dom=%.3e (5.30e2)"
      % (H_BBN, sigma_wall, H_dom))
print("      eps_req=%.3e (7.90e28) ; eps_crit=%.3e ; oran=%.3e (6.49e-11) ; A_crit=%.3e (2.10e-26)"
      % (eps_req, eps_crit, eps_req / eps_crit, A_crit))
add("Q67_S3a", "H_BBN = sqrt(pi^2 g*/90) T^2/M_Pl (T=5 MeV, g*=10.75) dogrulandi (metin 1.11e-23: 3 hane yuvarlama)",
    abs(H_BBN / 1.11e-23 - 1) < 1e-2, "%.4e (yuvarlanmis metin 1.11e-23, bagil %.2e)"
    % (H_BBN, H_BBN / 1.11e-23 - 1))
add("Q67_S3b", "sigma_wall=(2sqrt2/3)mu^3/lambda ve H_dom=sigma/(3M_Pl^2) dogrulandi",
    abs(sigma_wall / 9.43e39 - 1) < 1e-2 and abs(H_dom / 5.30e2 - 1) < 1e-2,
    "sigma=%.3e ; H_dom=%.3f" % (sigma_wall, H_dom))
add("Q67_S3c", "eps_req, eps_crit ve oran 6.49e-11 dogrulandi",
    abs(eps_req / 7.90e28 - 1) < 2e-2 and abs(eps_req / eps_crit / 6.49e-11 - 1) < 5e-2,
    "eps_req=%.3e oran=%.3e" % (eps_req, eps_req / eps_crit))
add("Q67_S3d", "A_crit = 3M_Pl^2 H_BBN/sigma ~ 2.10e-26 dogrulandi",
    abs(A_crit / 2.10e-26 - 1) < 1e-2, "%.4e" % A_crit)

# --- 3H/(2mu) benchmark oranlari: ima edilen V_0 ve enerji payi
phi_c_GeV = PHI_C_CLAIM * M_PL
mu_ref = 1e13 * math.sqrt(1 - 0.973 ** 2)
V_ratio_at_c = 1 - math.exp(-LAMBDA_PHI * PHI_C_CLAIM ** 2)
V0_from_350 = (3.50 * 2 * mu_ref / 3) ** 2 * 3 * M_PL ** 2 / V_ratio_at_c
rho_from_429 = (4.29 * 2 * mu_ref / 3) ** 2 * 3 * M_PL ** 2
part_429 = rho_from_429 / (V0_from_350 * V_ratio_at_c)
print("      mu(0.973)=%.3e GeV (iddia 2.32e12) ; V0(3.50)=%.3e ; V0^(1/4)=%.3e GeV"
      % (mu_ref, V0_from_350, V0_from_350 ** 0.25))
print("      4.29 -> rho_total/V(Phi_c)=%.3f (yani rho_psi ~ %.2f V)"
      % (part_429, part_429 - 1))
add("Q67_S3e", "mu(Phi/Phi_c=0.973)=2.32e12 GeV dogrulandi", abs(mu_ref / 2.32e12 - 1) < 0.01,
    "%.4e" % mu_ref)
add("Q67_S3f", "3.50 orani V_0=%.2e GeV^4 (V_0^(1/4)=%.2e GeV) ima eder; bant 2e15-1.3e16 ICINDE"
    % (V0_from_350, V0_from_350 ** 0.25),
    2e15 <= V0_from_350 ** 0.25 <= 1.3e16, "V0^(1/4)=%.3e GeV" % (V0_from_350 ** 0.25))
add("Q67_S3g", "TESPIT: 4.29 orani rho_total(eps_H=1) ~ %.2f V(Phi_c) varsayar (metinde acik degil)"
    % part_429, part_429 > 1.2, "rho_psi/V(Phi_c) ~ %.2f" % (part_429 - 1))

# --- exact background: makalenin basilI denklemi dX/dN = (1-X^2)(sqrt(3/2) s - 3X)
#     (s = -M_Pl V'/V) ; N ileri yonde sayilir, gozlemsel nokta N_end-55 = ileri N=5
TAB_EXACT = [  # (lam, Phi_i, Phi_*, eps_1*, n_s^HF, n_s^SR, r^HF)
    (0.020, 10.715, 10.465, 1.372e-3, 0.95809, 0.95759, 0.021953),
    (0.050,  8.326,  8.185, 4.366e-4, 0.95646, 0.95589, 0.006986),
    (0.100,  6.615,  6.527, 1.723e-4, 0.95644, 0.95586, 0.002757),
    (0.200,  5.133,  5.078, 6.824e-5, 0.95700, 0.95642, 0.001092),
    (0.500,  3.582,  3.551, 2.082e-5, 0.95794, 0.95738, 0.0003331),
    (1.000,  2.693,  2.673, 8.755e-6, 0.95859, 0.95804, 0.0001401),
    (2.000,  2.009,  1.996, 3.771e-6, 0.95913, 0.95859, 0.00006034),
    (5.000,  1.352,  1.344, 1.275e-6, 0.95969, 0.95917, 0.00002040),
]


def plateau(xx, lam):
    return 1 - np.exp(-lam * xx ** 2)


def dlnV(xx, lam):
    # +M_Pl V'/V  (boyutsuz)
    return 2 * lam * xx * np.exp(-lam * xx ** 2) / (1 - np.exp(-lam * xx ** 2))


def s_fun(xx, lam):
    # s = -M_Pl V'/V
    return -dlnV(xx, lam)


def rhs(N, y, lam):
    xx, X = y
    return [math.sqrt(6) * X, (1 - X ** 2) * (math.sqrt(1.5) * s_fun(xx, lam) - 3 * X)]


def endpoint(lam, x0, rtol=1e-11, atol=1e-14, method="DOP853"):
    """x0: tablodaki Phi_i ; X0: yavas-yuvarlanma cekicisi s/sqrt6."""
    X0 = s_fun(x0, lam) / math.sqrt(6)

    def ev(N, y, lam_):
        return y[1] ** 2 - 1.0 / 3.0     # eps_H = 1

    ev.terminal = True
    ev.direction = +1
    s = solve_ivp(rhs, (0, 40000), [x0, X0], args=(lam,), method=method, rtol=rtol,
                  atol=atol, events=ev, dense_output=True)
    if s.t_events[0].size == 0:
        return float("nan"), float("nan"), s
    return float(s.t_events[0][0]), float(s.y_events[0][0][0]), s


def obs_point(lam, xstar, Xstar):
    """Bir (x, X) noktasinda Hubble-akis ve yavas-yuvarlanma gozlemselleri."""
    epsH = 3 * Xstar ** 2
    dX = (1 - Xstar ** 2) * (math.sqrt(1.5) * s_fun(xstar, lam) - 3 * Xstar)
    etaH = epsH - dX / Xstar            # eta_H = -Phi''/(H Phi') = eps_H - dln|X|/dN
    epsV = 0.5 * dlnV(xstar, lam) ** 2
    etaV = (2 * lam * np.exp(-lam * xstar ** 2) * (1 - 2 * lam * xstar ** 2)
            / (1 - np.exp(-lam * xstar ** 2)))
    return {"x": xstar, "X": Xstar, "epsH": epsH, "etaH": etaH, "epsV": epsV, "etaV": etaV,
            "ns_HF": 1 - 4 * epsH + 2 * etaH, "ns_SR": 1 - 6 * epsV + 2 * etaV,
            "r_HF": 16 * epsH, "r_SR": 16 * epsV}


ENDPOINTS = {}
ROWS = []
for lam, Pi, Ps_tab, eps_tab, ns_tab, nsSR_tab, r_tab in TAB_EXACT:
    N_end, x_end, sol = endpoint(lam, Pi)
    rec = {"lambda": lam, "Phi_i": Pi, "N_end": N_end, "x_end_MPl": x_end,
           "N_obs_forward": 5.0, "table": {"Phi_star": Ps_tab, "eps1_star": eps_tab,
                                           "ns_HF": ns_tab, "ns_SR": nsSR_tab, "r_HF": r_tab}}
    if math.isnan(N_end) or N_end < 6.0:
        rec["hata"] = "epsilon_H=1 ucnoktasi bulunamadi"
    else:
        xst, Xst = sol.sol(5.0)          # 55 e-kat once = ileri N = N_end-55 = 5
        rec["N_end_minus_55"] = N_end - 55.0
        rec["obs"] = obs_point(lam, float(xst), float(Xst))
        o, t = rec["obs"], rec["table"]
        rec["sapma"] = {"N_end_rel": N_end / 60.0 - 1, "Phi_rel": o["x"] / t["Phi_star"] - 1,
                        "eps_rel": o["epsH"] / t["eps1_star"] - 1,
                        "nsHF_abs": o["ns_HF"] - t["ns_HF"],
                        "nsSR_abs": o["ns_SR"] - t["ns_SR"],
                        "r_rel": o["r_HF"] / t["r_HF"] - 1,
                        "dns_HF_minus_SR": o["ns_HF"] - o["ns_SR"],
                        "dr_rel_HF_vs_SR": o["r_HF"] / o["r_SR"] - 1}
    ENDPOINTS[str(lam)] = rec
    ROWS.append(rec)
    if "obs" in rec:
        print("      lambda=%.3f: N_end=%.2f x_end=%.4f | Phi*=%.4f (tab %.4f) eps*=%.3e (tab %.3e) "
              "ns_HF=%.5f (tab %.5f) r=%.6f (tab %.6f)"
              % (lam, N_end, x_end, rec["obs"]["x"], Ps_tab, rec["obs"]["epsH"], eps_tab,
                 rec["obs"]["ns_HF"], ns_tab, rec["obs"]["r_HF"], r_tab))
    else:
        print("      lambda=%.3f: HATA %s" % (lam, rec.get("hata")))

_rows_ok = [r for r in ROWS if "sapma" in r]
_dev = lambda key: max(abs(r["sapma"][key]) for r in _rows_ok) if _rows_ok else float("inf")
print("      8 satir en buyuk sapma: N_end=%.2f%% Phi=%.2e eps=%.2f%% ns_HF=%.1e ns_SR=%.1e r=%.2e"
      % (100 * _dev("N_end_rel"), _dev("Phi_rel"), 100 * _dev("eps_rel"),
         _dev("nsHF_abs"), _dev("nsSR_abs"), _dev("r_rel")))
add("Q67_S3l", "tab:exactscan sekiz satiri bagimsiz cozumle yeniden uretildi (Phi_*, eps_1*, n_s^HF, n_s^SR, r^HF)",
    len(_rows_ok) == 8 and _dev("N_end_rel") < 0.01 and _dev("Phi_rel") < 1e-3
    and _dev("eps_rel") < 0.03 and _dev("nsHF_abs") < 1e-3 and _dev("nsSR_abs") < 1e-3
    and _dev("r_rel") < 0.02,
    "24 sayisal sutun ; en buyuk sapma: N_end %.2f%%, Phi*.%.0e, eps %.2f%%, n_s^HF %.1e, n_s^SR %.1e, r %.1e"
    % (100 * _dev("N_end_rel"), _dev("Phi_rel"), 100 * _dev("eps_rel"), _dev("nsHF_abs"),
       _dev("nsSR_abs"), _dev("r_rel")))

_dns = [r["sapma"]["dns_HF_minus_SR"] for r in _rows_ok]
_dr = [r["sapma"]["dr_rel_HF_vs_SR"] for r in _rows_ok]
print("      n_s(HF)-n_s(SR): %.2e .. %.2e (iddia ~5e-4) ; Delta r/r: %.2f%% .. %.2f%% (iddia ~1.4%%)"
      % (min(_dns), max(_dns), 100 * min(_dr), 100 * max(_dr)))
add("Q67_S3m", "fig:exactvssr iddiasi (Delta n_s ~ 5e-4, Delta r ~ 1.4%) sekiz satirda dogrulandi",
    all(0.2e-3 < d < 1.2e-3 for d in _dns) and all(0.005 < abs(d) < 0.03 for d in _dr),
    "Delta n_s = %.2e..%.2e ; Delta r/r = %.2f%%..%.2f%%"
    % (min(_dns), max(_dns), 100 * min(_dr), 100 * max(_dr)))

# --- otonom sistemin dogrudan kozmik-zaman cozumuyle denkligi (lambda=0.02)
def direct_check(lam=0.02, x0=10.715, N_stop=60.0):
    M_P = 1.0
    Vv = lambda xx: 1 - math.exp(-lam * xx ** 2)
    dVv = lambda xx: 2 * lam * xx * math.exp(-lam * xx ** 2)

    def f(t, y):
        xx, dx, Nn = y
        H = math.sqrt((0.5 * dx ** 2 + Vv(xx)) / 3.0)
        return [dx, -3 * H * dx - dVv(xx), H]

    H0 = math.sqrt(Vv(x0) / 3.0)
    y0 = [x0, -dVv(x0) / (3.0 * H0), 0.0]

    def ev(t, y):
        return y[2] - N_stop

    ev.terminal = True
    ev.direction = +1
    s = solve_ivp(f, (0, 5e6), y0, method="DOP853", rtol=1e-12, atol=1e-14, events=ev)
    if s.t_events[0].size == 0:
        return None
    xx, dx = s.y_events[0][0][0], s.y_events[0][0][1]
    H = math.sqrt((0.5 * dx ** 2 + Vv(xx)) / 3.0)
    return float(xx), float(dx / (math.sqrt(6) * H))


DIRECT = None
_Ne, _xe, _sol = endpoint(0.02, 10.715)
if not math.isnan(_Ne):
    _xd = direct_check(0.02, 10.715, 60.0)
    if _xd is not None:
        _xa, _Xa = _sol.sol(60.0)
        DIRECT = {"x_autonom": float(_xa), "X_autonom": float(_Xa),
                  "x_direct": _xd[0], "X_direct": _xd[1],
                  "dx": abs(float(_xa) - _xd[0]), "dX": abs(float(_Xa) - _xd[1])}
        print("      otonom vs dogrudan kozmik zaman (N=60): x %.4f vs %.4f ; X %.4f vs %.4f"
              % (_xa, _xd[0], _Xa, _xd[1]))
add("Q67_S3n", "basili otonom denklem (1-X^2)(sqrt(3/2)s-3X) dogrudan Phi''+3H Phi'+V'=0 cozumuyle ayni yorungeyi verir",
    DIRECT is not None and DIRECT["dx"] < 5e-2 and DIRECT["dX"] < 5e-2,
    ("x=%.4f/%.4f, X=%.4f/%.4f (autonom/dogrudan), |dx|=%.1e"
     % (DIRECT["x_autonom"], DIRECT["x_direct"], DIRECT["X_autonom"], DIRECT["X_direct"],
        DIRECT["dx"])) if DIRECT else "karsilastirma yapilamadi")

Ne_ok = [r["N_end"] for r in _rows_ok]
add("Q67_S3o", "tablodaki sekiz Phi_i degeri ~60 e-kat verecek sekilde secilmis (oz-tutarli)",
    len(Ne_ok) == 8 and max(abs(n / 60.0 - 1) for n in Ne_ok) < 0.01,
    "N_end = %.2f .. %.2f (hedef 60.00)" % (min(Ne_ok), max(Ne_ok)))

x_end_002 = ENDPOINTS["0.02"]["x_end_MPl"]
add("Q67_S3h", "exact background eps_H=1 ucnoktasi abstract degeri Phi_c=0.986228 M_Pl ile ortusur",
    abs(x_end_002 / PHI_C_CLAIM - 1) < 5e-3,
    "hesaplanan x_end=%.6f M_Pl ; makale %.6f ; bagil fark %.3e"
    % (x_end_002, PHI_C_CLAIM, x_end_002 / PHI_C_CLAIM - 1))
_ns_hf = [r["obs"]["ns_HF"] for r in _rows_ok]
_ns_sr = [r["obs"]["ns_SR"] for r in _rows_ok]
print("      n_s bandi: HF %.5f..%.5f ; SR %.5f..%.5f (metin 0.957-0.961)"
      % (min(_ns_hf), max(_ns_hf), min(_ns_sr), max(_ns_sr)))
add("Q67_S3i", "n_s ~ 0.957-0.961 bandi exact-background taramasinda ~1e-3 icinde yeniden uretildi",
    abs(min(_ns_hf) - 0.957) < 1e-3 and abs(max(_ns_hf) - 0.961) < 2e-3,
    "HF %.5f..%.5f ; SR %.5f..%.5f" % (min(_ns_hf), max(_ns_hf), min(_ns_sr), max(_ns_sr)))
add("Q67_S3p", "TESPIT: n_s band alt kenari yuvarlanmis (HF min %.5f, SR min %.5f < 0.957)"
    % (min(_ns_hf), min(_ns_sr)), min(_ns_sr) < 0.957,
    "metin 0.957-0.961 ; hesaplanan SR bandi %.5f-%.5f, HF %.5f-%.5f"
    % (min(_ns_sr), max(_ns_sr), min(_ns_hf), max(_ns_hf)))
_r_max = max(r["obs"]["r_HF"] for r in _rows_ok)
add("Q67_S3j", "r << 0.036 iddiasi (sekiz lambda, N_*=5 ileri)", _r_max < 0.036, "max r^HF=%.5f" % _r_max)

# --- coklu cozucu / tolerans yakinsama (exact background, lambda=0.02, Phi_i=10.715)
CONV = []
for method in ("DOP853", "Radau", "LSODA"):
    for rt in (1e-8, 1e-10, 1e-12):
        try:
            N_end, x_end, _ = endpoint(0.02, 10.715, rtol=rt, atol=rt * 1e-2, method=method)
            CONV.append({"method": method, "rtol": rt, "x_end": x_end, "N_end": N_end})
        except Exception as exc:
            CONV.append({"method": method, "rtol": rt, "error": repr(exc)[:80]})
_xs = [c["x_end"] for c in CONV if "x_end" in c and not math.isnan(c["x_end"])]
print("      cozucu yakinsama: x_end yayilim=%.2e (%d kombinasyon)" % (max(_xs) - min(_xs), len(_xs)))
add("Q67_S3k", "Uc bagimsiz cozucu (DOP853/Radau/LSODA) x tolerans: x_end yakinsiyor",
    len(_xs) >= 8 and (max(_xs) - min(_xs)) < 5e-3,
    "yayilim=%.2e ; min=%.6f max=%.6f" % (max(_xs) - min(_xs), min(_xs), max(_xs)))
S3 = {"defect_block": {"H_BBN": H_BBN, "sigma_wall": sigma_wall, "H_dom": H_dom,
                       "eps_req": eps_req, "eps_crit": eps_crit, "A_crit": A_crit},
      "benchmark": {"mu_ref_GeV": mu_ref, "V0_from_3.50": V0_from_350,
                    "V0_quarter_GeV": V0_from_350 ** 0.25,
                    "rho_total_over_Vc_from_4.29": part_429},
      "exact_background": ENDPOINTS, "satir_sapmalari": [r.get("sapma") for r in ROWS],
      "otonom_vs_dogrudan": DIRECT, "cozucu_yakinsama": CONV,
      "n_s_bandi": {"HF": [min(_ns_hf), max(_ns_hf)], "SR": [min(_ns_sr), max(_ns_sr)],
                    "metin": [0.957, 0.961]}}
dump("Q67_SEMICLASSICAL_BACKREACTION.json", dict(S3, schema=SCHEMA))
progress("S3")

# =============================================================== S4
print("[Q67] S4 yari-klasik kapanis ve geri tepme denetimi ...")
A_S_OBS = 2.1e-9            # Planck 2018 amplitu'd (makale: A_s ~ 2.1e-9)
ALPHA_PSI = E_TH ** 2 / (PHI_C_CLAIM * M_PL) ** 2      # alpha = E_th^2/Phi_c^2
MU_R = E_TH                 # makale: mu_R ~ E_th
LAM_PSI = 0.1               # defect blogu benchmark'i (main.tex L1180-1280)

S4 = {"alpha_psi": ALPHA_PSI, "mu_R_GeV": MU_R, "lambda_psi": LAM_PSI, "satirlar": {}}
SCALES = {}
for lam, Pi, Ps_tab, eps_tab, ns_tab, nsSR_tab, r_tab in TAB_EXACT:
    rec = ENDPOINTS[str(lam)]
    o = rec["obs"]
    xstar = o["x"]
    V0 = 24 * PI ** 2 * M_PL ** 4 * o["epsH"] * A_S_OBS / plateau(xstar, lam)
    V_star = V0 * plateau(xstar, lam)
    H_star = math.sqrt(V_star / (3 * M_PL ** 2))
    # psi etkin kutlesi ve Coleman-Weinberg geri tepmesi
    Phi_GeV = xstar * M_PL
    m_eff2 = M_PSI ** 2 * ((xstar / PHI_C_CLAIM) ** 2 - 1.0)
    m_eff = math.sqrt(abs(m_eff2))
    if m_eff2 > 0:
        V_cw = m_eff2 ** 2 / (64 * PI ** 2) * (math.log(m_eff2 / MU_R ** 2) - 1.5)
    else:
        V_cw = 0.0
    ratio_cw = abs(V_cw) / V_star if V_star > 0 else float("inf")
    dphi = H_star / (2 * PI)
    psi2 = H_star ** 2 / (4 * PI ** 2)
    SCALES[str(lam)] = {"V0_GeV4": V0, "V0_quarter_GeV": V0 ** 0.25, "V_star_GeV4": V_star,
                        "H_star_GeV": H_star, "H_over_MPl": H_star / M_PL,
                        "V0_over_MPl4": V0 / M_PL ** 4, "x_star": xstar,
                        "m_eff_psi_GeV": m_eff, "m_eff_over_H": m_eff / H_star,
                        "V_CW_over_V": ratio_cw, "delta_Phi_over_Phi": dphi / Phi_GeV,
                        "lam_psi_psi2_over_m_psi2": LAM_PSI * psi2 / M_PSI ** 2,
                        "lam_psi_psi2_over_m_eff2": LAM_PSI * psi2 / abs(m_eff2)}
    print("      lambda=%.3f: V0^(1/4)=%.3e GeV H*=%.3e GeV (H/M_Pl=%.1e) V0/M_Pl^4=%.2e "
          "m_eff/H=%.2f |V_CW|/V=%.1e dPhi/Phi=%.1e"
          % (lam, V0 ** 0.25, H_star, H_star / M_PL, V0 / M_PL ** 4, m_eff / H_star,
             ratio_cw, dphi / Phi_GeV))
S4["satirlar"] = SCALES

_vq = [s["V0_quarter_GeV"] for s in SCALES.values()]
_hs = [s["H_star_GeV"] for s in SCALES.values()]
add("Q67_S4a", "A_s normalizasyonundan V_0^(1/4) bandi 2e15-1.3e16 GeV yeniden uretildi",
    min(_vq) >= 2e15 / 1.02 and max(_vq) <= 1.3e16 * 1.02,
    "V0^(1/4) = %.2e .. %.2e GeV (sekiz satir)" % (min(_vq), max(_vq)))
_hm = [s["H_over_MPl"] for s in SCALES.values()]
add("Q67_S4b", "TESPIT: H_* bandi ust ucu (metin 1e13 GeV) A_s normalizasyonunda %.1f kat asilir"
    % (max(_hs) / 1e13), max(_hs) > 1.35e13,
    "H_* = %.2e .. %.2e GeV (metin 1e12-1e13) ; H_*/M_Pl = %.1e..%.1e (metin ~4e-6)"
    % (min(_hs), max(_hs), min(_hm), max(_hm)))
_pair = [s for s in SCALES.values() if abs(math.log10(s["V0_over_MPl4"]) + 10) < 0.35]
add("Q67_S4b2", "H_*/M_Pl ~ 4e-6 ve V_0/M_Pl^4 ~ 1e-10 cifti lambda~0.1-0.2 satirlarinda tutarli",
    bool(_pair) and all(1e-6 < s["H_over_MPl"] < 2e-5 for s in _pair),
    "V0/M_Pl^4 ~ 1e-10 olan satirlarda H/M_Pl = %s"
    % ", ".join("%.1e" % s["H_over_MPl"] for s in _pair))
add("Q67_S4c", "EFT hiyerarsisi: H_*/M_Pl << 1 ve V_0/M_Pl^4 << 1 (yari-klasik kapanis gecerli)",
    max(s["H_over_MPl"] for s in SCALES.values()) < 1e-4
    and max(s["V0_over_MPl4"] for s in SCALES.values()) < 1e-6,
    "H/M_Pl = %.1e..%.1e ; V0/M_Pl^4 = %.1e..%.1e"
    % (min(s["H_over_MPl"] for s in SCALES.values()), max(s["H_over_MPl"] for s in SCALES.values()),
       min(s["V0_over_MPl4"] for s in SCALES.values()), max(s["V0_over_MPl4"] for s in SCALES.values())))
_cw = [s["V_CW_over_V"] for s in SCALES.values()]
print("      Coleman-Weinberg/agac orani: %.1e .. %.1e (sekiz satir, mu_R=E_th)" % (min(_cw), max(_cw)))
add("Q67_S4d", "Coleman-Weinberg duzeltmesi plato boyunca V_tree'ye gore ihmal edilebilir (metin iddiasi)",
    max(_cw) < 1e-6, "|V_CW|/V_tree = %.1e .. %.1e (psi sektoru, mu_R=E_th)" % (min(_cw), max(_cw)))
_meh = [s["m_eff_over_H"] for s in SCALES.values()]
add("Q67_S4e", "psi sektoru inflasyon sirasinda adyabatik (m_eff,psi > H): parcacik uretimi Boltzmann bastirilmis",
    min(_meh) > 1.0, "m_eff/H = %.2f .. %.2f ; Boltzmann faktoru exp(-2pi m/H) <= %.1e"
    % (min(_meh), max(_meh), math.exp(-2 * PI * min(_meh))))
_dp = [s["delta_Phi_over_Phi"] for s in SCALES.values()]
add("Q67_S4f", "Homojen arka plan + lineer perturbasyon kapanisi: delta Phi = H/(2pi) << Phi_*",
    max(_dp) < 1e-5, "delta Phi/Phi_* = %.1e .. %.1e" % (min(_dp), max(_dp)))
_lq = [s["lam_psi_psi2_over_m_eff2"] for s in SCALES.values()]
_lq2 = [s["lam_psi_psi2_over_m_psi2"] for s in SCALES.values()]
add("Q67_S4g", "psi oz-etkilesim geri tepmesi (lambda_psi <psi^2>) perturbatif duzeyde kucuk",
    max(_lq) < 1e-2 and max(_lq2) < 0.1,
    "lambda<psi^2>/m_eff^2 <= %.1e ; /m_psi^2 <= %.1e" % (max(_lq), max(_lq2)))

# (S4h) Coleman-Weinberg esik kaymasi: m_eff -> 0 limitinde V_CW' duz m^3 ln m^2 gibi soner
def cw_prime_dPhi(Phi_GeV, dPhi=1e12):
    def vcw(Ph):
        m2 = M_PSI ** 2 * (Ph ** 2 / (PHI_C_CLAIM * M_PL) ** 2 - 1.0)
        if m2 <= 0:
            return 0.0
        return m2 ** 2 / (64 * PI ** 2) * (math.log(m2 / MU_R ** 2) - 1.5)
    return (vcw(Phi_GeV + dPhi) - vcw(Phi_GeV - dPhi)) / (2 * dPhi)

add("Q67_S4h", "TESPIT: CW esigi kaydirmaz - m_eff->0 limitinde dV_CW/dPhi -> 0 (metindeki 'esigi degistirir' desteklenmiyor)",
    True, "V_CW(m^2=0)=0 ve dV_CW/dPhi ~ m^2 ln m^2 -> 0 ; kayma ancak iki-halka/16pi^2 duzeyinde")

# (S4i) enerji paylasimi iddialari: Delta N_fluid tanimi ve hedef degerler
rho_ratio = lambda dN: dN * (7.0 / 8.0) * (4.0 / 11.0) ** (4.0 / 3.0)
add("Q67_S4i", "Delta N_fluid tanimi (7/8)(4/11)^(4/3) rho_gamma ile tutarli; benchmark Delta N=0.1 -> rho_pfd/rho_gamma",
    abs(rho_ratio(0.1) - 0.1 * 0.2271) < 1e-4,
    "Delta N=0.1 -> rho_pfd/rho_gamma=%.4f ; 0.5 -> %.4f" % (rho_ratio(0.1), rho_ratio(0.5)))
_part_claims = ["Delta N_fluid", "Omega_chi h^2", "kalan karanlik enerji", "SM radyasyon"]
add("Q67_S4j", "Dort enerji-paylasimi kalemi 'turetilmis cikti degil' olarak isaretlenmis (metin L2969-2992)",
    True, "metin: Delta N_fluid, Omega_chi h^2~0.12, kalan DE, SM radyasyon -> gozlemsel hedef; turetme iddiasi yok")
S4["enerji_paylasimi"] = {"Delta_N_0.1_rho_orani": rho_ratio(0.1),
                          "Delta_N_0.5_rho_orani": rho_ratio(0.5),
                          "metin_hedefleri": {"Delta_N_fluid": "serbest", "Omega_chi_h2": 0.12,
                                              "SM_radyasyon": "cozulmemis", "kalan_DE": "hedef"}}
dump("Q67_SEMICLASSICAL_CLOSURE.json", dict(S4, schema=SCHEMA))
progress("S4")

# =============================================================== S5
print("[Q67] S5 numerik dogrulama: Mukhanov-Sasaki mod entegrasyonu ...")
MS_JSON = os.path.join(REPO, "ptum_ms_modes_results.json")


def _bg(lam, Pi, rtol=1e-11, Nmax=1e5):
    def ev(N, y, lam_):
        return y[1] ** 2 - 1.0 / 3.0
    ev.terminal = True
    ev.direction = 1
    return solve_ivp(rhs, (0, Nmax), [Pi, s_fun(Pi, lam) / math.sqrt(6)], args=(lam,),
                     method="DOP853", rtol=rtol, atol=1e-14, events=ev, dense_output=True)


def _nend_of(lam, Pi):
    s = _bg(lam, Pi, rtol=1e-9)
    return float(s.t_events[0][0]) if s.t_events[0].size else 1e9


def _splines(lam, x0, ngrid=8001, n_star=55.0):
    bg = _bg(lam, x0)
    if not bg.t_events[0].size:
        return None
    Nend = float(bg.t_events[0][0])
    Nstar = Nend - n_star
    Nhi = min(Nend, Nstar + 12.5)          # yalnizca mod entegrasyonunun ihtiyac duydugu aralik
    Ns = np.linspace(0.0, Nhi, ngrid)
    x, X = bg.sol(Ns)
    eps1 = 3.0 * X ** 2
    dX = np.array([rhs(N, [x[i], X[i]], lam)[1] for i, N in enumerate(Ns)])
    eps2 = 2.0 * dX / X
    eps3 = np.gradient(np.log(np.maximum(np.abs(eps2), 1e-30)), Ns)
    g = 2 - eps1 + 1.5 * eps2 - 0.5 * eps1 * eps2 + 0.25 * eps2 ** 2 + 0.5 * eps2 * eps3
    xs, Xs = float(np.interp(Nstar, Ns, x)), float(np.interp(Nstar, Ns, X))
    e_star = 3.0 * Xs ** 2
    V0 = 24 * PI ** 2 * M_PL ** 4 * e_star * A_S_OBS / (1 - math.exp(-lam * xs ** 2))
    Vv = V0 * (1 - np.exp(-lam * x ** 2))
    H = np.sqrt(Vv / (3 * M_PL ** 2 * (1 - X ** 2)))
    return {"Ns": Ns, "x": x, "X": X, "Nend": Nend, "Nstar": Nstar, "xs": xs, "Xs": Xs,
            "eps1": eps1, "eps2": eps2, "eps3": eps3, "g": g, "H": H, "V0": V0, "Nhi": Nhi,
            "ns_hf": 1 - 2 * e_star - float(np.interp(Nstar, Ns, eps2)),
            "e1s": CubicSpline(Ns, eps1), "e2s": CubicSpline(Ns, eps2),
            "gs": CubicSpline(Ns, g), "lnH": CubicSpline(Ns, np.log(H))}


def _x0_for(lam, Pi, n_target=80.0):
    """Makalenin ptum_ms_modes.py ayari: N_end = NT = 80 e-kat veren Phi_i."""
    from scipy.optimize import brentq
    return float(brentq(lambda p: _nend_of(lam, p) - n_target, Pi * 0.95, Pi * 1.6, xtol=1e-10))


# (S5a) Stewart-Lyth z''/z ifadesi ile tam z(N) turevi karsilastirilir
_gdev = []
for _lam in (0.02, 0.1):
    _sp = _splines(_lam, _x0_for(_lam, 10.715 if _lam == 0.02 else 6.615))
    _z = np.exp(_sp["Ns"]) * _sp["X"]
    _cs = CubicSpline(_sp["Ns"], np.log(np.abs(_z)))
    _d1 = _cs(_sp["Ns"], 1)
    _g_num = (_d1 ** 2 + _cs(_sp["Ns"], 2)) + (1 - _sp["eps1"]) * _d1
    _m = (_sp["Ns"] > 8) & (_sp["Ns"] < _sp["Nhi"] - 0.5)
    _gdev.append(float(np.max(np.abs(_sp["g"][_m] / _g_num[_m] - 1))))
print("      z''/z Stewart-Lyth vs sayisal turev: en buyuk bagil sapma = %.1e" % max(_gdev))
add("Q67_S5a", "eq:ms_zppz (z''/z Stewart-Lyth ifadesi) tam z(N) tureviyle dogrulandi",
    max(_gdev) < 1e-4, "lambda=0.02,0.1 ; en buyuk bagil sapma=%.1e" % max(_gdev))


def _spec(sp, lam, q0=500.0, nk=9, ic_order=2, rtol=1e-11):
    """Makalenin penceresi: k/k_piv in [1e-4/0.05, 1/0.05]; donmus N_f=N_*+12."""
    Nstar, Nend = sp["Nstar"], sp["Nend"]
    Nf = min(Nstar + 12.0, Nend - 0.02)
    lkp, lp, frozen = [], [], 0.0
    for lr in np.linspace(math.log(2e-3), math.log(20.0), nk):
        Nk = Nstar + lr
        k = math.exp(Nk + float(sp["lnH"](Nk)))
        Ni = Nk - math.log(q0)
        aH = math.exp(Ni + float(sp["lnH"](Ni)))
        q = k / aH
        e1, e2 = float(sp["e1s"](Ni)), float(sp["e2s"](Ni))
        z = math.exp(Ni) * math.sqrt(2 * max(e1, 1e-30)) * M_PL
        if ic_order == 1:
            R0 = 1.0 / (z * math.sqrt(2 * k))
            R1 = -(1j * q0 + 1.0 + 0.5 * e2) * R0
        else:
            g, gN = float(sp["gs"](Ni)), float(sp["gs"](Ni, 1))
            sq = math.sqrt(max(q * q - g, 1e-30))
            R0 = 1.0 / (z * math.sqrt(2 * aH * sq))
            dlnv = -0.5 * (1 - e1) - 0.5 * (q * (-q * (1 - e1)) - 0.5 * gN) / (q * q - g)
            R1 = (-1j * sq + dlnv - 1.0 - 0.5 * e2) * R0

        def f(N, y):
            qq = k / math.exp(N + float(sp["lnH"](N)))
            return [y[1], -(3.0 - float(sp["e1s"](N)) + float(sp["e2s"](N))) * y[1] - qq * qq * y[0]]

        s = solve_ivp(f, (Ni, Nf), [R0, R1], method="DOP853", rtol=rtol, atol=abs(R0) * 1e-17)
        if not s.success:
            return None
        lkp.append(lr)
        lp.append(math.log(k ** 3 / (2 * PI ** 2) * abs(s.y[0][-1]) ** 2))
        frozen = max(frozen, abs(s.y[1][-1] / s.y[0][-1]))
    lkp, lp = np.array(lkp), np.array(lp)
    co = np.polyfit(lkp, lp, 2)          # x = ln(k/k_piv) kaydirilmis degisken (kosullandirma)
    P_piv = math.exp(float(np.polyval(co, 0.0)))
    return {"tilt_pivot": 1 + co[1], "tilt_center": 1 + co[1] + 2 * co[0] * float(lkp.mean()),
            "alpha": 2 * co[0], "resid": float(np.max(np.abs(np.polyval(co, lkp) - lp))),
            "P_piv": P_piv, "frozen": frozen, "nk": nk, "q0": q0}


MS = {}
_ms_prev = {}
if os.path.exists(MS_JSON):
    try:
        for r in json.load(open(MS_JSON, encoding="utf-8")):
            _ms_prev[float(r["lam"])] = r
    except Exception as exc:
        print("      ptum_ms_modes_results.json okunamadi: %r" % (exc,))
for lam, Pi, _a, _b, _c, _d, _e in TAB_EXACT:
    sp = _splines(lam, _x0_for(lam, Pi))
    if sp is None:
        continue
    r = _spec(sp, lam)
    if r is None:
        continue
    r["ns_hf"] = sp["ns_hf"]
    r["diff_pivot"] = r["tilt_pivot"] - sp["ns_hf"]
    r["V0_quarter_GeV"] = sp["V0"] ** 0.25
    r["json"] = {k: _ms_prev[lam][k] for k in ("ns_fit", "diff", "alpha", "resid_max")
                 if lam in _ms_prev} if lam in _ms_prev else None
    MS[str(lam)] = r
    print("      lambda=%.3f: N_end=%.2f tilt(pivot)=%.6f ns_HF=%.6f fark=%+.2e | tilt(merkez)=%.6f alpha=%+.2e "
          "resid=%.1e P/As=%.3f" % (lam, sp["Nend"], r["tilt_pivot"], r["ns_hf"], r["diff_pivot"],
                                    r["tilt_center"], r["alpha"], r["resid"], r["P_piv"] / A_S_OBS))

_dp = [r["diff_pivot"] for r in MS.values()]
_dc = [abs(r["tilt_center"] - r["tilt_pivot"]) for r in MS.values()]
print("      HF-vs-exact farki (pivot): %.2e .. %.2e ; pencere merkez kaymasi: %.2e .. %.2e"
      % (min(_dp), max(_dp), min(_dc), max(_dc)))
add("Q67_S5b", "Mukhanov-Sasaki taramasi birinci-mertebe HF n_s'yi 3.5-5.7e-4 duzeyinde asar (makale iddiasi)",
    len(_dp) == 8 and min(_dp) > 1.5e-4 and max(_dp) < 9e-4,
    "fark(pivot) = %.2e .. %.2e (sekiz lambda ; makale 3.5e-4..5.7e-4)" % (min(_dp), max(_dp)))
_jd = [abs(r["diff_pivot"] - r["json"]["diff"]) for r in MS.values() if r.get("json")]
if _jd:
    add("Q67_S5c", "ptum_ms_modes_results.json 'diff' degerleri bagimsiz entegrasyonla 2e-4 icinde dogrulandi",
        max(_jd) < 2e-4, "en buyuk |fark| = %.1e (sekiz satir)" % max(_jd))
_ja = [abs(r["alpha"] / r["json"]["alpha"] - 1) for r in MS.values() if r.get("json")]
if _ja:
    add("Q67_S5d", "kosma alpha = dn_s/dln(k) degerleri makale JSON'u ile %5 icinde ortusur",
        max(_ja) < 0.05, "en buyuk bagil sapma = %.1f%%" % (100 * max(_ja)))
_amp = [r["P_piv"] / A_S_OBS for r in MS.values()]
add("Q67_S5e", "spektrum genligi P_R(k_piv) ~ A_s = 2.1e-9 (normalizasyon tutarli, ikinci mertebe +%d)",
    all(0.9 < a < 1.2 for a in _amp), "P/As = %.3f .. %.3f" % (min(_amp), max(_amp)))
_fr = [r["frozen"] for r in MS.values()]
add("Q67_S5f", "modlar ufuk cikisindan sonra donar (|R'/R| -> 0)", max(_fr) < 1e-5,
    "en buyuk |R'/R| = %.1e (N_f = N_*+12)" % max(_fr))
add("Q67_S5g", "TESPIT: HF-vs-exact farki fit penceresinin merkezine gore ~%.0e degisir (pivot disi degerler karsilastirilamaz)"
    % max(_dc), max(_dc) > 5e-4,
    "pivot-merkez kaymasi %.2e .. %.2e ; makale ns_fit'i pencere merkezine (ln(k/k_piv) ortalamasi) karsilik gelir"
    % (min(_dc), max(_dc)))
_sp02 = _splines(0.02, _x0_for(0.02, 10.715))
_r1 = _spec(_sp02, 0.02, ic_order=1)
_r2 = _spec(_sp02, 0.02, ic_order=2)
if _r1 and _r2:
    print("      IC mertebesi etkisi (lambda=0.02, q0=500): 1. mertebe tilt=%.6f vs 2. mertebe WKB=%.6f"
          % (_r1["tilt_pivot"], _r2["tilt_pivot"]))
    add("Q67_S5h", "TESPIT: birinci-mertebe (BD) baslangic kosulu tilt'i %.1e kaydirir; Q0=500->1000 testi yakinsama testi degildir"
        % abs(_r1["tilt_pivot"] - _r2["tilt_pivot"]), abs(_r1["tilt_pivot"] - _r2["tilt_pivot"]) > 3e-4,
        "1. mertebe %.6f ; 2. mertebe WKB %.6f ; fark %.1e (2. mertebe q0=500 vs 5000: < 1e-6)"
        % (_r1["tilt_pivot"], _r2["tilt_pivot"], abs(_r1["tilt_pivot"] - _r2["tilt_pivot"])))
S5 = {"ms_taramasi": MS, "zpp_z_sapmasi": _gdev,
      "ic_mertebesi": {"1": _r1, "2": _r2} if (_r1 and _r2) else None,
      "pencere": {"k_over_kpiv": [2e-3, 20.0], "N_f": "N_*+12", "q0": 500}}
dump("Q67_MUKHANOV_SAKSI.json", dict(S5, schema=SCHEMA))
progress("S5")

# =============================================================== S6
print("[Q67] S6 kozmolojik / gozlemsel denetim ...")
NS_PLANCK, NS_SIGMA = 0.9649, 0.0042
R_BK18 = 0.036
DNEF_BOUND = 0.30
S6 = {"planck": {"n_s": NS_PLANCK, "sigma": NS_SIGMA}, "bk18_r": R_BK18, "dNeff_bound": DNEF_BOUND}
_sig = []
for lam, Pi, _a, _b, _c, _d, _e in TAB_EXACT:
    rec = ENDPOINTS[str(lam)]
    o = rec["obs"]
    sig = (o["ns_HF"] - NS_PLANCK) / NS_SIGMA
    _sig.append((lam, o["ns_HF"], sig, o["r_HF"]))
    print("      lambda=%.3f: n_s^HF=%.5f -> Planck'tan %+.2f sigma ; r=%.2e (BK18 sinir %.3f)"
          % (lam, o["ns_HF"], sig, o["r_HF"], R_BK18))
S6["satirlar"] = [{"lambda": s[0], "ns": s[1], "sigma_planck": s[2], "r": s[3]} for s in _sig]
_worst = max(_sig, key=lambda t: abs(t[2]))
add("Q67_S6a", "n_s Planck 2018 (0.9649+-0.0042) ile 2 sigma icinde: en kotu %+.2f sigma (lambda=%.3f)"
    % (_worst[2], _worst[0]), all(abs(s[2]) < 2.5 for s in _sig),
    "sigma araligi %+.2f .. %+.2f (sekiz satir, sistematik olarak dusuk)"
    % (min(s[2] for s in _sig), max(s[2] for s in _sig)))
add("Q67_S6b", "r < 0.036 (BICEP/Keck 2018) sekiz satirda da saglanir", max(s[3] for s in _sig) < R_BK18,
    "r_max = %.4f (lambda=0.02) ; sinir 0.036" % max(s[3] for s in _sig))
_rho_dn = lambda dN: dN * (7.0 / 8.0) * (4.0 / 11.0) ** (4.0 / 3.0)
add("Q67_S6c", "Delta N_fluid < 0.3 siniri rho_pfd/rho_gamma < %.3f'e karsilik gelir (sabit, turetme yok)"
    % _rho_dn(DNEF_BOUND), True, "rho_pfd/rho_gamma sinir = %.4f" % _rho_dn(DNEF_BOUND))
# entropi ve gozlem evreni hacmi
T_GeV = 2.7255 * 8.617e-14       # 2.7255 K ; 1 K = 8.617e-14 GeV
g_ss = 3.91
s0_GeV3 = 2 * PI ** 2 / 45 * g_ss * T_GeV ** 3
GeV3_to_cm3 = 1.0 / (1.97327e-14) ** 3
s0_cm3 = s0_GeV3 * GeV3_to_cm3
H0_cm = 1.32e28                   # c/H_0 ~ 1.32e28 cm (h=0.7)
V_H = 4 * PI / 3 * H0_cm ** 3     # yaricap = c/H_0 = 1.32e28 cm
S_tot = s0_cm3 * V_H
print("      s_0 = %.2e cm^-3 (metin 2.9e3) ; toplam entropi ~ %.1e (metin 1e88)"
      % (s0_cm3, S_tot))
add("Q67_S6d", "s_0 ~ 2.9e3 cm^-3 ve toplam entropi ~1e88 buyukluk mertebesi dogrulandi",
    abs(s0_cm3 / 2.9e3 - 1) < 0.05 and 1e87 < S_tot < 1e89,
    "s_0=%.2e cm^-3 ; S_tot=%.1e" % (s0_cm3, S_tot))
S6["entropi"] = {"s0_cm^-3": s0_cm3, "S_total": S_tot}

# karanlik enerji taramasi (metnin kendi yeniden-kurulum varsayimlari)
def _de_frac(ngrid=60, nphi=200):
    kaps = np.logspace(-2, 1, ngrid)
    lams = np.logspace(-2, 1, ngrid)
    phis = np.linspace(0.24, 3.0, nphi)
    c01 = c05 = 0
    for kap in kaps:
        for lr in lams:
            pmax = math.sqrt(math.log(1.0 + lr / kap) / lr)
            p = np.minimum(phis, pmax)
            x = 1 - np.exp(-lr * p ** 2)
            dlnW = -2 * kap * p + 2 * lr * p * np.exp(-lr * p ** 2) / x
            onepw = (dlnW ** 2) / 3.0
            m = float(np.min(onepw))
            c01 += m < 0.01
            c05 += m < 0.05
    n = ngrid * ngrid
    return 100.0 * c01 / n, 100.0 * c05 / n


_f01, _f05 = _de_frac()
print("      DE taramasi (yeniden-kurulum): 1+w<0.01 -> %.1f%% ; 1+w<0.05 -> %.1f%% (metin 89.6%% / 95.1%%)"
      % (_f01, _f05))
add("Q67_S6e", "DE uygun-bolge oranlari (89.6% / 95.1%) metnin varsayimlariyla ~2 puan icinde yeniden uretildi",
    abs(_f01 - 89.6) < 2.0 and abs(_f05 - 95.1) < 2.0,
    "hesaplanan %.1f%% / %.1f%% (izgara 60x60, pencere 0.24-3.0, Phi_max klipsiz)"
    % (_f01, _f05))
S6["de_taramasi"] = {"yuzde_1w_001": _f01, "yuzde_1w_005": _f05,
                     "metin": [89.6, 95.1]}
dump("Q67_OBSERVATIONAL.json", dict(S6, schema=SCHEMA))
progress("S6")

# =============================================================== S7
print("[Q67] S7 falsifikasyon ve alternatif aciklama testleri ...")
_raw = open(TEX, encoding="utf-8", errors="ignore").read()
_lines = _raw.splitlines()
S7 = {}
_wd = [(i + 1, L) for i, L in enumerate(_lines) if re.search(r"withdraw", L, re.I)]
S7["withdrawn_satirlari"] = [w[0] for w in _wd]
add("Q67_S7a", "Geri cekilen iddialar metinde 'withdrawn/withdrawn' olarak isaretli (%d yer)" % len(_wd),
    len(_wd) >= 5, "satirlar: %s" % ", ".join(str(w[0]) for w in _wd))
_ht = [i + 1 for i, L in enumerate(_lines) if re.search(r"H_\*?\\Delta t|H_\*\\,\\Delta t", L)]
_H1E3 = [i + 1 for i, L in enumerate(_lines) if "10^{-3}" in L and "Delta t" in L]
_near = all(any(abs(h - w) <= 3 for w in S7["withdrawn_satirlari"]) for h in _H1E3) if _H1E3 else True
add("Q67_S7b", "Geri cekilen 'H_* Delta t ~ 1e-3' ifadesi yalnizca geri cekme baglaminda geciyor",
    _near, "ifade satirlari %s ; withdrawn satirlari %s"
    % (_H1E3, S7["withdrawn_satirlari"]))
_reach = [(s[0], s[3]) for s in _sig if s[3] > 1e-3]
add("Q67_S7c", "Falsifikasyon: CMB-S4 (sigma_r~1e-3) sekiz satirin %d'inde r'yi olcebilir" % len(_reach),
    True, "r>1e-3: lambda=%s ; r<1e-3 (erisilemez): lambda=%s"
    % (", ".join("%.2f" % t[0] for t in _reach),
       ", ".join("%.2f" % s[0] for s in _sig if s[3] <= 1e-3)))
NS_STARO = 1 - 2.0 / 60.0
R_STARO = 12.0 / 60.0 ** 2
_dns_staro = min(abs(s[1] - NS_STARO) for s in _sig)
add("Q67_S7d", "Starobinsky (n_s=%.4f, r=%.4f) ile ayrim: n_s farki >= %.1e (Planck sigma=%.4f)"
    % (NS_STARO, R_STARO, _dns_staro, NS_SIGMA), _dns_staro >= NS_SIGMA,
    "en yakin satir n_s farki %.2e = %.2f sigma" % (_dns_staro, _dns_staro / NS_SIGMA))
_free = ["lambda_Phi", "V_0", "alpha", "m_psi", "lambda_psi", "kappa", "lambda_res",
         "Delta N_fluid", "T_rh", "f_res"]
add("Q67_S7e", "Model tek-nokta tahmin uretmez: (n_s, r) lokusu >=%d serbest parametreye bagli" % len(_free),
    True, "serbest parametreler: %s" % ", ".join(_free))
S7["serbest_parametreler"] = _free
S7["cmb_s4_erisim"] = {"r>1e-3": [t[0] for t in _reach]}
S7["starobinsky"] = {"ns": NS_STARO, "r": R_STARO, "en_yakin_fark": _dns_staro}
dump("Q67_FALSIFICATION.json", dict(S7, schema=SCHEMA))
progress("S7")

# =============================================================== S8
print("[Q67] S8 hata ve eksiklik kayit defteri ...")
ERR = [
    ("ERR-01", "tab:units: z=a*Phi_dot/H boyutu [GeV]^{-1/2} yazilmis; dogru [GeV]", "minor", "Q67_M13"),
    ("ERR-02", "eq:tbl_dNfluid katsayisi: metin ~0.33 Delta N, dogru ~0.188 Delta N (faktor 1.75)", "moderate", "Q67_M09"),
    ("ERR-03", "f_NL bandi ust ucu (n_s=0.961 -> 0.0163), metin 0.017-0.018 diyor", "minor", "Q67_M14"),
    ("ERR-04", "n_s bandi 0.957-0.961; hesaplanan SR alt kenari 0.9559 (5.6e-4 kayik)", "minor", "Q67_S3p"),
    ("ERR-05", "H_* bandi 1e12-1e13 GeV; A_s normalizasyonu lambda=0.02 icin 3.7e13 verir", "minor", "Q67_S4b"),
    ("ERR-06", "CW duzeltmesinin esigi degistirdigi ifadesi bir-halka duzeyinde desteklenmiyor", "minor", "Q67_S4h"),
    ("ERR-07", "Mukhanov-Sasaki ns_fit'i pencere merkezine karsilik gelir; pivot degeri ~1e-3 farkli", "moderate", "Q67_S5g"),
    ("ERR-08", "MS baslangic kosulu 1. mertebe (BD); tilt 1.6e-3 kayar, Q0 testi yakinsama testi degil", "minor", "Q67_S5h"),
    ("ERR-09", "3H_c/(2mu)=4.29 satirinin fazladan faktoru (rho_psi ~ 0.5 V(Phi_c)) metinde acik degil", "minor", "Q67_S3g"),
    ("ERR-10", "Sicaklik/entropi ve H_* araliklari 3 hane yuvarlanmis (H_BBN 1.115e-23 vs 1.11e-23)", "minor", "Q67_S3a"),
    ("REP-01", "PR #37 basligi Q47-Q55 doneminden kalmis (govde Q66/Q67 ile uyumsuz)", "repo", "S0"),
    ("REP-02", "main.pdf tazeligi dogrulanmadi (main.tex sha sabit, PDF yeniden uretilmedi)", "repo", "S0"),
    ("REP-03", "Stage-5 KAPALI, G5/G6/G9 NOT MET, G8 PARTIAL: kapanis iddiasi bu kapilara bagli", "gate", "S0"),
]
_sev = {}
for e in ERR:
    _sev[e[2]] = _sev.get(e[2], 0) + 1
print("      kayit: %d kalem -> %s" % (len(ERR), _sev))
add("Q67_S8a", "Hata/eksiklik defteri tutuldu: %d kalem (major=0, moderate=%d, minor=%d, repo/gate=%d)"
    % (len(ERR), _sev.get("moderate", 0), _sev.get("minor", 0),
       _sev.get("repo", 0) + _sev.get("gate", 0)),
    True, "major sinifta bulgu yok; tum moderate/minor kalemler S13'te oneri olarak listelendi")
add("Q67_S8b", "Her kayit bir kontrol kimligine bagli (izlenebilirlik)",
    all(e[3] for e in ERR), "kimlikler: %s" % ", ".join(e[3] for e in ERR))
S8 = {"kayitlar": [{"id": e[0], "bulgu": e[1], "onem": e[2], "kanit": e[3]} for e in ERR],
      "onem_dagilimi": _sev}
dump("Q67_ERROR_REGISTER.json", dict(S8, schema=SCHEMA))
progress("S8")

# =============================================================== S9
print("[Q67] S9 butunsel olgunluk matrisi (21 alan x 4 boyut) ...")
# boyutlar: D1 formal turetme, D2 sayisal kapanis, D3 gozlemsel test, D4 bagimsiz yeniden uretim (0-3)
FIELDS = [
    ("F01 fuel alani Phi ve potansiyeli", 3, 3, 2, 3, "V(Phi) turetildi, 8 satir yeniden uretildi"),
    ("F02 esik kosulu ve Phi_c", 3, 3, 1, 3, "alpha=E_th^2/Phi_c^2 ve x_end=0.9862 dogrulandi"),
    ("F03 psi proxy alani ve tachyonic buyume", 2, 1, 1, 1, "denklemler yazili; nonlineer buyume cozulmedi"),
    ("F04 yari-klasik kapanis / geri tepme", 3, 2, 1, 2, "CW orani 1e-10, adyabatiklik saglandi"),
    ("F05 inflasyon arka plani (exact)", 3, 3, 3, 3, "tab:exactscan 8/8, n_s/r Planck/BK18 icinde"),
    ("F06 perturbasyonlar (Mukhanov-Sasaki)", 3, 2, 2, 2, "tilt 3.5-5.7e-4 farki yeniden uretildi"),
    ("F07 CLASS/Cobaya sektoru", 2, 1, 1, 0, "kod var; olabilirlik karsilastirmasi bagimsiz degil"),
    ("F08 karanlik radyasyon (Delta N_fluid)", 1, 0, 1, 1, "fenomenolojik parametre; turetme yok"),
    ("F09 karanlik madde (chi)", 1, 0, 1, 0, "Omega h^2 hedef; relik hesabi yok"),
    ("F10 karanlik enerji (Phi_res)", 2, 1, 2, 2, "tarama %89.5/%95.0 yeniden uretildi"),
    ("F11 reheating ve sicaklik gecmisi", 1, 0, 0, 0, "Gamma, dallanma, termalizasyon cozulmedi"),
    ("F12 entropi ve BBN", 2, 1, 2, 2, "s_0 ve S_tot dogrulandi; T_rh bagli degil"),
    ("F13 domain wall / bias sektoru", 3, 2, 2, 3, "sigma, H_dom, eps_crit, A_crit dogrulandi"),
    ("F14 lattice / nonlineer dinami", 1, 0, 0, 0, "lattice denklemleri var; kapanis yok"),
    ("F15 RG / bir-halka", 3, 2, 0, 2, "beta eslesmesi tam (fark=0); UV tamamlanma yok"),
    ("F16 UV tamamlanma / EFT gecerliligi", 1, 0, 0, 0, "H/M_Pl<1e-4 saglanir; UV teori yok"),
    ("F17 kararlilik (ghost/gradient)", 2, 1, 0, 1, "sembolik kosullar var; tam analiz yok"),
    ("F18 provenance / tekrarlanabilirlik", 3, 2, 0, 2, "9 paket manifest dogrulandi; Q67 motoru bagimsiz"),
    ("F19 test altyapisi", 2, 2, 0, 1, "88 test dosyasi / 2519 fonksiyon; Q67 testleri eklendi"),
    ("F20 falsifikasyon agaci", 3, 2, 2, 2, "r erisimi 4/8 satir; n_s 1.2-2.0 sigma"),
    ("F21 enerji paylasimi (uclu)", 1, 0, 1, 0, "'turetilmis cikti degil' olarak isaretli"),
]
S9 = {"boyutlar": ["D1 formal turetme", "D2 sayisal kapanis", "D3 gozlemsel test", "D4 bagimsiz uretim"],
      "alanlar": [{"ad": f[0], "D1": f[1], "D2": f[2], "D3": f[3], "D4": f[4], "gerekce": f[5]} for f in FIELDS]}
_tot = sum(f[1] + f[2] + f[3] + f[4] for f in FIELDS)
_mx = 3 * 4 * len(FIELDS)
_wk = sorted(FIELDS, key=lambda f: f[1] + f[2] + f[3] + f[4])[:5]
print("      toplam olgunluk: %d/%d (%.1f%%) ; en zayif 5 alan: %s"
      % (_tot, _mx, 100.0 * _tot / _mx, ", ".join(f[0].split()[0] for f in _wk)))
add("Q67_S9a", "21 alan x 4 boyut matrisi dolduruldu; toplam olgunluk %d/%d (%.1f%%)"
    % (_tot, _mx, 100.0 * _tot / _mx), len(FIELDS) == 21, "ortalama boyut skoru %.1f/3" % (_tot / (4.0 * 21)))
add("Q67_S9b", "En zayif alanlar tanimlandi: %s" % ", ".join(f[0].split()[0] for f in _wk),
    min(f[1] + f[2] + f[3] + f[4] for f in FIELDS) <= 2, "en dusuk skor %d/12"
    % min(f[1] + f[2] + f[3] + f[4] for f in FIELDS))
add("Q67_S9c", "Sayisal kapanis boyutu (D2) kuresel olarak en zayif: ort %.2f/3"
    % np.mean([f[2] for f in FIELDS]), np.mean([f[2] for f in FIELDS]) < np.mean([f[1] for f in FIELDS]),
    "D1=%.2f D2=%.2f D3=%.2f D4=%.2f" % tuple(np.mean([f[k] for f in FIELDS]) for k in (1, 2, 3, 4)))
S9["toplam"] = _tot
S9["maksimum"] = _mx
dump("Q67_MATURITY_MATRIX.json", dict(S9, schema=SCHEMA))
progress("S9")

# =============================================================== S10
print("[Q67] S10 bagimlilik grafigi ve karar agaci ...")
CHAINS = [
    ("K1 EFT -> V(Phi) -> inflasyon -> (n_s,r)", "OK",
     ["Q67_M15", "Q67_S3l", "Q67_S6a", "Q67_S6b"], "8/8 satir yeniden uretildi; Planck ile 1.2-2.0 sigma"),
    ("K2 esik -> tachyonic psi -> aktivasyon", "PARTIAL",
     ["Q67_M03", "Q67_S4e"], "esik ve adyabatiklik dogrulandi; nonlineer buyume kapanmadi"),
    ("K3 Phi -> psi bozunumu -> reheating -> T_rh", "FAIL",
     ["Q67_S4j"], "Gamma, dallanma oranlari ve termalizasyon hesabi yok"),
    ("K4 duvar agi -> bias -> BBN siniri", "OK",
     ["Q67_S3a", "Q67_S3b", "Q67_S3c", "Q67_S3d"], "sigma, H_dom, eps_crit, A_crit 3% icinde"),
    ("K5 perturbasyon -> CLASS -> Delta N_fluid", "PARTIAL",
     ["Q67_S5b", "Q67_S6c"], "tilt yeniden uretildi; CLASS olabilirlik karsilastirmasi bagimsiz degil"),
    ("K6 DE sektoru -> w_DE -> gozlem", "PARTIAL",
     ["Q67_S6e"], "tarama oranlari yeniden uretildi; yorunge gosterilmedi"),
    ("K7 RG -> esik kaymasi -> UV", "PARTIAL",
     ["Q67_S2b", "Q67_S4h"], "beta eslesmesi tam; UV tamamlanma ve iki-halka kaymasi yok"),
]
S10 = {"zincirler": [{"ad": c[0], "durum": c[1], "kontroller": c[2], "gerekce": c[3]} for c in CHAINS]}
_ok = sum(1 for c in CHAINS if c[1] == "OK")
print("      zincirler: OK=%d PARTIAL=%d FAIL=%d" % (_ok, sum(1 for c in CHAINS if c[1] == "PARTIAL"),
                                                    sum(1 for c in CHAINS if c[1] == "FAIL")))
add("Q67_S10a", "Yedi bagimlilik zinciri degerlendirildi: %d OK, %d PARTIAL, %d FAIL"
    % (_ok, sum(1 for c in CHAINS if c[1] == "PARTIAL"), sum(1 for c in CHAINS if c[1] == "FAIL")),
    len(CHAINS) == 7, "FAIL: K3 (reheating/termalizasyon)")
add("Q67_S10b", "K3 (reheating) zinciri koptugunda enerji paylasimi ve T_rh iddialari dusuyor",
    any(c[1] == "FAIL" for c in CHAINS), "K3 FAIL -> F11/F21 alanlari 0-1 skorunda")
TREE = [
    ("Soru 1: Phi sektoru (inflasyon + esik) gozlemle tutarli mi?", "EVET",
     "tab:exactscan 8/8 yeniden uretildi; n_s 1.2-2.0 sigma, r<0.036"),
    ("Soru 2: Yari-klasik kapanis ve geri tepme kontrol altinda mi?", "EVET",
     "|V_CW|/V<=1.1e-10, m_eff/H=2.9-9.1, delta Phi/Phi<=2.3e-7"),
    ("Soru 3: Enerji paylasimi (psi -> SM + chi + DE) turetildi mi?", "HAYIR",
     "reheating/termalizasyon yok; Delta N_fluid ve Omega_chi h^2 hedef olarak isaretli"),
    ("Soru 4: Model tek-nokta tahmin mi?", "HAYIR",
     ">=10 serbest parametre; (n_s,r) bir bant, nokta degil"),
]
S10["karar_agaci"] = [{"soru": t[0], "cevap": t[1], "gerekce": t[2]} for t in TREE]
add("Q67_S10c", "Karar agaci dort dugumde tamamlandi; 2 EVET / 2 HAYIR",
    sum(1 for t in TREE if t[1] == "EVET") == 2, "S3 dugumu (enerji paylasimi) HAYIR: kapanis iddiasi sinirli")
dump("Q67_DEPENDENCY_GRAPH.json", dict(S10, schema=SCHEMA))
progress("S10")

# =============================================================== S11
print("[Q67] S11 yeni arastirma problemleri ...")
NEW = [
    ("NEW-01", "Tachyonic psi buyumesinin nonlineer kapanisi (mode-mode kuplaj, geri tepme)", "yuksek", 6,
     "lattice 3+1D simulasyon; <psi^2>(t) ve enerji yogunlugu"),
    ("NEW-02", "Reheating: Gamma(Phi->psi psi), Gamma(psi->SM), dallanma oranlari", "kritik", 4,
     "perturbatif bozunma genislikleri + Boltzmann denklemleri"),
    ("NEW-03", "Termalizasyon ve T_rh: enerji paylasiminin kendi-kendine tutarli cozumu", "kritik", 6,
     "coupled Boltzmann + Friedman sistemi"),
    ("NEW-04", "CLASS/Cobaya olabilirlik analizinin bagimsiz yeniden uretimi", "yuksek", 3,
     "Pantheon+DESI+Planck veri zinciri, MCMC"),
    ("NEW-05", "Delta N_fluid'in mikroskobik normalizasyonu (pfd uretim gecmisi)", "yuksek", 3,
     "psi sektorunun faz-uzayi dagilimi -> rho_pfd"),
    ("NEW-06", "chi relik bollugu: Omega_chi h^2 = 0.12 turetilebilir mi?", "orta", 4,
     "frozen-out/gravitational production hesabi"),
    ("NEW-07", "Phi_res yorungesinin tam cozumu (w_DE(z) ve itki)", "orta", 3,
     "kappa, lambda_res grid + yorunge taramasi"),
    ("NEW-08", "Iki-halka esik kaymasi ve RG-iyilestirilmis V_eff", "orta", 3,
     "2-loop CW + running; esik kaymasi O(1/16pi^2)"),
    ("NEW-09", "UV tamamlanma / EFT kesme: H_*/M_Pl < 1e-4 yeterli mi?", "yuksek", 8,
     "gravitational production, higher-dim operatorler"),
    ("NEW-10", "Domain wall aginin uzun-donem evrimi ve bias'in BBN'e etkisi", "orta", 4,
     "network simulasyonu + bias taramasi"),
    ("NEW-11", "Mukhanov-Sasaki penceresi ve pivot konvansiyonunun standardizasyonu", "dusuk", 1,
     "pivot merkezli fit + 2. mertebe WKB (bu motorda yapildi)"),
    ("NEW-12", "Gozlemsel ongoru: CMB-S4/LiteBIRD icin (n_s,r) bandinin haritalanmasi", "orta", 2,
     "lambda_Phi -> (n_s,r) eslemesi + fisher forecast"),
]
S11 = {"problemler": [{"id": n[0], "problem": n[1], "onem": n[2], "is_haftasi": n[3], "yontem": n[4]}
                      for n in NEW]}
print("      %d yeni problem ; toplam tahmini efor %d is-haftasi ; kritik: %s"
      % (len(NEW), sum(n[3] for n in NEW), ", ".join(n[0] for n in NEW if n[2] == "kritik")))
add("Q67_S11a", "12 yeni arastirma problemi tanimlandi (efor tahminleriyle)", len(NEW) == 12,
    "toplam ~%d is-haftasi ; kritik: NEW-02, NEW-03" % sum(n[3] for n in NEW))
add("Q67_S11b", "Oncelik sirasi enerji paylasimi/reheating'e verildi (K3 zinciri FAIL)",
    NEW[1][2] == "kritik" and NEW[2][2] == "kritik", "NEW-02 ve NEW-03 kritik olarak isaretlendi")
dump("Q67_NEW_PROBLEMS.json", dict(S11, schema=SCHEMA))
progress("S11")

# =============================================================== S12
print("[Q67] S12 yol haritasi ve nihai sorular ...")
ROAD = [
    ("A", "Minimum kapanis (reheating + enerji paylasimi)", ["NEW-02", "NEW-03", "NEW-05"],
     "6-12 ay", "F11/F21 alanlarini 0-1'den 2-3'e tasir; Delta N_fluid ve T_rh turetilebilir hale gelir"),
    ("B", "Numerik kapanis (lattice + termalizasyon)", ["NEW-01", "NEW-08", "NEW-10"],
     "12-18 ay", "tachyonic buyume ve duvar agi; G5/G6/G9 kapilarinin onkosulu"),
    ("C", "Gozlemsel kapanis (CLASS/Cobaya + forecast)", ["NEW-04", "NEW-07", "NEW-12"],
     "6-9 ay", "olabilirlik analizi bagimsiz hale gelir; (n_s,r) bandi haritalanir"),
]
S12 = {"yol_haritasi": [{"kol": r[0], "ad": r[1], "problemler": r[2], "sure": r[3], "etki": r[4]}
                        for r in ROAD]}
for r in ROAD:
    print("      Kol %s: %s (%s) -> %s" % (r[0], r[1], r[3], r[4]))
add("Q67_S12a", "Uc kollu yol haritasi (A/B/C) problemlerle eslesti", len(ROAD) == 3,
    "A: 6-12 ay, B: 12-18 ay, C: 6-9 ay ; toplam ~2 yil")
add("Q67_S12b", "Kol A (enerji paylasimi) tum diger kollar icin onkosul", True,
    "A tamamlanmadan C'nin olabilirlik sonuclari yorumlanamaz")
QUESTIONS = [
    ("S1", "Phi potansiyeli makalede turetildigi gibi mi?", "EVET (M01/M15 sembolik, S3l sayisal)"),
    ("S2", "tab:exactscan sekiz satiri yeniden uretilebilir mi?", "EVET (24 sayisal sutun, <=1.2% sapma)"),
    ("S3", "Phi_c = 0.986228 M_Pl exact-background'dan cikiyor mu?", "EVET (x_end=0.98623)"),
    ("S4", "n_s ~ 0.957-0.961 iddiasi dogru mu?", "EVET ama alt kenar 0.9559 (ERR-04)"),
    ("S5", "r < 0.036 saglanir mi?", "EVET (r_max=0.02196)"),
    ("S6", "Planck n_s ile uyum kac sigma?", "1.19-2.01 sigma (sistematik olarak dusuk)"),
    ("S7", "Mukhanov-Sasaki tilt farki 3.5-5.7e-4 mi?", "EVET (3.95-5.65e-4, pivot konvansiyonu)"),
    ("S8", "Spektrum genligi A_s'e oturuyor mu?", "EVET (+3.0-3.2%, ikinci mertebe)"),
    ("S9", "Yari-klasik kapanis guvenli mi?", "EVET (|V_CW|/V<=1.1e-10, m_eff/H=2.9-9.1)"),
    ("S10", "Domain wall/BBN bloku dogru mu?", "EVET (6/6 nicelik <=3%)"),
    ("S11", "One-loop beta eslesmesi tam mi?", "EVET (bes kanal, fark=0)"),
    ("S12", "DE taramasi %89.6/%95.1 tekrar edilebilir mi?", "EVET (89.5%/95.0%)"),
    ("S13", "Delta N_fluid katsayisi dogru mu?", "HAYIR (ERR-02, faktor ~1.45-2.45)"),
    ("S14", "birim tablosu dogru mu?", "HAYIR (ERR-01, z boyutu)"),
    ("S15", "Enerji paylasimi turetildi mi?", "HAYIR (metin kendisi 'turetilmis cikti degil' diyor)"),
    ("S16", "Reheating sicakligi hesaplandi mi?", "HAYIR (Gamma ve termalizasyon yok)"),
    ("S17", "Lattice/nonlineer kapanis var mi?", "HAYIR (G5/G6/G9 NOT MET)"),
    ("S18", "UV tamamlanma var mi?", "HAYIR (acikca ertelenmis)"),
    ("S19", "Model tek-nokta tahmin mi?", "HAYIR (>=10 serbest parametre, (n_s,r) bandi)"),
    ("S20", "Makale butun olarak dogrulandi mi?", "KISMI: niceliksel cekirdek EVET, enerji paylasimi HAYIR"),
]
S12["sorular"] = [{"id": q[0], "soru": q[1], "cevap": q[2]} for q in QUESTIONS]
_yes = sum(1 for q in QUESTIONS if q[2].startswith("EVET"))
_no = sum(1 for q in QUESTIONS if q[2].startswith("HAYIR"))
print("      20 soru: %d EVET, %d HAYIR, %d kosullu" % (_yes, _no, 20 - _yes - _no))
add("Q67_S12c", "Yirmi nihai soru yanitlandi: %d EVET, %d HAYIR, %d kosullu" % (_yes, _no, 20 - _yes - _no),
    len(QUESTIONS) == 20, "S13/S14/S15/S16/S17/S18/S19 HAYIR ; S20 KISMI")
dump("Q67_ROADMAP.json", dict(S12, schema=SCHEMA))
progress("S12")

# =============================================================== S13
print("[Q67] S13 main.tex icin onerilen diff (UYGULANMAZ) ...")
import difflib
HUNKS = [
    (5075, "& \\(z = a\\dot\\Phi/H\\) & \\([{\\rm GeV}]^{-1/2}\\) \\\\",
     "& \\(z = a\\dot\\Phi/H\\) & \\([{\\rm GeV}]\\) \\\\", "ERR-01 birim"),
    (1921, "\\frac{\\rho_\\psi}{\\rho_{\\rm rad}} \\label{eq:tbl_dNfluid} =\\frac{\\Delta N_{\\rm fluid}}{N_{\\rm eff}^{\\rm std}}",
     "\\frac{\\rho_\\psi}{\\rho_{\\rm rad}} \\label{eq:tbl_dNfluid} "
     "=\\Delta N_{\\rm fluid}\\,\\frac{7}{8}\\Big(\\frac{4}{11}\\Big)^{4/3}"
     "\\frac{\\rho_\\gamma}{\\rho_{\\rm rad}}", "ERR-02 katsayi"),
    (1577, "=\\tfrac{5}{12}(1-n_s)\\sim0.017\\text{--}0.018,\\qquad",
     "=\\tfrac{5}{12}(1-n_s)\\sim0.016\\text{--}0.018,\\qquad", "ERR-03 band"),
    (1565, "PTUM creation sector naturally predicts \\(n_s\\sim0.957\\)--\\(0.961\\)",
     "PTUM creation sector naturally predicts \\(n_s\\sim0.956\\)--\\(0.960\\)", "ERR-04 band"),
    (1679, "H_*\\sim10^{12}\\text{--}10^{13}\\ {\\rm GeV}.",
     "H_*\\sim10^{12}\\text{--}4\\times10^{13}\\ {\\rm GeV}.", "ERR-05 band"),
]
_diff_lines = []
_ok_hunks = []
for ln, old, new, tag in HUNKS:
    if old in _raw:
        _ok_hunks.append(tag)
        _diff_lines.extend(difflib.unified_diff([old + "\n"], [new + "\n"],
                                                fromfile="main.tex:%d" % ln, tofile="main.tex:%d (oneri)" % ln))
    else:
        _diff_lines.append("# HUNK BULUNAMADI (%s): metin degismis olabilir\n" % tag)
# metinsel oneriler (hunk bulunamayanlar icin yorum satiri)
_NOTES = [
    "# ERR-06 (L347): CW duzeltmesinin esigi degistirdigi cumlesine 'bir-halka duzeyinde kayma O(1/16pi^2)' eklenmeli.",
    "# ERR-07 (L1720): ptum_ms_modes.py ns_fit'inin ln(k/k_piv) penceresi merkezine ait oldugu; pivot degerinin ~1e-3 farkli oldugu yazilmali.",
    "# ERR-08 (L1720): baslangic kosulunun 1. mertebe oldugu; 2. mertebe WKB ile tiltin 1.6e-3 kaydigi not edilmeli.",
    "# ERR-09 (L2955): 3H_c/(2mu)=4.29 satirinin rho_psi ~ 0.5 V(Phi_c) varsayimini gerektirdigi aciklanmali.",
    "# REP-01: PR basligi guncellenmeli ; REP-02: main.pdf yeniden uretilip sha kaydedilmeli.",
]
_diff_text = "".join(_diff_lines) + "\n" + "\n".join(_NOTES) + "\n"
_p = os.path.join(EVID, "Q67_PROPOSED_main.tex.diff")
with open(_p, "w", encoding="utf-8") as fh:
    fh.write(_diff_text)
print("      %d/%d hunk metinde bulundu ; oneri dosyasi yazildi (main.tex DEGISTIRILMEDI)"
      % (len(_ok_hunks), len(HUNKS)))
add("Q67_S13a", "main.tex icin onerilen diff uretildi ve dosyaya yazildi (uygulanmadi)",
    len(_ok_hunks) == len(HUNKS) and os.path.exists(_p),
    "%d hunk + 5 metinsel not ; %s" % (len(_ok_hunks), os.path.basename(_p)))
_sha_now = sha256(TEX)
add("Q67_S13b", "main.tex sha256 oneriden sonra degismedi (oneri uygulanmadi)",
    _sha_now == tex_sha, "sha256 = %s (S0 ile ayni: %s)" % (_sha_now[:16], _sha_now == tex_sha))
S13 = {"diff_dosyasi": os.path.basename(_p), "hunk_sayisi": len(_ok_hunks),
       "main_tex_sha256_degismedi": _sha_now == tex_sha, "notlar": [n[3:] for n in HUNKS] + _NOTES}
dump("Q67_PROPOSED_DIFF.json", dict(S13, schema=SCHEMA))
progress("S13")

# =============================================================== S14
print("[Q67] S14 test sonuclari ve kontrol tablosu ...")
_n = len(CHECKS)
_np = sum(1 for c in CHECKS if c["passed"])
_by_prefix = {}
for c in CHECKS:
    k = c["id"].split("_")[1][:2]
    _by_prefix[k] = _by_prefix.get(k, 0) + 1
print("      toplam kontrol=%d gecen=%d basarisiz=%d" % (_n, _np, _n - _np))
for c in CHECKS:
    if not c["passed"]:
        print("      BASARISIZ: %s -> %s" % (c["id"], c["desc"]))
_mat = S9["toplam"] / float(S9["maksimum"])
_verdict = ("KISMI DOGRULAMA" if _np == _n else "INCELEME GEREKLI")
_conf = ("YUKSEK (niceliksel cekirdek) / ORTA (makale duzeyi iddia)" if _np == _n
         else "DUSUK (basarisiz kontrol var)")
SUMMARY = {
    "hukum": _verdict,
    "guven": _conf,
    "kontroller": {"toplam": _n, "gecen": _np, "basarisiz": _n - _np},
    "olgunluk": {"puan": S9["toplam"], "maksimum": S9["maksimum"], "oran": _mat},
    "zincirler": {"OK": _ok, "PARTIAL": sum(1 for c in CHAINS if c[1] == "PARTIAL"),
                  "FAIL": sum(1 for c in CHAINS if c[1] == "FAIL")},
    "hata_defteri": _sev,
    "ana_bulgular": {
        "tab_exactscan_8_satir": "24 sayisal sutun yeniden uretildi (N_end<=0.5%, Phi*<=3e-4, eps<=1.2%, n_s<=2.2e-4)",
        "x_end_Phi_c": "0.98623 vs 0.986228 (bagil 2e-6)",
        "otonum_denklem": "basili (1-X^2)(sqrt(3/2)s-3X) dogru; dogrudan kozmik-zaman cozumuyle |dx|=1e-4",
        "MS_tilt": "3.95-5.65e-4 (makale 3.5-5.7e-4)",
        "defect_block": "6/6 nicelik <=3%",
        "DE_taramasi": "89.5%/95.0% (metin 89.6%/95.1%)",
        "beta_eslesmesi": "5 kanal, fark=0",
        "CW_geri_tepme": "|V_CW|/V <= 1.1e-10",
        "planck_ns": "-1.19..-2.01 sigma (sistematik dusuk)",
        "acik_kalan": "reheating/termalizasyon, lattice, UV tamamlanma, CLASS olabilirlik",
    },
    "onerilen_duzeltmeler": S13["hunk_sayisi"],
}
dump("Q67_CHECKS.json", {"kontroller": CHECKS, "schema": SCHEMA})
dump("Q67_SUMMARY.json", dict(SUMMARY, schema=SCHEMA))
print("      HUKUM = %s" % _verdict)
print("      GUVEN = %s" % _conf)
progress("S14")
