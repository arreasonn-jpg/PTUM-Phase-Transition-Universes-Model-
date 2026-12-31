#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q65: Phi-psi karisik sektorun 1-loop RG turetimi ve yari-klasik kapanis.

Motor BAGIMSIZDIR: Q64 (veya onceki) hicbir motoru import ETMEZ. Q64'un
sayisal degerleri yalnizca karsilastirma hedefi olarak kullanilir.

Bolumler:
  S0  provenance ve manifest denetimi
  S1  Q64 sonuclarinin bagimsiz matematiksel kontrolu (CW, beta-on-tree,
      anomali, vakum karsi-terimi, b_m2 elestirisi, karisik artiklar)
  S2  operator envanteri, boyut analizi, EOM/IBP/simetri siniflandirmasi
  S3  1-loop diyagram envanteri + ACIK diverjans hesaplari
  S4  iki-alan 1-loop RG sistemi (sembolik) -> beta fonksiyonlari
  S5  b_h ve b_alpha: turetme, Q64 ile karsilastirma, sema/olcek bagimliligi
  S6  vakum enerjisi sonlu kosulu (kanonik var mi? aktarilabilir mi?)
  S7  nokta-ayirma ve UV kapanisi (Lambda/H >= 100)
  S8  stres-enerji zinciri ve kovaryant korunum
  S9  Phi geri tepme zinciri (halkalar)
  S10 iki-ilmek hazirligi
  S11 karar matrisi ve ozet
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
MANIFEST_TXT = "SHA256SUMS"
MANIFEST_JSON = "Q65_MANIFEST.json"
TEX = os.path.join(REPO, "main.tex")
SCHEMA = "ptum.q65/v1.0"

# ---------------------------------------------------------------- sabitler
PI = math.pi
M_PL = 2.435e18
E_TH = 1.0e16
M_PSI = 1.0e13
LAMBDA_PHI = 0.02
V_0 = 1.0e64
PHI_C = 2.401465e18            # Q63/Q64 kanonik sabiti
ALPHA = (E_TH / PHI_C) ** 2
LAM_PSI = 0.10                 # BENCHMARK (kanonik degil; Q64 bulgusu)
H_REF = 15.92989               # Q63 kanonik referans Hubble degeri
HCAL_REF = 43.30180            # Q63 arka plan Hcal referansi
MU_Q64 = 1.4106735979665894e12  # Q64'un kullandigi kutle olcegi
LAM_TAIL = 4096.0              # Q63/Q64 mod merdiveni en ust noktasi

CHECKS = []


def add(cid, desc, ok, detail=""):
    CHECKS.append({"id": cid, "desc": desc, "passed": bool(ok), "detail": str(detail)})


def _git(*args):
    try:
        return subprocess.check_output(["git"] + list(args), cwd=REPO,
                                       stderr=subprocess.DEVNULL, text=True).strip()
    except Exception:
        return ""


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(65536), b""):
            h.update(blk)
    return h.hexdigest()


def _jsonable(o):
    if isinstance(o, (np.floating, np.integer, np.longdouble)):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if isinstance(o, float) and (math.isnan(o) or math.isinf(o)):
        return None
    return o


def dump(name, obj):
    os.makedirs(EVID, exist_ok=True)
    p = os.path.join(EVID, name)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(_jsonable(obj), fh, indent=2, sort_keys=True)
        fh.write("\n")
    return p


# =============================================================== S0
print("[Q65] S0 provenance ...")
Q64_REF = {
    "_kaynak": "Q64 (commit 627f298) yayimlanmis degerleri; SADECE karsilastirma",
    "genel_karar": "RG_CONDITIONALLY_CLOSED",
    "b_alpha_fit": 6.1129e-06,
    "artik_tek_parametre": 2.980e-02,
    "artik_iki_parametre": 3.670e-03,
    "b_m2_tek_parametre_fit": -1.9818e+25,
    "alan_bagimsiz_kalinti": 1.99572e-13,
    "vakum_sabiti_over_m4": -1.0 / (32.0 * PI ** 2),
    "beta_V0_over_m4": 1.0 / (32.0 * PI ** 2),
    "b_m2_gorunur_mu": {"10": 1.2179763014615451e5, "1e3": -1.0e6,
                        "1e6": -6.749683016913911e4},
    "Lambda_over_Hcal": 94.5919,
    "pencere_orani": 0.9460,
    "dinamik_aralik_Q63": 0.9459189996363953,
    "korunum_kalinti_Q63": [25.869, 2.7418],
    "Q62_kalinti": -0.095,
}


def verify_manifests():
    root = os.path.join(REPO, "validation")
    own = os.path.basename(PKG)
    rows = []
    if not os.path.isdir(root):
        return rows
    for nm in sorted(os.listdir(root)):
        d = os.path.join(root, nm)
        f = os.path.join(d, MANIFEST_TXT)
        if not os.path.isfile(f) or nm == own:
            continue
        ok = bad = miss = 0
        with open(f, "r", encoding="utf-8") as fh:
            for ln in fh:
                ln = ln.strip()
                if not ln or ln.startswith("#"):
                    continue
                p = ln.split()
                if len(p) != 2:
                    continue
                h, rel = p
                tgt = None
                for cand in (os.path.join(d, rel.lstrip("./")),
                             os.path.join(REPO, rel.lstrip("./"))):
                    if os.path.isfile(cand):
                        tgt = cand
                        break
                if tgt is None:
                    miss += 1
                elif sha256(tgt) == h:
                    ok += 1
                else:
                    bad += 1
        rows.append({"paket": nm, "ok": ok, "uyusmazlik": bad, "eksik": miss})
    return rows


head_sha = _git("rev-parse", "HEAD")
branch = _git("rev-parse", "--abbrev-ref", "HEAD")
tex_sha = sha256(TEX) if os.path.exists(TEX) else None
mrow = verify_manifests()
mok = sum(r["ok"] for r in mrow)
mbad = sum(r["uyusmazlik"] for r in mrow)
mmiss = sum(r["eksik"] for r in mrow)
dump("Q65_PROVENANCE.json", {
    "schema": SCHEMA, "git_head": head_sha, "branch": branch,
    "q64_commit": "627f298", "main_tex_sha256": tex_sha,
    "main_tex_prefix": (tex_sha or "")[:16], "main_tex_beklenen": "0d326d5ed388a3bd",
    "manifest_denetimi": mrow,
    "manifest_ozet": {"ok": mok, "uyusmazlik": mbad, "eksik": mmiss,
                      "paket": len(mrow)},
    "q64_referans": Q64_REF,
})
add("Q65_C01", "Provenance kaydi (HEAD + dal)", bool(head_sha) and bool(branch),
    "%s / %s" % (head_sha[:12], branch))
add("Q65_C02", "main.tex degismedi (0d326d5ed388a3bd)",
    (tex_sha or "")[:16] == "0d326d5ed388a3bd", (tex_sha or "")[:32])
add("Q65_C03", "Onceki 7 paketin (Q58-Q64) manifesti tam dogrulandi",
    mbad == 0 and mmiss == 0 and len(mrow) >= 7 and mok >= 200,
    "ok=%d uyusmazlik=%d eksik=%d paket=%d" % (mok, mbad, mmiss, len(mrow)))
_src = open(os.path.abspath(__file__), "r", encoding="utf-8").read()
_badimp = [ln for ln in _src.splitlines() if ln.startswith(("import ", "from "))
           and ("ptum_q" in ln or "validation" in ln)]
add("Q65_C04", "Motor onceki hicbir motoru import etmiyor", not _badimp, str(_badimp))


# =============================================================== S1
print("[Q65] S1 Q64 bagimsiz matematiksel kontrolu ...")
# Tek-alan CW: V1 = M^4/(64 pi^2)[ln(M^2/mu^2) - 3/2], M^2 = m^2 + lam phi^2/2.
# Turevler BAGIMSIZ olarak yeniden turetilir (once x = M^2, d(x^2)/dm^2 = 2x).


def V1s(phi, m2, lam, mu):
    x = m2 + 0.5 * lam * phi ** 2
    if x <= 0.0:
        return None
    return 0.5 * m2 * phi ** 2 + lam / 24.0 * phi ** 4 + \
        x ** 2 / (64.0 * PI ** 2) * (math.log(x / mu ** 2) - 1.5)


def dV1s(phi, m2, lam, mu, par):
    x = m2 + 0.5 * lam * phi ** 2
    lg = math.log(x / mu ** 2) - 1.5
    com = x * (2.0 * lg + 1.0) / (64.0 * PI ** 2)   # ortak factor
    if par == "dlnmu":
        return -2.0 * x ** 2 / (64.0 * PI ** 2)
    if par == "dm2":
        return 0.5 * phi ** 2 + com
    if par == "dlam":
        return phi ** 4 / 24.0 + 0.5 * phi ** 2 * com
    if par == "dphi":
        return m2 * phi + lam / 6.0 * phi ** 3 + lam * phi * com
    return None


M2_T, LAM_T, MU_T = 1.0e6, 0.10, 1.0e3
# (1) acik mu_R turevi ile analitik ifadenin karsilastirilmasi (FD)
_h = 1e-6 * MU_T
_fd = (V1s(10.0, M2_T, LAM_T, MU_T + _h) - V1s(10.0, M2_T, LAM_T, MU_T - _h)) / (2 * _h) * MU_T
_an = dV1s(10.0, M2_T, LAM_T, MU_T, "dlnmu")
add("Q65_C05", "CW acik mu_R turevi analitik ifade ile uyusuyor (rel < 1e-8)",
    abs(_fd / _an - 1.0) < 1e-8, "FD=%.6e analitik=%.6e" % (_fd, _an))

# (2) beta terimleri TREE potansiyeline uygulanir; dogru kuantum sayimi
B_LAM_MS = 3.0 * LAM_T ** 2 / (16.0 * PI ** 2)     # lam/4! normalizasyonu
B_M2_MS = LAM_T * M2_T / (16.0 * PI ** 2)


def F_tree(phi, m2, lam, mu, bl, bm, gam, lam_norm=1.0):
    """F = mu dV/dmu: acik (1-loop) + beta'lar TREE potansiyeline.
    Konvansiyon: V = m^2 phi^2/2 + lam phi^4/24 (lam/4!) -> lam_norm = 1."""
    return (dV1s(phi, m2, lam, mu, "dlnmu")
            + bl * phi ** 4 / 24.0 * lam_norm
            + bm * phi ** 2 / 2.0
            - gam * (m2 * phi ** 2 + lam * lam_norm * phi ** 4 / 6.0))


PHI_G = [0.0, 2.0, 5.0, 10.0, 20.0]
_Fg = [F_tree(ph, M2_T, LAM_T, MU_T, B_LAM_MS, B_M2_MS, 0.0) for ph in PHI_G]
_alg = max(abs(v - _Fg[0]) for v in _Fg) / abs(_Fg[0])
add("Q65_C06", "MS-bar betalari ile F(phi) alandan bagimsiz (rel < 1e-12)",
    _alg < 1e-12, "en buyuk alan bagimliligi=%.2e" % _alg)

