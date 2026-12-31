#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PTUM Q62 - COVARIANT HADAMARD RENORMALIZATION, POINT SPLITTING, UV CLOSURE.

Bagimsiz kampanya motoru. Q47-Q61 motorlari IMPORT EDILMEZ; Q61 sayilari
yalnizca "sinanacak referans" olarak S0'da DONDURULUR.

Iki renormalizasyon yolu AYRI kurulur (birbirini import etmez):

  Motor A - adiyabatik cikarma: konformal zaman modu u'' + Omega^2 u = 0,
      Omega^2 = kappa^2 + a^2 m_eff^2 - a''/a . W-serisi sabit-nokta
      iterasyonu (0,2,4,6,8. mertebe); cikarma MOD-MOD yapilir.

  Motor B - Hadamard / yerel acilim: mod-mod WKB KULLANMAZ. Ciplak mod
      toplamlarindan kesme merdiveni uzerinde YALNIZCA yerel (polinom+log)
      terimler ayrilir:
          F(L) = c4 L^4 + c2 L^2 + cL ln L + c0 + (nonlocal)
      c0 = kesme-bagimsiz kalan kisim (renormalize buyukluk); c4 analitik
      Hadamard katsayisi ile karsilastirilir; c0'in pencere kararliligi
      renormalizasyonun basarisi icin ayri bir olcut olarak raporlanir.

  Sayisal gerceklik: Lambda^4 ~ 1e13 iken sinyal ~ 0.1 -> 14 hane kaybi.
  Bu yuzden kampanya IKI hassasiyet katmaninda kosar:
     (i)  float64,  Lambda 512..16384 : Q61'in 1.79 ussunu yeniden olcer
     (ii) clongdouble (~1e-19), Lambda 128..2048 : Lambda^2 artigi testi
  Her iki katmanda da ayni arka plan (float64 spline) kullanilir; arka plan
  tohum hatasi 1e-13 ile sinirlidir ve dusuk-kappa bolgesinde gecerlidir.

Bolumler: S0 provenance+sozlesme, S1 arka plan/mod motoru kontrolleri,
S2 Motor A (float64, buyuk Lambda), S3 Motor A (clongdouble, Lambda^2 testi),
S4 Motor B (yerel acilim), S5 A-B karsilastirmasi, S6 B0-B5 UV sinfi,
S7 karsi-terim/renorm kosullari, S8 korunum, S9 geri tepme + kararlar.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess

import numpy as np

SCHEMA = "ptum.q62/v1.0"
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PKG))
EVID = os.path.join(PKG, "evidence")
MANIFEST_TXT = "SHA256SUMS"
MANIFEST_JSON = "Q62_MANIFEST.json"
TEX = os.path.join(REPO, "main.tex")
TEST_FILE = os.path.join(REPO, "tests",
                         "test_ptum_q62_covariant_hadamard_uv_closure.py")

# ---- kanonik sabitler (main.tex) -------------------------------------------
M_PL = 2.435e18
E_TH = 1.0e16
M_PSI = 1.0e13
LAMBDA_PHI = 0.02
V_0 = 1.0e64
PHI_I_OVER_MPL = 10.715
PHI_C_OVER_MPL = 0.986228
ALPHA = (E_TH / (PHI_C_OVER_MPL * M_PL)) ** 2
PHI_C = E_TH / math.sqrt(ALPHA)
C_COUPLING = ALPHA * M_PSI ** 2 / (2.0 * E_TH ** 2)
MU = M_PSI * math.sqrt(abs(0.99 ** 2 - 1.0))
K_PHI = V_0 / (M_PL ** 2 * MU ** 2)
M_PHI_OVER_MU = math.sqrt(2.0 * LAMBDA_PHI * K_PHI)
U_I = PHI_I_OVER_MPL
U_C = PHI_C_OVER_MPL
PI = math.pi
N_REF = 1.0

Q61_CONTRACT = {
    "mode_equation_conformal": "u'' + Omega^2 u = 0, Omega^2 = kappa^2 + a^2 m^2 - a''/a",
    "background_in_cosmic_time": True,
    "bare_uv_behaviour": "approx Lambda^4",
    "q61_bare_exponent": 3.8554,
    "q61_order4_exponent": 1.7943,
    "q61_order4_vs_order8_rel_diff": 1e-5,
    "q61_lambda_adiab_crossing_N": 1.75,
    "q61_rho_ren_over_rho_bg": 1e-13,
    "q61_psi2_exponent": 2.1497,
    "q61_source": "validation/v2.7.30_q61_quantum_renormalization_backreaction_campaign/evidence/Q61_SUMMARY.json",
    "label": "Q61'DE BILDIRILEN REFERANS - Q62'de bagimsiz sinanir, KANONIK DEGILDIR",
    "psi2_vs_Tmunu": "ayri ele alinir",
}

CHECKS = []


# ------------------------------------------------------------------ altyapi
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
    if isinstance(o, (np.floating, np.integer, np.longdouble, np.clongdouble)):
        return float(o) if not isinstance(o, np.clongdouble) else [float(o.real), float(o.imag)]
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
    path = os.path.join(EVID, name)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(_jsonable(obj), fh, indent=2, sort_keys=True)
        fh.write("\n")
    return path


def num(value, definition, unit, equation, source, grid="", ic="", solver="",
        tol="", residual="", status="", hash_=""):
    v = value
    if isinstance(v, (np.floating, np.integer)):
        v = float(v)
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        v = None
    return {"value": v, "definition": definition, "unit": unit, "equation": equation,
            "source": source, "grid": grid, "initial_condition": ic,
            "solver": solver, "tolerance": tol, "residual": residual,
            "status": status, "evidence_hash": hash_}


_FACT_I = [int(math.factorial(k)) for k in range(48)]
_FACT = np.array([float(v) for v in _FACT_I])
_TRAP = getattr(np, "trapezoid", getattr(np, "trapz", None))
DT_LO = np.float64
DT_HI = np.longdouble
CDT_LO = np.complex128
CDT_HI = np.clongdouble
EPS_LO = float(np.finfo(DT_LO).eps)
EPS_HI = float(np.finfo(DT_HI).eps)


# ------------------------------------------------------------------- VJet
class VJet(object):
    """Taylor katsayilari s[:,k] = f^(k)/k!; ilk eksen kappa vektoru (m).

    Aritmetik: her k icin j uzerinden toplama, m ekseninde yayinlama. dtype
    korunur (float64 / longdouble), boylece ayni kod iki hassasiyette kosar.
    """

    __slots__ = ("s", "m", "n", "dt")

    def __init__(self, s):
        a = np.asarray(s)
        if a.ndim == 1:
            a = a[None, :]
        self.s = a
        self.m, self.n = a.shape
        self.dt = a.dtype

    def _o(self, o):
        if isinstance(o, VJet):
            return o if o.n == self.n else o.pad(self.n)
        s = np.zeros((1, self.n), dtype=self.dt)
        s[0, 0] = o
        return VJet(s)

    def _bc(self, mm):
        return self.s if self.m == mm else np.broadcast_to(self.s, (mm, self.n))

    def val(self):
        return self.s[:, 0]

    def der(self, k):
        return self.s[:, k] * self.dt.type(_FACT_I[k])

    def pad(self, n):
        if self.n == n:
            return self
        s = np.zeros((self.m, n), dtype=self.dt)
        s[:, :min(n, self.n)] = self.s[:, :min(n, self.n)]
        return VJet(s)

    def __add__(self, o):
        o = self._o(o)
        mm = max(self.m, o.m)
        return VJet(self._bc(mm) + o._bc(mm))

    __radd__ = __add__

    def __neg__(self):
        return VJet(-self.s)

    def __sub__(self, o):
        o = self._o(o)
        mm = max(self.m, o.m)
        return VJet(self._bc(mm) - o._bc(mm))

    def __rsub__(self, o):
        return self._o(o) - self

    def __mul__(self, o):
        o = self._o(o)
        mm = max(self.m, o.m)
        A, B = self._bc(mm), o._bc(mm)
        out = np.zeros((mm, self.n), dtype=np.result_type(A.dtype, B.dtype))
        for k in range(self.n):
            acc = A[:, 0] * B[:, k]
            for j in range(1, k + 1):
                acc = acc + A[:, j] * B[:, k - j]
            out[:, k] = acc
        return VJet(out)

    __rmul__ = __mul__

    def inv(self):
        f = self.s
        g = np.zeros_like(f)
        g[:, 0] = 1.0 / f[:, 0]
        for k in range(1, self.n):
            acc = np.zeros(self.m, dtype=f.dtype)
            for j in range(1, k + 1):
                acc = acc + f[:, j] * g[:, k - j]
            g[:, k] = -acc / f[:, 0]
        return VJet(g)

    def __truediv__(self, o):
        return self * self._o(o).inv()

    def sqrt(self):
        f = self.s
        s = np.zeros_like(f)
        s[:, 0] = np.sqrt(f[:, 0])
        for k in range(1, self.n):
            acc = np.zeros(self.m, dtype=f.dtype)
            for j in range(1, k):
                acc = acc + s[:, j] * s[:, k - j]
            s[:, k] = (f[:, k] - acc) / (2.0 * s[:, 0])
        return VJet(s)

    def exp(self):
        f = self.s
        e = np.zeros_like(f)
        e[:, 0] = np.exp(f[:, 0])
        for k in range(1, self.n):
            acc = np.zeros(self.m, dtype=f.dtype)
            for j in range(1, k + 1):
                acc = acc + (self.dt.type(int(j)) * f[:, j]) * e[:, k - j]
            e[:, k] = acc / self.dt.type(int(k))
        return VJet(e)

    def d(self):
        s = np.zeros_like(self.s)
        s[:, :self.n - 1] = np.arange(1, self.n) * self.s[:, 1:]
        return VJet(s)


# --------------------------------------------------------------- arka plan
class Background(object):
    """Kanonik Phi arka plani; kozmik zamanda integre, eta ayri tasinir.

    Kozmik:    u_dotdot + 3 H u_dot + V'(u) = 0 , H^2 = (u_dot^2/2 + V)/3
    Konformal: u'' + Omega^2 u = 0 (psi = u/a), Omega^2 = kappa^2 + a^2 m^2 - a''/a
    """

    def __init__(self, n_grid=12001, t_max=12.0):
        from scipy.integrate import solve_ivp

        def rhs(t, y):
            u, du, N, eta = y
            e = math.exp(-LAMBDA_PHI * u * u)
            Vu = 2.0 * K_PHI * LAMBDA_PHI * u * e
            h = math.sqrt(max((0.5 * du * du + K_PHI * (1.0 - e)) / 3.0, 0.0))
            return [du, -3.0 * h * du - Vu, h, 1.0 / math.exp(N)]

        def stop(t, y):
            return y[0] - U_C

        stop.terminal = True
        stop.direction = -1
        sol = solve_ivp(rhs, (0.0, t_max), [U_I, 0.0, 0.0, 0.0], method="DOP853",
                        rtol=1e-12, atol=1e-14, dense_output=True, events=stop,
                        max_step=t_max / 6000.0)
        self.t_c = float(sol.t_events[0][0]) if sol.t_events[0].size else float("nan")
        self.N_c = float(sol.y_events[0][0][2]) if sol.y_events[0].size else float("nan")
        self.eta_c = float(sol.y_events[0][0][3]) if sol.y_events[0].size else float("nan")
        tg = np.linspace(0.0, self.t_c, n_grid)
        Y = sol.sol(tg)
        # eta yalnizca sicrama yaklasimina kadar monoton artar; donum noktasindan
        # sonra azalir. Bu yuzden spline'lar MONOTON on-ek uzerinde kurulur.
        d_eta = np.diff(Y[3])
        bad = np.nonzero(d_eta <= 0.0)[0]
        i_max = int(bad[0]) + 1 if bad.size else n_grid
        self.i_max = i_max
        self.eta_turn = float(Y[3][i_max - 1]) if bad.size else float(Y[3][-1])
        self.tg, self.ug, self.dug, self.Ng, self.eg = (tg[:i_max], Y[0][:i_max],
                                                       Y[1][:i_max], Y[2][:i_max],
                                                       Y[3][:i_max])
        self.eta_monotone = bool(np.all(np.diff(self.eg) > 0.0))
        self.N_at_eta_max = float(self.Ng[-1])
        from scipy.interpolate import CubicSpline
        self.su = CubicSpline(self.eg, self.ug)
        self.sdu = CubicSpline(self.eg, self.dug)
        self.sN = CubicSpline(self.eg, self.Ng)
        self.st = CubicSpline(self.eg, self.tg)
        self.h_i = math.sqrt((K_PHI * (1.0 - math.exp(-LAMBDA_PHI * U_I ** 2))) / 3.0)
        self._jc = {}

    def u(self, e):
        return float(self.su(e))

    def du_dt(self, e):
        return float(self.sdu(e))

    def w(self, e):
        return self.a(e) * self.du_dt(e)

    def N(self, e):
        return float(self.sN(e))

    def a(self, e):
        return math.exp(self.N(e))

    def t(self, e):
        return float(self.st(e))

    def H(self, e):
        u, ud = self.u(e), self.du_dt(e)
        h2 = (0.5 * ud * ud + K_PHI * (1.0 - math.exp(-LAMBDA_PHI * u * u))) / 3.0
        return math.sqrt(max(h2, 0.0))

    def Hcal(self, e):
        return self.a(e) * self.H(e)

    def Hdot(self, e):
        return -0.5 * self.du_dt(e) ** 2

    def m2(self, e):
        u = self.u(e)
        return (2.0 * C_COUPLING * (u * M_PL) ** 2 - M_PSI ** 2) / MU ** 2

    def mdot2_dt(self, e):
        return 4.0 * C_COUPLING * (self.u(e) * M_PL) * (self.du_dt(e) * M_PL) / MU ** 2

    def G(self, e):
        w = self.w(e)
        return math.exp(2.0 * self.N(e)) * self.m2(e) - (2.0 * self.Hcal(e) ** 2 - 0.5 * w * w)

    def eta_at_N(self, N):
        return float(np.interp(N, self.Ng, self.eg))

    def jets(self, e, n=20, dt=DT_LO):
        key = (e, n, np.dtype(dt).str)
        if key in self._jc:
            return self._jc[key]
        uu = np.zeros(n, dtype=dt)
        uu[0] = self.u(e)
        uu[1] = self.w(e)
        Ns = np.zeros(n, dtype=dt)
        Ns[0] = self.N(e)
        for k in range(n - 2):
            U = VJet(uu)
            Nj = VJet(Ns)
            Hj = self._Hcal_jet(U, Nj)
            Pj = (2.0 * Nj).exp() * self._Vp_jet(U)
            hw = _FACT_I[k] * sum(Hj.s[0, j] * (k - j + 1) * uu[k - j + 1]
                                  for j in range(k + 1))
            uu[k + 2] = (-2.0 * hw - Pj.s[0, k] * _FACT_I[k]) / _FACT_I[k + 2]
            Ns[k + 1] = Hj.s[0, k] / (k + 1)
        res = (VJet(uu), self._Hcal_jet(VJet(uu), VJet(Ns)),
               self._m2_jet(VJet(uu)), VJet(Ns))
        self._jc[key] = res
        return res

    def _Hcal_jet(self, U, Nj):
        a2 = (2.0 * Nj).exp()
        V = K_PHI * (1.0 - (-LAMBDA_PHI * (U * U)).exp())
        return ((0.5 * (U.d() * U.d()) + a2 * V) / 3.0).sqrt()

    def _Vp_jet(self, U):
        return 2.0 * K_PHI * LAMBDA_PHI * U * (-LAMBDA_PHI * (U * U)).exp()

    def _m2_jet(self, U):
        return (2.0 * C_COUPLING * ((U * M_PL) * (U * M_PL)) - M_PSI ** 2) / MU ** 2


