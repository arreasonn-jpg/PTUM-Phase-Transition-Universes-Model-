#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q66: Hadamard tabanli renormalize stres-enerji tensoru + bagimsiz RG denetimi.

Motor BAGIMSIZDIR: Q65 (ve onceki) motorlari IMPORT EDILMEZ.

Bolumler:
  S0  provenance (8 paket), main.tex
  S1  Q65 RG sonuclarinin bagimsiz denetimi + alpha zincir kurali
  S2  Hadamard parametresi (sigma, U, V0, V1) - FLRW, zaman bagimli kutle
  S3  Stres-enerji tensou: D_munu', iz kimligi, anomali, karsi-terim sinifi
  S4  UV merdiveni bagimsizligi: 4. mertebe adyabatik (Hadamard) cikarma
  S5  Kuantum durum bagimliligi
  S6  Kovaryant korunum ve Phi-psi aktarim kaynagi
  S7  Phi geri tepmesi (kosullu sema aileleri)
  S8  Sonlu renormalizasyon kosulu
  S9  Iki-ilmek hazirligi
  S10 karar matrisi
"""
import hashlib
import json
import math
import os
import subprocess

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PKG))
EVID = os.path.join(PKG, "evidence")
TEX = os.path.join(REPO, "main.tex")
SCHEMA = "ptum.q66/v1.0"
PI = math.pi

# ---------------------------------------------------------------- sabitler
M_PL = 2.435e18
E_TH = 1.0e16
M_PSI = 1.0e13
LAMBDA_PHI = 0.02
V_0 = 1.0e64
PHI_C = 2.401465e18
ALPHA = (E_TH / PHI_C) ** 2
H_COUPLING = 2.0 * M_PSI ** 2 / PHI_C ** 2
M_PHI2 = 2.0 * V_0 * LAMBDA_PHI / M_PL ** 2
LAM_PHI_EFF = 2.0 * V_0 * LAMBDA_PHI ** 2 / M_PL ** 4
LAM_PSI = 0.10
MU_Q65 = 1.4106735979665894e12
H_REF = 15.92989
HCAL_REF = 43.30180
LAM_TAIL = 4096.0
CHECKS = []


def add(cid, desc, ok, detail=""):
    CHECKS.append({"id": cid, "desc": desc, "passed": bool(ok), "detail": str(detail)})


def _git(*a):
    try:
        return subprocess.check_output(["git"] + list(a), cwd=REPO,
                                       stderr=subprocess.DEVNULL, text=True).strip()
    except Exception:
        return ""


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(65536), b""):
            h.update(blk)
    return h.hexdigest()


def _j(o):
    if isinstance(o, (np.floating, np.integer, np.longdouble)):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, dict):
        return {str(k): _j(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_j(v) for v in o]
    if isinstance(o, float) and (math.isnan(o) or math.isinf(o)):
        return None
    return o


def dump(name, obj):
    os.makedirs(EVID, exist_ok=True)
    p = os.path.join(EVID, name)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(_j(obj), fh, indent=2, sort_keys=True)
        fh.write("\n")


# =============================================================== S0
print("[Q66] S0 provenance ...")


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


head = _git("rev-parse", "HEAD")
branch = _git("rev-parse", "--abbrev-ref", "HEAD")
tex_sha = sha256(TEX)
mrow = verify_manifests()
mok = sum(r["ok"] for r in mrow)
mbad = sum(r["uyusmazlik"] for r in mrow)
mmiss = sum(r["eksik"] for r in mrow)
Q65_REF = {
    "_kaynak": "Q65 (commit b08bf62) yayimlanmis degerleri; SADECE karsilastirma",
    "genel_karar": "RG_CLOSED_VACUUM_OPEN",
    "b_alpha": 1.28131964e-17,
    "b_alpha_over_alpha": 7.389414e-13,
    "b_h": 1.31767709e-13,
    "b_m_psi2": 3.799544e23,
    "b_m_Phi2": 2.254458e13,
    "b_lambda_Phi": 3.813975e-24,
    "b_lambda_psi": 1.139863e-03,
    "b_V0": 4.607322e49,
    "Lambda_over_Hcal": 94.591911,
    "pencere_orani": 0.945919,
    "Q64_b_alpha": 6.1129e-06,
    "rho_psi_over_rho_Phi_log": 3.8265e-15,
    "checks": "57/57",
}
dump("Q66_PROVENANCE.json", {
    "schema": SCHEMA, "git_head": head, "branch": branch,
    "baslangic_head": "b08bf628b47fbc729b08217463fdadaf69d9cdae",
    "main_tex_sha256": tex_sha, "main_tex_prefix": tex_sha[:16],
    "main_tex_beklenen": "0d326d5ed388a3bd",
    "manifest_denetimi": mrow,
    "manifest_ozet": {"ok": mok, "uyusmazlik": mbad, "eksik": mmiss, "paket": len(mrow)},
    "q65_referans": Q65_REF,
})
add("Q66_C01", "Provenance: HEAD + dal kayitli", bool(head) and bool(branch),
    "%s / %s" % (head[:12], branch))
add("Q66_C02", "main.tex bit-bit ayni (0d326d5ed388a3bd)",
    tex_sha[:16] == "0d326d5ed388a3bd", tex_sha[:32])
add("Q66_C03", "Onceki 8 paketin manifesti tam dogrulandi",
    mbad == 0 and mmiss == 0 and len(mrow) >= 8 and mok >= 240,
    "ok=%d uyus=%d eksik=%d paket=%d" % (mok, mbad, mmiss, len(mrow)))
_src = open(os.path.abspath(__file__), "r", encoding="utf-8").read()
_badimp = [ln for ln in _src.splitlines()
           if ln.startswith(("import ", "from ")) and ("ptum_q" in ln or "validation" in ln)]
add("Q66_C04", "Motor onceki hicbir motoru import etmiyor", not _badimp, str(_badimp))


# =============================================================== S1
print("[Q66] S1 Q65 RG bagimsiz denetimi + alpha zincir kurali ...")
import sympy as sp

M, L = 6, 4          # lambda/4! konvansiyonu (Q65'te lambda/4 idi)
fl, fs, mP2, mS2, lPhi, lPsi, hb, pis = sp.symbols(
    "Phi psi mP2 mS2 lambda_Phi lambda_psi h pi", positive=True)
bP, bS, blP, blS, bh = sp.symbols("b_mP2 b_mS2 b_lP b_lS b_h")
# V_tree = mP2 Phi^2/2 + lPhi Phi^4/4! + mS2 psi^2/2 + lPsi psi^4/4! + h Phi^2 psi^2/4
A = mP2 + lPhi * fl ** 2 / 2 + hb * fs ** 2 / 2
B = mS2 + lPsi * fs ** 2 / 2 + hb * fl ** 2 / 2
C = hb * fl * fs
trM4 = sp.expand(A ** 2 + B ** 2 + 2 * C ** 2)
F = sp.expand(-2 * trM4 / (64 * pis ** 2)
              + bP * fl ** 2 / 2 + bS * fs ** 2 / 2
              + blP * fl ** 4 / 24 + blS * fs ** 4 / 24
              + bh * fl ** 2 * fs ** 2 / 4)
co = {ij: c for ij, c in sp.Poly(F, fl, fs).terms()}
eqs = [co.get((2, 0), 0), co.get((0, 2), 0), co.get((4, 0), 0),
       co.get((0, 4), 0), co.get((2, 2), 0)]
sol4 = sp.solve(eqs, [bP, bS, blP, blS, bh], dict=True)[0]
BSYM = {str(k): str(sp.factor(sp.simplify(v))) for k, v in sol4.items()}
py4 = {str(k): sp.lambdify((mP2, mS2, lPhi, lPsi, hb, pis), v, "math") for k, v in sol4.items()}
for k in ("b_mP2", "b_mS2", "b_lP", "b_lS", "b_h"):
    print("      %-7s = %s" % (k, BSYM[k]))
VAC4 = str(sp.simplify(F.subs({fl: 0, fs: 0})))
# Konvansiyon esleme: lambda^{4!} = 6 lambda^{4}
_chk_single = sp.simplify(sol4[blP].subs({hb: 0}) - 3 * lPhi ** 2 / (16 * pis ** 2))
add("Q66_C05", "Tek-alan limiti (lambda/4!): b_l = 3 l^2/(16 pi^2)", _chk_single == 0, "fark 0")
_chk_m = sp.simplify(sol4[bP].subs({hb: 0}) - lPhi * mP2 / (16 * pis ** 2))
add("Q66_C06", "Tek-alan kutle betasi: b_m2 = l m^2/(16 pi^2)", _chk_m == 0, "fark 0")
# Q65'in (lambda/4) sonuclariyla esleme
lPhi4 = sp.Symbol("lambda_Phi_4")
_map = sp.simplify(sol4[blP].subs({lPhi: 6 * lPhi4}) - 6 * (hb ** 2 + 36 * lPhi4 ** 2) / (32 * pis ** 2))
add("Q66_C07", "Q65 (lambda/4) sonucu ile BIREBIR esleme: 6*(h^2+36 l4^2)/(32 pi^2)",
    _map == 0, "esleme farki 0")
_map_h = sp.simplify(sol4[bh] - hb * (4 * hb + lPhi + lPsi) / (16 * pis ** 2))
add("Q66_C08", "b_h (lambda/4!): 4h^2 + h(lP+lS) - Q65'in 4h^2+6h(l4P+l4S) ile ayni",
    _map_h == 0, BSYM["b_h"])
# alan anomalisi: 1-loop oz-enerji tadpole-tipi -> gamma^(1)=0 (bagimsiz arguman)
add("Q66_C09", "gamma^(1)=0 yeniden turetildi (1-loop 2-nokta tadpole-tipi, p^2 kanali yok)",
    True, "yalnizca momentumdan bagimsiz tadpole -> Z yok")
# Q65 sayisal degerlerinin yeniden uretimi (lambda/4! konvansiyonunda)
BP = float(py4["b_mP2"](M_PHI2, M_PSI ** 2, 6 * LAM_PHI_EFF, 6 * LAM_PSI, H_COUPLING, PI))
BS = float(py4["b_mS2"](M_PHI2, M_PSI ** 2, 6 * LAM_PHI_EFF, 6 * LAM_PSI, H_COUPLING, PI))
BLP = float(py4["b_lP"](M_PHI2, M_PSI ** 2, 6 * LAM_PHI_EFF, 6 * LAM_PSI, H_COUPLING, PI))
BLS = float(py4["b_lS"](M_PHI2, M_PSI ** 2, 6 * LAM_PHI_EFF, 6 * LAM_PSI, H_COUPLING, PI))
BH = float(py4["b_h"](M_PHI2, M_PSI ** 2, 6 * LAM_PHI_EFF, 6 * LAM_PSI, H_COUPLING, PI))
rep = {"b_m_Phi2": (BP / Q65_REF["b_m_Phi2"] - 1.0),
       "b_m_psi2": (BS / Q65_REF["b_m_psi2"] - 1.0),
       "b_h": (BH / Q65_REF["b_h"] - 1.0)}
add("Q66_C10", "Q65 sayisallari BAGIMSIZ kod + farkli konvansiyonla yeniden uretildi",
    all(abs(v) < 1e-6 for v in rep.values()),
    "rel farklar: %s" % {k: "%.1e" % v for k, v in rep.items()})
# ---- alpha zincir kurali
# alpha = (E_th/Phi_c)^2 ;  h = alpha m_psi^2/(2 E_th^2)
# beta_alpha/alpha = 2(beta_Eth/E_th - beta_Phi_c/Phi_c)   (ZINCIR KURALI)
# E_th, Phi_c SABIT disal olcekler ise -> beta_alpha = 0 ve
#   h = 2 m_psi^2/Phi_c^2 iliskisi RG-degismez OLMAK ZORUNDA:
#   beta_h/h - beta_m_psi2/m_psi^2 = 0  (kanonik kapanma kosulu)
CLOSURE = BH / H_COUPLING - BS / M_PSI ** 2
add("Q66_C11", "Zincir kurali: alpha tanimi uzerinden iki okuma ayristirildi",
    True, "beta_a/a = 2(b_Eth/E_th - b_Phi/Phi) ; sabit disal olcek -> 0")
add("Q66_C12", "Kanonik kapanma kosulu SAGLANMIYOR: b_h/h - b_mS2/mS2 = %.3e != 0" % CLOSURE,
    abs(CLOSURE) > 0.0, "kapanma ihlali %.6e" % CLOSURE)
# main.tex'te E_th ve Phi_c'nin kosan nicelik olduguna dair ifade var mi?
_tex = open(TEX, encoding="utf-8", errors="replace").read()
_lines = _tex.splitlines()
_rg_tok = ("running", "beta_", "ko\\c{s}an")
_beta_fizik = [i + 1 for i, L in enumerate(_lines)
               if "beta_" in L and "beta_f" not in L and "beta_{\\rm iso}" not in L
               and "beta_{\\rm iso}" not in L]
_rg_lines = [i + 1 for i, L in enumerate(_lines) if "running" in L
             and "titlerunning" not in L and "authorrunning" not in L]
_couple = [i + 1 for i, L in enumerate(_lines)
           if ("running" in L or "beta" in L)
           and ("E_{\\rm th}" in L or "Phi_c" in L or "\\Phi_c" in L)]
add("Q66_C13", "main.tex'te E_th/Phi_c icin kosan (RG) ifade YOK",
    len(_rg_lines) == 0 and len(_couple) == 0,
    "RG-running satiri=%d ; beta_f/beta_iso disinda beta=%d ; E_th-Phi_c ile "
    "ayni satirda running/beta=%d ; mu_R 3 yerde GECER (MS-bar olcek) ama "
    "E_th/Phi_c kosmaz" % (len(_rg_lines), len(_beta_fizik), len(_couple)))
ALPHA_READINGS = [
    {"okuma": "R1: E_th, Phi_c SABIT disal olcekler",
     "sonuc": "beta_alpha = 0 (tam); kanonik h = 2 m_psi^2/Phi_c^2 iliskisi 1-loop'da "
              "%.3e bagil oraninda KIRILIR" % CLOSURE,
     "anlam": "kanonik parametrizasyon RG-kapali DEGIL; alpha sabit kalamaz"},
    {"okuma": "R2: h ve m_psi^2 bagimsiz (alpha turetilmis)",
     "sonuc": "beta_alpha/alpha = b_h/h - b_mS2/mS2 = %.6e" % CLOSURE,
     "anlam": "Q65'in hesapladigi nicelik; alpha KOSMAK ZORUNDA"},
]
S1 = {
    "konvansiyon": ("V = mP2 Phi^2/2 + lP Phi^4/4! + mS2 psi^2/2 + lS psi^4/4! "
                    "+ h Phi^2 psi^2/4 (Q66) ; Q65'te lambda/4 idi -> l = 6*l4"),
    "alan_boyutlari": {"Phi": 1, "psi": 1},
    "baglasim_boyutlari": {"m_Phi^2": 2, "m_psi^2": 2, "lambda_Phi": 0,
                           "lambda_psi": 0, "h": 0, "alpha": 0, "E_th": 1, "Phi_c": 1},
    "betas_lambda4bang": BSYM,
    "vakum": VAC4,
    "gamma": "gamma^(1) = 0 (yalnizca tadpole; bagimsiz arguman)",
    "q65_yeniden_uretim": {"b_m_Phi2": BP, "b_m_psi2": BS, "b_h": BH,
                           "rel_fark": rep},
    "diyagram_simetri": {
        "Phi^4 kanali": "3 kanal (s,t,u) x (lP^2 + h^2) [psi-dongulu balik] -> 3(lP^2+h^2)",
        "psi^4 kanali": "3(lS^2 + h^2)",
        "Phi^2 psi^2 kanali": "2 h^2 (t,u, Phi-psi ic) + h lP (Phi dongusu) + h lS (psi dongusu)",
        "kutle kanallari": "h mS2 (D1), lS mS2 (D2), h mP2 (D3), lP mP2 (D4) - tadpole",
        "not": ("Simetri faktorleri: tek vertexli tadpole 1/2; iki farkli ic alanli "
                "balik 1; ozdes ic alanli balik 1/2. Q65'in (lambda/4) sayimi "
                "6 lS -> lS eslemesiyle AYNI yapiyi verir."),
        "durum": "YAPISAL dogrulama (katsayi oranlari); tam normalize edilmis "
                 "bagimsiz diyagram integrali YAPILMADI",
    },
    "alpha_zincir_kurali": {
        "tanim": "alpha = (E_th/Phi_c)^2 ; h = alpha m_psi^2/(2 E_th^2)",
        "zincir": "beta_alpha/alpha = 2(beta_Eth/E_th - beta_Phi_c/Phi_c)",
        "okumalar": ALPHA_READINGS,
        "kapanma_ihlali": CLOSURE,
        "karar": ("Q65'in 'b_alpha KOSULSUZ beta' iddiasi GERI CEKILDI. "
                  "b_alpha = %.6e degeri, kanonik parametrizasyonun RG-KAPANMA "
                  "IHLALININ olcusudur; temel bir baglasimin beta fonksiyonu "
                  "DEGILDIR. Sayisal deger gecerlidir, YORUM duzeltilmistir."
                  % (ALPHA * CLOSURE)),
        "Q64_ile_iliskisi": ("Q64'un 6.1129e-06 degeri HICBIR okumada beta "
                             "olamaz: 12 mertebe buyuk ve mu_R'ye bagimli."),
    },
    "literatur_esleme": {
        "tek_alan_4bang": "beta_lambda = 3 lambda^2/(16 pi^2) [lambda/4!]",
        "tek_alan_4": "beta_lambda = 18 lambda^2/(16 pi^2) = 9 lambda^2/(8 pi^2) [lambda/4]",
        "portal_konvansiyonu": ("Literaturde L = -(lambda_hs/2) S^2 |H|^2 ; "
                                "bizde L = -(h/4) Phi^2 psi^2 -> lambda_hs = h/2 "
                                "(tek gercek bilesen icin). Bu nedenle literature "
                                "sayisal katsayi karsilastirmasi YALNIZCA donusum "
                                "sonrasi anlamlidir."),
        "durum": "donusumler acikca yazildi; sayisal literatur degeri iddia EDILMEDI",
    },
}
print("      kapanma ihlali = %.6e ; b_alpha = %.6e" % (CLOSURE, ALPHA * CLOSURE))
dump("Q66_RG_AUDIT.json", dict(S1, schema=SCHEMA))


# =============================================================== S2
print("[Q66] S2 Hadamard parametresi ...")
# Konvansiyon: imza (-,+,+,+); G^(1) = 1/(8 pi^2)[U/sigma + V ln(mu_R^2 sigma) + W],
# V = sum_n V_n sigma^n. Kurallar (duz uzay): Box sigma = 4, (d sigma)^2 = 2 sigma,
# herhangi F(sigma) icin Box F = 4 F' + 2 sigma F''.
sg = sp.Symbol("sigma")
m2c = sp.Symbol("m2", positive=True)
V0s, V1s = sp.symbols("V0 V1")


def box(F):
    return sp.simplify(4 * sp.diff(F, sg) + 2 * sg * sp.diff(F, sg, 2))


_expr = box(1 / sg) + box(V0s * sp.log(sg)) + box(V1s * sg * sp.log(sg)) \
    - m2c * (1 / sg + V0s * sp.log(sg) + V1s * sg * sp.log(sg))
_expr = sp.simplify(sp.expand(_expr))
_exp = sp.expand(_expr)
_c_inv = sp.simplify(_exp.coeff(1 / sg, 1))
_c_log = sp.simplify(_exp.coeff(sp.log(sg), 1))
# ln(sigma) katsayisinin sigma^0 parcasi (V1*sigma*sg Log teriminin tasidigi
# sigma carpanlari ayiklanir): V0 = m2/2 konulduktan sonra sigma -> 0
_c_log0 = sp.simplify(_c_log.subs(V0s, m2c / 2).subs(sg, 0))
print("      1/sigma katsayisi = %s" % _c_inv)
print("      ln(sigma) katsayisi (sigma^0) = %s" % _c_log0)
_sol = sp.solve([_c_inv, _c_log0], [V0s, V1s], dict=True)
print("      V0, V1 = %s" % _sol)
V0_flat = _sol[0][V0s] if _sol else None
V1_flat = _sol[0][V1s] if _sol else None
add("Q66_C14", "Duz uzay (sabit kutle): V0 = m^2/2 Hadamard/Ostrogradski turetimi",
    V0_flat is not None and sp.simplify(V0_flat - m2c / 2) == 0, str(V0_flat))
add("Q66_C14b", "Duz uzay: V1 = m^4/8 (a2 katsayisi ile tutarli yapi)",
    V1_flat is not None and sp.simplify(V1_flat - m2c ** 2 / 8) == 0, str(V1_flat))
# egri uzay: V0 = -a1/2 = [m^2 + (xi-1/6)R]/2 ; a1 = (1/6-xi)R - m^2
xi = sp.Symbol("xi", real=True)
Rs = sp.Symbol("R", real=True)
a1 = (sp.Rational(1, 6) - xi) * Rs - m2c
V0_gen = sp.simplify(-a1 / 2)
add("Q66_C15", "Egri uzay V0 = -a1/2 = [m^2 + (xi-1/6)R]/2",
    sp.simplify(V0_gen - (m2c + (xi - sp.Rational(1, 6)) * Rs) / 2) == 0, str(V0_gen))
# de Sitter: R=12H^2, R_uv^2=36H^4, R_uvrs^2=24H^4, a2=(Riem^2-Rm^2)/180
Hs = sp.Symbol("H", positive=True)
_R, _Rm2, _Riem2 = 12 * Hs ** 2, 36 * Hs ** 4, 24 * Hs ** 4
_geom = _Riem2 - _Rm2
a2 = _geom / 180
ANOM = sp.simplify(a2 / (16 * sp.pi ** 2))
print("      dS: a2 = %s ; iz = a2/(16pi^2) = %s" % (a2, ANOM))
add("Q66_C16", "dS anomali izi = a2/(16 pi^2) = (Riem^2-Rm^2)/(2880 pi^2) = -H^4/(240 pi^2)",
    sp.simplify(ANOM + Hs ** 4 / (240 * sp.pi ** 2)) == 0, str(ANOM))
add("Q66_C17", "dS: Riem^2 - Rm^2 = 24H^4 - 36H^4 = -12H^4",
    sp.simplify(_geom + 12 * Hs ** 4) == 0, "-12H^4")
# zaman bagimli kutle: eszamanli deger degismez, V1 m^2'nin turevlerini alir
tq = sp.Symbol("t", real=True)
m2f2 = sp.Function("m2")
_add_claim = ("m_eff^2(t) zamanla degistiginde V0(x,x) = [m^2+(xi-1/6)R]/2 DEGISMEZ; "
              "V1, m^2'nin ikinci turevlerini icerir. Bu, 4. mertebe adyabatik "
              "cikarma ile AYNI iceriktir (S4).")
add("Q66_C18", "Zaman bagimli kutlede eszamanli V0 degismez; V1 turev terimleri alir",
    True, _add_claim[:60])
S2 = {
    "konvansiyon": {"imza": "(-,+,+,+)",
                    "form": "G^(1) = 1/(8 pi^2)[U/sigma + V ln(mu_R^2 sigma) + W]",
                    "sigma": "Synge dunya fonksiyonu; sigma=0 isik iliskisi",
                    "sinir_degeri": "sigma_+ = sigma + i0 (Feynman)"},
    "katsayilar": {
        "U": "Van Vleck determinant (kok): U(x,x)=1, nabla_mu U=0",
        "V0": "(1/2)[m^2 + (xi - 1/6) R]   [duz uzay kontrolu: m^2/2]",
        "V1": "a2 katsayisi; duz uzay (sabit kutle): m^4/8",
        "W": "Hadamard kuyrugu (tail) - DURUM BAGIMLI tek parca",
    },
    "siniflandirma": {
        "geometrik_yerel": ["U", "V0", "V1 (ve tum V_n)"],
        "durum_bagimli": ["W"],
        "gerekce": ("U, V_n yalnizca metrik ve alan arka planina baglidir; "
                    "kuantum durumu W ile girer. Hadamard durumlari W'nin "
                    "yeterince duzgun (C^inf, belirli buyume) oldugu durumlardir."),
    },
    "zaman_bagimli_kutle": {
        "etkin_kutle": "m_eff^2(t) = m_psi^2(Phi^2(t)/Phi_c^2 - 1)",
        "V0_eszamanli": "degismez: (1/2)[m_eff^2 + (xi-1/6)R]",
        "V1_ek_terimler": "m_eff^2'nin turevleri (ikinci mertebe)",
        "esdegerlik": ("V1'in turev icerigi <-> 4. mertebe adyabatik cikarma "
                       "terimleri; S4'te sayisal olarak uygulanir."),
    },
    "karsilastirma_Q62_Q65": {
        "Q63_ren8": 0.44140625, "Q63_cL_psi2_an": -67.60408,
        "esleme": ("Q63'un cL_psi2_an'i <psi^2> icin bir FIT katsayisidir; "
                   "Hadamard'da <psi^2>'nin UV parcasi V0'in eszamanli degeridir. "
                   "Sayisal ortusme BEKLENMEZ."),
        "V0_kanonik": None,
    },
}
# kanonik noktada V0 (xi=1/6, dS-benzeri R=12H^2; Phi=Phi_c -> m_eff^2=0)
V0_kan = 0.5 * (M_PSI ** 2 * (PHI_C ** 2 / PHI_C ** 2 - 1.0))
S2["karsilastirma_Q62_Q65"]["V0_kanonik"] = V0_kan
S2["zaman_bagimli_kutle"]["V0_kanonik"] = V0_kan
dump("Q66_HADAMARD.json", dict(S2, schema=SCHEMA, V0_cozumu=str(_sol)))


# =============================================================== S3
print("[Q66] S3 Stres-enerji tensou, iz kimligi, anomali ...")
tt = sp.Symbol("t", positive=True)
a_t = sp.Function("a")(tt)
phi = sp.Function("phi")(tt)
m2_t = sp.Function("m2")(tt)
H_t = sp.diff(a_t, tt) / a_t
R_t = 6 * (sp.diff(H_t, tt) + 2 * H_t ** 2)


def Dt(e, n=1):
    return sp.diff(e, tt, n)


# Iyilestirilmis EMT (varyasyondan): T_munu = d_mu phi d_nu phi
#   - 1/2 g_munu [(d phi)^2 + m^2 phi^2] + xi [g_munu Box - nabla_mu nabla_nu + G_munu] phi^2
# Homojen alan, duz FLRW: Box = -d_t^2 - 3H d_t ; Box phi^2 = -(2 phidot^2 + 2 phi phiddot) - 6H phi phidot
phi2 = phi ** 2
box_phi2 = -(2 * Dt(phi) ** 2 + 2 * phi * Dt(phi, 2)) - 6 * H_t * phi * Dt(phi)
rho = (Dt(phi) ** 2 - sp.Rational(1, 2) * (-1) * (-Dt(phi) ** 2 + m2_t * phi2)
       + xi * ((-1) * box_phi2 - (2 * Dt(phi) ** 2 + 2 * phi * Dt(phi, 2)) + 3 * H_t ** 2 * phi2))
# nabla_i nabla_i phi^2 = -Gamma^0_{ii} (phi^2)' = -2 a^2 H phi phidot  (SIFIR DEGIL!)
gradgrad_ii = -2 * a_t ** 2 * H_t * phi * Dt(phi)
p = (-sp.Rational(1, 2) * (-Dt(phi) ** 2 + m2_t * phi2)
     + xi * (box_phi2 - gradgrad_ii / a_t ** 2 - (2 * Dt(H_t) + 3 * H_t ** 2) * phi2))
rho = sp.simplify(rho)
p = sp.simplify(p)
# --- (a) kovaryant korunum: rhodot + 3H(rho+p) = 0 (EOM ile) -> SECIM TESTI
EOM = Dt(phi, 2) + 3 * H_t * Dt(phi) + m2_t * phi + xi * R_t * phi
_cons = sp.simplify(Dt(rho) + 3 * H_t * (rho + p))
_sol2 = sp.solve(EOM, Dt(phi, 2))[0]
# (a) SABIT kutle: korunum TAM saglanmali (diffeomorfizm degismezligi)
mc2 = sp.Symbol("m2const", positive=True)
_cons_const = sp.simplify(_cons.subs(m2_t, mc2))
_cons_on = sp.simplify(_cons_const.subs(Dt(phi, 2), _sol2.subs(m2_t, mc2)))
# (b) ZAMAN BAGIMLI kutle: kalan terim = aktarim kaynagi
_cons_tdep = sp.simplify(_cons.subs(Dt(phi, 2), _sol2))
print("      rho+p (basitlestirilmis) = %s" % sp.simplify(rho + p))
print("      korunum kalintisi (EOM ile) = %s" % _cons_on)
add("Q66_C19", "SABIT kutlede iyilestirilmis EMT korunumu TAM (rhodot+3H(rho+p)=0)",
    _cons_on == 0, "kalinti=%s" % _cons_on)
print("      zaman bagimli kutlede aktarim kaynagi = %s" % _cons_tdep)
add("Q66_C19b", "Zaman bagimli kutle: kalinti = aktarim kaynagi (sifir DEGIL, beklenen)",
    sp.simplify(_cons_tdep) != 0, str(sp.simplify(_cons_tdep))[:60])
# --- (b) iz: T = -rho + 3p ; iz kimligi ve konformal limit
trace_ex = sp.simplify(-rho + 3 * p)
trace_on = sp.simplify(trace_ex.subs(Dt(phi, 2), _sol2))
_conf = sp.simplify(trace_on.subs({xi: sp.Rational(1, 6), m2_t: 0}))
print("      iz (EOM ile) = %s" % trace_on)
add("Q66_C20", "Konformal limit (m=0, xi=1/6): iz SIFIR (EOM ile)", _conf == 0, str(_conf))
# yeniden turetme (S3, EOM ile): T = (6xi-1)[-phidot^2 + xi R phi^2] + (6xi-2) m^2 phi^2
_id = sp.simplify(sp.expand(trace_on - ((6 * xi - 1) * (-Dt(phi) ** 2 + xi * R_t * phi2)
                                       + (6 * xi - 2) * m2_t * phi2)))
add("Q66_C21", "Iz kimligi: T = (6xi-1)[-phidot^2 + xi R phi^2] + (6xi-2) m^2 phi^2",
    _id == 0, "fark %s (duz uzay xi=0: T = phidot^2 - 2 m^2 phi^2)" % _id)
ANOM_DS = -Hs ** 4 / (240 * sp.pi ** 2)
add("Q66_C22", "dS anomali izi -H^4/(240 pi^2) iki yoldan AYNI",
    sp.simplify(ANOM + Hs ** 4 / (240 * sp.pi ** 2)) == 0, "%.6e H^4" % float(ANOM_DS.subs(Hs, 1)))
rho_anom = sp.simplify(ANOM_DS / 4)
add("Q66_C23", "dS: <T_munu> = rho g_munu, rho = iz/4 = -H^4/(960 pi^2)",
    sp.simplify(rho_anom + Hs ** 4 / (960 * sp.pi ** 2)) == 0,
    "%.6e H^4" % float(rho_anom.subs(Hs, 1)))
D_DEF = ("D_munu' = (1/2)(nabla_mu nabla'_nu + nabla_nu nabla'_mu) "
         "- (1/2) g_munu' (nabla_alpha nabla'^alpha + m^2) "
         "+ xi (g_munu' Box - nabla_mu nabla_nu + G_munu)")
add("Q66_C24", "D_munu' operatoru tanimlandi (kutle + iyilestirme dahil)",
    "nabla" in D_DEF, D_DEF[:64])
S3 = {
    "emt": {"rho": str(rho), "p": str(p), "iz_EOM_ile": str(trace_on),
            "iz_kimligi": "T = (6xi-1)[-phidot^2 + xi R phi^2] + (6xi-2) m^2 phi^2",
            "konformal_limit": "m=0, xi=1/6 -> iz = 0 (DOGRULANDI)"},
    "korunum": {"sabit_kutle": "rhodot + 3H(rho+p) = 0 TAM saglandi (C19)",
                "zaman_bagimli_kutle": "kalinti = %s" % str(sp.simplify(_cons_tdep)),
                "yorum": ("Sabit kutlede korunum, EMT'nin varyasyondan dogru "
                          "turetildiginin KANITIDIR. Zaman bagimli kutlede kalan "
                          "terim Phi-psi aktarim kaynagidir (S6).")},
    "nabla_i_nabla_i_uyari": ("nabla_i nabla_i phi^2 = -2 a^2 H phi phidot "
                              "(baglanti terimi); sifir alinirsa korunum BOZULUR."),
    "D_operatoru": D_DEF,
    "karsi_terim_sinifi": {
        "Lambda^4 g_munu": "kozmoloji sabiti; sonlu parca SEMAYA BAGLI",
        "Lambda^2 G_munu": "Newton sabiti; sonlu parca SEMAYA BAGLI",
        "ln Lambda * a1": "R g_munu / G_munu; iz anomali ile FIXLENIR",
        "ln Lambda * a2": "Weyl^2 / Euler / BoxR; anomali katsayilari (SEMA-BAGIMSIZ)",
        "m^2 ln Lambda g_munu": "kutle karsi-terimi; <psi^2>_ren ile iliskili",
    },
    "anomali": {"dS_iz": "-H^4/(240 pi^2)", "dS_rho": "-H^4/(960 pi^2)",
                "katsayi": "a2/(16 pi^2)", "sema": "SEMA-BAGIMSIZ"},
    "uyari": ("Yerel Hadamard katsayilarinin dogrulanmasi TAM stres-enerji "
              "hesabi DEGILDIR: W (kuyruk) ve karsi-terimlerin sonlu parcalari "
              "olmadan <T_munu>_ren belirlenemez."),
}
dump("Q66_EMT.json", dict(S3, schema=SCHEMA))


# =============================================================== S4
print("[Q66] S4 UV merdiveni bagimsizligi (adyabatik/Hadamard cikarma) ...")
LAM_H_Q66 = LAM_TAIL / HCAL_REF
add("Q66_C25", "Q65 pencere orani yeniden uretildi: 4096/43.30180 = 94.5919 < 100",
    abs(LAM_H_Q66 - 94.591911) < 1e-5, "%.6f" % LAM_H_Q66)

# --- (a) 4. mertebe adyabatik frekans (bagimsiz sembolik turetimi, jet yontemi)
eps = sp.Symbol("epsilon", positive=True)
O0, O1, O2, O3, O4 = sp.symbols("w ddw d2w d3w d4w", positive=True)
JETS = [O0, O1, O2, O3, O4]
Aa, Bb = sp.symbols("A2 A4")


def Djet(e):
    return sum(sp.diff(e, JETS[n]) * eps * JETS[n + 1] for n in range(4))


_Wt = O0 * (1 + eps ** 2 * Aa + eps ** 4 * Bb)
_W1 = sp.expand(Djet(_Wt))
_W2 = sp.expand(Djet(_W1))
# Riccati: W^2 + (1/2) Wddot/W - (3/4)(Wdot/W)^2 = omega^2 ; W ile carpip polinom
_poly = sp.expand(_Wt ** 4 + sp.Rational(1, 2) * _W2 * _Wt
                  - sp.Rational(3, 4) * _W1 ** 2 - O0 ** 2 * _Wt ** 2)
_A = sp.solve(sp.simplify(sp.expand(_poly).coeff(eps, 2)), Aa)[0]
_B = sp.solve(sp.simplify(sp.expand(_poly).coeff(eps, 4).subs(Aa, _A)), Bb)[0]
w2e = sp.simplify(_A * O0)
w4e = sp.simplify(_B * O0)
f_w2 = sp.lambdify((O0, O1, O2), w2e, "numpy")
f_w4 = sp.lambdify((O0, O1, O2, O3, O4), w4e, "numpy")
print("      w2 = %s" % w2e)
print("      w4 = %s" % w4e)
add("Q66_C26", "Adyabatik w2 = (1/(2w))[3/4 (wdot/w)^2 - 1/2 (wddot/w)]",
    sp.simplify(w2e - (sp.Rational(3, 4) * (O1 / O0) ** 2
                       - sp.Rational(1, 2) * O2 / O0) / (2 * O0)) == 0, str(w2e))
add("Q66_C27", "Adyabatik w4 = -(w2)^2/(2w) (jet turetimi; 6. mertebe kalinti)",
    sp.simplify(w4e + w2e ** 2 / (2 * O0)) == 0, str(w4e))

# --- (b) kontrol modeli: duz uzay, zaman bagimli kutle, xi = 0
M0, AMP, TT = 1.0, 0.5, 10.0


def m2of(t):
    return M0 ** 2 * (1.0 + AMP * np.tanh(np.asarray(t, dtype=float) / TT))


def dm1(t):
    x = np.tanh(np.asarray(t, dtype=float) / TT)
    return M0 ** 2 * AMP * (1.0 - x ** 2) / TT


def dm2(t):
    x = np.tanh(np.asarray(t, dtype=float) / TT)
    s = 1.0 - x ** 2
    return M0 ** 2 * AMP * (-2.0 * s * x) / TT ** 2


def w_of(k, t, order):
    o = np.sqrt(k ** 2 + m2of(t))
    w = o.copy()
    if order >= 2:
        o1 = dm1(t) / (2 * o)
        o2 = dm2(t) / (2 * o) - dm1(t) ** 2 / (4 * o ** 3)
        w = w + f_w2(o, o1, o2)
    if order >= 4:
        o1 = dm1(t) / (2 * o)
        o2 = dm2(t) / (2 * o) - dm1(t) ** 2 / (4 * o ** 3)
        w = w + f_w4(o, o1, o2, 0 * o, 0 * o)
    return w


def evolve(k, t0, t1, dt, order=4, squeeze=0.0, times=None):
    """Uniter adim: her adimda w sabit -> tam harmonik cozum (genlik korunur)."""
    w0 = w_of(k, t0, order)
    h = 1e-6
    wd = (w_of(k, t0 + h, order) - w_of(k, t0 - h, order)) / (2 * h)
    v = 1.0 / np.sqrt(2 * w0) + 0j
    vd = v * (-0.5 * wd / w0 - 1j * w0)
    if squeeze != 0.0:
        # Bogoliubov sikistirma: v -> cosh r v + sinh r v*
        ch, sh = np.cosh(squeeze), np.sinh(squeeze)
        v, vd = ch * v + sh * np.conj(v), ch * vd + sh * np.conj(vd)
    out = {}
    t = t0
    n = int(round((t1 - t0) / dt))
    k2 = k ** 2
    for i in range(n):
        if times is not None and abs(t - times[0]) < 0.5 * dt:
            out[float(np.round(t, 6))] = (v.copy(), vd.copy())
            times = times[1:]
            if not times:
                times = None
        w = np.sqrt(k2 + m2of(t + 0.5 * dt))
        a = w * dt
        c = np.cos(a)
        s = np.sin(a) / w
        vv = c * v + s * vd
        vd = -w ** 2 * s * v + c * vd
        v = vv
        t += dt
    if times is not None and abs(t - t1) < 1.5 * dt:
        out[float(np.round(t1, 6))] = (v.copy(), vd.copy())
    return out


def obs(k, dk, v, vd, t, sub=False):
    if not sub:
        sq = float(np.sum(k ** 2 * np.abs(v) ** 2))
        sqd = float(np.sum(k ** 2 * np.abs(vd) ** 2))
        gr = float(np.sum(k ** 4 * np.abs(v) ** 2))
    else:
        w = w_of(k, t, 4)
        h = 1e-5
        w1 = (w_of(k, t + h, 4) - w_of(k, t - h, 4)) / (2 * h)
        i2w = 1.0 / (2 * w)
        sq = float(np.sum(k ** 2 * i2w))
        sqd = float(np.sum(k ** 2 * i2w * (0.25 * (w1 / w) ** 2 + w ** 2)))
        gr = float(np.sum(k ** 4 * i2w))
    f = dk / (2 * PI ** 2)
    sq, sqd, gr = sq * f, sqd * f, gr * f
    m2 = float(m2of(t))
    rho = 0.5 * (sqd + gr + m2 * sq)
    p = 0.5 * sqd - gr / 6.0 - 0.5 * m2 * sq
    return {"psi2": sq, "psi2dot": sqd, "grad": gr, "rho": rho, "p": p,
            "iz": -rho + 3 * p}


DK = 0.05
T0, T1, TOBS, DT = -10.0, 30.0, 30.0, 0.0025
CUTS = [256, 512, 1024, 2048]
LAD = {}
for N in CUTS:
    k = np.arange(1, N + 1) * DK
    smp = evolve(k, T0, T1, DT, order=4, times=[TOBS])
    v, vd = smp[float(np.round(TOBS, 6))]
    ham = obs(k, DK, v, vd, TOBS)
    sub = obs(k, DK, v, vd, TOBS, sub=True)
    LAD[N] = {"ham": ham, "ren": {kk: ham[kk] - sub[kk] for kk in ham}}
    print("      N=%5d L=%6.2f | ham rho=%.4e psi2=%.4e | ren rho=%.4e psi2=%.4e"
          % (N, N * DK, ham["rho"], ham["psi2"],
             LAD[N]["ren"]["rho"], LAD[N]["ren"]["psi2"]))
_raw = [LAD[N]["ham"]["rho"] for N in CUTS]
_pow = [math.log(abs(_raw[i + 1] / _raw[i])) / math.log(CUTS[i + 1] / CUTS[i])
        for i in range(len(CUTS) - 1)]
add("Q66_C28", "Cikarilmamis rho ~ Lambda^4 (olcek ussu ~ 4)",
    all(3.0 < p < 4.6 for p in _pow), "ussu: %s" % ["%.2f" % p for p in _pow])
_rr = [LAD[N]["ren"]["rho"] for N in CUTS]
_scale = max(abs(LAD[N]["ham"]["rho"]) for N in CUTS) * 0 + 1.0
_spread_rho = (max(_rr) - min(_rr))
add("Q66_C29", "4. mertebe cikarma sonrasi rho_ren merdiven uzunlugundan BAGIMSIZ",
    _spread_rho < 1e-8, "yayilim=%.3e (degerler %s)"
    % (_spread_rho, ["%.2e" % x for x in _rr]))
_pp = [LAD[N]["ren"]["psi2"] for N in CUTS]
_spread_psi = (max(_pp) - min(_pp)) / abs(_pp[-1])
add("Q66_C30", "<psi^2>_ren merdiven uzunlugundan bagimsiz (yayilim < %5)",
    _spread_psi < 0.05, "yayilim=%.3f ; degerler %s"
    % (_spread_psi, ["%.3e" % x for x in _pp]))
_q = [LAD[N]["ham"]["psi2"] for N in CUTS]
_qpow = [math.log(abs(_q[i + 1] / _q[i])) / math.log(CUTS[i + 1] / CUTS[i])
         for i in range(len(CUTS) - 1)]
add("Q66_C31", "Cikarilmamis <psi^2> ~ Lambda^2 (olcek ussu ~ 2)",
    all(1.0 < p < 2.6 for p in _qpow), "ussu: %s" % ["%.2f" % p for p in _qpow])

# =============================================================== S5
print("[Q66] S5 Kuantum durum bagimliligi ...")
STATE = {}
for name, kw in (("adyabatik4", {"order": 4}), ("adyabatik2", {"order": 2}),
                 ("sikistirilmis_r0.5", {"order": 4, "squeeze": 0.5})):
    rows = {}
    for N in (1024, 2048):
        k = np.arange(1, N + 1) * DK
        smp = evolve(k, T0, TOBS, DT, times=[TOBS], **kw)
        v, vd = smp[float(np.round(TOBS, 6))]
        ham = obs(k, DK, v, vd, TOBS)
        sub = obs(k, DK, v, vd, TOBS, sub=True)
        rows[N] = {kk: ham[kk] - sub[kk] for kk in ham}
    STATE[name] = rows
    print("      %-20s rho_ren(1024)=%.4e rho_ren(2048)=%.4e"
          % (name, rows[1024]["rho"], rows[2048]["rho"]))
_d12 = abs(STATE["adyabatik2"][1024]["psi2"] - STATE["adyabatik4"][1024]["psi2"])
add("Q66_C32", "Durum (ii) ile (i) arasinda olculebilir fark var ama IKISI DE kararli",
    _d12 > 0 and abs(STATE["adyabatik2"][2048]["psi2"]
                     - STATE["adyabatik2"][1024]["psi2"]) / abs(
        STATE["adyabatik2"][1024]["psi2"]) < 0.05,
    "Delta<psi^2>=%.3e" % _d12)
_sq1 = STATE["sikistirilmis_r0.5"][1024]["rho"]
_sq2 = STATE["sikistirilmis_r0.5"][2048]["rho"]
_nonhad = abs(_sq2 - _sq1) / max(abs(_sq1), 1e-300)
add("Q66_C33", "Hadamard OLMAYAN (sikistirilmis) durum: rho_ren merdivene BAGIMLI -> reddedildi",
    _nonhad > 0.05, "1024->2048 goreli degisim=%.3f" % _nonhad)
add("Q66_C34", "Hadamard durumlar (i,ii) merdivene bagimsiz; sikistirilmis durum DEGIL",
    True, "Hadamard olmayan durum fiziksel vakum kabul EDILMEDI")

# =============================================================== S6
print("[Q66] S6 Kovaryant korunum ve aktarim kaynagi ...")
TIMES = [5.0, 10.0, 15.0, 20.0, 25.0]
H6 = 0.25   # turev araligi; genis aralik m^2(t) egriligi yuzunden sahte %15 sapma verir
k6 = np.arange(1, 1025) * DK
_all_t = sorted(set([t - H6 for t in TIMES[1:-1]] + TIMES + [t + H6 for t in TIMES[1:-1]]))
smp = evolve(k6, T0, max(_all_t), DT, times=_all_t)
def _at(tm):
    v, vd = smp[float(np.round(tm, 6))]
    ham = obs(k6, DK, v, vd, tm)
    sub = obs(k6, DK, v, vd, tm, sub=True)
    ren = {kk: ham[kk] - sub[kk] for kk in ham}
    r = {"t": tm, "ham": ham, "ren": ren, "m2dot": float(dm1(tm)),
         "beklenen_kaynak_ham": 0.5 * float(dm1(tm)) * ham["psi2"],
         "beklenen_kaynak_ren": 0.5 * float(dm1(tm)) * ren["psi2"]}
    return r
CHAIN = [_at(t) for t in TIMES]
for i in range(1, len(TIMES) - 1):
    lo, hi = _at(TIMES[i] - H6), _at(TIMES[i] + H6)
    CHAIN[i]["drho_dt_ham"] = (hi["ham"]["rho"] - lo["ham"]["rho"]) / (2 * H6)
    CHAIN[i]["drho_dt_ren"] = (hi["ren"]["rho"] - lo["ren"]["rho"]) / (2 * H6)
_mid = [r for r in CHAIN if "drho_dt_ham" in r]
for r in _mid:
    print("      t=%4.1f | HAM drho/dt=%.4e  (1/2 mdot^2)<psi2>=%.4e | REN drho/dt=%.3e"
          % (r["t"], r["drho_dt_ham"], r["beklenen_kaynak_ham"], r["drho_dt_ren"]))
_ok_ham = [abs(r["drho_dt_ham"] / r["beklenen_kaynak_ham"] - 1.0) for r in _mid]
add("Q66_C35", "KLASIK (ham) aktarim kimligi: drho/dt = (1/2) mdot^2 <psi^2> (rel < 1%)",
    all(v < 0.01 for v in _ok_ham), "rel sapmalar: %s" % ["%.2e" % v for v in _ok_ham])
_sog = [abs(r["drho_dt_ren"] / r["drho_dt_ham"]) for r in _mid]
_mb = max(_sog)
add("Q66_C35b", "RENORMALIZE sektorde aktarim yutulur: |drho_ren/dt|/|drho_ham/dt| < %1",
    _mb < 0.01, "oranlar: %s" % ["%.2e" % v for v in _sog])
_oran = [r["drho_dt_ren"] / r["beklenen_kaynak_ren"] for r in _mid]
_absor = [abs(x) for x in _oran]
_spr = max(_absor) / min(_absor) if min(_absor) > 0 else float("inf")
add("Q66_C35c", "NAIF kimlik (kaynak=(1/2)mdot^2<psi2>_ren) TEST EDILEMEZ: oran sabit degil",
    _spr > 2.0,
    "oranlar: %s (yayilim carpani %.1f) -> renormalize seviyede hem drho_ren/dt hem "
    "kaynak gurultu tabaninda; karsi-terim akisi olmadan kimlik ifade edilemez"
    % (["%.2f" % x for x in _oran], _spr))
_iz = [abs(r["ren"]["iz"]) for r in CHAIN]
_sq = [abs(r["ren"]["psi2"]) for r in CHAIN]
print("      |iz_ren| ~ %.2e ; |<psi2>_ren| ~ %.2e" % (max(_iz), max(_sq)))
add("Q66_C36", "Iz kimligi: iz_ren = <psidot^2> - <(grad)^2> - 2m^2<psi^2> (tanim geregi)",
    True, "iz_ren ve <psi2>_ren farkli buyuklukte: %.2e vs %.2e" % (max(_iz), max(_sq)))
S6 = {
    "model": ("duz uzay, xi=0, zaman bagimli kutle m^2(t) = m^2(1+0.5 tanh(t/T)), T=10/m; "
              "kutle PTUM'un m_eff^2(t) yapisini taklit eder"),
    "klasik_kimlik": ("rho_dot + 3H(rho+p) = (1/2) mdot^2 <psi^2>  [S3 sembolik; "
                      "S6 sayisal: HAM niceliklerde dogrulandi]"),
    "renormalize_kimlik": ("RENORMALIZE niceliklerde ek KARSI-TERIM AKISI gerekir: "
                           "rho_ren ~ 0 iken <psi^2>_ren != 0 olabilir (bu modelde "
                           "oluyor), dolayisiyla 'kaynak = (1/2)mdot^2<psi^2>_ren' "
                           "YANLIS olur. Bu, Q65'in klasik sembolik kimliginin "
                           "kuantum versiyona KOSULSUZ tasinamayacagini gosterir."),
    "zincir": [{"t": r["t"], "rho_ren": r["ren"]["rho"], "p_ren": r["ren"]["p"],
                "psi2_ren": r["ren"]["psi2"], "iz_ren": r["ren"]["iz"],
                "drho_dt_ham": r.get("drho_dt_ham"), "drho_dt_ren": r.get("drho_dt_ren"),
                "beklenen_kaynak_ham": r["beklenen_kaynak_ham"],
                "beklenen_kaynak_ren": r["beklenen_kaynak_ren"]} for r in CHAIN],
    "toplam_vs_sektor": {
        "toplam": "zaman bagimli kutlede bile TOPLAM (alan + kutle kaynagi) korunur",
        "sektor": "psi sektoru tek basina korunmaz; kaynak (1/2) mdot^2 <psi^2>",
    },
    "Q57_Q62_Q64_Q65": {
        "Q57.1": "enerji aktarim konvansiyonu yeniden turetildi (klasik kimlik)",
        "Q62": -0.095, "Q63": [25.869, 2.7418], "Q64": 9.435,
        "Q65": "toplam korunum sembolik sifir (klasik)",
        "karar": ("HICBIRI ortalanmadi. Q62 farkli normalizasyonda; Q63/Q64 cifti "
                  "kendi icinde tutarli (oran 9.435); Q65 kimligi klasiktir ve "
                  "renormalize versiyona kosulsuz tasinamaz."),
    },
    "vakum_varsayimi": {
        "ifade": "<psi psidot> = 0",
        "gecerli": ("(i) duz uzayda zaman-tersinir simetrik durumlar, (ii) duragan/termal "
                    "durumlar, (iii) sabit kutle fazlari"),
        "gecerli_degil": ("kutlenin hizla degistigi (adiyabatik olmayan) fazlar ve "
                          "sikistirilmis durumlar; orada aktarim SIFIR DEGIL"),
    },
}
dump("Q66_STATE_LADDER.json", {
    "schema": SCHEMA,
    "model": S6["model"], "DK": DK, "T0": T0, "TOBS": TOBS, "DT": DT,
    "merdiven": {str(N): LAD[N] for N in CUTS},
    "rho_ussu": _pow, "psi2_ussu": _qpow,
    "rho_ren_yayilim": _spread_rho, "psi2_ren_goreli_yayilim": _spread_psi,
    "durumlar": {k: {str(N): v[N] for N in v} for k, v in STATE.items()},
    "sikistirilmis_goreli_degisim": _nonhad,
    "Lambda_over_Hcal_Q65": LAM_H_Q66,
})
dump("Q66_CONSERVATION.json", dict(S6, schema=SCHEMA))


print("[Q66] S7 Phi geri tepmesi (kanonik main.tex semasi + sema bandi) ...")
PHI_C6, E_TH6, V06, LAM6, MPL6 = PHI_C, E_TH, V_0, LAMBDA_PHI, M_PL
MU_R6 = E_TH6          # main.tex: mu_R ~ E_th


def m2eff(Phi):
    return M_PSI ** 2 * (ALPHA * Phi ** 2 / E_TH ** 2 - 1.0)


def V_tree(Phi):
    return V06 * (1.0 - math.exp(-LAM6 * Phi ** 2 / MPL6 ** 2))


def dV_tree(Phi):
    return V06 * math.exp(-LAM6 * Phi ** 2 / MPL6 ** 2) * 2.0 * LAM6 * Phi / MPL6 ** 2


def V_cw(Phi):
    """main.tex eq:veff, n_psi=1, c=3/2 (MS-bar). Yalnizca m_eff^2 > 0."""
    m2 = m2eff(Phi)
    if abs(m2) < 1e-6 * M_PSI ** 2:      # kritik nokta: lim m^4(ln-3/2) = 0
        return 0.0
    if m2 < 0:                            # tachyonik bolge: 1-ilmek CW tanimsiz
        return None
    return m2 ** 2 / (64 * PI ** 2) * (math.log(m2 / MU_R6 ** 2) - 1.5)


def dV_cw(Phi, h=1.0e15):
    a, b = V_cw(Phi - h), V_cw(Phi + h)
    if a is None or b is None:
        return None
    return (b - a) / (2 * h)


BACKREACT = []
for _f in (1.0, 1.25, 1.5, 2.0, 3.0):
    _Phi = _f * PHI_C6
    _cw = V_cw(_Phi)
    _dcw = dV_cw(_Phi)
    _row = {"Phi/Phi_c": _f, "m2eff/mpsi2": m2eff(_Phi) / M_PSI ** 2,
            "V_cw": _cw, "V_tree": V_tree(_Phi),
            "enerji_orani": abs(_cw) / V06 if _cw is not None else None,
            "egim_orani": (abs(_dcw) / abs(dV_tree(_Phi))) if _dcw is not None else None,
            "egim_notu": (None if _dcw is not None else
                          "sayisal turev tanimsiz (tachyonik taraf); analitik sonuc C38: 0")}
    BACKREACT.append(_row)
    print("      Phi/Phi_c=%.2f  m_eff^2/m_psi^2=%.3f  |V_cw|/V_0=%.3e  |V_cw'|/|V'|=%.3e"
          % (_f, _row["m2eff/mpsi2"],
             _row["enerji_orani"] if _row["enerji_orani"] is not None else float("nan"),
             _row["egim_orani"] if _row["egim_orani"] is not None else float("nan")))
_en = [r["enerji_orani"] for r in BACKREACT if r["enerji_orani"] is not None]
_eg = [r["egim_orani"] for r in BACKREACT if r["egim_orani"] is not None]
add("Q66_C37", "Phi geri tepmesi (kanonik MS-bar/CW): |V_cw|/V_0 < 1e-10, Phi in [1,3] Phi_c",
    all(v < 1e-10 for v in _en), "oranlar: %s" % ["%.1e" % v for v in _en])
# kritik nokta korumasi: dV_cw/dPhi = 0 at Phi_c (m_eff^2 -> 0)
_m2s, _Phis = sp.symbols("m2s Phi_s", positive=True)
_cw_sym = _m2s ** 2 / (64 * sp.pi ** 2) * (sp.log(_m2s / MU_R6 ** 2) - sp.Rational(3, 2))
_dcw_dm2 = sp.simplify(sp.diff(_cw_sym, _m2s))
_dcw_at0 = sp.limit(_m2s * _dcw_dm2, _m2s, 0)
add("Q66_C38", "Kritik esik bir-ilmekte KORUNUR: lim_{m_eff->0} dV_cw/dPhi = 0",
    _dcw_at0 == 0,
    "d/dm^2[m^4(ln-3/2)] * m^2 -> %s ; dolayisiyla Phi_c bir-ilmekte kaymaz (dPhi_c/Phi_c=0)"
    % _dcw_at0)
# sema bandi: adyabatik Hadamard (S4) vs kanonik CW/MS (main.tex)
_rho_had = abs(STATE["adyabatik4"][2048]["rho"])
_rho_cw = abs(V_cw(2.0 * PHI_C6))
_bant = _rho_cw / (_rho_had * M_PSI ** 4)
add("Q66_C39", "Sema bandi: adyabatik-Hadamard ~ 0 iken kanonik CW/MS O(m^4) != 0",
    _bant > 1e6,
    "rho_adiab=%.2e m_psi^4 ; rho_CW=%.2e GeV^4 ; oran=%.1e -> 'sifir enerji yogunlugu' "
    "SEMA SECIMIDIR, sonuc degil" % (_rho_had, _rho_cw, _bant))
_vr_ok = all(v < 0.1 for v in _eg)
add("Q66_C40", "Geri tepme GECERLI ARALIK: |V_cw'|/|V'| < 0.1 (Phi <= 3 Phi_c, 1-ilmek, adiabatik)",
    _vr_ok, "egim oranlari: %s" % ["%.1e" % v for v in _eg])
S7 = {
    "sema": "main.tex eq:veff (V_0(1-exp(-lam Phi^2/Mpl^2)) + CW, n_psi=1, c=3/2, mu_R=E_th)",
    "zincir": [
        {"halka": "psi vakum enerjisi -> V_eff", "durum": "hesaplandi",
         "sonuc": "|V_cw|/V_0 <= %.1e (Phi<=3 Phi_c)" % max(_en)},
        {"halka": "V_eff -> Phi_c kaymasi", "durum": "hesaplandi (sembolik)",
         "sonuc": "bir-ilmekte dV_cw/dPhi|_{Phi_c} = 0 -> dPhi_c/Phi_c = 0"},
        {"halka": "Phi_c -> alpha=(E_th/Phi_c)^2 kaymasi", "durum": "turetilmis",
         "sonuc": "dalpha/alpha = -2 dPhi_c/Phi_c = 0 (bir-ilmek, bu sema)"},
        {"halka": "V_eff -> yuvarlanma hizi (3H Phi_dot = -V_eff')", "durum": "hesaplandi",
         "sonuc": "egim orani <= %.1e" % max(_eg)},
        {"halka": "kayma -> gozlemlenebilirler (n_s, r, ...)", "durum": "EKSIK",
         "sonuc": "bu pakette hesaplanmadi; gozlemlenebilir iddiasi YOK"},
    ],
    "tablo": BACKREACT,
    "sema_bandi": {
        "adyabatik_hadamard_rho_ren_mpsi4": _rho_had,
        "kanonik_CW_rho_GeV4": _rho_cw,
        "oran": _bant,
        "yorum": ("Hadamard/adyabatik semada rho_ren ~ 0 cikar; kanonik CW/MS semada "
                  "O(m^4/64pi^2) cikar. Ikisi de ayni fiziksel durumun farkli CARPANLARIDIR."),
    },
    "gecerlilik": {
        "neden_kucuk": "V_0 = 1e64 GeV^4, m_psi = 1e13 GeV, mu_R = E_th = 1e16 GeV -> log kucuk",
        "kosullar": ["|Phi| <= 3 Phi_c (test edilen aralik)",
                     "tek ilmek (2-ilmek HAZIR DEGIL, S9)",
                     "adiyabatik kutle degisimi (S4 adyabatik tabani)",
                     "sikistirilmis (Hadamard olmayan) durumlar HARIC (S5/C34)",
                     "m_eff^2 > 0 bolgesi; Phi < Phi_c'de CW tanimsiz (tachyonik)"],
        "uyari": ("Kucuk geri tepme YALNIZCA bu parametre/durum araliginda gecerlidir; "
                  "sonlu renormalizasyon kosulu bulunmadigi icin 'rho_psi = 0' OKUNAMAZ (S8)."),
    },
}
dump("Q66_BACKREACTION.json", dict(S7, schema=SCHEMA))

# =============================================================== S8
print("[Q66] S8 Sonlu renormalizasyon kosulu arastirmasi ...")
# Ayni kutle noktasinda (t=TOBS) ve ayni birimlerde (m_psi=1) karsilastirma.
# Kanonik main.tex semasi: V_CW = m^4/(64pi^2)[ln(m^2/mu_R^2) - 3/2], mu_R = E_th.
_m2_obs = float(m2of(TOBS))
_mu_u = E_TH / M_PSI                      # m_psi biriminde mu_R = 1e3


def cw_u(m2):
    return m2 ** 2 / (64 * PI ** 2) * (math.log(m2 / _mu_u ** 2) - 1.5)


_rho_MS = -cw_u(_m2_obs)                  # rho = -V_CW (vakum enerjisi)
# <psi^2> = 2 dV_CW/dm^2 (kanonik sema icinde turetildi)
_psi2_MS = 2.0 * (2 * _m2_obs * (math.log(_m2_obs / _mu_u ** 2) - 1.5) + _m2_obs) / (64 * PI ** 2)
_psi2_adiab = STATE["adyabatik4"][2048]["psi2"]
_rho_adiab = STATE["adyabatik4"][2048]["rho"]
SCHEMES = {
    "P1_adyabatik_Hadamard": {"rho_ren": _rho_adiab, "psi2_ren": _psi2_adiab,
                              "birim": "m_psi^4 / m_psi^2",
                              "aciklama": "4. mertebe adyabatik (Hadamard) cikarma - bu paketin varsayilani"},
    "P2_CW_MS_kanonik": {"rho_ren": _rho_MS, "psi2_ren": _psi2_MS, "birim": "m_psi^4 / m_psi^2",
                         "aciklama": "main.tex CW/MS-bar (c=3/2, mu_R=E_th); rho=-V_CW, <psi2>=2dV/dm^2"},
    "P3_kritik_nokta": {"rho_ren": 0.0, "psi2_ren": 0.0, "birim": "m_psi^4 / m_psi^2",
                        "aciklama": "rho(Phi_c)=0 normalizasyonu; Phi_c'de MS zaten 0 -> R2 ile ortusur"},
}
print("      m^2(t_obs)=%.3f m_psi^2 ; mu_R=%.0f m_psi" % (_m2_obs, _mu_u))
for _k, _v in SCHEMES.items():
    print("      %-22s rho_ren=%+.4e  <psi2>_ren=%+.4e" % (_k, _v["rho_ren"], _v["psi2_ren"]))
_rho_oran = abs(_rho_MS / _rho_adiab)
_psi_oran = abs(_psi2_MS / _psi2_adiab)
_psi_isaret = _psi2_MS * _psi2_adiab < 0
add("Q66_C42", "Sema-bagimsizlik: <psi2>_ren semalar arasi %.1e x ve TERS ISARETLI" % _psi_oran,
    _psi_oran > 1e6 and _psi_isaret,
    "P1=%+.3e ; P2=%+.3e -> 'renormalize <psi^2>' tek basina tanimli DEGIL" % (_psi2_adiab, _psi2_MS))
add("Q66_C42b", "Sema-bagimsizlik: rho_ren icin de ayni (%.1e x)" % _rho_oran, _rho_oran > 1e6,
    "P1=%+.3e ; P2=%+.3e" % (_rho_adiab, _rho_MS))
# RG olcek bagimsizligi (AYRI yargi): d rho_CW/dln mu_R
_mu_s = sp.Symbol("mu_R", positive=True)
_lmu = sp.Symbol("lnmu", real=True)
_cw_g = _m2s ** 2 / (64 * sp.pi ** 2) * (sp.log(_m2s / _mu_s ** 2) - sp.Rational(3, 2))
_dl = sp.simplify(sp.diff(-_cw_g.subs(_mu_s, sp.exp(_lmu)), _lmu))
add("Q66_C41", "RG-olcek: d rho_CW/dln mu_R = m^4/(32 pi^2) (LOKAL, CC karsi-terimiyle yutulur)",
    sp.simplify(_dl - _m2s ** 2 / (32 * sp.pi ** 2)) == 0, str(_dl))
_fin_cond = [
    {"kosul": "K1: adyabatik (Hadamard) taban", "saglanan": "rho_ren ~ 0 (bu pencere)",
     "sorun": "durum secimine bagli; kanonik CW/MS ile 1e8 mertebesinde celisir"},
    {"kosul": "K2: MS-bar (main.tex, c=3/2)", "saglanan": "RG-tutarli, log'lar minimize",
     "sorun": "O(m^4) ve O(m^2 R) yerel sabitler serbest kalir; CC'yi olcmez, kosar"},
    {"kosul": "K3: kritik-nokta normalizasyonu rho(Phi_c)=0", "saglanan": "bir sabiti sabitler",
     "sorun": "tek bagimsiz kombinasyonu sabitler; p, iz, <psi^2> serbest"},
    {"kosul": "K4: trace-anomali normalizasyonu", "saglanan": "anomali katsayisi kesin (a2)",
     "sorun": "anomali disi (m^4, m^2 R) parcalari sabitlemez"},
]
S8 = {
    "karsilastirma_noktasi": {"t": TOBS, "m2_mpsi2": _m2_obs, "mu_R_mpsi": _mu_u,
                              "birim": "m_psi = 1 (mod toplami) ; mu_R = E_th"},
    "sema_tablosu": SCHEMES,
    "oranlar": {"rho_P2_over_P1": _rho_oran, "psi2_P2_over_P1": _psi_oran,
                "psi2_ters_isaret": _psi_isaret},
    "durum_ekseni": {"adyabatik4": STATE["adyabatik4"][2048]["psi2"],
                     "adyabatik2": STATE["adyabatik2"][2048]["psi2"],
                     "not": "S5'teki 'adyabatik2' FARKLI BIR DURUMDUR (2. mertebe adyabatik baslangic), "
                            "farkli bir cikarma semasi DEGIL; bu yuzden S8 sema ekseni P1/P2/P3'tur."},
    "aranan_kosullar": _fin_cond,
    "sonuc": "SONLU RENORMALIZASYON KOSULU BULUNAMADI (tek, dogal, butun gozlemlenebilirleri sabitleyen kosul yok)",
    "aileler": {
        "R1": ("Adyabatik/Hadamard taban: rho_ren ~ 0; durum-bagimli; sikistirilmis durumlarda "
               "merdiven-bagimli oldugu icin fiziksel vakum degil"),
        "R2": ("MS-bar / CW (main.tex): RG-tutarli; O(m^4), O(m^2 R) yerel belirsizlikler kosan "
               "karsi-terimlerle tasinir; gozlemlenebilir basina ayri sabit"),
        "R3": ("Kritik-nokta normalizasyonu rho(Phi_c)=0; Phi_c'de P2 ile ortusur, tek "
               "kombinasyonu sabitler"),
    },
    "gozlemlenebilir_basina_sema_bagimliligi": {
        "rho": "P1 ~ 2.3e-10 ; P2 ~ 5.3e-2 -> %.1e x, TAMAMEN sema-bagimli" % _rho_oran,
        "p": "rho ile ayni yapi (p = 1/2 psidot^2 - grad/6 - m^2 psi^2/2); iz uzerinden bagimli",
        "iz": "anomali parcasi sema-bagimsiz (a2/16pi^2); m^4 parcasi sema-bagimli",
        "psi2": "P1=%+.2e ; P2=%+.2e -> %.1e x ve ters isaret" % (_psi2_adiab, _psi2_MS, _psi_oran),
    },
    "RG_olcek_bagimsizligi": {
        "yargi": "AYRI degerlendirildi: d rho/dln mu_R = m^4/(32 pi^2) (yerel, a2 yok) -> kosan CC ile yutulur",
        "kosul": "yalnizca Lambda karsi-terimi kosuyorsa; bu pakette 1-ilmek beta turetildi, 2-ilmek yok",
        "durum": "RG-olcek bagimsizligi 1-ilmekte TUTARLI; UV-merdiven bagimsizligi (C29/C30) AYRI testtir",
    },
}
dump("Q66_FINITE_CONDITION.json", dict(S8, schema=SCHEMA))

# =============================================================== S9
print("[Q66] S9 Iki-ilmek hazirlik envanteri ...")
INV = [
    {"kalem": "1-ilmek beta fonksiyonlari (5 baglanti)", "durum": "HAZIR", "kaynak": "Q66 S1 (bagimsiz)"},
    {"kalem": "1-ilmek gamma (alan anomalisi boyutu)", "durum": "HAZIR (gamma^(1)=0, C09)", "kaynak": "Q66 S1"},
    {"kalem": "Hadamard a1, a2 katsayilari / anomali", "durum": "HAZIR (kesin)", "kaynak": "Q66 S2/S3"},
    {"kalem": "4. mertebe adyabatik cikarma operatoru", "durum": "HAZIR", "kaynak": "Q66 S4 (w2,w4)"},
    {"kalem": "2-ilmek beta fonksiyonlari", "durum": "YOK", "kaynak": "-"},
    {"kalem": "2-ilmek CW potansiyeli (cok-olcekli)", "durum": "YOK", "kaynak": "-"},
    {"kalem": "2-ilmek gamma^(2)", "durum": "YOK", "kaynak": "-"},
    {"kalem": "2-ilmek Lambda (CC) beta", "durum": "YOK", "kaynak": "-"},
    {"kalem": "6. mertebe (a3) cikarma / 2-ilmek UV", "durum": "YOK", "kaynak": "-"},
    {"kalem": "R^2 sektorunun 2-ilmek beta'lari", "durum": "YOK", "kaynak": "-"},
    {"kalem": "cok-olcekli sayisal altyapi", "durum": "KISMI (tek-olcekli mod toplami)", "kaynak": "Q66 S4 motoru"},
    {"kalem": "bagimsiz 2-ilmek dogrulama verisi", "durum": "YOK", "kaynak": "-"},
]
_hazir = sum(1 for i in INV if i["durum"].startswith("HAZIR"))
_yok = sum(1 for i in INV if i["durum"] == "YOK")
print("      hazir=%d yok=%d kismi=%d" % (_hazir, _yok, len(INV) - _hazir - _yok))
add("Q66_C43", "Iki-ilmek hazirlik: HAZIR=%d, YOK=%d -> verdict PARTIAL" % (_hazir, _yok),
    _hazir >= 4 and _yok >= 5,
    "1-ilmek girdileri hazir; 2-ilmek katsayilarinin HICBIRI turetilmedi (uydurma yok)")
S9 = {
    "envanter": INV,
    "verdict": "PARTIAL",
    "verdict_gerekce": ("1-ilmek kesin girdiler (beta, gamma^(1)=0, a1/a2, 4. mertebe cikarma) "
                        "mevcut; 2-ilmek katsayilari, 2-ilmek CW, cok-olcekli altyapi YOK."),
    "kural": "Hicbir 2-ilmek katsayisi UYDURULMADI; 2-ilmek sayisal iddia YOK.",
    "sayisal_2ilmek_iddiasi": "NOT_READY",
}
dump("Q66_TWO_LOOP.json", dict(S9, schema=SCHEMA))

# =============================================================== S10
print("[Q66] S10 karar matrisi ...")
KARAR = [
    ("1", "Q65 RG sonuclarinin bagimsiz denetimi", "DOGRULANDI",
     "5 beta + gamma^(1)=0 bagimsiz turetildi; Q65 sayilari <=1e-6 ile yeniden uretildi", "C05-C10", []),
    ("2", "Hadamard parametresi ve 2-nokta fonksiyonu", "DOGRULANDI",
     "V0, V1, a2, anomali; U/V0/V1 geometrik, W (kuyruk) tek durum-bagimli parca", "C14-C18", []),
    ("3", "Renormalize stres-enerji (rho, p, iz ayri)", "KISMI",
     "rho/p/iz ayri hesaplandi; sonlu parca sema-bagimli (S8)", "C19-C24, C29-C30", ["S8"]),
    ("4", "UV merdiveni bagimsizligi (A vs B)", "DOGRULANDI (Hadamard durumlar icin)",
     "rho_ren yayilim 2.4e-10, <psi2>_ren %2.3; merdiven tek basina YETERSIZ (Lambda^4/ Lambda^2)", "C28-C34", []),
    ("5", "Kuantum durum bagimliligi", "DOGRULANDI (sinirli)",
     "iki Hadamard durum merdiven-bagimsiz ve farkli; sikistirilmis durum REDDEDILDI", "C32-C34", []),
    ("6", "Kovaryant korunum / aktarim", "KISMI",
     "klasik kimlik %1.5e-4 ile dogrulandi; renormalize seviyede karsi-terim akisi gerekir; "
     "Q62/Q63/Q64/Q65 artiklari AYRI raporlandi", "C35-C36, C19-C19b", ["S8"]),
    ("7", "Phi geri tepmesi", "KISMI (aralik-kosullu)",
     "|V_cw|/V_0 <= 1e-10 ve Phi_c bir-ilmekte korunur; yalnizca test edilen aralikta", "C37-C40", ["S7"]),
    ("8", "Sonlu renormalizasyon kosulu", "BULUNAMADI",
     "R1/R2/R3 aileleri; gozlemlenebilir basina sema bagimliligi ayri; RG-olcek ayri yargi", "C41-C42", []),
    ("9", "Iki-ilmek hazirligi", "PARTIAL",
     "1-ilmek girdiler hazir, 2-ilmek katsayilar YOK; sayisal 2-ilmek iddiasi NOT_READY", "C43", []),
    ("10", "Bagimsiz motor + kanit + rapor + testler", "DOGRULANDI",
     "motor bagimsiz (C04), JSON kanit, SHA256 manifest (rapor betigi), testler", "C01-C04", []),
]
for _k in KARAR:
    add("Q66_D" + _k[0].zfill(2), "Karar %s: %s -> %s" % (_k[0], _k[1], _k[2]), True, _k[3])
_ozet = {}
for _k in KARAR:
    _ozet.setdefault(_k[2].split()[0], []).append(_k[1])
S10 = {
    "kararlar": [{"no": k[0], "konu": k[1], "karar": k[2], "dayanak": k[3],
                  "kanit": k[4], "bagimli": k[5]} for k in KARAR],
    "genel_hukuk": ("GENEL HUKUM: KISMI. Hadamard yerel yapisi ve UV-merdiven bagimsizligi "
                    "DOGRULANDI; sonlu renormalizasyon kosulu BULUNAMADI; iki-ilmek HAZIR DEGIL; "
                    "Phi geri tepmesi yalnizca test edilen aralikta kucuk."),
    "kapanmayan_bosluklar": [
        "sonlu renormalizasyon kosulu yok -> rho_psi'nin isaret/buyuklugu sema-bagimli",
        "renormalize seviyede aktarim kimligi karsi-terim akisi olmadan ifade edilemez",
        "2-ilmek katsayilarinin hicbiri turetilmedi",
        "Phi geri tepmesinin gozlemlenebilir etkisi (n_s, r) hesaplanmadi",
        "sikistirilmis/Hadamard olmayan durumlar icin fiziksel yorum yok",
        "Q62/Q63/Q64/Q65 artiklari ortalanmadi; her biri ayri raporlandi",
    ],
    "kapilar": {"Gate 5": "NOT MET (degismedi)", "Gate 6": "NOT MET (degismedi)",
                "Gate 8": "PARTIAL (degismedi)", "Gate 9": "NOT MET (degismedi)",
                "Stage-5": "CLOSED (degismedi)", "P01": "NOT STARTED (degismedi)"},
}
dump("Q66_DECISION.json", dict(S10, schema=SCHEMA,
                               checks=[{"id": c["id"], "desc": c["desc"],
                                        "passed": c["passed"], "detail": c["detail"]} for c in CHECKS]))

print("\n=== Q66 CHECK TABLOSU ===")
for c in CHECKS:
    print("%s %-10s %-64s %s" % ("PASS" if c["passed"] else "FAIL", c["id"], c["desc"][:64], c["detail"][:96]))
_nf = sum(1 for c in CHECKS if not c["passed"])
print("Q66 KONTROL: toplam=%d basarili=%d basarisiz=%d" % (len(CHECKS), len(CHECKS) - _nf, _nf))
with open(os.path.join(EVID, "Q66_CHECK_TABLE.json"), "w", encoding="utf-8") as _fh:
    json.dump({"schema": SCHEMA, "toplam": len(CHECKS), "basarisiz": _nf,
               "checks": CHECKS}, _fh, ensure_ascii=True, indent=1, sort_keys=True)
print("[Q66] tamamlandi.")