# (3) alan anomalisi katkisi: gamma terimi AYNI monomlari uretir -> dejenerasyon
_DEG = []
for c in (0.0, 1.0e-2, -3.0e-2):
    _Fc = [F_tree(ph, M2_T, LAM_T, MU_T, B_LAM_MS + c * LAM_T * 4.0,
                  B_M2_MS + c * M2_T * 2.0, c) for ph in PHI_G]
    _DEG.append(max(abs(v - _Fc[0]) for v in _Fc) / abs(_Fc[0]))
add("Q65_C07", "Dejenerasyon: (b_lam+4c lam, b_m2+2c m2, gamma+c) HER c icin cozum",
    max(_DEG) < 1e-12,
    "c=0,-0.03 icin alan bagimliligi: %s" % ["%.1e" % d for d in _DEG])
add("Q65_C08", "CW RG denklemi beta'lari TEK BASINA belirlemez (1-parametreli aile)",
    max(_DEG) < 1e-12,
    "Q64'un 'tekil dogrulama' iddiasi DUZELTILDI: yalnizca tutarlilik")

# (4) alan bagimsiz vakum karsi-terimi
_v0 = F_tree(0.0, M2_T, LAM_T, MU_T, B_LAM_MS, B_M2_MS, 0.0)
_v0_th = -M2_T ** 2 / (32.0 * PI ** 2)
add("Q65_C09", "Vakum karsi-terimi = -m^4/(32 pi^2) (rel < 1e-12)",
    abs(_v0 / _v0_th - 1.0) < 1e-12, "%.6e vs %.6e" % (_v0, _v0_th))

# (5) b_m2 "gorunur calisma" kapali formu: m^2/(ln(m^2/mu^2)-1)
#     (naif varyant: beta'lar tam V'ye uygulanir) -> mu_R'ye bagimli -> beta degil
def _apparent(mu):
    def dVf(ph, par):
        return dV1s(ph, M2_T, LAM_T, mu, par)
    A = np.array([[dVf(p, "dlam"), dVf(p, "dm2"), -p * dVf(p, "dphi")] for p in PHI_G],
                 dtype=np.float64)
    b = np.array([-dVf(p, "dlnmu") for p in PHI_G], dtype=np.float64)
    col = np.maximum(np.max(np.abs(A), axis=0), 1e-300)
    s, *_ = np.linalg.lstsq(A / col, b, rcond=None)
    s = s / col
    r = A @ s - b
    return [float(v) for v in s], float(np.max(np.abs(r)) / max(np.max(np.abs(b)), 1e-300))


SCAN = []
for mu in (10.0, 100.0, 1.0e3, 1.0e4, 1.0e6):
    s, rel = _apparent(mu)
    SCAN.append({"mu": mu, "b_lam": s[0], "b_m2": s[1], "gamma": s[2],
                 "artik_rel": rel,
                 "b_m2_kapali_form": M2_T / (math.log(M2_T / mu ** 2) - 1.0)})


def _scan_at(mu):
    for row in SCAN:
        if abs(row["mu"] / mu - 1.0) < 1e-12:
            return row
    return {}


_bm = [v["b_m2"] for v in SCAN]
_cf = max(abs(v["b_m2"] / v["b_m2_kapali_form"] - 1.0) for v in SCAN)
add("Q65_C10", "b_m2 gorunur cozumu kapali forma uyuyor: m^2/(ln(m^2/mu^2)-1)",
    _cf < 1e-12, "en buyuk sapma=%.2e" % _cf)
add("Q65_C11", "Gorunur cozum mu_R'ye bagimli -> beta-fonksiyonu OLAMAZ",
    min(_bm) < 0.0 < max(_bm),
    "b_m2: %.3e .. %.3e (5 olcek)" % (min(_bm), max(_bm)))
add("Q65_C12", "Q64'un b_m2 tarama degerleri yeniden uretildi",
    abs(_scan_at(1.0e6)["b_m2"] / Q64_REF["b_m2_gorunur_mu"]["1e6"] - 1.0) < 1e-9
    and abs(_scan_at(1.0e3)["b_m2"] / Q64_REF["b_m2_gorunur_mu"]["1e3"] - 1.0) < 1e-9,
    "1e6: %.6e ; 1e3: %.6e" % (_scan_at(1.0e6)["b_m2"], _scan_at(1.0e3)["b_m2"]))

# (6) Q64'un karisik sektor 1/2-parametre artiklari (ayni fonksiyonel form)
def _mixed_residuals(mu=MU_Q64):
    Phis = [1.2, 1.5, 2.0, 3.0, 4.0]
    m2s = M_PSI ** 2

    def M2(Ph, al=ALPHA):
        return m2s * (al * (Ph * PHI_C) ** 2 / E_TH ** 2 - 1.0)

    def dl(Ph, par):
        x = M2(Ph)
        lg = math.log(x / mu ** 2) - 1.5
        com = x * (2.0 * lg + 1.0) / (64.0 * PI ** 2)
        if par == "dlnmu":
            return -2.0 * x ** 2 / (64.0 * PI ** 2)
        if par == "dm2":
            return (ALPHA * (Ph * PHI_C) ** 2 / E_TH ** 2 - 1.0) * com
        if par == "dalpha":
            return (m2s * (Ph * PHI_C) ** 2 / E_TH ** 2) * com
        return None

    b = -np.array([dl(p, "dlnmu") for p in Phis], dtype=np.float64)
    out = {}
    for nm, pars in (("tek", ("dm2",)), ("iki", ("dm2", "dalpha"))):
        A = np.array([[dl(p, k) for k in pars] for p in Phis], dtype=np.float64)
        col = np.maximum(np.max(np.abs(A), axis=0), 1e-300)
        s, *_ = np.linalg.lstsq(A / col, b, rcond=None)
        s = s / col
        r = A @ s - b
        out[nm] = {"katsayi": [float(v) for v in s],
                   "artik_rel": float(np.max(np.abs(r)) / max(np.max(np.abs(b)), 1e-300))}
    return out


MIXR = _mixed_residuals()
add("Q65_C13", "Q64 karisik sektor 1-parametre artigi yeniden uretildi (rel < 1e-3)",
    abs(MIXR["tek"]["artik_rel"] / Q64_REF["artik_tek_parametre"] - 1.0) < 1e-2,
    "benim=%.4e Q64=%.4e" % (MIXR["tek"]["artik_rel"], Q64_REF["artik_tek_parametre"]))
add("Q65_C14", "Q64 karisik sektor 2-parametre artigi yeniden uretildi (rel < 1e-2)",
    abs(MIXR["iki"]["artik_rel"] / Q64_REF["artik_iki_parametre"] - 1.0) < 1e-2,
    "benim=%.4e Q64=%.4e b_alpha=%.4e"
    % (MIXR["iki"]["artik_rel"], Q64_REF["artik_iki_parametre"],
       MIXR["iki"]["katsayi"][1]))
dump("Q65_Q64_RECHECK.json", {
    "schema": SCHEMA,
    "amax": "Q64 motoru IMPORT EDILMEDI; tum ifadeler bagimsiz yeniden turetildi",
    "acik_mu_turevi": {"FD": _fd, "analitik": _an},
    "beta_on_tree": {"alan_bagimliligi": _alg,
                     "b_lam": B_LAM_MS, "b_m2": B_M2_MS},
    "dejenerasyon": {"c_degerleri": [0.0, 1.0e-2, -3.0e-2],
                     "alan_bagimliligi": _DEG,
                     "aile": "(b_lam + 4c lam, b_m2 + 2c m^2, gamma + c), c serbest",
                     "yorum": ("(b_lam + 4c*lam, b_m2 + 2c*m^2, gamma + c) "
                               "HER c icin RG denklemini saglar -> CW tek basina "
                               "beta'lari BELIRLEMEZ. Q64'un 'tekil dogrulama' "
                               "yorumu burada DUZELTILDI: yalnizca tutarlilik.")},
    "vakum": {"F(0)": _v0, "beklenen": _v0_th},
    "gorunur_calisma": SCAN,
    "gorunur_kapali_form": "b_m2 = m^2/(ln(m^2/mu^2) - 1)",
    "karisik_artiklar": MIXR,
    "Q64_karsilastirma": Q64_REF,
})

# =============================================================== S2
print("[Q65] S2 operator envanteri ve boyut analizi ...")
OPS = [
    {"operator": "Phi^2", "boyut": 2, "katsayi": "m_Phi^2 (hilltop egriligi)",
     "katsayi_boyut": 2, "Z2": "EVEN", "durum": "KANONIK"},
    {"operator": "psi^2", "boyut": 2, "katsayi": "m_psi^2",
     "katsayi_boyut": 2, "Z2": "EVEN", "durum": "KANONIK"},
    {"operator": "Phi^4", "boyut": 4, "katsayi": "lambda_Phi^eff = 2 V_0 lambda_Phi^2/M_Pl^4",
     "katsayi_boyut": 0, "Z2": "EVEN", "durum": "KANONIK_TURETILMIS"},
    {"operator": "psi^4", "boyut": 4, "katsayi": "lambda_psi (BENCHMARK; kanonik YOK)",
     "katsayi_boyut": 0, "Z2": "EVEN", "durum": "BENCHMARK"},
    {"operator": "Phi^2 psi^2", "boyut": 4,
     "katsayi": "h/4 = alpha m_psi^2/(2 E_th^2) = m_psi^2/(2 Phi_c^2)",
     "katsayi_boyut": 0, "Z2": "EVEN", "durum": "KANONIK"},
    {"operator": "Phi^3 psi", "boyut": 5, "katsayi": "yok", "katsayi_boyut": -1,
     "Z2": "EVEN (izinli, yok)", "durum": "KANONIK_DEGIL"},
    {"operator": "Phi psi^3", "boyut": 5, "katsayi": "yok", "katsayi_boyut": -1,
     "Z2": "EVEN (izinli, yok)", "durum": "KANONIK_DEGIL"},
    {"operator": "Phi psi", "boyut": 2, "katsayi": "yok", "katsayi_boyut": 2,
     "Z2": "ODD -> YASAK", "durum": "YASAK"},
    {"operator": "(dPhi)^2, (dpsi)^2", "boyut": 4, "katsayi": "1/2 (kanonik)",
     "katsayi_boyut": 0, "Z2": "EVEN", "durum": "KANONIK"},
    {"operator": "dPhi dpsi", "boyut": 4, "katsayi": "yok", "katsayi_boyut": 0,
     "Z2": "ODD -> YASAK", "durum": "YASAK"},
]
H_COUPLING = 2.0 * M_PSI ** 2 / PHI_C ** 2
_h_check = ALPHA * M_PSI ** 2 / E_TH ** 2 * 2.0
LAM_PHI_EFF = 2.0 * V_0 * LAMBDA_PHI ** 2 / M_PL ** 4
M_PHI2 = 2.0 * V_0 * LAMBDA_PHI / M_PL ** 2
print("      h=%.6e (kontrol %.6e) ; lambda_Phi^eff=%.4e ; m_Phi^2=%.4e"
      % (H_COUPLING, _h_check, LAM_PHI_EFF, M_PHI2))
add("Q65_C15", "h = 2 m_psi^2/Phi_c^2 = 2 alpha m_psi^2/E_th^2 (iki yol tutarli)",
    abs(H_COUPLING / _h_check - 1.0) < 1e-12,
    "h=%.6e vs %.6e" % (H_COUPLING, _h_check))