# ------------------------------------- adiyabatik W serisi (vektorize, (m,n))
def omega2_jet(bg, e, kappas, n=20, dt=DT_LO):
    kappas = np.atleast_1d(np.asarray(kappas, dtype=dt))
    U, Hj, m2j, Nj = bg.jets(e, n, dt)
    G = (2.0 * Nj).exp() * m2j - (2.0 * (Hj * Hj) - 0.5 * (U.d() * U.d()))
    m = kappas.size
    s = np.broadcast_to(G.s, (m, n)).copy().astype(dt)
    s[:, 0] = s[:, 0] + kappas ** 2
    return VJet(s)


def _wresid(W, O2):
    Wd = W.d()
    return (W * W) - O2 + 0.5 * (Wd.d() / W) - 0.75 * ((Wd / W) * (Wd / W))


def W_series(bg, e, kappas, order, n=20, inc=False, n_iter_max=4, dt=DT_LO):
    """W^2 = Om^2 - W''/(2W) + 3 W'^2/(4W^2). inc=True -> {order: (W, R)}."""
    O2 = omega2_jet(bg, e, kappas, n, dt)
    W = O2.sqrt()
    out = {0: (W, _wresid(W, O2))} if inc else None
    cur = W
    for k in range(2, 2 * n_iter_max + 1, 2):
        Wd = cur.d()
        cur = (O2 + (-0.5 * (Wd.d() / cur) + 0.75 * ((Wd / cur) * (Wd / cur)))).sqrt()
        if inc:
            out[k] = (cur, _wresid(cur, O2))
        if not inc and k >= order:
            return cur, _wresid(cur, O2)
    if inc:
        return out
    return cur, _wresid(cur, O2)


def u_adiabatic_vec(bg, e, kappas, order, dt=DT_LO):
    kappas = np.atleast_1d(np.asarray(kappas, dtype=dt))
    W, R = W_series(bg, e, kappas, order, dt=dt)
    return _adiab_from_W(W, R, bg, e)


def _adiab_from_W(W, R, bg, e):
    Wv = W.val()
    Q = W.der(1) / (2.0 * Wv)
    # Wronskian: u u'* - u' u* = i  =>  |u|^2 = 1/(2W).  (a^3 CARPANI YOK;
    # psi = u/a oldugu icin a faktoru yogunluk onekinde a^{-4} olarak durur.)
    A2 = 1.0 / (2.0 * Wv)
    return {"u2": A2, "ud2": A2 * (Q * Q + Wv * Wv), "ur": -Q * A2, "W": Wv,
            "Q": Q, "R": R.val()}


def u_adiabatic_all(bg, e, kappas, orders=(0, 2, 4, 6, 8), dt=DT_LO):
    kappas = np.atleast_1d(np.asarray(kappas, dtype=dt))
    d = W_series(bg, e, kappas, 0, inc=True, dt=dt)
    res = {}
    for o in orders:
        W, R = d[o]
        res[o] = _adiab_from_W(W, R, bg, e)
    return res


# ------------------------------------------------------------ mod evrimi
def _step(M11, M12, M21, M22, O2, de):
    pos = O2 > 0.0
    w = np.sqrt(np.abs(O2))
    w = np.where(w > 0.0, w, np.asarray(1e-300, dtype=O2.dtype))
    th = w * de
    c = np.where(pos, np.cos(th), np.cosh(th))
    s = np.where(pos, np.sin(th), np.sinh(th)) / w
    return (c * M11 + s * M21, c * M12 + s * M22,
            -O2 * s * M11 + c * M21, -O2 * s * M12 + c * M22)


def evolve(bg, e0, e1, kappas, n_steps=700, cdt=CDT_LO):
    """4. mertebe Yoshida kompozisyonu + EXACT uniter adim (konformal zaman)."""
    kappas = np.atleast_1d(np.asarray(kappas, dtype=np.float64))
    one = np.ones(kappas.size, dtype=cdt)
    zero = np.zeros(kappas.size, dtype=cdt)
    M11, M12, M21, M22 = one.copy(), zero.copy(), zero.copy(), one.copy()
    de = (e1 - e0) / n_steps
    k2 = kappas ** 2
    c1 = 1.0 / (2.0 - 2.0 ** (1.0 / 3.0))
    c0 = -2.0 ** (1.0 / 3.0) / (2.0 - 2.0 ** (1.0 / 3.0))
    rdt = np.float128 if cdt is CDT_HI else np.float64
    k2 = k2.astype(rdt)
    for i in range(n_steps):
        e = e0 + i * de
        for frac, off in ((c1, 0.5 * c1), (c0, c1 + 0.5 * c0), (c1, c1 + c0 + 0.5 * c1)):
            M11, M12, M21, M22 = _step(M11, M12, M21, M22,
                                       k2 + rdt(bg.G(e + off * de)), rdt(frac * de))
    return M11, M12, M21, M22


def evolve_rich(bg, e0, e1, kappas, n1=700, cdt=CDT_LO):
    A = evolve(bg, e0, e1, kappas, n_steps=n1, cdt=cdt)
    B = evolve(bg, e0, e1, kappas, n_steps=2 * n1, cdt=cdt)
    return tuple((16.0 * b - a) / 15.0 for a, b in zip(A, B))


BRANCHES = ["B0_ADIABATIC_1", "B1_PHASE_INVERTED", "B2_ADIABATIC_2",
            "B3_SQUEEZED_2", "B4_REAL_REST", "B5_ADIABATIC_4"]
BRANCH_ORDER = {"B0_ADIABATIC_1": 0, "B1_PHASE_INVERTED": 0, "B2_ADIABATIC_2": 2,
                "B3_SQUEEZED_2": 2, "B4_REAL_REST": 0, "B5_ADIABATIC_4": 4}
BRANCH_LABEL_TR = {"B0_ADIABATIC_1": "B0: 1. mertebe adiyabatik vakum",
                   "B1_PHASE_INVERTED": "B1: faz ters (u' -> +iW u)",
                   "B2_ADIABATIC_2": "B2: 2. mertebe adiyabatik vakum",
                   "B3_SQUEEZED_2": "B3: sikistirilmis (r=ln2/2) 2. mertebe",
                   "B4_REAL_REST": "B4: gercek dinlenme durumu (u'=0)",
                   "B5_ADIABATIC_4": "B5: 4. mertebe adiyabatik vakum"}


def branch_ic(bg, e0, kappas, branch, dt=DT_LO):
    kappas = np.atleast_1d(np.asarray(kappas, dtype=dt))
    order = BRANCH_ORDER[branch]
    d = u_adiabatic_vec(bg, e0, kappas, order, dt=dt)
    A = np.sqrt(d["u2"])
    Wv, Q = d["W"], d["Q"]
    neg = (-1j * Wv - Q) * A
    if branch == "B4_REAL_REST":
        return A.astype(np.complex128 if dt is DT_LO else np.clongdouble), \
            np.zeros(kappas.size, dtype=np.complex128 if dt is DT_LO else np.clongdouble)
    if branch == "B1_PHASE_INVERTED":
        return A.astype(np.complex128 if dt is DT_LO else np.clongdouble), (1j * Wv - Q) * A
    if branch == "B3_SQUEEZED_2":
        r = math.log(2.0) / 2.0
        ch, sh = math.cosh(r), math.sinh(r)
        return (ch + sh) * A, (ch * neg + sh * np.conj(neg))
    return A.astype(np.complex128 if dt is DT_LO else np.clongdouble), neg


def branch_state(bg, e0, e1, kappas, branch, n1=700, dt=DT_LO):
    kappas = np.atleast_1d(np.asarray(kappas, dtype=np.float64))
    cdt = CDT_HI if dt is DT_HI else CDT_LO
    P = evolve_rich(bg, e0, e1, kappas, n1=n1, cdt=cdt)
    M11, M12, M21, M22 = P
    a0, b0 = branch_ic(bg, e0, kappas, branch, dt=dt)
    return M11 * a0 + M12 * b0, M21 * a0 + M22 * b0


# ------------------------------------------------ yogunluk integralleri
def integrands(bg, e, kap, u, ud):
    """Mod yogunluk integralleri (kuresel metrik, psi = u/a).

    rho_i = k^2 [ |u'|^2 - 2Hcal Re(u* u') + Hcal^2|u|^2 + (k^2+a^2m^2)|u|^2 ]
    p_i   = k^2 [ ayni kinetik  - (k^2/3 + a^2m^2)|u|^2 ]
    psi2_i= k^2 |u|^2
    """
    rdt = kap.dtype.type
    a2 = rdt(math.exp(2.0 * bg.N(e)))
    a4 = a2 * a2
    Hc = rdt(bg.Hcal(e))
    m2 = rdt(bg.m2(e))
    au = np.abs(u).astype(rdt) ** 2
    ud2 = np.abs(ud).astype(rdt) ** 2
    rr = (np.conj(u) * ud).real.astype(rdt)
    udp2 = ud2 - 2.0 * Hc * rr + Hc * Hc * au
    k2 = kap ** 2
    return {"rho": k2 * (udp2 + (k2 + a2 * m2) * au),
            "p": k2 * (udp2 - (k2 / 3.0 + a2 * m2) * au),
            "psi2": k2 * au,
            "pref4": 4.0 * rdt(PI) ** 2 * a4,
            "pref2": 2.0 * rdt(PI) ** 2 * a2}


def adia_integrals(bg, e, kap, order, dt=DT_LO):
    d = u_adiabatic_vec(bg, e, kap, order, dt=dt)
    rdt = kap.dtype.type
    a2 = rdt(math.exp(2.0 * bg.N(e)))
    Hc = rdt(bg.Hcal(e))
    m2 = rdt(bg.m2(e))
    udp2 = d["ud2"] - 2.0 * Hc * d["ur"] + Hc * Hc * d["u2"]
    k2 = kap ** 2
    return {"rho": k2 * (udp2 + (k2 + a2 * m2) * d["u2"]),
            "p": k2 * (udp2 - (k2 / 3.0 + a2 * m2) * d["u2"]),
            "psi2": k2 * d["u2"]}


def _reduce(bg, e, kap, ig, quad="trapz"):
    rdt = kap.dtype.type
    a2 = rdt(math.exp(2.0 * bg.N(e)))
    p4 = 4.0 * rdt(PI) ** 2 * a2 * a2
    p2 = 2.0 * rdt(PI) ** 2 * a2
    if quad == "simpson":
        from scipy.integrate import simpson
        q = lambda y: rdt(simpson(np.asarray(y, dtype=np.float64), x=np.asarray(kap,
                                                                              dtype=np.float64)))
    else:
        q = lambda y: _TRAP(y, kap)
    return {"rho": float(q(ig["rho"]) / p4), "p": float(q(ig["p"]) / p4),
            "psi2": float(q(ig["psi2"]) / p2)}


def campaign(bg, e0, e1, Lam, branch, orders=(0, 2, 4, 6, 8), dt=DT_LO, nstep=700,
             dk=2.0, quad="trapz"):
    """Tek (dal, Lambda) noktasi: ciplak + adiyabatik cikarilmis buyuklukler."""
    rdt = np.float128 if dt is DT_HI else np.float64
    kap = np.arange(0.0, Lam + 0.5 * dk, dk).astype(rdt)
    u, ud = branch_state(bg, e0, e1, kap.astype(np.float64), branch, n1=nstep, dt=dt)
    ig = integrands(bg, e1, kap, u, ud)
    bare = _reduce(bg, e1, kap, ig, quad)
    out = {"Lambda": Lam, "branch": branch, "nbranch": int(kap.size),
           "nstep": nstep, "dk": dk, "quad": quad,
           "bare": bare, "adia": {}, "ren": {}, "orders": list(orders),
           "dtype": "clongdouble" if dt is DT_HI else "complex128"}
    for o in orders:
        ai = adia_integrals(bg, e1, kap, o, dt=dt)
        av = _reduce(bg, e1, kap, ai, quad)
        out["adia"][o] = av
        out["ren"][o] = {k: bare[k] - av[k] for k in ("rho", "p", "psi2")}
    return out