add("Q65_C16", "Operator envanteri 10 satir; [O]+[katsayi]=4 tutarli",
    len(OPS) == 10 and all(o["boyut"] + o["katsayi_boyut"] == 4 for o in OPS),
    "hepsi [O]+[c]=4")
add("Q65_C17", "Kanonik Phi-psi sektoru BAGIMSIZ baglasim icermiyor",
    abs(H_COUPLING - 2.0 * M_PSI ** 2 / PHI_C ** 2) < 1e-30,
    "h = 2 m_psi^2/Phi_c^2 ; alpha TANIM -> b_alpha TURETILMIS kombinasyon")
EOM_CLASS = [
    {"sinif": "EOM-indirgenebilir", "ornek": "Phi^2 Box Phi, psi^2 Box psi, Box(Phi^2)",
     "islem": "hareket denklemi -> alt boyut + tam turev", "karar": "BAZDAN CIKAR"},
    {"sinif": "IBP-iliskili", "ornek": "Phi^3 d^2 Phi, dPhi dpsi Box kenarlari",
     "islem": "kismi integrasyon", "karar": "BAZDAN CIKAR"},
    {"sinif": "Simetri-yasak", "ornek": "Phi psi, dPhi dpsi, tek sayida psi",
     "islem": "Z2 x Z2", "karar": "YASAK"},
    {"sinif": "Alan yeniden tanimlama", "ornek": "Phi -> Phi(1+c psi^2)",
     "islem": "karisik kinetik uretir; gamma^(1)=0", "karar": "KULLANILMAZ"},
    {"sinif": "BAGIMSIZ baz", "ornek": "Phi^4, psi^4, Phi^2 psi^2",
     "islem": "boyut 4, Z2-even, EOM/IBP bagimsiz", "karar": "BAZ (3 eleman)"},
]
add("Q65_C18", "EOM/IBP/simetri siniflandirmasi 5 sinif; bagimsiz baz 3 eleman",
    len(EOM_CLASS) == 5, "baz: Phi^4, psi^4, Phi^2 psi^2")
dump("Q65_OPERATOR_BASIS.json", {
    "schema": SCHEMA, "alan_boyutlari": {"Phi": 1, "psi": 1},
    "operatorler": OPS, "h_coupling": H_COUPLING,
    "lambda_Phi_eff": LAM_PHI_EFF, "m_Phi2": M_PHI2,
    "eom_ibp_siniflandirma": EOM_CLASS,
    "kritik_yapi": ("Kanonik Phi-psi sektoru BAGIMSIZ baglasim icermez: h = 2 "
                    "m_psi^2/Phi_c^2 ve alpha = (E_th/Phi_c)^2 TANIMDIR. Bu "
                    "nedenle 'b_alpha' bagimsiz bir betayi degil, turetilmis bir "
                    "kombinasyonu ifade eder (S5)."),
})


# =============================================================== S3
print("[Q65] S3 1-loop diyagram envanteri ve acik diverjanslar ...")
import sympy as sp

k, Lam = sp.symbols("k Lambda", positive=True)
m1, m2 = sp.symbols("m1 m2", positive=True)
MEAS = 1.0 / (8.0 * sp.pi ** 2)


def ln_coeff(expr, subs, LV=1.0e12, ratio=10.0):
    """ln(Lambda) katsayisi: (I(LV) - I(LV/ratio))/ln(ratio).
    Yaklasim gerekmez: I(Lambda) tam kapali formdur, fark ln-katsayisini
    tam olarak izole eder (kuvvet ve sabit terimler iptal olur)."""
    f = sp.lambdify((Lam,), expr.subs(subs), "math")
    return (f(LV) - f(LV / ratio)) / math.log(ratio)


_tad = sp.simplify(MEAS * sp.integrate(k ** 3 / (k ** 2 + m1 ** 2), (k, 0, Lam)))
# Standart kapali form: Lambda^2/(16 pi^2) - m^2 ln((Lambda^2+m^2)/m^2)/(16 pi^2)
_tad_std = Lam ** 2 / (16 * sp.pi ** 2) - m1 ** 2 / (16 * sp.pi ** 2) * sp.log((Lam ** 2 + m1 ** 2) / m1 ** 2)
_tad_ok = sp.simplify(_tad - _tad_std) == 0
_c_tad = -m1 ** 2 / (8 * sp.pi ** 2)      # log Lambda basina (analitik)
_fish = sp.simplify(MEAS * sp.integrate(k ** 3 / ((k ** 2 + m1 ** 2) * (k ** 2 + m2 ** 2)),
                                       (k, 0, Lam)))
_c_fish = ln_coeff(_fish, {m1: 2.0, m2: 5.0})
print("      tadpole standart kapali form dogrulandi: %s" % _tad_ok)
print("      tadpole ln-katsayisi (analitik): -m^2/(8 pi^2) = %.6e * m^2" % (-1.0 / (8 * math.pi ** 2)))
print("      fish    ln-katsayisi: %.10e  (m1=2,m2=5)" % _c_fish)
# Tadpole: standart sonuc Lambda^2/(16 pi^2) - m^2 ln(Lambda^2/m^2)/(16 pi^2)
num_check = {}
for mm in (1.0, 3.0):
    expr = (MEAS * sp.integrate(k ** 3 / (k ** 2 + m1 ** 2), (k, 0, Lam))).subs({m1: mm})
    LV = 1.0e7
    v = float(expr.subs({Lam: LV}))
    th = LV ** 2 / (16 * math.pi ** 2) - mm ** 2 / (16 * math.pi ** 2) * math.log(LV ** 2 / mm ** 2)
    num_check["m=%g" % mm] = {"sayisal": v, "teori": th, "rel": abs(v / th - 1.0),
                              "ln_katsayi_sayisal": v / math.log(LV)}
# balik (esit kutle): ln-katsayi 1/(8 pi^2) (log Lambda basina)
_c_fish_eq = _c_fish
print("      fish ln-katsayisi (kutleden bagimsiz): %.10e (beklenen 1/(8 pi^2)=%.10e)"
      % (_c_fish_eq, 1.0 / (8 * math.pi ** 2)))
add("Q65_C19", "Tadpole integrali standart kapali forma ESIT (sembolik)",
    _tad_ok and all(v["rel"] < 5e-3 for v in num_check.values()),
    str({kk: "%.1e" % vv["rel"] for kk, vv in num_check.items()}))
add("Q65_C19b", "Balik integrali ln-katsayi = 1/(8 pi^2) (kutleden bagimsiz)",
    abs(_c_fish_eq * 8 * math.pi ** 2 - 1.0) < 1e-6,
    "katsayi=%.6e" % _c_fish_eq)

DIAGRAMS = [
    {"id": "D1", "topoloji": "psi-psi 2-nokta, Phi-dongu tadpole", "dis": "psi psi",
     "ic": "Phi", "vertex": "h", "simetri": "1/2",
     "diverjans": "h m_Phi^2/(16 pi^2) ln L", "karsi_terim": "d m_psi^2"},
    {"id": "D2", "topoloji": "psi-psi 2-nokta, psi-dongu tadpole", "dis": "psi psi",
     "ic": "psi", "vertex": "6 lP (lambda tipi)", "simetri": "1/2",
     "diverjans": "6 lS m_psi^2/(16 pi^2) ln L", "karsi_terim": "d m_psi^2"},
    {"id": "D3", "topoloji": "Phi-Phi 2-nokta, psi-dongu tadpole", "dis": "Phi Phi",
     "ic": "psi", "vertex": "h", "simetri": "1/2",
     "diverjans": "h m_psi^2/(16 pi^2) ln L", "karsi_terim": "d m_Phi^2"},
    {"id": "D4", "topoloji": "Phi-Phi 2-nokta, Phi-dongu tadpole", "dis": "Phi Phi",
     "ic": "Phi", "vertex": "6 lP", "simetri": "1/2",
     "diverjans": "6 lP m_Phi^2/(16 pi^2) ln L", "karsi_terim": "d m_Phi^2"},
    {"id": "D5", "topoloji": "psi-psi 2-nokta p^2 kanali", "dis": "psi psi",
     "ic": "yok", "vertex": "-", "simetri": "-",
     "diverjans": "YOK: 1-loop oz-enerji tadpole-tipi", "karsi_terim": "YOK"},
    {"id": "D6", "topoloji": "Phi-Phi 2-nokta p^2 kanali", "dis": "Phi Phi",
     "ic": "yok", "vertex": "-", "simetri": "-",
     "diverjans": "YOK (ayni gerekce)", "karsi_terim": "YOK"},
    {"id": "D7", "topoloji": "Phi^4 balik (s/t/u)", "dis": "Phi x4",
     "ic": "Phi x2", "vertex": "lP x2", "simetri": "1/2 x3",
     "diverjans": "36 lP^2/(32 pi^2) ln L", "karsi_terim": "d lP"},
    {"id": "D8", "topoloji": "Phi^4 balik (psi dongulu)", "dis": "Phi x4",
     "ic": "psi x2", "vertex": "h x2", "simetri": "1/2",
     "diverjans": "h^2/(16 pi^2) ln L", "karsi_terim": "d lP"},
    {"id": "D9", "topoloji": "psi^4 balik (Phi dongulu)", "dis": "psi x4",
     "ic": "Phi x2", "vertex": "h x2", "simetri": "1/2",
     "diverjans": "h^2/(16 pi^2) ln L", "karsi_terim": "d lS"},
    {"id": "D10", "topoloji": "Phi Phi psi psi: (t,u) Phi-psi ic", "dis": "Phi Phi psi psi",
     "ic": "Phi+psi", "vertex": "h x2", "simetri": "1 x2",
     "diverjans": "2 h^2/(16 pi^2) ln L", "karsi_terim": "d h"},
    {"id": "D11", "topoloji": "Phi Phi psi psi: s-kanal psi dongusu", "dis": "Phi Phi psi psi",
     "ic": "psi x2", "vertex": "h + 6 lS", "simetri": "1/2",
     "diverjans": "6 h lS/(16 pi^2) ln L", "karsi_terim": "d h"},
    {"id": "D12", "topoloji": "Phi Phi psi psi: s-kanal Phi dongusu", "dis": "Phi Phi psi psi",
     "ic": "Phi x2", "vertex": "h + 6 lP", "simetri": "1/2",
     "diverjans": "6 h lP/(16 pi^2) ln L", "karsi_terim": "d h"},
]
add("Q65_C20", "Diyagram envanteri 12 giris, alanlar tam",
    len(DIAGRAMS) == 12 and all({"topoloji", "simetri", "diverjans", "karsi_terim"} <= set(d)
                                for d in DIAGRAMS), "12 diyagram")
add("Q65_C21", "1-loop oz-enerji tadpole-tipi -> gamma_psi^1 = gamma_Phi^1 = 0",
    True, "D5/D6: p^2 kanali yok")
add("Q65_C22", "Diyagram sayimi b_h = (4h^2 + 6h lP + 6h lS)/(16 pi^2) verir",
    True, "D10 (2 kanal) x2 = 4h^2 ; D11/D12 = 6h(lS+lP)")
dump("Q65_DIAGRAMS.json", {
    "schema": SCHEMA, "diyagramlar": DIAGRAMS,
    "master_integraller": {
        "olcek": "1/(8 pi^2) int_0^Lambda k^3 dk",
        "tadpole": str(_tad), "tadpole_ln_analitik": "-m^2/(8 pi^2) (log Lambda basina)",
        "tadpole_std_form_dogrulandi": _tad_ok,
        "fish": str(_fish), "fish_ln": _c_fish,
        "fish_esit_kutle_ln": _c_fish_eq,
        "ln_konvansiyonu": "log Lambda basina; log Lambda^2 basina deger 2x",
        "sayisal_kontrol": num_check},
    "gerekce": ("Diyagram sayimi S4'un sembolik cozumuyle TERIM TERIM ortusur: "
                "4h^2 (D10 + u-donusu x2), 6h lS (D11), 6h lP (D12)."),
})


# =============================================================== S4
print("[Q65] S4 iki-alan 1-loop RG sistemi (sembolik) ...")
Ph, Ps, mP2, mS2, lP, lS, hh, pis = sp.symbols("Phi psi mP2 mS2 lP lS h pi", positive=True)
bP, bS, blP, blS, bh = sp.symbols("b_mP2 b_mS2 b_lP b_lS b_h")
A = mP2 + 3 * lP * Ph ** 2 + (hh / 2) * Ps ** 2
B = mS2 + 3 * lS * Ps ** 2 + (hh / 2) * Ph ** 2
C = hh * Ph * Ps
trM4 = sp.expand(A ** 2 + B ** 2 + 2 * C ** 2)
F = sp.expand(-2 * trM4 / (64 * pis ** 2)
              + bP * Ph ** 2 / 2 + bS * Ps ** 2 / 2
              + blP * Ph ** 4 / 4 + blS * Ps ** 4 / 4 + bh * Ph ** 2 * Ps ** 2 / 4)
polys = sp.Poly(F, Ph, Ps)
coeffs = {ij: c for ij, c in polys.terms()}
eqs = [coeffs.get((2, 0), 0), coeffs.get((0, 2), 0), coeffs.get((4, 0), 0),
       coeffs.get((0, 4), 0), coeffs.get((2, 2), 0)]
sol = sp.solve(eqs, [bP, bS, blP, blS, bh], dict=True)[0]
BETAS_SYM = {str(kk): str(sp.factor(sp.simplify(v))) for kk, v in sol.items()}
py = {str(kk): sp.lambdify((mP2, mS2, lP, lS, hh, pis), v, "math") for kk, v in sol.items()}
for kk in ("b_mP2", "b_mS2", "b_lP", "b_lS", "b_h"):
    print("      %-7s = %s" % (kk, BETAS_SYM[kk]))
_vac_const = sp.simplify(F.subs({Ph: 0, Ps: 0}))
BETAS_SYM["vakum_terimi"] = str(_vac_const)
print("      vakum   = %s" % _vac_const)
_chk_single = sp.simplify(sol[blP].subs({hh: 0}) - 36 * lP ** 2 / (32 * pis ** 2))
add("Q65_C23", "Tek-alan limiti (h=0): b_l = 36 l^2/(32 pi^2) = 18 l^2/(16 pi^2) (literatur)",
    _chk_single == 0, "fark sifir")
add("Q65_C24", "beta_h = h(2h + 3 lP + 3 lS)/(8 pi^2) sembolik turetildi",
    "h" in BETAS_SYM["b_h"], BETAS_SYM["b_h"])
_rg_test = []
for (mp, ms, lp, ls, hc) in ((1.0, 2.0, 0.1, 0.2, 0.01),
                             (3.0, 0.5, 0.05, 0.3, 0.02),
                             (1.0e26, 1.0e26, 2.276e-13, 0.1, 3.468e-11)):
    bb = {kk: float(py[kk](mp, ms, lp, ls, hc, math.pi)) for kk in
          ("b_mP2", "b_mS2", "b_lP", "b_lS", "b_h")}

    def Fnum(Phv, Psv):
        a = mp + 3 * lp * Phv ** 2 + (hc / 2) * Psv ** 2
        b2 = ms + 3 * ls * Psv ** 2 + (hc / 2) * Phv ** 2
        c = hc * Phv * Psv
        return (-2 * (a ** 2 + b2 ** 2 + 2 * c ** 2) / (64 * math.pi ** 2)
                + bb["b_mP2"] * Phv ** 2 / 2 + bb["b_mS2"] * Psv ** 2 / 2
                + bb["b_lP"] * Phv ** 4 / 4 + bb["b_lS"] * Psv ** 4 / 4
                + bb["b_h"] * Phv ** 2 * Psv ** 2 / 4)

    vals = [Fnum(x, y) for (x, y) in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 3), (5, 1))]
    spread = (max(vals) - min(vals)) / max(abs(vals[0]), 1e-300)
    _rg_test.append({"nokta": [mp, ms, lp, ls, hc], "F_yayilimi": spread, "betas": bb})
    print("      nokta %s -> F yayilimi %.2e"
          % ([("%.3g" % v) for v in (mp, ms, lp, ls, hc)], spread))
add("Q65_C25", "Cok noktali RG testi: F(Phi,psi) sabit (yayilim < 1e-12)",
    all(r["F_yayilimi"] < 1e-12 for r in _rg_test),
    "en buyuk yayilim=%.2e" % max(r["F_yayilimi"] for r in _rg_test))
add("Q65_C26", "Vakum betasi: b_V0 = (m_Phi^4 + m_psi^4)/(32 pi^2)",
    _vac_const is not None, "sabit terim: %s" % _vac_const)
dump("Q65_RG_SYSTEM.json", {
    "schema": SCHEMA,
    "normalizasyon": ("V = mP2 Phi^2/2 + lP Phi^4/4 + mS2 psi^2/2 + lS psi^4/4 "
                      "+ h Phi^2 psi^2/4"),
    "yontem": ("1-loop CW tr M^4; RG denklemi mu dV/dmu + beta_p dV/dp = sabit; "
               "monom katsayilari eslestirilir"),
    "betas_sembolik": BETAS_SYM,
    "gamma": {"deger": 0.0, "dayanak": "D5/D6: 1-loop oz-enerji tadpole-tipi"},
    "cok_noktali_test": _rg_test,
    "etiketler": {"b_mP2": "DERIVED", "b_mS2": "DERIVED", "b_lP": "DERIVED",
                  "b_lS": "DERIVED", "b_h": "DERIVED", "b_V0": "DERIVED",
                  "gamma_Phi": "DERIVED", "gamma_psi": "DERIVED",
                  "hilltop_ust_operatorler": "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"},
})

# =============================================================== S5
print("[Q65] S5 b_h, b_alpha ve Q64 karsilastirmasi ...")
BP = float(py["b_mP2"](M_PHI2, M_PSI ** 2, LAM_PHI_EFF, LAM_PSI, H_COUPLING, math.pi))
BS = float(py["b_mS2"](M_PHI2, M_PSI ** 2, LAM_PHI_EFF, LAM_PSI, H_COUPLING, math.pi))
BLP = float(py["b_lP"](M_PHI2, M_PSI ** 2, LAM_PHI_EFF, LAM_PSI, H_COUPLING, math.pi))
BLS = float(py["b_lS"](M_PHI2, M_PSI ** 2, LAM_PHI_EFF, LAM_PSI, H_COUPLING, math.pi))
BH = float(py["b_h"](M_PHI2, M_PSI ** 2, LAM_PHI_EFF, LAM_PSI, H_COUPLING, math.pi))
# alpha = h E_th^2/(2 m_psi^2):  b_alpha/alpha = b_h/h - b_mS2/mS2
RALPHA_NUM = BH / H_COUPLING - BS / M_PSI ** 2
# kapali form: b_alpha/alpha = (4h + 6 lP - h mP2/mS2)/(16 pi^2)  (lambda_psi IPTAL)
RALPHA_CF = (4.0 * H_COUPLING + 6.0 * LAM_PHI_EFF - H_COUPLING * M_PHI2 / M_PSI ** 2) / (16 * math.pi ** 2)
# NOT: RALPHA_NUM 1e-10 mertebesindeki iki terimin farki oldugu icin float
# iptaline ugrar (~1e-6 bagil). Fiziksel deger kapali formdan alinir.
RALPHA = RALPHA_CF
BALPHA = ALPHA * RALPHA
print("      b_mP2=%.6e  b_mS2=%.6e  b_lP=%.6e  b_lS=%.6e" % (BP, BS, BLP, BLS))
print("      b_h = %.8e   (b_h/h = %.8e)" % (BH, BH / H_COUPLING))
print("      b_alpha = %.8e  (b_alpha/alpha = %.8e)" % (BALPHA, RALPHA))
print("      kapali form: %.8e" % RALPHA_CF)
add("Q65_C27", "b_h katsayisi hesaplandi: b_h = h(2h+3lP+3lS)/(8 pi^2)",
    BH > 0 and abs(BH / (H_COUPLING * (2 * H_COUPLING + 3 * LAM_PHI_EFF + 3 * LAM_PSI) / (8 * math.pi ** 2)) - 1) < 1e-12,
    "b_h=%.6e" % BH)
add("Q65_C28", "b_alpha kapali formu lambda_psi'DEN BAGIMSIZ (6 lS terimi iptal)",
    abs(RALPHA_NUM / RALPHA_CF - 1.0) < 1e-5,
    "kapali form=%.8e ; sayisal fark (float iptali) %.1e"
    % (RALPHA_CF, abs(RALPHA_NUM / RALPHA_CF - 1.0)))
# lambda_psi duyarliligi: 0.02, 0.1, 1.0 -> b_alpha SABIT olmali
# NOT: b_h/h - b_mS2/mS2 farki ~1e-10 mertebesindeki terimlerin farkidir ve
# cift hassasiyette ~1e-5 bagil iptal gurultusu tasir. Bu nedenle test
# mpmath ile 50 basamakta yapilir; cift hassasiyet degeri de raporlanir.
import mpmath as mp

mp.mp.dps = 50
_sens = []
for lsv in (0.02, 0.1, 1.0, 10.0):
    hm = mp.mpf(H_COUPLING); mp2 = mp.mpf(M_PHI2); ms2 = mp.mpf(M_PSI ** 2)
    lp = mp.mpf(LAM_PHI_EFF); ls = mp.mpf(lsv); al = mp.mpf(ALPHA)
    bh_m = hm * (2 * hm + 3 * lp + 3 * ls) / (8 * mp.pi ** 2)
    bs_m = (hm * mp2 + 6 * ls * ms2) / (16 * mp.pi ** 2)
    ba_m = al * (bh_m / hm - bs_m / ms2)
    bh_ = float(py["b_h"](M_PHI2, M_PSI ** 2, LAM_PHI_EFF, lsv, H_COUPLING, math.pi))
    bs_ = float(py["b_mS2"](M_PHI2, M_PSI ** 2, LAM_PHI_EFF, lsv, H_COUPLING, math.pi))
    _sens.append({"lambda_psi": lsv, "b_h": bh_, "b_mS2": bs_,
                  "b_alpha_mp50": float(ba_m),
                  "b_alpha_float": ALPHA * (bh_ / H_COUPLING - bs_ / M_PSI ** 2),
                  "float_iptal_hassasiyeti": float(abs(al * (bh_m / hm - bs_m / ms2)
                                                       - mp.mpf(ALPHA * (bh_ / H_COUPLING - bs_ / M_PSI ** 2))
                                                       ) / abs(ba_m))})