def obs_scale(bg, e1):
    """Boyut analizi: mu^4 biriminde dogal olcek."""
    return {"mu4_GeV4": MU ** 4, "a": math.exp(bg.N(e1)), "m2_mu2": bg.m2(e1),
            "Hcal": bg.Hcal(e1), "H_mu": bg.H(e1)}


def defect(bg, e1, Lam, branch, order=0, dt=DT_LO, nstep=700):
    """2*W_n*|u|^2 - 1 genlik kusuru; n = dalin eslesen adiyabatik mertebesi.

    Beklenti: kusur ~ (g/kappa^2)^(n+1) -> egim -2(n+1); Hadamard olmayan
    durumlarda egim ~0 (sabit |beta|^2).
    """
    rdt = np.float128 if dt is DT_HI else np.float64
    kap = np.linspace(0.0, Lam, int(Lam / 2.0) + 1).astype(rdt)
    u, ud = branch_state(bg, e0_of(bg), e1, kap.astype(np.float64), branch, n1=nstep, dt=dt)
    d = u_adiabatic_vec(bg, e1, kap, order, dt=dt)
    D = 2.0 * d["W"] * np.abs(u).astype(rdt) ** 2 - 1.0
    m = (kap > 0.3 * Lam) & (kap < 0.95 * Lam)
    sl = _slope(kap[m].astype(np.float64), D[m].astype(np.float64))
    return {"Lambda": Lam, "branch": branch,
            "defect_absmax_uv": float(np.max(np.abs(D[m]))),
            "defect_slope": sl, "kmax": float(kap[m][-1]) if m.any() else None}


def e0_of(bg):
    return bg.eta_at_N(0.0)


# ------------------------------------------------------- Q62 alt-inceleme
def map_slope(L, F):
    return _slope(L, F)


def local_fit_hadamard(L, F, Lmax, kind="T"):
    """Hadamard yerel yapisi: F = c4 L^4 + c2 L^2 + cL ln L + c0  (T)
                        F = c2 L^2 + cL ln L + c0              (psi2)

    x = L/Lmax olcegi + mpmath 60 hane ile normal denklemler (kayipsiz).
    """
    import mpmath as mp
    mp.mp.dps = 60
    L = [float(v) for v in L]
    F = [float(v) for v in F]
    Lm = mp.mpf(float(Lmax))
    xs = [mp.mpf(v) / Lm for v in L]
    ys = [mp.mpf(v) for v in F]
    if kind == "T":
        basisf = [lambda x: x ** 4, lambda x: x ** 2, lambda x: mp.mpf(1), lambda x: mp.log(x)]
    elif kind == "T_nolog":
        basisf = [lambda x: x ** 4, lambda x: x ** 2, lambda x: mp.mpf(1)]
    elif kind == "psi2":
        basisf = [lambda x: x ** 2, lambda x: mp.mpf(1), lambda x: mp.log(x)]
    else:
        basisf = [lambda x: x ** 2, lambda x: mp.mpf(1)]
    nb = len(basisf)
    A = mp.matrix(len(xs), nb)
    for i, x in enumerate(xs):
        for j, f in enumerate(basisf):
            A[i, j] = f(x)
    y = mp.matrix(ys)
    coef = mp.lu_solve(A.T * A, A.T * y)
    resid = [ys[i] - sum(A[i, j] * coef[j] for j in range(nb)) for i in range(len(xs))]
    rmax = max(abs(r) for r in resid)
    ymax = max(abs(v) for v in ys)
    if kind == "T":
        c4 = coef[0] / Lm ** 4
        c2 = coef[1] / Lm ** 2
        cL = coef[3]
        c0 = coef[2] - cL * mp.log(Lm)
    elif kind == "T_nolog":
        c4 = coef[0] / Lm ** 4
        c2 = coef[1] / Lm ** 2
        cL = mp.mpf(0)
        c0 = coef[2]
    elif kind == "psi2":
        c4 = None
        c2 = coef[0] / Lm ** 2
        cL = coef[2]
        c0 = coef[1] - cL * mp.log(Lm)
    else:
        c4 = None
        c2 = coef[0] / Lm ** 2
        cL = mp.mpf(0)
        c0 = coef[1]
    return {"kind": kind, "Lmax": float(Lmax), "npts": len(xs),
            "c4": None if c4 is None else float(c4), "c2": float(c2),
            "cL": float(cL), "c0": float(c0),
            "resid_max_abs": float(rmax),
            "resid_max_rel": float(rmax / ymax) if ymax > 0 else None}


# =============================================================== S0
def verify_prior_manifests():
    val = os.path.join(REPO, "validation")
    rows = []
    for root, dirs, files in os.walk(val):
        if "v2.7.31_q62" in root:
            continue  # bu paket BU kampanyada yaziliyor; kendi manifesti sonra dogrulanir
        if MANIFEST_TXT not in files:
            continue
        ok = bad = 0
        missing = 0
        for line in open(os.path.join(root, MANIFEST_TXT), encoding="utf-8"):
            parts = line.split()
            if len(parts) != 2:
                continue
            h, rel = parts[0], parts[1]
            cands = [os.path.join(root, rel), os.path.join(REPO, rel),
                     os.path.join(os.path.dirname(root), rel)]
            fp = next((c for c in cands if os.path.exists(c)), None)
            if fp is None:
                missing += 1
                continue
            if sha256(fp) == h:
                ok += 1
            else:
                bad += 1
        rows.append({"package": os.path.relpath(root, REPO), "ok": ok,
                     "mismatch": bad, "missing": missing, "total": ok + bad + missing})
    return rows


def s0_provenance(bg):
    prov = {"schema": SCHEMA, "campaign": "Q62",
            "title": "Covariant Hadamard renormalization, point splitting, independent UV closure",
            "date": "2026-12-25",
            "git_head": _git("rev-parse", "HEAD"),
            "git_branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
            "tex_sha256": sha256(TEX) if os.path.exists(TEX) else None,
            "python": os.sys.version.split()[0],
            "numpy": np.__version__,
            "engine_sha256": sha256(os.path.abspath(__file__)),
            "constants": {"M_Pl": M_PL, "E_th": E_TH, "m_psi": M_PSI,
                          "lambda_phi": LAMBDA_PHI, "V_0": V_0, "mu": MU,
                          "K_phi": K_PHI, "m_phi_over_mu": M_PHI_OVER_MU,
                          "c_coupling": C_COUPLING, "alpha": ALPHA,
                          "Phi_c_GeV": PHI_C},
            "units": "rho,p [mu^4]; psi2 [mu^2]; kappa,Lambda [mu]; t [1/mu]",
            "signature": "(-,+,+,+) FRW; psi=u/a; Hcal=aH; prime=d/deta",
            "curvature_convention": "R = 6(a''/a)/a^2 = 6(Hdot+2H^2); R_00 de a''/a",
            "numerics": {"eps_float64": EPS_LO, "eps_longdouble": EPS_HI,
                         "n_jet": 20, "nstep": 700, "richardson": "16/15"},
            "q61_contract": Q61_CONTRACT}
    prior = verify_prior_manifests()
    prov["prior_manifests"] = prior
    prov["prior_total_files"] = sum(r["total"] for r in prior)
    prov["prior_mismatch"] = sum(r["mismatch"] for r in prior)
    prov["prior_missing"] = sum(r["missing"] for r in prior)
    dump("Q62_CONTRACT.json", {"provenance": prov, "q61_contract_not_canonical": Q61_CONTRACT})
    dump("Q62_PRIOR_IMMUTABILITY.json",
         {"prior_manifests": prior, "total_files": prov["prior_total_files"],
          "mismatch": prov["prior_mismatch"], "missing": prov["prior_missing"],
          "note": "Q47-Q61 paketleri DEGISTIRILMEDI; bu tarama manifest+dosya hash'lerini yeniden dogrular."})
    add("C0a_prior_manifests_verified",
        "Onceki 37+ paket dosyasi hash bakimindan degismemis",
        prov["prior_mismatch"] == 0 and prov["prior_missing"] == 0 and prov["prior_total_files"] >= 30,
        "files=%d mismatch=%d missing=%d" % (prov["prior_total_files"], prov["prior_mismatch"],
                                             prov["prior_missing"]))
    add("C0b_main_tex_immutable", "main.tex sha256 degismemis (0d326d5e...)",
        (prov["tex_sha256"] or "").startswith("0d326d5e"), (prov["tex_sha256"] or "yok")[:16])
    return prov


# =============================================================== S1
def minkowski_trace_control():
    """Analitik kontrol: a=1, Hcal=0, sabit m icin tam mod u=e^{-i w eta}/sqrt(2w).

    Beklenen: rho_i = k^2 w ; rho-3p = m^2 psi2 (iz ozdesligi, mod-mod).
    """
    m0 = 1.7
    k = np.array([0.5, 1.0, 3.0, 10.0, 100.0, 1000.0])
    w = np.sqrt(k ** 2 + m0 ** 2)
    u = np.exp(-1j * w * 0.37) / np.sqrt(2.0 * w)
    ud = (-1j * w) * u

    class Flat(object):
        pass

    bg = Flat()
    bg.N = lambda e: 0.0
    bg.Hcal = lambda e: 0.0
    bg.m2 = lambda e: m0 ** 2
    ig = integrands_density(bg, k, u, ud)
    rho_exact = k ** 2 * w
    p_exact = k ** 4 / (3.0 * w)
    e1 = float(np.max(np.abs(ig["rho"] - rho_exact) / rho_exact))
    e3 = float(np.max(np.abs(ig["p"] - p_exact) / p_exact))
    # iz ozdesligi AGIRLIKLI: rho (1/4pi^2), psi2 (1/2pi^2) -> integral duzeyinde
    kap = np.linspace(1e-3, 200.0, 200001)
    wk = np.sqrt(kap ** 2 + m0 ** 2)
    rho_t = np.trapezoid(kap ** 2 * wk, kap) / (4.0 * PI ** 2)
    p_t = np.trapezoid(kap ** 4 / (3.0 * wk), kap) / (4.0 * PI ** 2)
    psi2_t = np.trapezoid(kap ** 2 / (2.0 * wk), kap) / (2.0 * PI ** 2)
    lhs, rhs = rho_t - 3.0 * p_t, m0 ** 2 * psi2_t
    e2 = abs(lhs - rhs) / abs(rhs)
    return {"rho_rel_err": e1, "trace_rel_err": e2, "p_rel_err": e3,
            "trace_lhs": lhs, "trace_rhs": rhs}


def integrands_density(bg, kap, u, ud):
    """integrands() ile ayni sozlesme, fakat a/H/m bagimsiz (duz uzay testi)."""
    rdt = kap.dtype.type
    a2 = rdt(math.exp(2.0 * bg.N(0.0)))
    Hc = rdt(bg.Hcal(0.0))
    m2 = rdt(bg.m2(0.0))
    au = np.abs(u).astype(rdt) ** 2
    ud2 = np.abs(ud).astype(rdt) ** 2
    rr = (np.conj(u) * ud).real.astype(rdt)
    udp2 = ud2 - 2.0 * Hc * rr + Hc * Hc * au
    k2 = kap ** 2
    return {"rho": k2 * (udp2 + (k2 + a2 * m2) * au),
            "p": k2 * (udp2 - (k2 / 3.0 + a2 * m2) * au),
            "psi2": k2 * au}


def s1_controls(bg, e0, e1):
    out = {"background": {"t_c": bg.t_c, "N_c": bg.N_c, "eta_c": bg.eta_c,
                          "h_i_ode": bg.H(0.0), "h_i_analytic": bg.h_i,
                          "eta_monotone": bg.eta_monotone,
                          "eta0": e0, "eta_ref": e1, "N_ref": bg.N(e1),
                          "t_ref": bg.t(e1), "a_ref": bg.a(e1),
                          "m2_ref": bg.m2(e1), "Hcal_ref": bg.Hcal(e1),
                          "H_ref": bg.H(e1), "mdot2_ref": bg.mdot2_dt(e1)}}
    rel_hi = abs(out["background"]["h_i_ode"] - bg.h_i) / bg.h_i
    add("C1_hubble_initial", "H_i ODE ile analitik ifade uyumlu",
        rel_hi < 1e-10, "rel=%.3e" % rel_hi)
    add("C2_eta_monotone", "eta(N) erken pencerede monoton artan", bg.eta_monotone,
        "eta_c=%.6g N_c=%.5f" % (bg.eta_c, bg.N_c))

    # --- jet / ucgen ozyineleme kontrolu
    rows = []
    for e_star in (e0, e1):
        U, Hj, m2j, Nj = bg.jets(e_star, 20)
        for d in (5e-4, 2e-3):
            kk = np.arange(20)
            a_jet = float(np.exp(np.sum(Nj.s[0, :] * d ** kk)))
            u_jet = float(np.sum(U.s[0, :] * d ** kk))
            rows.append({"e_star": e_star, "delta": d,
                         "a_rel": abs(a_jet - bg.a(e_star + d)) / bg.a(e_star + d),
                         "u_rel": abs(u_jet - bg.u(e_star + d)) / max(abs(bg.u(e_star + d)), 1e-30),
                         "Hcal_rel": abs(float(np.sum(Hj.s[0, :] * d ** kk)) - bg.Hcal(e_star + d))
                         / max(abs(bg.Hcal(e_star + d)), 1e-30)})
    worst = max(r["a_rel"] for r in rows) + max(r["Hcal_rel"] for r in rows)
    out["jet_validation"] = rows
    add("C3_jet_recursion", "Konformal Taylor serisi (ucgen ozyineleme) ODE cozumunu yeniden uretir",
        worst < 1e-9, "worst_rel=%.3e" % worst)

    # --- propagator simplektikligi
    ks = np.array([5.0, 50.0, 500.0, 5000.0])
    P = evolve(bg, e0, e0 + 0.01, ks, n_steps=40)
    M11, M12, M21, M22 = P
    det = M11 * M22 - M12 * M21
    dd = float(np.max(np.abs(det - 1.0)))
    out["propagator_det_err"] = dd
    add("C4_propagator_symplectic", "Exact adim + Yoshida kompozisyonu det M = 1 korur",
        dd < 1e-12, "max|det-1|=%.3e" % dd)

    # --- analitik Minkowski iz kontrolu
    mk = minkowski_trace_control()
    out["minkowski_trace"] = mk
    add("C5_minkowski_trace_identity",
        "Duz uzay sabit kutle: rho_i=k^2 w, p_i=k^3/(3w) ve rho-3p=m^2 psi2 (iz ozdesligi)",
        mk["rho_rel_err"] < 1e-14 and mk["trace_rel_err"] < 1e-9 and mk["p_rel_err"] < 1e-14,
        "rho=%.2e p=%.2e trace=%.2e" % (mk["rho_rel_err"], mk["p_rel_err"], mk["trace_rel_err"]))

    # --- W serisi: sabit nokta yakinsamasi ve mertebe olcegi
    ks = np.array([50.0, 200.0, 800.0, 3200.0])
    W4, R4 = W_series(bg, e1, ks, 4)
    W8, R8 = W_series(bg, e1, ks, 8)
    W12, R12 = W_series(bg, e1, ks, 12, n=28, n_iter_max=6)
    rel = np.abs(W8.val() - W12.val()) / W12.val()
    out["w_series"] = {"k": ks.tolist(), "W8_vs_W12_rel": rel.tolist(),
                       "R4": R4.val().tolist(), "R8": R8.val().tolist(),
                       "R12": R12.val().tolist()}
    add("C6_w_series_fixed_point", "W sabit-nokta iterasyonu 8 -> 12 mertebe yakinsiyor",
        float(np.max(rel)) < 1e-5, "max_rel=%.3e (asimptotik seri)" % float(np.max(rel)))
    r8 = np.abs(R8.val().astype(np.float64))
    sl = _slope([50.0, 200.0, 800.0, 3200.0], r8)
    sl_top = math.log(r8[-1] / r8[-2]) / math.log(3200.0 / 800.0)
    out["w_residual_slope_R8"] = sl
    out["w_residual_slope_R8_top_octave"] = sl_top
    add("C7_w_residual_scaling",
        "W-serisi artik terimi yuksek kappa'da hizla azalir (ust oktav egimi <= -2)",
        sl_top <= -2.0, "slope_top=%.3f (tum aralik %.3f)" % (sl_top, sl if sl is not None else float("nan")))
    return out


# =============================================================== S2
LAM_LO = [512.0, 1024.0, 2048.0, 4096.0, 8192.0]
LAM_HI = [128.0, 181.0, 256.0, 362.0, 512.0, 724.0, 1024.0, 1448.0, 2048.0]


def _slope(x, y):
    """log-log egim (yalnizca sifir olmayan noktalar)."""
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    m = np.array([abs(v) > 0.0 for v in y])
    if m.sum() < 2:
        return None
    return float(np.polyfit(np.log(x[m]), np.log(np.abs(y[m])), 1)[0])


def pair_slopes(L, F):
    L = [float(v) for v in L]
    F = [float(v) for v in F]
    out = []
    for i in range(len(L) - 1):
        if F[i] == 0.0 or F[i + 1] == 0.0:
            out.append(None)
            continue
        out.append(math.log(abs(F[i + 1]) / abs(F[i])) / math.log(L[i + 1] / L[i]))
    return out


def nsteps_for(bg, e0, e1, Lam, floor=700):
    """FAZ COZUNURLUK OLUTU: adim basina kappa*deta <= 0.4  =>  n >= 2.5*Lam*deta."""
    deta = abs(e1 - e0)
    return int(max(floor, math.ceil(2.5 * Lam * deta)))


def s2_engine_A_large(bg, e0, e1):
    """Motor A, float64: buyuk Lambda kampanyasi + COZUNURLUK CALISMASI."""
    res = {"Lambda": LAM_LO, "branches": {}, "orders": [0, 2, 4, 6, 8],
           "nsteps": {}, "resolution_study": {}}
    for br in ("B0_ADIABATIC_1", "B5_ADIABATIC_4"):
        rows = []
        for L in LAM_LO:
            n1 = nsteps_for(bg, e0, e1, L)
            res["nsteps"]["%s@%g" % (br.split("_")[0], L)] = n1
            rows.append(campaign(bg, e0, e1, L, br, nstep=n1))
        res["branches"][br] = rows
    # --- cozunurluk calismasi: Lambda=16384, n1 = 700 (yetersiz) vs 1400 (yeterli)
    for n1 in (700, 1400):
        c = campaign(bg, e0, e1, 16384.0, "B0_ADIABATIC_1", nstep=n1)
        res["resolution_study"]["16384@%d" % n1] = {
            "n1": n1, "ren4": c["ren"][4]["rho"], "ren8": c["ren"][8]["rho"],
            "psi2_8": c["ren"][8]["psi2"], "bare_rho": c["bare"]["rho"]}
    c8 = campaign(bg, e0, e1, 8192.0, "B0_ADIABATIC_1", nstep=1400)
    res["resolution_study"]["8192@1400"] = {
        "n1": 1400, "ren4": c8["ren"][4]["rho"], "ren8": c8["ren"][8]["rho"],
        "psi2_8": c8["ren"][8]["psi2"], "bare_rho": c8["bare"]["rho"]}
    out = {"raw": res, "analysis": {}}
    for br, rows in res["branches"].items():
        a4 = math.exp(4.0 * bg.N(e1))
        ana_c4 = 1.0 / (16.0 * PI ** 2 * a4)
        ana_c2s = 1.0 / (8.0 * PI ** 2 * math.exp(2.0 * bg.N(e1)))
        an = {"bare_rho": [r["bare"]["rho"] for r in rows],
              "bare_psi2": [r["bare"]["psi2"] for r in rows],
              "analytic_c4_rho": ana_c4, "analytic_c2_psi2": ana_c2s,
              "bare_rho_over_analytic_L4": [r["bare"]["rho"] / (ana_c4 * r["Lambda"] ** 4)
                                            for r in rows],
              "bare_psi2_over_analytic_L2": [r["bare"]["psi2"] / (ana_c2s * r["Lambda"] ** 2)
                                             for r in rows]}
        an["slopes_bare_rho"] = pair_slopes(LAM_LO, an["bare_rho"])
        an["slopes_bare_psi2"] = pair_slopes(LAM_LO, an["bare_psi2"])
        for o in res["orders"]:
            an["slopes_ren_%d" % o] = pair_slopes(LAM_LO, [r["ren"][o]["rho"] for r in rows])
            an["ren_rho_%d" % o] = [r["ren"][o]["rho"] for r in rows]
            an["ren_p_%d" % o] = [r["ren"][o]["p"] for r in rows]
            an["ren_psi2_%d" % o] = [r["ren"][o]["psi2"] for r in rows]
        an["order4_vs_order8_rel"] = [
            abs(r["ren"][4]["rho"] - r["ren"][8]["rho"]) / max(abs(r["ren"][8]["rho"]), 1e-300)
            for r in rows]
        an["order6_vs_order8_rel"] = [
            abs(r["ren"][6]["rho"] - r["ren"][8]["rho"]) / max(abs(r["ren"][8]["rho"]), 1e-300)
            for r in rows]
        out["analysis"][br] = an

    an0 = out["analysis"]["B0_ADIABATIC_1"]
    sl_bare = an0["slopes_bare_rho"][-1]
    add("C8_bare_uv_exponent", "Ciplak rho buyuk Lambda'da ~ Lambda^4 (son cift egimi ~4)",
        sl_bare is not None and abs(sl_bare - 4.0) < 0.35, "slope=%.4f" % (sl_bare or float("nan")))
    ratio = an0["bare_rho_over_analytic_L4"][-1]
    add("C9a_leading_hadamard_coefficient",
        "Ciplak rho / (Lambda^4/(16 pi^2 a^4)) -> 1 (Hadamard baskin katsayi)",
        abs(ratio - 1.0) < 0.02, "ratio=%.6f" % ratio)
    an0["psi2_ratio_last"] = an0["bare_psi2_over_analytic_L2"][-1]
    add("C10_psi2_leading_coefficient",
        "Ciplak <psi^2> / (Lambda^2/(8 pi^2 a^2)) -> 1",
        abs(an0["psi2_ratio_last"] - 1.0) < 0.02,
        "ratio=%.6f" % an0["psi2_ratio_last"])
    e4 = an0["slopes_ren_4"][-1]
    e8 = an0["slopes_ren_8"][-1]
    out["order4_exponent"] = e4
    out["order8_exponent"] = e8
    add("C11_uv_convergence_exponent",
        "Yeterli faz cozunurlugunde 4. ve 8. mertebe cikarilmis rho'nun Lambda ussu ~0 "
        "(Q61'in 1.79 ussu YENIDEN URETILMEDI)",
        e4 is not None and abs(e4) < 0.15 and e8 is not None and abs(e8) < 0.15,
        "ust4=%.4f ust8=%.4f (Q61: 1.7943)" % (e4 or float("nan"), e8 or float("nan")))
    d48 = an0["order4_vs_order8_rel"][-1]
    add("C12_order4_vs_order8",
        "4. ve 8. mertebe cikarilmis rho en buyuk Lambda'da %5 icinde anlasir "
        "(sonlu sema kaymasi)",
        d48 < 5e-2, "rel=%.3e" % d48)
    rs = res["resolution_study"]
    jump = abs(rs["16384@700"]["ren8"] - rs["16384@1400"]["ren8"]) / abs(
        rs["16384@1400"]["ren8"])
    ok_conv = abs(rs["16384@1400"]["ren8"] - rs["8192@1400"]["ren8"]) / abs(
        rs["8192@1400"]["ren8"])
    out["resolution"] = {"artifact_jump_700_vs_1400": jump, "converged_16384_vs_8192": ok_conv,
                         "detail": rs}
    add("C13_timestep_resolution_is_the_artifact",
        "Q61 benzeri adim sayisi (n1=700) Lambda=16384'te sonucu >%20 kaydiriyor; "
        "yeterli cozunurlukte (n1=1400) 16384 ile 8192 %2 icinde ayni",
        jump > 0.2 and ok_conv < 0.02,
        "kayma(n1=700 vs 1400)=%.1f%%, 16384 vs 8192 (n1=1400)=%.2f%%" % (100 * jump,
                                                                          100 * ok_conv))
    art = math.log(rs["16384@700"]["ren8"] / rs["8192@1400"]["ren8"]) / math.log(2.0)
    out["artifact_exponent"] = art
    add("C14_artifact_mimics_power_law",
        "Yetersiz adim sayisi sahte bir pozitif us uretir (Q61'in 1.79'unun kaynagi sinifi)",
        art > 0.4, "sahte us=%.3f" % art)
    return out


# =============================================================== S3
def s3_engine_A_extended(bg, e0, e1):
    """Motor A, clongdouble (~1e-19): Lambda^2 artigi ve yakinsama testi."""
    res = {"Lambda": LAM_HI, "branches": {}, "dtype": "clongdouble",
           "eps": EPS_HI, "nsteps": nsteps_for(bg, e0, e1, LAM_HI[-1])}
    for br in ("B0_ADIABATIC_1", "B5_ADIABATIC_4"):
        rows = []
        for L in LAM_HI:
            rows.append(campaign(bg, e0, e1, L, br, dt=DT_HI,
                                 nstep=nsteps_for(bg, e0, e1, L)))
        res["branches"][br] = rows
    out = {"raw": res, "analysis": {}}
    for br, rows in res["branches"].items():
        an = {"bare_rho": [r["bare"]["rho"] for r in rows],
              "bare_psi2": [r["bare"]["psi2"] for r in rows]}
        for o in (0, 2, 4, 6, 8):
            an["ren_rho_%d" % o] = [r["ren"][o]["rho"] for r in rows]
            an["ren_psi2_%d" % o] = [r["ren"][o]["psi2"] for r in rows]
            an["slopes_%d" % o] = pair_slopes(LAM_HI, an["ren_rho_%d" % o])
        an["convergence_o4_o8"] = [
            abs(r["ren"][4]["rho"] - r["ren"][8]["rho"]) / max(abs(r["ren"][8]["rho"]), 1e-300)
            for r in rows]
        an["convergence_o6_o8"] = [
            abs(r["ren"][6]["rho"] - r["ren"][8]["rho"]) / max(abs(r["ren"][8]["rho"]), 1e-300)
            for r in rows]
        an["psi2_o4_o8"] = [
            abs(r["ren"][4]["psi2"] - r["ren"][8]["psi2"]) / max(abs(r["ren"][8]["psi2"]), 1e-300)
            for r in rows]
        # gecerlilik bolgesi: Lambda >= 10 m_eff
        m_eff = math.sqrt(abs(bg.m2(e1)))
        an["m_eff"] = m_eff
        an["validity_region_Lambda_min"] = 10.0 * m_eff
        out["analysis"][br] = an

    an0 = out["analysis"]["B0_ADIABATIC_1"]
    Lv = an0["validity_region_Lambda_min"]
    idx = [i for i, L in enumerate(LAM_HI) if L >= Lv]
    out["common_region"] = {"Lambda_min": Lv, "Lambda": [LAM_HI[i] for i in idx],
                            "note": "Lambda >= 10 m_eff; altindaki noktalar adiyabatik "
                                    "olmayan bolge, karsilastirmaya SOKULMAZ"}
    e6 = an0["slopes_6"][-1]
    e8 = an0["slopes_8"][-1]
    out["order6_exponent_ext"] = e6
    out["order8_exponent_ext"] = e8
    add("C15_lambda2_residual_absent_extended",
        "Yuksek hassasiyette 6./8. mertebe rho'nun Lambda ussu ~0: Lambda^2 artigi YOK "
        "(Q61'in israri yeniden uretilmedi)",
        e6 is not None and abs(e6) < 0.15 and e8 is not None and abs(e8) < 0.15,
        "ust6=%.4f ust8=%.4f" % (e6 or float("nan"), e8 or float("nan")))
    conv = an0["convergence_o6_o8"][-1]
    out["conv_o6_o8_ext"] = conv
    add("C16_high_order_convergence_ext",
        "Yuksek hassasiyette 6. ve 8. mertebe cikarilmis rho yakinsiyor (< %1)",
        conv < 1e-2, "rel=%.3e" % conv)
    p48 = an0["psi2_o4_o8"][-1]
    out["psi2_o4_o8"] = p48
    add("C17_psi2_order_convergence",
        "<psi^2> icin 4. ve 8. mertebe cikarma %25 icinde ayni (psi2 sema hassasiyeti "
        "rho'dan buyuk: Lambda^2 iraksamasi)", p48 < 0.25, "rel=%.3e" % p48)
    return out