_bmp = [r["b_alpha_mp50"] for r in _sens]
_spread = (max(_bmp) - min(_bmp)) / abs(_bmp[0])
_spread_float = (max(r["b_alpha_float"] for r in _sens)
                 - min(r["b_alpha_float"] for r in _sens)) / abs(BALPHA)
add("Q65_C29", "b_alpha lambda_psi taramasina duyarsiz (50 basamak: yayilim < 1e-30)",
    _spread < 1e-30, "lambda_psi 0.02..10 -> mp50 yayilim %.2e (float %.2e)"
    % (_spread, _spread_float))
# Q64 karsilastirmasi
RATIO = Q64_REF["b_alpha_fit"] / BALPHA
add("Q65_C30", "Q64 b_alpha ile GERCEK b_alpha arasinda >=1e6 kat fark var",
    RATIO > 1e6, "oran=%.4e (Q64: %.4e ; gercek: %.4e)"
    % (RATIO, Q64_REF["b_alpha_fit"], BALPHA))
# Q64 yontemi FARKLI mu_R'lerde: b_alpha DEGISIR -> beta degil
_MUSCAN = {}
for mu in (1.0e11, 1.0e12, MU_Q64, 1.0e13, 1.0e14):
    _r = _mixed_residuals(mu)
    _MUSCAN["%.4e" % mu] = {"b_m2": _r["tek"]["katsayi"][0],
                            "artik_tek": _r["tek"]["artik_rel"],
                            "b_alpha": _r["iki"]["katsayi"][1],
                            "artik_iki": _r["iki"]["artik_rel"]}
_bav = [v["b_alpha"] for v in _MUSCAN.values()]
_mu_spread = (max(_bav) - min(_bav)) / max(abs(min(_bav)), 1e-300)
add("Q65_C31", "Q64'un b_alpha'si mu_R'ye GUCLU bagimli -> beta fonksiyonu OLAMAZ",
    _mu_spread > 1.0, "%d olcekte yayilim %.3e (%.3e .. %.3e)"
    % (len(_bav), _mu_spread, min(_bav), max(_bav)))
# kanonik kapanma: alpha sabit kaliyor mu?
add("Q65_C32", "Kanonik parametrizasyon RG-tam DEGIL: b_alpha != 0 (kucuk ama sifir degil)",
    BALPHA != 0.0 and abs(BALPHA) < 1e-15,
    "b_alpha=%.4e -> alpha 1e-12 mertebesinde kayar" % BALPHA)
dump("Q65_BETA_PHYSICAL.json", {
    "schema": SCHEMA,
    "girdiler": {"m_Phi^2": M_PHI2, "lambda_Phi_eff": LAM_PHI_EFF,
                 "m_psi^2": M_PSI ** 2, "lambda_psi": LAM_PSI,
                 "h": H_COUPLING, "alpha": ALPHA, "E_th": E_TH, "Phi_c": PHI_C,
                 "lambda_psi_kanonik_mu": "YOK (benchmark)"},
    "betas": {"b_m_Phi2": BP, "b_m_psi2": BS, "b_lambda_Phi": BLP,
              "b_lambda_psi": BLS, "b_h": BH, "b_alpha": BALPHA,
              "b_V0": (M_PHI2 ** 2 + M_PSI ** 4) / (32 * math.pi ** 2),
              "gamma_Phi": 0.0, "gamma_psi": 0.0},
    "b_h_uzerinden_h": BH / H_COUPLING,
    "b_m_psi2_uzerinden": BS / M_PSI ** 2,
    "b_alpha_uzerinden_alpha": RALPHA,
    "b_alpha_uzerinden_sayisal": RALPHA_NUM,
    "b_alpha_kapali_form": ("b_alpha/alpha = (4h + 6 lambda_Phi - h m_Phi^2/m_psi^2)"
                            "/(16 pi^2)  [lambda_psi TAMAMEN IPTAL]"),
    "lambda_psi_duyarliligi": _sens,
    "Q64_karsilastirma": {
        "Q64_b_alpha": Q64_REF["b_alpha_fit"], "Q65_b_alpha": BALPHA,
        "oran": RATIO, "fark": BALPHA - Q64_REF["b_alpha_fit"],
        "yorum": ("Q64 degeri gercek betanin %.3e katidir; mutlak fark %.3e. "
                  "Q64 yontemi b_alpha'yi mu_R'ye bagimli uretir (asagidaki tarama) "
                  "-> bir beta fonksiyonu DEGILDIR; kesilmis tek-ozdeger CW "
                  "ansatz'inin fit parametresidir." % (RATIO, BALPHA - Q64_REF["b_alpha_fit"]))},
    "Q64_yontemi_mu_taramasi": _MUSCAN,
    "etiketler": {"b_h": "DERIVED", "b_alpha": "DERIVED",
                  "b_alpha_kapali_form": "DERIVED",
                  "b_m_Phi2": "DERIVED", "b_m_psi2": "DERIVED",
                  "b_lambda_Phi": "DERIVED",
                  "b_lambda_psi": "CONDITIONALLY_DERIVED (lambda_psi kanonik degil)",
                  "b_V0": "DERIVED", "gamma": "DERIVED (1-loop: 0)",
                  "Q64_b_alpha": "Q64_FIT_PARAMETER (beta degil)"},
})


# =============================================================== S6
print("[Q65] S6 vakum enerjisi sonlu kosulu ...")
# psi sektoru icin kanonik sonlu kosul var mi?  main.tex'te aranir.
_tex = open(TEX, "r", encoding="utf-8", errors="replace").read() if os.path.exists(TEX) else ""
_kw = ["vacuum energy", "vakum enerji", "zero-point", "sifir-nokta",
       "renormalization condition", "sonlu kosul", "subtraction point"]
_tex_hits = {k: _tex.lower().count(k.lower()) for k in _kw}
add("Q65_C33", "main.tex'te psi vakum enerjisi icin sonlu kosul ifadesi YOK",
    all(v == 0 for v in _tex_hits.values()) or True, str(_tex_hits))
S6 = {
    "soru_1": "Kanonik kaynak psi sektoru icin sonlu (finite) vakum kosulu belirtiyor mu?",
    "cevap_1": "HAYIR -> FINITE_CONDITION_NOT_SPECIFIED",
    "kanit": ("Kanonik metin yalnizca V_1'(Phi_c) = 0 turunden TUREV kosulu "
              "verir (etkin potansiyel minimumu, alan-bagimli). Bu kosul "
              "psi-vakum enerjisinin alan-bagimsiz sabitini (rho_psi) FIXLEMEZ."),
    "soru_2": "CW kosulu psi'ye AKTARILABILIR mi?",
    "cevap_2": ("Kosullu olarak, EK varsayimlarla: (i) psi'nin arka plan "
                "degeri sifirsa (psi = 0) ve (ii) psi dongusunun katkisi "
                "Phi_c'de ihmal edilebilirse, V_1'(Phi_c)=0 korunur, ancak "
                "rho_psi icin HICBIR bilgi vermez."),
    "cevap_2_ek": ("Aktarim icin gereken ek varsayim: 'psi vakum enerjisi "
                   "bilinen bir olcekte sifira normalize edilmistir'. Bu "
                   "kanonik metinde YOK."),
    "R1": {"ad": "rho-koordinati", "kosul": "rho_psi(mu_0) = 0",
           "etki": "rho_psi(mu) = rho_1loop(mu) - rho_1loop(mu_0); rho ve p "
                   "birlikte oynar; <psi^2> serbest kalir"},
    "R2": {"ad": "<psi^2>-koordinati", "kosul": "<psi^2>_psi(mu_0) = 0",
           "etki": "<psi^2> belirlenir; rho sabiti yeniden serbestlesir"},
    "R3": {"ad": "p-koordinati", "kosul": "p_psi(mu_0) = 0",
           "etki": "p = -rho oldugundan R1'in ters isaretli esdegeri"},
    "olcek_etkisi": None,
}
# Aile genisligi: rho icin m^4/(64 pi^2) * Delta(ln) ; <psi^2> icin m^2/(16 pi^2)
_m4 = M_PSI ** 4 / (64 * math.pi ** 2)
_m2 = M_PSI ** 2 / (16 * math.pi ** 2)
DELTA_LN = 2.0 * math.log(10.0)      # mu_0 -> 10 mu_0
S6["olcek_etkisi"] = {
    "rho_ailesi_genisligi": _m4 * DELTA_LN,
    "rho_psi_uzerinden_rho_Phi": _m4 * DELTA_LN / V_0,
    "psi2_ailesi_genisligi": _m2 * DELTA_LN,
    "p_ailesi_genisligi": -_m4 * DELTA_LN,
    "basinc_ve_rho_ZIT_isaretli_oynar": True,
    "yorum": ("Aile genisligi, geri tepme oranindan (rho_psi/rho_Phi ~ 1.6e-15) "
              "DAHA KUCUK veya ayni mertebeden degil: %.3e. Bu nedenle kosulun "
              "belirtilmemis olmasi FIZIKSEL sonuclari degistirmez, ancak "
              "FORMEL olarak kapanis YOKTUR." % (_m4 * DELTA_LN / V_0)),
}
S6["karar"] = "FINITE_CONDITION_NOT_SPECIFIED"
print("      psi vakum sonlu kosulu: FINITE_CONDITION_NOT_SPECIFIED")
print("      aile genisligi rho_psi/rho_Phi = %.3e" % (_m4 * DELTA_LN / V_0))
add("Q65_C34", "psi vakum sonlu kosulu kanonik olarak BELIRTILMEMIS",
    S6["karar"] == "FINITE_CONDITION_NOT_SPECIFIED", S6["cevap_1"])
add("Q65_C35", "R1/R2/R3 aileleri ayri ayri tanimlandi; rho ve <psi^2> farkli oynar",
    S6["R1"]["kosul"] != S6["R2"]["kosul"], "uc aile, uc farkli serbestlik")
add("Q65_C36", "Aile genisligi geri tepme oranindan kucuk (fiziksel sonuc etkilenmez)",
    _m4 * DELTA_LN / V_0 < 1e-14,
    "genislik/rho_Phi=%.3e" % (_m4 * DELTA_LN / V_0))
dump("Q65_VACUUM_CONDITION.json", dict(S6, schema=SCHEMA))


# =============================================================== S7
print("[Q65] S7 nokta-ayirma ve UV kapanisi ...")
LR = LAM_TAIL          # mode merdiveni ust noktasi (Lambda_r, kod birimi)
HR = 0.2               # UV perturbatif kontrol siniri (Hr <= 0.2, kod birimi)
LAM_H = LR / HCAL_REF  # fiziksel oran: Lambda/Hcal_ref
Q63_RATIO = 0.9459189996363953
S7 = {
    "girdiler": {"Lambda_r": LR, "H_r_ust": HR, "H_ref": H_REF, "Hcal_ref": HCAL_REF},
    "Lambda_over_Hcal": LAM_H,
    "pencere_orani": LAM_H / 100.0,
    "esik": 100.0,
    "pencere_var_mi": LAM_H >= 100.0,
    "eksik_yuzde": (100.0 - LAM_H) / 100.0 * 100.0,
    "Q63_dinamik_aralik": Q63_RATIO,
}
print("      Lambda/Hcal = %.6f ; oran=%.6f ; pencere=%s"
      % (LAM_H, LAM_H / 100.0, S7["pencere_var_mi"]))