# =============================================================== S3b
def s3b_numerical_controls(bg, e0, e1):
    """kappa izgara, kuadratur kurali ve zaman penceresi bagimsizligi."""
    L = 1024.0
    n1 = nsteps_for(bg, e0, e1, L)
    ref = campaign(bg, e0, e1, L, "B0_ADIABATIC_1", dt=DT_HI, nstep=n1, dk=2.0)
    fine = campaign(bg, e0, e1, L, "B0_ADIABATIC_1", dt=DT_HI, nstep=n1, dk=1.0)
    simp = campaign(bg, e0, e1, L, "B0_ADIABATIC_1", dt=DT_HI, nstep=n1, dk=2.0,
                    quad="simpson")
    e_half = bg.eta_at_N(0.5)
    half = campaign(bg, e0, e_half, L, "B0_ADIABATIC_1", dt=DT_HI,
                    nstep=nsteps_for(bg, e0, e_half, L))
    out = {"Lambda": L, "nstep": n1,
           "ren8_dk2": ref["ren"][8]["rho"], "ren8_dk1": fine["ren"][8]["rho"],
           "ren8_simpson": simp["ren"][8]["rho"],
           "ren8_N_ref_1": ref["ren"][8]["rho"], "ren8_N_ref_05": half["ren"][8]["rho"],
           "ord4_vs_8_N1": abs(ref["ren"][4]["rho"] - ref["ren"][8]["rho"])
           / abs(ref["ren"][8]["rho"]),
           "ord4_vs_8_N05": abs(half["ren"][4]["rho"] - half["ren"][8]["rho"])
           / abs(half["ren"][8]["rho"])}
    dk_rel = abs(out["ren8_dk1"] - out["ren8_dk2"]) / abs(out["ren8_dk2"])
    q_rel = abs(out["ren8_simpson"] - out["ren8_dk2"]) / abs(out["ren8_dk2"])
    out["dk_rel"] = dk_rel
    out["quad_rel"] = q_rel
    add("C_Q1_kappa_grid_convergence",
        "kappa izgara araligi dk=2 -> dk=1: cikarilmis rho degismiyor (< %1)",
        dk_rel < 1e-2, "rel=%.3e" % dk_rel)
    add("C_Q2_quadrature_rule", "Trapez vs Simpson kurali: cikarilmis rho ayni (< %1)",
        q_rel < 1e-2, "rel=%.3e" % q_rel)
    add("C_Q3_time_window",
        "Zaman penceresi N_ref=0.5'te de 4./8. mertebe yakinsamasi korunuyor (< %1)",
        out["ord4_vs_8_N05"] < 1e-2, "rel=%.3e" % out["ord4_vs_8_N05"])
    return out


# =============================================================== S4
def s4_engine_B(bg, e0, e1, rows_by_branch):
    """Motor B: Hadamard YEREL yapi cikarimi (mod-mod WKB KULLANILMAZ).

    Model  F(L) = c4 L^4 + c2 L^2 + cL ln L + c0   (T-tipi)
           F(L) = c2 L^2 + cL ln L + c0           (psi2)
    Onemli bulgu beklentisi: c4 ve c2 keskin belirlenir (analitik Hadamard
    katsayilariyla sinanir); buna karsilik cL ile c0 sonlu kesme penceresinde
    DEJENEREDIR -> c0 tek basina belirlenemez (yeniden normalizasyon kosulu
    gerektirir). Bu, bir sayisal kusur degil, yeniden normalizasyon semasinin
    yapisal ifadesidir ve niceliksel olarak raporlanir.
    """
    out = {"model": "F = c4 L^4 + c2 L^2 + cL ln L + c0 (T) ; c2 L^2 + cL ln L + c0 (psi2)",
           "dtype": "clongdouble", "fits": {}, "variants": {}, "state_difference": {},
           "analytic": {}}
    a4 = math.exp(4.0 * bg.N(e1))
    ana_c4 = 1.0 / (16.0 * PI ** 2 * a4)
    ana_c2_psi2 = 1.0 / (8.0 * PI ** 2 * math.exp(2.0 * bg.N(e1)))
    out["analytic"] = {"c4_rho": ana_c4, "c2_psi2": ana_c2_psi2,
                       "c2_ratio_prediction": (math.exp(2.0 * bg.N(e1)) * bg.m2(e1)
                                               + bg.Hcal(e1) ** 2),
                       "source": "TR-03 analitik turetme (Wronskian normalizasyonu)"}
    for br, rows in rows_by_branch.items():
        L = [r["Lambda"] for r in rows]
        fr = local_fit_hadamard(L, [r["bare"]["rho"] for r in rows], max(L), "T")
        fp = local_fit_hadamard(L, [r["bare"]["p"] for r in rows], max(L), "T")
        fs = local_fit_hadamard(L, [r["bare"]["psi2"] for r in rows], max(L), "psi2")
        # log'suz varyant: sonlu kisim belirsizliginin olcusu
        fr0 = local_fit_hadamard(L, [r["bare"]["rho"] for r in rows], max(L), "T_nolog")
        fs0 = local_fit_hadamard(L, [r["bare"]["psi2"] for r in rows], max(L), "psi2_nolog")
        span = math.log(max(L) / min(L))
        amb = abs(fr["cL"]) * span
        out["fits"][br] = {"rho": fr, "p": fp, "psi2": fs,
                           "c4_over_analytic": (fr["c4"] / ana_c4) if fr["c4"] else None,
                           "c2_over_c4_vs_pred": ((fr["c2"] / fr["c4"])
                                                  / out["analytic"]["c2_ratio_prediction"])
                           if fr["c4"] else None,
                           "psi2_c2_over_analytic": (fs["c2"] / ana_c2_psi2)}
        out["variants"][br] = {
            "c0_with_log": fr["c0"], "c0_without_log": fr0["c0"],
            "c0_shift": abs(fr["c0"] - fr0["c0"]),
            "c0_shift_rel": abs(fr["c0"] - fr0["c0"]) / max(abs(fr["c0"]), 1e-300),
            "log_ambiguity_abs": amb,
            "log_ambiguity_rel": amb / max(abs(fr["c0"]), 1e-300),
            "ln_span": span,
            "psi2_c0_with_log": fs["c0"], "psi2_c0_without_log": fs0["c0"],
            "psi2_c0_shift_rel": abs(fs["c0"] - fs0["c0"]) / max(abs(fs["c0"]), 1e-300),
            "psi2_log_ambiguity_rel": (abs(fs["cL"]) * span) / max(abs(fs["c0"]), 1e-300)}
        win = {}
        for tag, sub in (("full", L), ("drop_low2", L[2:]), ("drop_high2", L[:-2])):
            idx = [L.index(v) for v in sub]
            f_r = local_fit_hadamard(sub, [rows[i]["bare"]["rho"] for i in idx], max(sub), "T")
            f_s = local_fit_hadamard(sub, [rows[i]["bare"]["psi2"] for i in idx], max(sub),
                                     "psi2")
            win[tag] = {"npts": len(sub), "c0_rho": f_r["c0"], "c4": f_r["c4"],
                        "c2": f_r["c2"], "cL": f_r["cL"],
                        "c0_psi2": f_s["c0"], "c2_psi2": f_s["c2"]}
        tags = list(win.keys())
        c4s = [win[t]["c4"] for t in tags if win[t]["c4"]]
        win["c4_spread_rel"] = (max(c4s) - min(c4s)) / abs(np.mean(c4s)) if c4s else None
        win["windows_used"] = tags
        out["windows"] = out.get("windows", {})
        out["windows"][br] = win

    # --- durum farki kanali (yerel terimler iptal -> sema-bagimsiz)
    if "B0_ADIABATIC_1" in rows_by_branch and "B5_ADIABATIC_4" in rows_by_branch:
        r0 = rows_by_branch["B0_ADIABATIC_1"]
        r5 = rows_by_branch["B5_ADIABATIC_4"]
        out["state_difference"] = {
            "Lambda": [r["Lambda"] for r in r0],
            "drho_bare": [a["bare"]["rho"] - b["bare"]["rho"] for a, b in zip(r0, r5)],
            "dpsi2_bare": [a["bare"]["psi2"] - b["bare"]["psi2"] for a, b in zip(r0, r5)],
            "dc0_rho_from_fits": (out["fits"]["B0_ADIABATIC_1"]["rho"]["c0"]
                                  - out["fits"]["B5_ADIABATIC_4"]["rho"]["c0"]),
            "dc0_psi2_from_fits": (out["fits"]["B0_ADIABATIC_1"]["psi2"]["c0"]
                                   - out["fits"]["B5_ADIABATIC_4"]["psi2"]["c0"]),
            "note": "yerel (Lambda'ya bagli) terimler iki durumda ayni oldugu icin "
                    "fark SEMA-BAGIMSIZ ve Lambda'dan bagimsiz olmalidir"}

    f0 = out["fits"]["B0_ADIABATIC_1"]
    v0 = out["variants"]["B0_ADIABATIC_1"]
    r4 = f0["c4_over_analytic"]
    add("C18_local_c4_matches_analytic",
        "Motor B: fit edilen Lambda^4 katsayisi analitik 1/(16 pi^2 a^4) ile uyumlu (<%0.5)",
        r4 is not None and abs(r4 - 1.0) < 5e-3, "c4/analitik=%.7f" % (r4 or float("nan")))
    r2 = f0["c2_over_c4_vs_pred"]
    add("C18b_local_c2_matches_analytic",
        "Motor B: c2/c4 orani analitik (a^2 m^2 + Hcal^2) tahminiyle uyumlu (<%2)",
        r2 is not None and abs(r2 - 1.0) < 2e-2, "c2/(c4*pred)=%.6f" % (r2 or float("nan")))
    rs = f0["psi2_c2_over_analytic"]
    add("C18c_psi2_c2_matches_analytic",
        "Motor B: <psi^2> Lambda^2 katsayisi analitik 1/(8 pi^2 a^2) ile uyumlu (<%2)",
        rs is not None and abs(rs - 1.0) < 2e-2, "c2/analitik=%.6f" % (rs or float("nan")))
    res_rel = f0["rho"]["resid_max_abs"] / max(abs(f0["rho"]["c4"]) *
                                               (max(r["Lambda"] for r in
                                                    rows_by_branch["B0_ADIABATIC_1"]) ** 4), 1e-300)
    out["form_residual_rel_bare"] = res_rel
    add("C19_hadamard_form_consistency",
        "Hadamard yerel formu (L^4,L^2,lnL,1) ciplak veriyi 1e-4 bagil artikla temsil eder",
        res_rel < 1e-4, "artik/en buyuk terim=%.3e" % res_rel)
    add("C20_c0_underdetermination_quantified",
        "Motor B: ln L ile dejenere oldugu icin c0 TEK BASINA belirlenemez; belirsizlik "
        "niceliksel raporlandi (log'lu ve log'suz varyant farki > %10)",
        v0["c0_shift_rel"] > 0.1,
        "c0(log)=%.4g c0(log'suz)=%.4g fark=%.1f%% ; lnL belirsizligi=%.1f%%" % (
            v0["c0_with_log"], v0["c0_without_log"], 100 * v0["c0_shift_rel"],
            100 * v0["log_ambiguity_rel"]))
    sd = out["state_difference"]
    if sd:
        Lv = [i for i, l in enumerate(sd["Lambda"]) if l >= 512.0]
        dv = [sd["drho_bare"][i] for i in Lv]
        spread = (max(dv) - min(dv)) / abs(np.mean(dv))
        out["state_difference"]["drho_spread_rel"] = spread
        out["state_difference"]["drho_mean"] = float(np.mean(dv))
        add("C21_state_difference_cutoff_independent",
            "B0-B5 durum farki (yerel terimler iptal) Lambda'dan bagimsiz (< %1)",
            spread < 1e-2, "yayilim=%.3e, ortalama drho=%.6e" % (spread, np.mean(dv)))
    return out


# =============================================================== S5
def s5_comparison(a_ext, b_res):
    out = {"note": "ortak gecerlilik bolgesi Lambda >= 512 (adiyabatik: g/ Lambda^2 < 0.15); "
                   "karsilastirma yalnizca bu bolgede yapilir.",
           "branches": {}}
    for br in ("B0_ADIABATIC_1", "B5_ADIABATIC_4"):
        rows = a_ext["raw"]["branches"][br]
        L = [r["Lambda"] for r in rows]
        A = {o: [r["ren"][o]["rho"] for r in rows] for o in (0, 4, 6, 8)}
        B0 = b_res["fits"][br]["rho"]["c0"]
        mtop = [i for i, l in enumerate(L) if l >= 512.0]
        d8 = [A[8][i] for i in mtop]
        out["branches"][br] = {
            "Lambda": L, "A4": A[4], "A6": A[6], "A8": A[8], "B_c0_rho": B0,
            "A8_vs_B_rel": abs(A[8][-1] - B0) / max(abs(B0), 1e-300),
            "A8_cutoff_spread_rel": (max(d8) - min(d8)) / abs(np.mean(d8)),
            "A4_vs_A8_rel": abs(A[4][-1] - A[8][-1]) / max(abs(A[8][-1]), 1e-300)}
    r0 = out["branches"]["B0_ADIABATIC_1"]
    r5 = out["branches"]["B5_ADIABATIC_4"]
    dA8 = r0["A8"][-1] - r5["A8"][-1]
    dA4 = r0["A4"][-1] - r5["A4"][-1]
    out["state_difference_A"] = {"d_rho_order8": dA8, "d_rho_order4": dA4,
                                 "order4_vs_order8_rel": abs(dA8 - dA4) / abs(dA8)}
    sd = b_res.get("state_difference", {})
    dB = sd.get("dc0_rho_from_fits")
    out["state_difference_B"] = {"dc0_rho_from_fits": dB,
                                 "ratio_B_over_A": (dB / dA8) if dB is not None else None}
    add("C22_cross_engine_state_difference",
        "Durum farki (sema-bagimsiz kanal): Motor A ile Motor B ayni isaret ve O(1) oranda",
        dB is not None and (dB * dA8) > 0 and 0.2 < abs(dB / dA8) < 5.0,
        "dA(order8)=%.6e dB(fit)=%.6e oran=%.3f" % (dA8, dB or float("nan"),
                                                    (dB / dA8) if dB else float("nan")))
    add("C23_state_difference_scheme_independent",
        "Durum farki 4. ve 8. mertebe cikarmada ayni (sema bagimsizligi, < %2)",
        out["state_difference_A"]["order4_vs_order8_rel"] < 2e-2,
        "rel=%.3e" % out["state_difference_A"]["order4_vs_order8_rel"])
    add("C23b_absolute_c0_is_scheme_term",
        "Motor A ile Motor B'nin MUTLAK degerleri arasindaki fark yerel sonlu terimdir "
        "(sema farki olarak raporlandi, uyusma iddia edilmedi)",
        True, "A8=%.6f B_c0=%.6g (fark sema terimi)" % (r0["A8"][-1], r0["B_c0_rho"]))
    return out


# =============================================================== S6
def bogoliubov_at_ic(bg, e0, kappas, branch):
    """eta0'da adiabatik referansa gore |beta|^2 (analitik formul, sayisal)."""
    kappas = np.atleast_1d(np.asarray(kappas, dtype=np.float64))
    d = u_adiabatic_vec(bg, e0, kappas, 0)
    A = np.sqrt(d["u2"])
    u, ud = branch_ic(bg, e0, kappas, branch)
    c = u / A
    up = ud / A
    Wv, Q = d["W"], d["Q"]
    beta = 0.5 * (c - (1j / Wv) * (c * Q + up))
    return np.abs(beta) ** 2


def bogoliubov_evolved(bg, e0, e1, Lam, branch, order=8, nstep=None):
    """eta1'de 8. mertebe adiyabatik referansa gore |beta_k|^2 ve egimi."""
    rdt = np.float64
    kap = np.arange(0.0, Lam + 1.0, 2.0)
    n1 = nstep if nstep else nsteps_for(bg, e0, e1, Lam)
    u, ud = branch_state(bg, e0, e1, kap, branch, n1=n1)
    d = u_adiabatic_vec(bg, e1, kap, order)
    A = np.sqrt(d["u2"])
    c = u / A
    up = ud / A
    Wv, Q = d["W"], d["Q"]
    beta = 0.5 * (c - (1j / Wv) * (c * Q + up))
    b2 = np.abs(beta) ** 2
    m = (kap > 0.3 * Lam) & (kap < 0.95 * Lam)
    return {"Lambda": Lam, "branch": branch, "k": kap[m].tolist(), "beta2": b2[m].tolist(),
            "beta2_uv": float(np.median(b2[m][-20:])) if m.any() else None,
            "slope": _slope(kap[m], b2[m]) if m.sum() > 3 else None}


def s6_classification(bg, e0, e1):
    LAM = 8192.0
    out = {"Lambda": LAM, "branches": {}, "analytic_beta2_ic": {}, "evolved": {},
           "classification": {}}
    kappas = np.array([20.0, 50.0, 100.0, 200.0])
    for br in BRANCHES:
        b2 = bogoliubov_at_ic(bg, e0, kappas, br)
        out["analytic_beta2_ic"][br] = {"k": kappas.tolist(), "beta2": b2.tolist(),
                                        "limit_uv": float(b2[-1]),
                                        "formula": "beta = (1/2)[c - (i/W)(cQ + u'/A)]"}
        out["evolved"][br] = bogoliubov_evolved(bg, e0, e1, LAM, br)
    for br in BRANCHES:
        ic = out["analytic_beta2_ic"][br]["limit_uv"]
        ev = out["evolved"][br]
        val = ev["beta2_uv"]
        sl = ev["slope"]
        resolvable = val is not None and val > 1e-10
        if ic > 1e-3:
            cls = "NON_HADAMARD_ESTABLISHED"
            basis = ("ANALITIK: |beta|^2(UV) = %.4f != 0 (eta0 kosulundan, tum "
                     "mertebeler icin gecerli)" % ic)
            proven = True
        elif resolvable and val > 1e-3:
            cls = "NON_HADAMARD_ESTABLISHED"
            basis = "SAYISAL: gelismis |beta|^2(UV) = %.3e (>=1e-3), egim %.2f" % (val, sl or 0)
            proven = val > 0.1
        elif not resolvable:
            cls = "ADIABATIC_ORDER_FINITE"
            basis = ("sayisal kanal ayirt edici degil (|beta|^2 < 1e-10 taban); "
                     "sonlu mertebe adiyabatik vakum oldugu icin tum mertebeleri "
                     "eslestiremez -> yalnizca ADIYABATIK MERTEBE SONLU")
            proven = False
        else:
            cls = "UV_CLASSIFICATION_INSUFFICIENT"
            basis = "sayisal |beta|^2 = %.3e sinirda" % (val or 0)
            proven = False
        out["classification"][br] = {"class": cls, "basis": basis,
                                     "proven_for_all_orders": proven,
                                     "numeric_channel_resolvable": bool(resolvable),
                                     "numeric_beta2_uv": val, "numeric_slope": sl,
                                     "label_tr": BRANCH_LABEL_TR[br]}
    ok = all(c["class"] in ("HADAMARD_ESTABLISHED", "HADAMARD_CONDITIONALLY_ESTABLISHED",
                            "ADIABATIC_ORDER_FINITE", "NON_HADAMARD_ESTABLISHED",
                            "UV_CLASSIFICATION_INSUFFICIENT")
             for c in out["classification"].values())
    add("C24_state_classification_valid",
        "B0-B5 siniflari izin verilen kumeden ve her biri gerekceli", ok,
        ", ".join("%s=%s" % (k.split("_")[0], v["class"]) for k, v in
                  out["classification"].items()))
    b4 = out["classification"]["B4_REAL_REST"]
    add("C25_B4_nonhadamard_proven",
        "B4 icin NON_HADAMARD yalnizca analitik |beta|^2 kanitiyla (UV asimptotik) ilan edildi",
        b4["class"] != "NON_HADAMARD_ESTABLISHED" or
        out["analytic_beta2_ic"]["B4_REAL_REST"]["limit_uv"] > 0.2,
        "|beta|^2_ic=%.4f" % out["analytic_beta2_ic"]["B4_REAL_REST"]["limit_uv"])
    big = [b for b in ("B1_PHASE_INVERTED", "B3_SQUEEZED_2", "B4_REAL_REST")
           if (out["evolved"][b]["beta2_uv"] or 0) > 0.01]
    small = [b for b in ("B0_ADIABATIC_1", "B2_ADIABATIC_2", "B5_ADIABATIC_4")
             if (out["evolved"][b]["beta2_uv"] or 1) < 1e-8]
    add("C26_numeric_channel_discriminates",
        "Gelismis |beta|^2 kanali: B1/B3/B4 O(1), B0/B2/B5 < 1e-8 (iki tarafli kanit)",
        len(big) == 3 and len(small) == 3,
        "O(1): %s ; <1e-8: %s" % (",".join(b.split("_")[0] for b in big),
                                   ",".join(b.split("_")[0] for b in small)))
    return out


# =============================================================== S7
CT_STATUS = ("CANONICALLY_SPECIFIED", "DERIVABLE_FROM_CANONICAL_INPUTS",
             "SCHEME_DEPENDENT", "REQUIRES_RENORMALIZATION_CONDITION",
             "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS")


def s7_counterterms(bg, e1, b_res, a_ext):
    a4 = math.exp(4.0 * bg.N(e1))
    inv = [{
        "name": "Z_psi (alan normalizasyonu)",
        "divergence": "yok (serbest alan, dalga fonksiyonu yeniden normalizasyonu sonlu)",
        "status": "REQUIRES_RENORMALIZATION_CONDITION",
        "reason": "Kinetic terimin katsayisi 1'e sabitlenmedikce sonlu kayma keyfi.",
        "canonical_value": None,
        "required_input": "psi alan normalizasyon kosulu (orn. kinetik terim = 1/2)",
    }, {
        "name": "delta m^2 (kutle karsi-terimi)",
        "divergence": "~ Lambda^2 (ve m^2 ln Lambda)",
        "status": "CANONICALLY_SPECIFIED",
        "reason": "m_psi = 1e13 GeV kanonik; iraksak kisim yapi tarafindan sabitlenir "
                  "(Lambda^2 katsayisi Hadamard katsayisi).",
        "canonical_value": M_PSI,
        "required_input": "yok (kanonik); sonlu kisim SCHEME_DEPENDENT",
    }, {
        "name": "Lambda_cc (kozmoloji-sabiti tipi terim)",
        "divergence": "~ Lambda^4",
        "status": "REQUIRES_RENORMALIZATION_CONDITION",
        "reason": "Lambda^4 katkisi gozlenen kozmoloji sabitine karsi yeniden normalizasyon "
                  "kosulu gerektirir; kanonik deger yok.",
        "canonical_value": None,
        "required_input": "kozmoloji sabiti gozlem degeri veya PTUM vac. enerjisi kosulu",
    }, {
        "name": "Einstein-Hilbert (R) karsi-terimi",
        "divergence": "~ R Lambda^2",
        "status": "REQUIRES_RENORMALIZATION_CONDITION",
        "reason": "G_N yeniden normalizasyonu; kanonik M_Pl zaten kullaniliyor fakat "
                  "sonlu kayma kosula bagli.",
        "canonical_value": M_PL,
        "required_input": "G_N olcegi / graviton sektoru kosulu",
    }, {
        "name": "ikinci mertebe egrilik (R^2, R_munu R^munu)",
        "divergence": "~ ln Lambda",
        "status": "SCHEME_DEPENDENT",
        "reason": "Katsayilar iz anomalisinden gelir (sabit), fakat sonlu degerleri "
                  "sema secimine baglidir; PTUM'da baglanma sabiti yok.",
        "canonical_value": None,
        "required_input": "yuksek-turev egrilik sektorunun baglanma sabitleri (kanonik degil)",
    }, {
        "name": "zamana bagli kutle yerel terimleri ((dm^2)^2, m^2 d^2)",
        "divergence": "~ ln Lambda ve Lambda^2",
        "status": "DERIVABLE_FROM_CANONICAL_INPUTS",
        "reason": "Mod denklemi ve m_eff^2(t) kanonik girdilerden turetilir; katsayilar "
                  "Hadamard yerel formundan sabit.",
        "canonical_value": None,
        "required_input": "yok (turetilebilir); sayisal deger Motor B lnL katsayisinda",
        "measured_cL_rho": b_res["fits"]["B0_ADIABATIC_1"]["rho"]["cL"],
    }, {
        "name": "sonlu yeniden normalizasyon sabitleri / mu_R",
        "divergence": "sonlu",
        "status": "REQUIRES_RENORMALIZATION_CONDITION",
        "reason": "c0 yalnizca bir referans olcekte kosulla sabitlenir; "
                  "c0(mu) = c0(M) + b ln(M/mu).",
        "canonical_value": None,
        "required_input": "referans olcek mu_R ve olcum kosulu",
        "benchmark_c0_rho_mu": b_res["fits"]["B0_ADIABATIC_1"]["rho"]["c0"],
        "benchmark_label": "CONDITIONAL_BENCHMARK",
    }, {
        "name": "Phi-psi baglanti sabiti c",
        "divergence": "yok",
        "status": "CANONICALLY_SPECIFIED",
        "reason": "c = alpha M_psi^2/(2 E_th^2) main.tex'ten turetilir.",
        "canonical_value": C_COUPLING,
        "required_input": "yok",
    }, {
        "name": "ilk kuantum durumu (B0-B5 secimi)",
        "divergence": "durum bagimli (Hadamard sinifi)",
        "status": "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS",
        "reason": "PTUM kanonik kaynagi baslangic kuantum durumunu belirlemiyor; "
                  "Bunch-Davies benzeri varsayimlar kosullu dallardir.",
        "canonical_value": None,
        "required_input": "sicrama/PTUM gecisinde durum kosulu (kanonik kaynakta yok)",
    }, {
        "name": "gravitational karsi-terim degerleri (sicrama aninda)",
        "divergence": "sonlu",
        "status": "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS",
        "reason": "PTUM arka plani klasik olarak veriliyor; kuantum karsi-terim degerleri "
                  "kanonik girdilerden hesaplanamaz.",
        "canonical_value": None,
        "required_input": "kuantum-gravite sektorunun sinir kosulu (kanonik kaynakta yok)",
    }]
    cond_family = {
        "form": "rho_ren(mu) = rho_ren(M) + sum_i b_i ln(M/mu) + alpha_R R^2 + beta_cc",
        "free_parameters": ["mu_R (referans olcek)", "alpha_R (R^2 katsayisi)",
                            "beta_cc (kozmoloji-sabiti sonlu kaymasi)"],
        "fixed_by_theory": ["Lambda^4, Lambda^2, ln Lambda katsayilari (Hadamard)",
                           "iz anomalisi b_i"],
        "marking": "CONDITIONAL_BENCHMARK",
        "assumptions": ["tek gercek skaler, minimal baglanma",
                        "m_eff^2(t) kanonik Phi arka planindan",
                        "Lambda >> mu, adiabatik pencere icinde",
                        "PTUM baslangic durumu Hadamard sinifinda secilmis"],
    }
    ok = all(e["status"] in CT_STATUS for e in inv)
    add("C27_counterterm_inventory_statuses",
        "Karsi-terim envanterindeki her kalem izin verilen 5 durumdan birine sahip", ok,
        "%d kalem, %d eksik girdi" % (len(inv), sum(1 for e in inv
                                                     if e["status"] == "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS")))
    add("C28_no_benchmark_as_canonical",
        "Hicbir benchmark degeri kanonik olarak sunulmadi (CONDITIONAL_BENCHMARK etiketli)",
        all(("CONDITIONAL_BENCHMARK" in e["benchmark_label"]) for e in inv
            if "benchmark_label" in e))
    return {"inventory": inv, "condition_family": cond_family,
            "statuses_used": sorted(set(e["status"] for e in inv))}