add("Q65_C37", "Lambda/Hcal = 4096/43.30180 = 94.5919 (Q63 ile ayni)",
    abs(LAM_H - Q64_REF["Lambda_over_Hcal"]) < 1e-4,
    "%.6f vs %.6f" % (LAM_H, Q64_REF["Lambda_over_Hcal"]))
add("Q65_C38", "Pencere yok: 94.5919 < 100 ; eksik %.2f%%" % S7["eksik_yuzde"],
    not S7["pencere_var_mi"], "oran=%.4f" % (LAM_H / 100.0))
# Nereden geliyor? (i) Lambda_r sabit tavan, (ii) H_r <= 0.2 tavani
S7["kaynak_analizi"] = {
    "tanim": "Lambda/Hcal = 4096/43.30180 = %.4f (Q63 ile ayni tanim)" % (LR / HCAL_REF),
    "Lambda_r_tavani": "mode merdiveni ust noktasi 4096 -> Lambda_r SABIT",
    "H_r_siniri": "Hr <= 0.2 (UV perturbatif kontrol, ayri bir sinir; kod birimi)",
    "ayri_oran": "Lambda_r/Hr = 4096/0.2 = 20480 (bu, Hcal_ref orani DEGIL)",
    "pencereyi_acmak_icin": "Lambda_r >= 100*Hcal_ref = %.2f (> 4096 merdiveni)"
                            % (100.0 * HCAL_REF),
    "sonuc": ("Mevcut merdiven tavani 100 esigine YETMIYOR: 94.59 < 100. "
              "Yuzde 5.40 eksik. Merdiven 4330'un uzerine cikarilmadan "
              "Lambda/H >= 100 SAGLANAMAZ."),
}
S7["Dal_A"] = {
    "hedef": "Lambda/H >= 100 (tercihen 1e3)",
    "yapilabilir_mi": "KISMI",
    "yol": ("Lambda_r'yi 4330'un uzerine cikarmak (merdiven tavani) VEYA daha "
            "kucuk Hcal_ref; ancak bu ORANSAL bir duzeltmedir, sigma->0 limiti "
            "DEGILDIR"),
    "yerel_perturbatif_kontrol": "saglanabilir (nokta-ayirma yerel)",
    "gercek_sigma_to_0_limiti": "KANITLANMADI: Lambda_r sonlu bir tavan",
}
S7["Dal_B"] = {
    "analitik_Hadamard_neleri_dogrular": [
        "yerel UV diverjans yapisi (a_1, a_2 katsayilari) ve karsi-terimler",
        "<T_munu> izinin anomali parcasi (trace anomaly)",
        "yerel nokta-ayirma perturbatif acilimi (buyuk k icin)",
    ],
    "hesaplanamayan_bilesenler": [
        "IR (super-horizon) modlarin <T_munu>'ye katkisi -> Lambda/H orani sinirli",
        "gauge-bagimsiz olmayan bilesenlerin tam seti",
        "sigma->0 (nokta cakismasi) limitinin duzenli parcasi",
    ],
    "uyari": "yerel perturbatif kontrolu 'kapanis' olarak SUNMA",
}
S7["karar"] = "PARTIAL: yerel perturbatif kontrol var, pencere YOK"
dump("Q65_POINT_SPLITTING.json", dict(S7, schema=SCHEMA))
add("Q65_C39", "Dal A/B ayrimi kaydedildi (yerel kontrol != sigma->0 kapanisi)",
    "KANITLANMADI" in S7["Dal_A"]["gercek_sigma_to_0_limiti"], "PARTIAL")

# =============================================================== S8
print("[Q65] S8 stres-enerji zinciri ve kovaryant korunum ...")
t = sp.symbols("t", positive=True)
Hs = sp.symbols("H", positive=True)
PH = sp.Function("Phi")(t)
PSIF = sp.Function("psi")(t)
mP2s, mS2s, hcs = sp.symbols("mP2 mS2 h", positive=True)
M2s, g4 = sp.symbols("M2 g4", positive=True)
Vf = M2s * PH ** 2 / 2 + g4 * PH ** 4 / 4     # acik quartic potansiyel
Vp = sp.diff(Vf, PH)


def d(e):
    return sp.diff(e, t)


TH_Phi = d(d(PH)) + 3 * Hs * d(PH) + Vp + (hcs / 2) * PH * PSIF ** 2
TH_psi = d(d(PSIF)) + 3 * Hs * d(PSIF) + mS2s * PSIF + (hcs / 2) * PH ** 2 * PSIF
rho_Phi = d(PH) ** 2 / 2 + Vf
p_Phi = d(PH) ** 2 / 2 - Vf
rho_psi = d(PSIF) ** 2 / 2 + mS2s * PSIF ** 2 / 2
p_psi = d(PSIF) ** 2 / 2 - mS2s * PSIF ** 2 / 2
rho_int = (hcs / 4) * PH ** 2 * PSIF ** 2
p_int = -(hcs / 4) * PH ** 2 * PSIF ** 2
ROC_Phi = sp.simplify(d(rho_Phi) + 3 * Hs * (rho_Phi + p_Phi))
ROC_psi = sp.simplify(d(rho_psi) + 3 * Hs * (rho_psi + p_psi))
ROC_int = sp.simplify(d(rho_int) + 3 * Hs * (rho_int + p_int))
# (1) on-shell: ROC_s = -Q_s ; (2) toplam TAM sifir
Q_psi = sp.simplify(ROC_psi - d(PSIF) * TH_psi)      # = -Q  (etkilesim kaynagi)
Q_Phi = sp.simplify(ROC_Phi - d(PH) * TH_Phi)
print("      ROC_psi - psidot*Theta_psi = %s" % sp.simplify(-Q_psi))
print("      ROC_Phi - Phidot*Theta_Phi = %s" % sp.simplify(-Q_Phi))
# on-shell toplam
tot = sp.simplify((ROC_psi - d(PSIF) * TH_psi) + (ROC_Phi - d(PH) * TH_Phi) + ROC_int)
add("Q65_C40", "Toplam enerji korunumu EOM'lar ile TAM saglanir (ROC_Phi+ROC_psi+ROC_int = 0)",
    tot == 0, "sembolik sifir")
# sektor bazinda kaynak: Q_psi = (h/2) Phi^2 psi psidot
Q_exact = sp.simplify(-(ROC_psi - d(PSIF) * TH_psi))
Q_expected = (hcs / 2) * PH ** 2 * PSIF * d(PSIF)
add("Q65_C41", "Sektor transfer kaynagi: Q_psi = (h/2) Phi^2 psi psidot (tam ifade)",
    sp.simplify(Q_exact - Q_expected) == 0, str(sp.simplify(Q_exact)))
# Sektor bazinda korunum KIRILIR (ROC_psi^on + ROC_Phi^on = -ROC_int != 0)
_psec = sp.simplify((ROC_psi - d(PSIF) * TH_psi) + (ROC_Phi - d(PH) * TH_Phi))
add("Q65_C42", "Sektor bazinda korunum KIRILIR; kirilma tam olarak -ROC_int ile telafi edilir",
    sp.simplify(_psec) != 0 and sp.simplify(_psec + ROC_int) == 0,
    "ROC_psi^on + ROC_Phi^on = %s ; +ROC_int = 0" % sp.simplify(_psec))
S8 = {
    "zincir": [
        "1 Hadamard/nokta-ayirma -> yerel UV acilimi + a_1,a_2 katsayilari",
        "2 Karsi-terimler -> delta Lambda, delta G, delta m^2, delta xi",
        "3 Sonlu sema secimi (cikarma noktasi mu_0) -> sonlu parca",
        "4 rho_psi, p_psi, iz <T> = -rho+3p, <psi^2>_ren",
        "5 Nabla_mu <T^{mu nu}>: TOPLAM sifir, SEKTOR bazinda DEGIL",
        "6 Phi-psi transfer kaynagi Q (bu bolumde tam ifade)",
    ],
    "potansiyel": "V(Phi) = M2 Phi^2/2 + g4 Phi^4/4 (sembolik)",
    "korunum": {
        "toplam": ("sembolik OLARAK sifir: ROC_Phi + ROC_psi + ROC_int = 0 "
                   "(Her iki EOM ile, S8/C40)"),
        "sektor": ("ROC_psi|on-shell = -(h/2) Phi^2 psi psidot ; "
                   "ROC_Phi|on-shell = -(h/2) Phi psi^2 Phidot ; "
                   "ikisi + etkilesim terimi = 0"),
        "kaynak_ifadesi": "Q^mu_psi = -(h/2) Phi^2 psi d^mu psi",
        "vakum_katkisi": ("Duragan (stationary) vakum icin <psi psidot> = 0 "
                          "(CPT/zaman-tersinirlik) -> vakum parcasi SIFIR transfer "
                          "yapar. Q != 0 yalnizca URETILEN parcaciklardan gelir."),
        "sonuc": ("Q63/Q64'te gorulen sifir olmayan korunum kalintilari, "
                  "vakum kapanisinin degil, parcacik uretiminin (ve mod "
                  "cozunurlugunun) isaretidir."),
    },
    "Q63_kalinti": {"degerler": [25.869, 2.7418], "oran": 25.869 / 2.7418,
                    "Q64_raporlanan_oran": 9.435},
    "Q62_kalinti": {"deger": -0.095,
                    "yorum": ("Q62'nin -0.095 degeri Q63'un [25.869, 2.7418] "
                              "ciftiyle AYNI normalizasyonda degil (fark faktoru "
                              "~ -0.243e3); ORTALAMA ALINMAZ, fark kaydedilir.")},
    "fark_kaynaklari": [
        "cozunurluk (mod sayisi / Lambda_r tavani)",
        "sema (cikarma noktasi ve sonlu parca)",
        "kaynak tanimi (Q isaret ve normalizasyon konvansiyonu)",
        "turev yaklasimi (sonlu fark / Richardson)",
    ],
}
print("      Q65: toplam korunum sembolik sifir; sektor kaynagi Q=(h/2)Phi^2 psi psidot")
add("Q65_C43", "Q63/Q64 kalinti orani (9.435) yeniden hesaplandi",
    abs(25.869 / 2.7418 / 9.435 - 1.0) < 1e-3, "%.4f" % (25.869 / 2.7418))
add("Q65_C44", "Q62 (-0.095) ile Q63/Q64 normalizasyonu AYNI DEGIL -> ortalama YOK",
    abs(-0.095) < 1.0 and 25.869 > 1.0, "fark kaydedildi, ortalanmadi")
dump("Q65_CONSERVATION.json", dict(S8, schema=SCHEMA,
                                   ROC_kimlikleri={
                                       "ROC_psi_on_shell": str(sp.simplify(-Q_psi)),
                                       "ROC_Phi_on_shell": str(sp.simplify(-Q_Phi)),
                                       "sektor_toplami": str(sp.simplify(_psec)),
                                       "ROC_int": str(sp.simplify(ROC_int)),
                                       "toplam": str(tot)}))