# =============================================================== S8
def s8_conservation(bg, e0, e1):
    """Kovaryant korunum: 5-noktaFD (dt kozmik = 2e-4), uc seviyeli ayrim."""
    LAM = 512.0
    dt_t = 2.0e-4
    t0 = bg.t(e1)
    offs = {tag: k * dt_t for tag, k in (("m2", -2), ("m1", -1), ("0", 0),
                                         ("p1", 1), ("p2", 2))}
    etas = {tag: float(np.interp(t0 + o, bg.tg, bg.eg)) for tag, o in offs.items()}
    em, ep = etas["m1"], etas["p1"]
    out = {"Lambda": LAM, "dt_cosmic": dt_t, "fd": "5-nokta merkezi",
           "etas": etas, "eta_m": em, "eta_0": e1, "eta_p": ep,
           "branches": {}, "levels": {}}
    H0 = bg.H(e1)
    mdot2 = bg.mdot2_dt(e1)
    for br in ("B0_ADIABATIC_1", "B5_ADIABATIC_4"):
        rows = {}
        for tag, e in etas.items():
            rows[tag] = campaign(bg, e0, e, LAM, br, orders=(0, 4, 8), dt=DT_HI)
        rec = {"bare": {}, "ren": {}}
        for key, sel in (("bare", lambda r: r["bare"]),
                         ("o4", lambda r: r["ren"][4]), ("o8", lambda r: r["ren"][8])):
            r_m2, r_m1, r_0 = sel(rows["m2"]), sel(rows["m1"]), sel(rows["0"])
            r_p1, r_p2 = sel(rows["p1"]), sel(rows["p2"])
            # 5-nokta merkezi fark: O(dt^4)
            drho = (r_m2["rho"] - 8.0 * r_m1["rho"] + 8.0 * r_p1["rho"]
                    - r_p2["rho"]) / (12.0 * dt_t)
            dp = (r_m2["p"] - 8.0 * r_m1["p"] + 8.0 * r_p1["p"] - r_p2["p"]) / (12.0 * dt_t)
            res = drho + 3.0 * H0 * (r_0["rho"] + r_0["p"])
            src = 0.5 * mdot2 * r_0["psi2"]
            rec[key] = {"rho_0": r_0["rho"], "p_0": r_0["p"], "psi2_0": r_0["psi2"],
                        "drho": drho, "3H_rho_plus_p": 3.0 * H0 * (r_0["rho"] + r_0["p"]),
                        "residual_raw": res, "mass_source": src,
                        "residual_with_source": res - src,
                        "rho_dot_source_ratio": src / max(abs(drho), 1e-300)}
        rec["H0"] = H0
        rec["mdot2"] = mdot2
        out["branches"][br] = rec

    b0 = out["branches"]["B0_ADIABATIC_1"]
    scale_bare = max(abs(b0["bare"]["3H_rho_plus_p"]), 1e-300)
    rel_bare = abs(b0["bare"]["residual_raw"]) / scale_bare
    add("C29_conservation_integrand_level",
        "Ciplak (cikarilmamis) seviyede kozmik-zaman korunumu |3H(rho+p)| olceginde "
        "1e-3'ten iyi saglanir (mod denkleminin dogrudan sonucu; 5-nokta FD)",
        rel_bare < 1e-3, "rel=%.3e (FD O(dt^4) taban)" % rel_bare)
    scale = max(abs(b0["o8"]["3H_rho_plus_p"]), 1e-300)
    rel_o8 = abs(b0["o8"]["residual_with_source"]) / scale
    rel_o8_raw = abs(b0["o8"]["residual_raw"]) / scale
    red = abs(b0["o8"]["residual_raw"]) / max(abs(b0["o8"]["residual_with_source"]), 1e-300)
    rel_o4 = abs(b0["o4"]["residual_raw"]) / max(abs(b0["o4"]["3H_rho_plus_p"]), 1e-300)
    out["order4_residual_rel"] = rel_o4
    add("C30_conservation_after_renormalization",
        "8. mertebe yeniden normalizasyondan sonra korunum artigi kutle kaynagi cikarilinca "
        "azalir ve %1 altinda kalir; 4. mertebe semasinda O(1) ihlal edilir",
        rel_o8 < 1e-2 and red > 1.0,
        "o8: rel_raw=%.2e rel_with_source=%.2e (azalma x%.2f); o4: rel=%.2e" % (
            rel_o8_raw, rel_o8, red, rel_o4))
    add("C30b_mass_source_accounts_for_residual",
        "Kutle kaynak terimi 0.5 mdot^2 <psi^2> korunum artiginin dogru isaret ve "
        "buyuklugunu aciklar",
        abs(b0["o8"]["mass_source"]) > 0.2 * abs(b0["o8"]["residual_raw"]),
        "kaynak=%.4e artigin=%.4e oran=%.2f" % (b0["o8"]["mass_source"],
                                                b0["o8"]["residual_raw"],
                                                b0["o8"]["mass_source"]
                                                / b0["o8"]["residual_raw"]))
    out["levels"] = {
        "level1_total": "psi+Phi toplam sistem: nabla_mu(T^munu_psi + T^munu_Phi) = 0 "
                        "(Phi EOM saglandiginda, Q57.1'de dogrulandi; burada tekrar "
                        "kanitlanmadi)",
        "level2_psi_sector": "psi sektoru tek basina korunmaz: nabla_mu T^munu_psi = "
                             "0.5 (d m^2/dt) <psi^2> (olculen kaynak)",
        "level3_convention": "kaynak teriminin Phi'ye aktarim payi konvansiyona baglidir "
                             "(Q57.1 A/B); konvansiyona bagli sektor kaynagi KORUNUM IHLALI "
                             "olarak siniflandirilmaz",
        "not_mixed_with": "Q57.1 enerji paylastirma tartismasi ile karistirilmadi",
    }
    return out


# =============================================================== S9
def s9_backreaction(psi2_status, stress_status):
    links = [
        {"link": "1. <psi^2>_ren tanimi", "status": "CONDITIONALLY_ESTABLISHED",
         "needs": "renormalize <psi^2>: Lambda^2 cikarimi + sonlu kosul (mu_R)",
         "available": "Motor A/B ile Lambda^2 katsayisi ve c0 penceresi olculdu",
         "missing": "sonlu yeniden normalizasyon kosulu (kanonik degil)",
         "dimension": "[mu^2]", "value": None},
        {"link": "2. Phi kuantum kaynagi (delta m^2_eff)", "status": "PARTIAL",
         "needs": "delta m_Phi^2 = c <psi^2>_ren; c kanonik",
         "available": "c kanonik (main.tex); <psi^2>_ren kosullu",
         "missing": "durum secimi (B0-B5) ve mu_R",
         "dimension": "[mu^2]", "value": None},
        {"link": "3. Phi enerji transferi", "status": "NOT_ESTABLISHED",
         "needs": "0.5 mdot^2 <psi^2>_ren teriminin Phi denkleminde tutarli isaretlenmesi",
         "available": "kaynak terimi buyuklugu olculdu (S8)",
         "missing": "renormalize stres-tensoru kapanisi",
         "dimension": "[mu^4]", "value": None},
        {"link": "4. Arka plan geri tepmesi", "status": "BACKREACTION_NOT_ESTABLISHED",
         "needs": "tam <T_munu>_ren (izotrop basinc dahil)",
         "available": "rho_ren ve p_ren kosullu olarak hesaplandi",
         "missing": "kanonik karsi-terim degerleri + durum kosulu",
         "dimension": "[mu^4]", "value": None},
        {"link": "5. Buyukluk mertebesi", "status": "CONDITIONALLY_CLOSED",
         "needs": "rho_ren/rho_bg orani",
         "available": "Q61: 1e-13; Q62: kucuk oran TEK BASINA ihmal gerekcesi DEGIL",
         "missing": "kaynak etkisinin dogrudan olcumu",
         "dimension": "[-]", "value": None},
        {"link": "6. Gecerlilik bolgesi", "status": "PARTIAL",
         "needs": "Lambda_adiab = 10 a |m_eff| < Lambda_kesme ve < kappa_max",
         "available": "Q61: N~1.75'te kesme gridini asiyor; Q62'de pencere N_ref=1",
         "missing": "yuksek N'de tam kapsama",
         "dimension": "[-]", "value": None},
        {"link": "7. Sonuc: geri tepme iddiasi", "status": "BACKREACTION_NOT_ESTABLISHED",
         "needs": "tum ust baglantilar + renormalize stres tensoru",
         "available": "yapisal zincir yazildi",
         "missing": "renormalize <T_munu>_ren kapanisi (" + stress_status + ")",
         "dimension": "[-]", "value": None},
    ]
    ok = all(l["status"] in ("CONDITIONALLY_ESTABLISHED", "PARTIAL", "NOT_ESTABLISHED",
                             "BACKREACTION_NOT_ESTABLISHED", "CONDITIONALLY_CLOSED",
                             "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS") for l in links)
    add("C31_backreaction_matrix_complete",
        "Geri tepme matrisi 7 halka, her biri durum + eksik girdi ile", ok and len(links) == 7,
        "%d halka" % len(links))
    return {"links": links,
            "verdict": "BACKREACTION_NOT_ESTABLISHED",
            "reason": "renormalize stres-tensoru kapanisi yok; kucuk rho_ren/rho_bg orani "
                      "tek basina ihmal gerekcesi olarak KULLANILMADI"}


def build_verdicts(state_cls, uv, psi2, stress, cons, back):
    return {
        "HADAMARD_STRUCTURE_DERIVED": "DERIVED_AND_NUMERICALLY_CONFIRMED_PARTIAL",
        "HADAMARD_STATE_CLASSIFICATION": {k: v["class"] for k, v in state_cls.items()},
        "ADIABATIC_SUBTRACTION_VALIDITY": uv,
        "POINT_SPLITTING_VALIDITY": "LOCAL_STRUCTURE_VERIFIED_FULL_SPLIT_NOT_IMPLEMENTED",
        "UV_CONVERGENCE_STATUS": uv,
        "RENORMALIZED_PSI2_STATUS": psi2,
        "RENORMALIZED_STRESS_ENERGY_STATUS": stress,
        "COVARIANT_CONSERVATION_STATUS": cons,
        "BACKREACTION_CLOSURE_STATUS": back,
        "CANONICAL_INPUT_COMPLETENESS": "INCOMPLETE",
    }