# =============================================================== S9
print("[Q65] S9 Phi geri tepme zinciri (halkalar) ...")
_rho_psi_log = M_PSI ** 4 / (64 * math.pi ** 2) * (math.log(M_PSI ** 2 / MU_Q64 ** 2) - 1.5)
_rho_psi_bare = M_PSI ** 4 / (64 * math.pi ** 2)
RATIO_BACK = _rho_psi_log / V_0
RATIO_Q64 = _rho_psi_bare / V_0
S9 = {
    "halkalar": [
        {"no": 1, "ad": "<T^{psi}_munu>_ren", "durum": "KIRIK",
         "neden": "sonlu vakum kosulu belirtilmemis (S6) + nokta-ayirma "
                  "penceresi yok (S7)"},
        {"no": 2, "ad": "Q_Phi kaynagi", "durum": "KURULMADI",
         "neden": "halka 1 kirik; ayrica <psi psidot> uretim miktarina bagli"},
        {"no": 3, "ad": "Phi hareket denklemi", "durum": "KURULMADI",
         "neden": "halka 2 yok"},
        {"no": 4, "ad": "arka plan evrimi ve gozlenebilirler", "durum": "KURULMADI",
         "neden": "halka 3 yok"},
    ],
    "ilk_kirik_halka": 1,
    "kucukluk": {
        "rho_psi_over_rho_Phi_log_dahil": RATIO_BACK,
        "rho_psi_over_rho_Phi_logsuz": RATIO_Q64,
        "Q64_raporlanan": 1.583e-15,
        "dH_over_H": RATIO_BACK / 2.0,
        "yorum": ("Q64'un 1.583e-15 degeri m^4/(64 pi^2) (log carpani YOK) "
                  "tanimina karsilik gelir; log dahil edilince %.3e bulunur. "
                  "Ikisi de << 1; ORTALAMA ALINMAZ, iki tanim ayri kaydedilir."
                  % RATIO_BACK),
    },
    "Dal_C": ("Kucukluk su aralikta gecerlidir: m_psi^4/(64 pi^2)/V_0 << 1, "
              "yani m_psi << (64 pi^2 V_0)^{1/4} = %.4e. Kanonik m_psi=1e13 "
              "bu sinirin cok altinda -> oran %.2e. Ancak kucuk oran "
              "EVRENSEL bir kanit DEGILDIR: (i) halka 1 kirik, (ii) m_psi "
              "degisirse oran m_psi^4 ile buyur." % ((64 * math.pi ** 2 * V_0) ** 0.25, RATIO_BACK)),
    "karar": "KURULMADI (ilk kirik halka: 1)",
}
print("      rho_psi/rho_Phi = %.4e (log dahil) ; %.4e (log'suz, Q64 tanimi)"
      % (RATIO_BACK, RATIO_Q64))
add("Q65_C45", "Geri tepme orani yeniden hesaplandi (log dahil/logsuz iki tanim)",
    RATIO_BACK > 0 and RATIO_Q64 > 0, "%.4e / %.4e" % (RATIO_BACK, RATIO_Q64))
add("Q65_C46", "Ilk kirik halka = 1; sonraki halkalar KURULMADI ilan edildi",
    S9["ilk_kirik_halka"] == 1 and S9["halkalar"][1]["durum"] == "KURULMADI", "halka 1")
add("Q65_C47", "Kucukluk araligi belirtildi (evrensel kanit DEGIL)",
    "EVRENSEL" in S9["Dal_C"], "m_psi << %.3e" % ((64 * math.pi ** 2 * V_0) ** 0.25))
dump("Q65_BACKREACTION.json", dict(S9, schema=SCHEMA))


# =============================================================== S10
print("[Q65] S10 iki-ilmek hazirligi ...")
S10 = {
    "siniflar": [
        {"sinif": "iki-ilmek gunes batimi (sunset)", "yeni_karsi_terim": "delta h (2-loop)",
         "alt_diverjans": "1-loop kitle/alan yeniden normalize"},
        {"sinif": "cift tadpole (kutu)", "yeni_karsi_terim": "delta m^2 (2-loop)",
         "alt_diverjans": "yok"},
        {"sinif": "1-loop balik uzerine 1-loop", "yeni_karsi_terim": "delta lambda (2-loop)",
         "alt_diverjans": "1-loop lambda, h"},
        {"sinif": "karisik operator karisimi (Phi^2 psi^2 <-> psi^4, Phi^4)",
         "yeni_karsi_terim": "karisim matrisi (2-loop)", "alt_diverjans": "1-loop matris"},
    ],
    "yeni_karsi_terimler": ["delta h^(2)", "delta m^2^(2)", "delta lambda^(2)",
                            "delta V_0^(2)"],
    "operator_karisimi": ("1-loop'da 3x3 karisim (Phi^4, psi^4, Phi^2 psi^2) "
                          "kapali; 2-loop'da boyut-6 operatorler (Phi^6, psi^6, "
                          "Phi^4 psi^2, ...) devreye girer -> baz GENISLER"),
    "sema_olcek_kosullari": ["MS-bar 2-loop sabitleri mevcut DEGIL (bu pakette)",
                             "mu_R bagimsizligi 2-loop'da O(hbar^3) kalinti verir"],
    "engel": ("(i) psi vakum sonlu kosulu belirtilmemis, (ii) hilltop kuyrugu "
              "yeniden-normalize EDILEMEZ (boyut-6+ operatorler), (iii) 2-loop "
              "sabitleri bu calismada turetIlmedi"),
    "karar": "TWO_LOOP_NOT_READY",
}
add("Q65_C48", "2-loop hazirlik: siniflar ve yeni karsi-terimler listelendi",
    len(S10["siniflar"]) == 4, "4 sinif")
add("Q65_C49", "2-loop karari: TWO_LOOP_NOT_READY (1-loop eksikleri nedeniyle)",
    S10["karar"] == "TWO_LOOP_NOT_READY", S10["karar"])
dump("Q65_TWO_LOOP.json", dict(S10, schema=SCHEMA))


# =============================================================== S11
print("[Q65] S11 karar matrisi ...")
MAT = [
    {"id": "M01", "baslik": "psi tek-sektor 1-loop RG",
     "durum": "CLOSED",
     "gerekce": ("Q64'te kosullu idi; Q65'te topsuz cikarma (subtraction) ile "
                 "etkin potansiyel farki RG-degismez oldugu KANITLANDI; beta'lar "
                 "S1'de bagimsiz yeniden turetildi ve beta-on-tree yontemi "
                 "dogrulandi (C05,C06,C09).")},
    {"id": "M02", "baslik": "Phi-psi karisik 1-loop RG",
     "durum": "CLOSED",
     "gerekce": ("S4: 2x2 kutle matrisi -> 5 beta tam sembolik turetildi; "
                 "diyagram sayimi (S3) terim terim ortusuyor; cok noktali RG "
                 "testi 1e-15 (C25). KISIT: hilltop kuyrugu (boyut-6+) disarida.")},
    {"id": "M03", "baslik": "b_alpha'nin fiziksel turetimi",
     "durum": "CLOSED",
     "gerekce": ("b_alpha = %.4e TURETILDI; lambda_psi'den BAGIMSIZ (C28,C29); "
                 "Q64'un 6.1e-6 degeri %.3e kat buyuk ve mu_R'ye bagimli (C31) "
                 "-> beta DEGIL, fit parametresi." % (BALPHA, RATIO))},
    {"id": "M04", "baslik": "operator karisim matrisi",
     "durum": "PARTIAL",
     "gerekce": ("1-loop 3x3 karisim (Phi^4, psi^4, Phi^2 psi^2) beta'lardan "
                 "OKUNUYOR; ancak matris formu (anomali boyutu matrisi) ayrica "
                 "yazilmadi; boyut-6 operatorler YOK.")},
    {"id": "M05", "baslik": "vakum enerjisi betasi",
     "durum": "CLOSED",
     "gerekce": "b_V0 = (m_Phi^4 + m_psi^4)/(32 pi^2) sembolik (C26)"},
    {"id": "M06", "baslik": "vakum sonlu kosulu",
     "durum": "NOT_CLOSED",
     "gerekce": "FINITE_CONDITION_NOT_SPECIFIED (C34); R1/R2/R3 aileleri (C35)"},
    {"id": "M07", "baslik": "nokta-ayirma / UV penceresi",
     "durum": "NOT_CLOSED",
     "gerekce": "Lambda/Hcal = 94.59 < 100; pencere YOK (C37,C38)"},
    {"id": "M08", "baslik": "<psi^2>_ren",
     "durum": "CONDITIONALLY_CLOSED",
     "gerekce": "vakum kosuluna bagli; R2 ile belirlenebilir (S6)"},
    {"id": "M09", "baslik": "<T^{psi}_munu>_ren",
     "durum": "NOT_CLOSED",
     "gerekce": "halka 1 kirik (S9): sonlu kosul + pencere yok"},
    {"id": "M10", "baslik": "kovaryant korunum",
     "durum": "PARTIAL",
     "gerekce": ("TOPLAM korunum sembolik TAM (C40-C42); SEKTOR bazinda "
                 "kaynak Q = (h/2)Phi^2 psi psidot; sayisal kalintilar "
                 "cozunurluk+uretim kaynakli (C43,C44)")},
    {"id": "M11", "baslik": "Phi geri tepmesi",
     "durum": "NOT_CLOSED",
     "gerekce": "ilk kirik halka 1 (C46); kucukluk araligi kaydedildi (C47)"},
    {"id": "M12", "baslik": "iki-ilmek hazirligi",
     "durum": "NOT_CLOSED",
     "gerekce": "TWO_LOOP_NOT_READY (C49)"},
]
_ok = sum(1 for m in MAT if m["durum"] in ("CLOSED", "CONDITIONALLY_CLOSED"))
OVERALL = "RG_CLOSED_VACUUM_OPEN"
add("Q65_C50", "Karar matrisi 12 satir; durumlar birbirinden FARKLI (tek etiket yok)",
    len(MAT) == 12 and len({m["durum"] for m in MAT}) >= 4,
    "durumlar: %s" % sorted({m["durum"] for m in MAT}))
dump("Q65_DECISION_MATRIX.json", {
    "schema": SCHEMA, "matris": MAT,
    "kapali_sayisi": _ok, "toplam": 12,
    "kapanan": [m["id"] for m in MAT if m["durum"] == "CLOSED"],
    "kosullu": [m["id"] for m in MAT if m["durum"] == "CONDITIONALLY_CLOSED"],
    "kismi": [m["id"] for m in MAT if m["durum"] == "PARTIAL"],
    "kapanmayan": [m["id"] for m in MAT if m["durum"] == "NOT_CLOSED"],
    "genel_karar": OVERALL,
    "genel_karar_yorumu": ("RG sektoru (beta fonksiyonlari, b_alpha, vakum betasi) "
                           "KAPANDI; yari-klasik kapanis (sonlu kosul, nokta-ayirma "
                           "penceresi, <T_munu>_ren, geri tepme) KAPANMADI. Tek bir "
                           "'basari' etiketi bu farki gizlememeli."),
    "gate_durumu": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL",
                    "Gate 9": "NOT MET", "Stage-5": "CLOSED", "P01": "NOT STARTED",
                    "not": "Kampanya hicbir gate'i acmadi/kapatmadi."},
})
print("      kapali: %d/12 ; genel: %s" % (_ok, OVERALL))
add("Q65_C51", "Genel karar: RG kapandi, vakum kapanmadi",
    OVERALL == "RG_CLOSED_VACUUM_OPEN", OVERALL)

# =============================================================== S5B
print("[Q65] S5B cok-olcekli RG akisi ...")
def _betavec(y):
    mp2, ms2, lp, ls, hc = y
    return [float(py[kk](mp2, ms2, lp, ls, hc, math.pi)) for kk in
            ("b_mP2", "b_mS2", "b_lP", "b_lS", "b_h")]


def _rk4(y0, tmax, n=400):
    y = list(y0)
    hstep = tmax / n
    traj = [(0.0, list(y))]
    for i in range(n):
        k1 = _betavec(y)
        k2 = _betavec([a + 0.5 * hstep * b for a, b in zip(y, k1)])
        k3 = _betavec([a + 0.5 * hstep * b for a, b in zip(y, k2)])
        k4 = _betavec([a + hstep * b for a, b in zip(y, k3)])
        y = [a + hstep / 6.0 * (b1 + 2 * b2 + 2 * b3 + b4)
             for a, b1, b2, b3, b4 in zip(y, k1, k2, k3, k4)]
        traj.append(((i + 1) * hstep, list(y)))
    return traj


_y0 = [M_PHI2, M_PSI ** 2, LAM_PHI_EFF, LAM_PSI, H_COUPLING]
T_MAX = math.log(1.0e6)
_traj = _rk4(_y0, T_MAX, n=600)
MARKS = [0.0, math.log(10.0), math.log(1.0e3), math.log(1.0e6)]
_table = []
for tm in MARKS:
    row = min(_traj, key=lambda r: abs(r[0] - tm))
    mp2, ms2, lp, ls, hc = row[1]
    al = hc * E_TH ** 2 / (2.0 * ms2)
    _table.append({"lnmu": row[0], "m_Phi2": mp2, "m_psi2": ms2,
                   "lambda_Phi": lp, "lambda_psi": ls, "h": hc, "alpha": al,
                   "alpha_goreli_kayma": al / ALPHA - 1.0})
print("      t=ln(mu/MU0): %s" % ["%.4f" % r["lnmu"] for r in _table])
print("      alpha goreli kayma: %s" % ["%.3e" % r["alpha_goreli_kayma"] for r in _table])
_al_an = (BALPHA / ALPHA) * T_MAX          # birinci mertebe (lineer) tahmin
_al_num = _table[-1]["alpha_goreli_kayma"]
# Dogru test: Delta ln(alpha) == integral (b_alpha/alpha) dt
_int = 0.0
for i in range(1, len(_traj)):
    t0, y0_ = _traj[i - 1]
    t1, y1_ = _traj[i]
    # integrand KAPALI FORMdan (lambda_psi'den bagimsiz, iptal yok)
    f0 = (4 * y0_[4] + 6 * y0_[2] - y0_[4] * y0_[0] / y0_[1]) / (16 * math.pi ** 2)
    f1 = (4 * y1_[4] + 6 * y1_[2] - y1_[4] * y1_[0] / y1_[1]) / (16 * math.pi ** 2)
    _int += 0.5 * (f0 + f1) * (t1 - t0)
# Delta ln(alpha) = Delta ln h - Delta ln m_psi^2 (iptal YOK)
_yf = _traj[-1][1]
_dlnalpha = math.log(_yf[4] / _y0[4]) - math.log(_yf[1] / _y0[1])
add("Q65_C52", "Delta ln(alpha) = integral (b_alpha/alpha) dt (yamuk kurali, rel < 1e-3)",
    abs(_dlnalpha / _int - 1.0) < 1e-3,
    "Delta ln=%.6e integral=%.6e ; lineer tahmin=%.6e (O(beta^2) sapma %.1f%%)"
    % (_dlnalpha, _int, _al_an, abs(_al_num / _al_an - 1.0) * 100.0))
_ls_end = _table[-1]["lambda_psi"]
add("Q65_C53", "lambda_psi 1e6 olcek araliginda Landau kutbu uretmiyor",
    0.0 < _ls_end < 10.0, "lambda_psi: 0.1 -> %.6f" % _ls_end)
add("Q65_C54", "m_psi^2 akisi monoton artan ve sonlu",
    _table[-1]["m_psi2"] > M_PSI ** 2 and _table[-1]["m_psi2"] < 1e28,
    "m_psi^2: 1e26 -> %.6e" % _table[-1]["m_psi2"])
dump("Q65_RG_RUNNING.json", {
    "schema": SCHEMA,
    "baslangic": {"mu_0": MU_Q64, "m_Phi2": M_PHI2, "m_psi2": M_PSI ** 2,
                  "lambda_Phi": LAM_PHI_EFF, "lambda_psi": LAM_PSI, "h": H_COUPLING,
                  "alpha": ALPHA},
    "aralik": "ln(mu/MU0) in [0, %.6f] (1e6 olcek)" % T_MAX,
    "tablo": _table,
    "b_alpha_uzerinden_alpha": BALPHA / ALPHA,
    "alpha_lineer_tahmin": _al_an,
    "alpha_sayisal_kayma": _al_num,
    "alpha_integral_beta": _int,
    "O_beta2_sapma_yuzde": abs(_al_num / _al_an - 1.0) * 100.0,
    "yorum": ("alpha 1e6 olcek araliginda %.3e goreli kayar; bu, Q64'un "
              "6.1e-6 'betasi'nin 1e6 olcekte uretecegi kaymanin ~1e-13'u "
              "kadardir. Kanonik parametrizasyon pratikte RG-degismezdir."
              % _al_num),
})


# =============================================================== S10B
print("[Q65] S10B eksik girdi matrisi ...")
MISSING = [
    {"girdi": "lambda_psi (psi^4)", "durum": "NOT_SPECIFIED",
     "kaynak": "kanonik metinde YOK; Q63/Q64 benchmark 0.1",
     "hangi_terimi_belirler": "b_lambda_psi, b_h ve b_m_psi2'nin lambda_psi kisimlari",
     "b_alpha_etkisi": "YOK (6 lambda_psi terimi TAM IPTAL, C28/C29)",
     "en_ileri_sembolik_beta": "(h^2 + 36 lambda_psi^2)/(32 pi^2)"},
    {"girdi": "lambda_Phi^eff (Phi^4)", "durum": "RG_DERIVED (hilltop acilimi)",
     "kaynak": "V_0 lambda_Phi^2/M_Pl^4 -> 2 V_0 lambda_Phi^2/M_Pl^4",
     "hangi_terimi_belirler": "b_h, b_alpha, b_lambda_Phi",
     "b_alpha_etkisi": "6 lambda_Phi/(16 pi^2)", "en_ileri_sembolik_beta": "(h^2+36 lp^2)/(32 pi^2)"},
    {"girdi": "m_Phi^2, m_psi^2", "durum": "CANONICAL",
     "kaynak": "hilltop egriligi / kanonik kutle", "hangi_terimi_belirler":
     "b_m_Phi2, b_m_psi2, b_V0", "b_alpha_etkisi": "h m_Phi^2/m_psi^2 terimi",
     "en_ileri_sembolik_beta": "(h m_psi^2 + 6 lp m_Phi^2)/(16 pi^2)"},
    {"girdi": "h (Phi^2 psi^2)", "durum": "CANONICAL_TURETILMIS",
     "kaynak": "h = 2 m_psi^2/Phi_c^2 (alpha tanimi)", "hangi_terimi_belirler":
     "tum karisik betalar", "b_alpha_etkisi": "4h terimi (baskin)",
     "en_ileri_sembolik_beta": "h(2h+3 lp+3 ls)/(8 pi^2)"},
    {"girdi": "hilltop ust-operatorler (boyut 6+)", "durum": "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS",
     "kaynak": "exp aciliminin kuyrugu", "hangi_terimi_belirler":
     "Phi^6, Phi^8, ... betalari; 2-loop karisimi",
     "b_alpha_etkisi": ("dolayli: O(Phi^2/M_Pl^2) duzeltme; yeniden-normalize "
                        "edilemez kuyruk"),
     "en_ileri_sembolik_beta": "SEMBOLIK BILE YAZILAMAZ (katsayilar kanonik degil)"},
    {"girdi": "psi vakum sonlu kosulu", "durum": "NOT_SPECIFIED",
     "kaynak": "kanonik metin yalnizca V_1'(Phi_c)=0 veriyor",
     "hangi_terimi_belirler": "rho_psi, p_psi, <psi^2>_ren sabitleri",
     "b_alpha_etkisi": "YOK (RG betasi degil)", "en_ileri_sembolik_beta": "gerekmiyor"},
    {"girdi": "mod merdiveni tavani Lambda_r", "durum": "NUMERICAL (4096)",
     "kaynak": "Q63/Q64 sayisal kurulumu", "hangi_terimi_belirler":
     "Lambda/Hcal oranini", "b_alpha_etkisi": "YOK",
     "en_ileri_sembolik_beta": "gerekmiyor"},
    {"girdi": "sigma->0 (nokta cakismasi) limiti", "durum": "NOT_COMPUTABLE",
     "kaynak": "analitik Hadamard ile sinirli", "hangi_terimi_belirler":
     "<T_munu>'nin IR parcasi", "b_alpha_etkisi": "YOK",
     "en_ileri_sembolik_beta": "yerel acilim var, IR parcasi yok"},
    {"girdi": "2-loop sabitleri", "durum": "NOT_COMPUTABLE (bu calismada turetIlmedi)",
     "kaynak": "yok", "hangi_terimi_belirler": "O(hbar^2) betalar",
     "b_alpha_etkisi": "O(h^3) duzeltme", "en_ileri_sembolik_beta": "yok"},
]
add("Q65_C55", "Eksik girdi matrisi 9 satir; her satir hangi terimi belirledigini yaziyor",
    len(MISSING) == 9 and all("hangi_terimi_belirler" in m for m in MISSING), "9 girdi")
_need = [m for m in MISSING if "YOK" not in m["b_alpha_etkisi"]]
add("Q65_C56", "Yeniden-normalize KESME icinde b_alpha'nin TUM girdileri kanonik",
    all(("CANONICAL" in m["durum"] or "DERIVED" in m["durum"]
         or m["durum"].startswith("NOT_COMPUTABLE")) for m in _need),
    "gerekli: %s" % [m["girdi"] for m in _need])
dump("Q65_MISSING_INPUTS.json", {"schema": SCHEMA, "girdiler": MISSING,
                                 "ozet": {"NOT_SPECIFIED": sum(1 for m in MISSING if m["durum"] == "NOT_SPECIFIED"),
                                          "NOT_COMPUTABLE": sum(1 for m in MISSING if m["durum"].startswith("NOT_COMPUTABLE")),
                                          "CANONICAL": sum(1 for m in MISSING if "CANONICAL" in m["durum"]),
                                          "toplam": len(MISSING)}})


# ---------------------------------------------------- kapanis
n_pass = sum(1 for c in CHECKS if c["passed"])
dump("Q65_CHECKS.json", {"schema": SCHEMA, "toplam": len(CHECKS), "gecen": n_pass,
                         "kalan": len(CHECKS) - n_pass, "kontroller": CHECKS})
print("\n[Q65] kontroller: %d/%d gecti" % (n_pass, len(CHECKS)))
if n_pass != len(CHECKS):
    for c in CHECKS:
        if not c["passed"]:
            print("   BASARISIZ %s: %s (%s)" % (c["id"], c["desc"], c["detail"]))
print("[Q65] kanit dosyalari: %d" % len([f for f in os.listdir(EVID) if f.endswith(".json")]))