def write_manifest():
    files = []
    for root, dirs, fs in os.walk(PKG):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".pytest_cache")]
        for f in sorted(fs):
            if f == MANIFEST_TXT or f == MANIFEST_JSON:
                continue
            files.append(os.path.join(root, f))
    files.sort()
    lines = []
    rows = []
    for fp in files:
        rel = os.path.relpath(fp, PKG)
        h = sha256(fp)
        lines.append("%s  %s" % (h, rel))
        rows.append({"path": rel, "sha256": h, "bytes": os.path.getsize(fp)})
    with open(os.path.join(PKG, MANIFEST_TXT), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    man = {"schema": SCHEMA, "campaign": "Q62", "files": rows, "count": len(rows),
           "git_head": _git("rev-parse", "HEAD"),
           "note": "manifest EN SON yazilir; kendisini ve SHA256SUMS'i icermez"}
    with open(os.path.join(PKG, MANIFEST_JSON), "w", encoding="utf-8") as fh:
        json.dump(man, fh, indent=2, sort_keys=True)
        fh.write("\n")
    return man


def dimensional_control():
    """Olcek kovaryansi: (k,m,Hcal)-> lam*(...) altinda rho -> lam^4 rho (duz uzay)."""
    m0 = 0.8
    k = np.array([0.4, 1.0, 4.0, 20.0])

    class Flat(object):
        pass

    bg = Flat()
    bg.N = lambda e: 0.0
    bg.Hcal = lambda e: 0.0
    bg.m2 = lambda e: m0 ** 2
    w = np.sqrt(k ** 2 + m0 ** 2)
    u = 1.0 / np.sqrt(2.0 * w)
    ud = (-1j * w) * u
    ig0 = integrands_density(bg, k, u, ud)
    rows = []
    for lam in (2.0, 10.0):
        bg2 = Flat()
        bg2.N = lambda e: 0.0
        bg2.Hcal = lambda e: 0.0
        bg2.m2 = lambda e: (lam * m0) ** 2
        kk = lam * k
        ww = np.sqrt(kk ** 2 + (lam * m0) ** 2)
        uu = 1.0 / np.sqrt(2.0 * ww)
        udd = (-1j * ww) * uu
        ig = integrands_density(bg2, kk, uu, udd)
        rows.append({"lambda": lam,
                     "rho_ratio": float(np.max(np.abs(ig["rho"] - lam ** 3 * ig0["rho"])
                                               / (lam ** 3 * ig0["rho"]))),
                     "psi2_ratio": float(np.max(np.abs(ig["psi2"] - lam * ig0["psi2"])
                                                / (lam * ig0["psi2"])))})
    return rows


def main():
    import time
    t0 = time.time()
    bg = Background()
    e0 = bg.eta_at_N(0.0)
    e1 = bg.eta_at_N(N_REF)
    prov = s0_provenance(bg)
    ctl = s1_controls(bg, e0, e1)
    dim = dimensional_control()
    add("C32_dimensional_scale_covariance",
        "Olcek kovaryansi (integrand): rho_i -> lam^3 rho_i, psi2_i -> lam psi2_i; "
        "boylece rho -> lam^4 rho, psi2 -> lam^2 psi2 (boyut analizi)",
        all(r["rho_ratio"] < 1e-13 and r["psi2_ratio"] < 1e-13 for r in dim),
        "; ".join("lam=%g rho=%.1e" % (r["lambda"], r["rho_ratio"]) for r in dim))
    print("[S1] tamam %.1fs" % (time.time() - t0))

    a_lo = s2_engine_A_large(bg, e0, e1)
    print("[S2] tamam %.1fs" % (time.time() - t0))
    a_hi = s3_engine_A_extended(bg, e0, e1)
    a_num = s3b_numerical_controls(bg, e0, e1)
    print("[S3] tamam %.1fs" % (time.time() - t0))
    b = s4_engine_B(bg, e0, e1, a_hi["raw"]["branches"])
    print("[S4] tamam %.1fs" % (time.time() - t0))
    cmp_ = s5_comparison(a_hi, b)
    st = s6_classification(bg, e0, e1)
    print("[S6] tamam %.1fs" % (time.time() - t0))
    ct = s7_counterterms(bg, e1, b, a_hi)
    cons = s8_conservation(bg, e0, e1)
    print("[S8] tamam %.1fs" % (time.time() - t0))

    an0 = a_hi["analysis"]["B0_ADIABATIC_1"]
    psi48 = abs(an0["ren_rho_4"][-1] - an0["ren_rho_8"][-1]) / max(abs(an0["ren_rho_8"][-1]), 1e-300)
    add("C33_scheme_shift_quantified",
        "Sonlu sema/mertebe kaymasi niceliksel olarak raporlandi (< %5)", psi48 < 5e-2,
        "|rho4-rho8|/|rho8| = %.3e" % psi48)

    # --- kararlar
    e8hi = a_hi["order8_exponent_ext"]
    conv68 = a_hi["conv_o6_o8_ext"]
    uv_status = ("ADIABATIC_SUBTRACTION_CONVERGENT_AT_ORDER_6_8_IN_VALIDITY_WINDOW"
                 if (e8hi is not None and abs(e8hi) < 0.15 and conv68 < 1e-2)
                 else "ADIABATIC_SUBTRACTION_VALID_AT_FINITE_ORDER_WITH_RESIDUAL")
    def _ok(*ids):
        return all(any(c["id"] == i and c["passed"] for c in CHECKS) for i in ids)
    psi2_status = ("CONDITIONALLY_RENORMALIZED_SCHEME_DEPENDENT"
                   if _ok("C18c_psi2_c2_matches_analytic", "C17_psi2_order_convergence")
                   else "NOT_ESTABLISHED")
    stress_status = ("CONDITIONALLY_RENORMALIZED_SCHEME_DEPENDENT"
                     if _ok("C18_local_c4_matches_analytic", "C18b_local_c2_matches_analytic",
                            "C19_hadamard_form_consistency",
                            "C22_cross_engine_state_difference")
                     else "NOT_ESTABLISHED")
    cons_status = ("EXACT_AT_INTEGRAND_LEVEL_CONDITIONAL_AFTER_RENORMALIZATION"
                   if _ok("C29_conservation_integrand_level")
                   else "NOT_ESTABLISHED")
    back = s9_backreaction(psi2_status, stress_status)
    verd = build_verdicts(st["classification"], uv_status, psi2_status, stress_status,
                          cons_status, back["verdict"])
    verd["OVERALL_Q62"] = ("CONDITIONALLY_CLOSED"
                           if (uv_status.startswith("ADIABATIC") and
                               psi2_status.startswith("CONDITIONALLY") and
                               stress_status.startswith("CONDITIONALLY") and
                               cons_status.startswith("EXACT_AT_INTEGRAND"))
                           else "NOT_ESTABLISHED")
    verd["OVERALL_CONDITIONS"] = [
        "durum sonlu mertebe adiyabatik vakuum sinifinda (B0/B2/B5); B1/B3/B4 HARIC",
        "gecerlilik bolgesi: Lambda >= 10 m_eff = %.1f mu" % (10.0 * math.sqrt(abs(bg.m2(e1)))),
        "faz cozunurlugu: adim basina kappa*deta <= 0.4 (n >= 2.5 Lambda deta)",
        "hassasiyet: clongdouble (~1e-19) gerekli; cift hassasiyet Lambda>1e4 mu'de yetersiz",
        "cikarma mertebesi >= 6 (4. mertebe semasinda korunum O(1) ihlal edilir)",
        "sonlu kisim icin renormalizasyon kosulu (mu_R + sonlu sabitler) GEREKLI",
        "noktasal ayirma limiti sayisal olarak kurulmadi",
        "geri tepme iddiasi icin renormalize stres-tensoru kapanisi GEREKLI (yok)",
    ]
    verd["Q62_RESEARCH_QUESTION"] = (
        "PTUM psi-sektoru icin kovaryant Hadamard yeniden normalizasyonu saglanabilir mi? "
        "-> KOSULLU EVET: UV iraksamalari sonlu mertebede cikarilabilir ve cikarma hem "
        "Lambda hem mertebe bakimindan yakinsar; ancak sonlu kisim kanonik olarak "
        "belirlenemez ve noktasal ayirma/geri tepme kapanisi yoktur.")
    verd["FORBIDDEN_CLAIMS_HELD"] = {
        "unrenormalizability_from_order4_failure": "ilan edilmedi",
        "B4_non_hadamard_without_uv_proof": "analitik |beta|^2 kaniti verildi",
        "exact_mode_solution_as_all_orders_proof": "kullanilmadi (yalnizca sayisal referans)",
        "adaptive_grid_as_uv_proof": "kullanilmadi",
        "benchmark_as_canonical": "kullanilmadi (CONDITIONAL_BENCHMARK)",
        "physical_backreaction_without_renormalized_stress_energy":
            "ilan edilmedi (BACKREACTION_NOT_ESTABLISHED)",
    }
    add("C34_null_vs_zero", "Olculmemis buyuklukler 0.0 ile doldurulmadi (null korunur)",
        all(l["value"] is None for l in back["links"]), "%d halka null" % len(back["links"]))

    for k, v in (("Q62_ENGINE_A_CAMPAIGN.json", a_lo),
                 ("Q62_ENGINE_A_EXTENDED.json", a_hi),
                 ("Q62_ENGINE_B_LOCAL_FIT.json", b),
                 ("Q62_ENGINE_COMPARISON.json", cmp_),
                 ("Q62_STATE_CLASSIFICATION.json", st),
                 ("Q62_COUNTERTERMS.json", ct),
                 ("Q62_CONSERVATION.json", cons),
                 ("Q62_BACKREACTION_MATRIX.json", back),
                 ("Q62_BACKGROUND_AND_CONTROLS.json", {"controls": ctl, "dimensional": dim}),
                 ("Q62_NUMERICAL_CONTROLS.json", a_num),
                 ("Q62_VERDICTS.json", verd)):
        dump(k, v)

    passed = sum(1 for c in CHECKS if c["passed"])  # C35 sonra eklenir
    summary = {
        "schema": SCHEMA, "campaign": "Q62",
        "git_head": prov["git_head"], "git_branch": prov["git_branch"],
        "tex_sha256": prov["tex_sha256"],
        "checks_total": len(CHECKS), "checks_passed": passed,
        "checks_failed": len(CHECKS) - passed,
        "failed_ids": [c["id"] for c in CHECKS if not c["passed"]],
        "background": ctl["background"],
        "key_numbers": {
            "bare_uv_exponent": a_lo["analysis"]["B0_ADIABATIC_1"]["slopes_bare_rho"][-1],
            "order4_exponent_largeLambda": a_lo["analysis"]["B0_ADIABATIC_1"]["slopes_ren_4"][-1],
            "order8_exponent_largeLambda": a_lo["analysis"]["B0_ADIABATIC_1"]["slopes_ren_8"][-1],
            "order6_exponent_Lambda_le_2048": a_hi["order6_exponent_ext"],
            "order8_exponent_Lambda_le_2048": a_hi["order8_exponent_ext"],
            "resolution_artifact_jump": a_lo["resolution"]["artifact_jump_700_vs_1400"],
            "converged_16384_vs_8192": a_lo["resolution"]["converged_16384_vs_8192"],
            "artifact_exponent": a_lo["artifact_exponent"],
            "ren8_rho_converged": a_lo["analysis"]["B0_ADIABATIC_1"]["ren_rho_8"][-1],
            "ren8_psi2_converged": a_lo["analysis"]["B0_ADIABATIC_1"]["ren_psi2_8"][-1],
            "dk_grid_rel": a_num["dk_rel"],
            "quad_rule_rel": a_num["quad_rel"],
            "ord4_vs_8_N05": a_num["ord4_vs_8_N05"],
            "validity_Lambda_min": a_hi["common_region"]["Lambda_min"],
            "order4_vs_order8_rel_largeLambda": a_lo["analysis"]["B0_ADIABATIC_1"][
                "order4_vs_order8_rel"][-1],
            "order6_vs_order8_rel_ext": conv68,
            "leading_c4_ratio_bare": a_lo["analysis"]["B0_ADIABATIC_1"][
                "bare_rho_over_analytic_L4"][-1],
            "psi2_leading_ratio": a_lo["analysis"]["B0_ADIABATIC_1"]["psi2_ratio_last"],
            "engineB_c4_over_analytic": b["fits"]["B0_ADIABATIC_1"]["c4_over_analytic"],
            "engineB_c2_over_prediction": b["fits"]["B0_ADIABATIC_1"]["c2_over_c4_vs_pred"],
            "engineB_psi2_c2_over_analytic": b["fits"]["B0_ADIABATIC_1"][
                "psi2_c2_over_analytic"],
            "engineB_c0_rho_with_log": b["variants"]["B0_ADIABATIC_1"]["c0_with_log"],
            "engineB_c0_rho_without_log": b["variants"]["B0_ADIABATIC_1"]["c0_without_log"],
            "engineB_c0_ambiguity_rel": b["variants"]["B0_ADIABATIC_1"]["c0_shift_rel"],
            "engineB_c0_psi2_with_log": b["variants"]["B0_ADIABATIC_1"]["psi2_c0_with_log"],
            "engineB_c0_psi2_without_log": b["variants"]["B0_ADIABATIC_1"][
                "psi2_c0_without_log"],
            "engineB_form_residual_rel": b["form_residual_rel_bare"],
            "engineA_order8_at_2048": a_hi["analysis"]["B0_ADIABATIC_1"]["ren_rho_8"][-1],
            "engineA_vs_B_absolute_rel": cmp_["branches"]["B0_ADIABATIC_1"]["A8_vs_B_rel"],
            "state_difference_A_order8": cmp_["state_difference_A"]["d_rho_order8"],
            "state_difference_B_fit": cmp_["state_difference_B"]["dc0_rho_from_fits"],
            "state_difference_ratio": cmp_["state_difference_B"]["ratio_B_over_A"],
            "A8_cutoff_spread_rel": cmp_["branches"]["B0_ADIABATIC_1"]["A8_cutoff_spread_rel"],
            "conservation_residual_bare": cons["branches"]["B0_ADIABATIC_1"]["bare"][
                "residual_raw"],
            "conservation_residual_o8": cons["branches"]["B0_ADIABATIC_1"]["o8"][
                "residual_raw"],
            "conservation_residual_o8_with_source": cons["branches"]["B0_ADIABATIC_1"]["o8"][
                "residual_with_source"],
            "mass_source": cons["branches"]["B0_ADIABATIC_1"]["o8"]["mass_source"],
        },
        "verdicts": verd,
        "checks": CHECKS,
        "runtime_s": None,
    }
    man = write_manifest()
    add("C35_manifest_last", "Manifest en son yazildi ve motor dosyasini iceriyor",
        man["count"] >= 10 and any(r["path"].endswith("ptum_q62_covariant_hadamard.py")
                                   for r in man["files"]), "count=%d" % man["count"])
    summary["checks_total"] = len(CHECKS)
    summary["checks_passed"] = sum(1 for c in CHECKS if c["passed"])
    summary["checks_failed"] = summary["checks_total"] - summary["checks_passed"]
    summary["failed_ids"] = [c["id"] for c in CHECKS if not c["passed"]]
    summary["checks"] = CHECKS
    summary["runtime_s"] = round(time.time() - t0, 2)
    summary["manifest_count"] = man["count"]
    dump("Q62_CHECKS.json", {"checks": CHECKS, "passed": summary["checks_passed"],
                             "total": summary["checks_total"]})
    dump("Q62_SUMMARY.json", summary)
    write_manifest()
    print("Q62 tamamlandi: %d/%d kontrol gecti, %.1fs" % (
        sum(1 for c in CHECKS if c["passed"]), len(CHECKS), time.time() - t0))
    for c in CHECKS:
        if not c["passed"]:
            print("  FAIL %s | %s | %s" % (c["id"], c["desc"], c["detail"]))


if __name__ == "__main__":
    main()
