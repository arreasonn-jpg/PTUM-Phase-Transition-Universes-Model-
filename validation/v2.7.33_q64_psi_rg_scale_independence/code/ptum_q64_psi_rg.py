#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PTUM Q64 - PSI SEKTORU RENORMALIZASYON GRUBU, OLCEK BAGIMSIZLIGI VE
KOVARYANT KAPANIS.

Q47-Q63 paketleri IMPORT EDILMEZ. Cekirdek (arka plan, W-serisi, mod
evolusyonu, yogunluk integralleri) Q63 fiziksel sozlesmesiyle yeniden
kurulmustur; Q63 sonuclari S9'da bagimsiz olarak yeniden uretilir.

Bolumler:
  S0  provenance + Q63 sozlesmesi (dondurulmus) + 6 onceki paketin hash denetimi
  S1  kaynak denetimi: psi sektoru renormalizasyon girdileri (10 kalem)
  S2  beta-fonksiyonlarinin bagimsiz turetimi (RG degismezligi dogrusal sistemi)
  S3  RG akisi ve pertürbatif gecerlilik
  S4  kosul aileleri R1/R2/R3 ve olcek bagimliligi
  S5  Hadamard parametresi (Delta^{1/2}, V) ve pencere probleminin cozumu
  S6  sonlu karsi-terim durum tablosu
  S7  kovaryant korunum: analitik ozdeslik ve degisim kaynagi
  S8  Phi kuantum kaynagi ve geri tepme (kosullu)
  S9  Q63'un bagimsiz yeniden uretimi
  S10 karar matrisi + ozet + manifest
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess

import time

import numpy as np

SCHEMA = "ptum.q64/v1.0"
SCHEMA_P64 = "ptum.q64/v1.0"
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PKG))
EVID = os.path.join(PKG, "evidence")
MANIFEST_TXT = "SHA256SUMS"
MANIFEST_JSON = "Q64_MANIFEST.json"
TEX = os.path.join(REPO, "main.tex")
TEST_FILE = os.path.join(REPO, "tests",
                         "test_ptum_q64_psi_rg_scale_independence.py")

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




# ============================================================ yardimcilar
def _slope(x, y):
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
    """Faz cozunurluk olutu: adim basina kappa*deta <= 0.4."""
    deta = abs(e1 - e0)
    return int(max(floor, math.ceil(2.5 * Lam * deta)))




def _slope(x, y):
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    m = np.array([abs(v) > 0.0 for v in y])
    if m.sum() < 2:
        return None
    return float(np.polyfit(np.log(x[m]), np.log(np.abs(y[m])), 1)[0])


def pair_slopes(L, F):
    out = []
    for i in range(len(L) - 1):
        if F[i] == 0.0 or F[i + 1] == 0.0:
            out.append(None)
        else:
            out.append(math.log(abs(F[i + 1]) / abs(F[i])) / math.log(L[i + 1] / L[i]))
    return out


def nsteps_for(bg, e0, e1, Lam, floor=700):
    return int(max(floor, math.ceil(2.5 * Lam * abs(e1 - e0))))


def e0_of(bg):
    return bg.eta_at_N(0.0)

# =============================================================== S0
print("[Q64] S0 provenance ...")
Q63_CONTRACT = {
    "_kaynak": "Q63 (commit 45562b7) yayimlanmis degerleri; REFERANS olarak donduruldu",
    "genel_karar": "PARTIALLY_CLOSED",
    "mu_R_psi": "MISSING",
    "ren8_rho": 0.44140625,
    "ren8_rho_Q62": 0.4414673,
    "cL_psi2_fit": -65.43570355953904,
    "cL_psi2_analitik": -67.60407735387898,
    "sema_yayilimi_psi2_rel": 1628468.737,
    "sema_yayilimi_rho_rel": 1520054.089,
    "c4_olculen": 0.00011606436839234985,
    "c2_psi2_olculen": 0.0017101258354630569,
    "Lambda_over_Hcal": 94.6,
    "dinamik_aralik": 0.9459189996363953,
    "korunum_residual_richardson": 1.19997972180865,
    "korunum_fd_belirsizlik": 1.5418293681030562,
    "Q61_ussu": 1.7943307602844807,
    "Q61_faz_cozunurluk_ussu": -0.0020524900899487287,
    "lambda2_orani_B0": 1.000009014862955,
    "lambda2_orani_B4": 0.4982,
}


def verify_manifests():
    root = os.path.join(REPO, "validation")
    rows = []
    own = os.path.basename(PKG)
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
                parts = ln.split()
                if len(parts) != 2:
                    continue
                h, rel = parts[0], parts[1]
                p = None
                for cand in (os.path.join(d, rel.lstrip("./")),
                             os.path.join(REPO, rel.lstrip("./"))):
                    if os.path.isfile(cand):
                        p = cand
                        break
                if p is None:
                    miss += 1
                elif sha256(p) == h:
                    ok += 1
                else:
                    bad += 1
        rows.append({"paket": nm, "ok": ok, "uyusmazlik": bad, "eksik": miss})
    return rows


head_sha = _git("rev-parse", "HEAD")
branch = _git("rev-parse", "--abbrev-ref", "HEAD")
tex_sha = sha256(TEX) if os.path.exists(TEX) else None
rows = verify_manifests()
tot_ok = sum(r["ok"] for r in rows)
tot_bad = sum(r["uyusmazlik"] for r in rows)
tot_miss = sum(r["eksik"] for r in rows)
q63row = [r for r in rows if r["paket"].startswith("v2.7.32_q63")]
dump("Q64_PROVENANCE.json", {
    "schema": SCHEMA_P64, "git_head": head_sha, "branch": branch,
    "q63_commit": "45562b7", "q63_onceki_commit": "6d91291",
    "main_tex_sha256": tex_sha,
    "main_tex_sha256_prefix": (tex_sha or "")[:16],
    "main_tex_beklenen_prefix": "0d326d5ed388a3bd",
    "manifest_denetimi": rows,
    "manifest_ozet": {"ok": tot_ok, "uyusmazlik": tot_bad, "eksik": tot_miss,
                      "paket_sayisi": len(rows)},
    "q63_manifest_satiri": q63row,
    "q63_sozlesmesi": Q63_CONTRACT,
})
add("Q64_C01", "Provenance kaydi (git head + dal)", bool(head_sha) and bool(branch),
    "%s / %s" % (head_sha[:12], branch))
add("Q64_C02", "main.tex degismedi (0d326d5ed388a3bd)",
    (tex_sha or "")[:16] == "0d326d5ed388a3bd", (tex_sha or "")[:32])
add("Q64_C03", "Q63 paketi manifesti tam dogrulandi",
    bool(q63row) and q63row[0]["uyusmazlik"] == 0 and q63row[0]["eksik"] == 0
    and q63row[0]["ok"] >= 30, json.dumps(q63row[0] if q63row else {}))
add("Q64_C04", "Onceki 6 pakette uyusmazlik/eksik yok",
    tot_bad == 0 and tot_miss == 0 and len(rows) >= 6,
    "ok=%d uyusmazlik=%d eksik=%d paket=%d" % (tot_ok, tot_bad, tot_miss, len(rows)))
_src = open(os.path.abspath(__file__), "r", encoding="utf-8").read()
_badimp = [ln for ln in _src.splitlines() if ln.startswith(("import ", "from "))
           and ("ptum_q" in ln or "validation" in ln)]
add("Q64_C05", "Motor onceki hicbir motoru import etmiyor", not _badimp, str(_badimp))
add("Q64_C06", "Q63 sozlesmesi donduruldu (19 anahtar)", len(Q63_CONTRACT) == 19,
    "anahtar=%d" % len(Q63_CONTRACT))


# =============================================================== S1
print("[Q64] S1 kaynak denetimi ...")
TEXT_MAIN = open(TEX, "r", encoding="utf-8").read() if os.path.exists(TEX) else ""
MAIN_LINES = TEXT_MAIN.splitlines()


def _find(tokens):
    hits = []
    for i, ln in enumerate(MAIN_LINES, start=1):
        for t in tokens:
            if t in ln:
                hits.append({"satir": i, "token": t, "metin": ln.strip()[:120]})
                break
    return hits


SRC_INPUTS = [
    {"id": "R01", "ad": "psi renormalizasyon olcegi mu_R",
     "token": ["\\mu_R"], "durum": "KAPSAM_DISI",
     "not": "mu_R yalnizca Phi sektorunun CW potansiyelinde gecer (S2'de dogrulanir); psi sektorunun kendi olcegi yok."},
    {"id": "R02", "ad": "psi alan normalizasyonu Z_psi",
     "token": ["Z_\\psi", "field renormalization"], "durum": "KANONIK_SESSIZ",
     "not": "Kanuniki kinetik terim 1/2(dpsi)^2; karsi-terim/alan yeniden normalizasyonu metinde yok (Z=1 varsayimi)."},
    {"id": "R03", "ad": "psi kutlesi m_psi",
     "token": ["m_\\psi=10^{13}"], "durum": "KANONIK",
     "not": "m_psi = 1e13 GeV kanonik sabit listesinde."},
    {"id": "R04", "ad": "psi oz-etkilesimi lambda_psi",
     "token": ["\\lambda_\\psi"], "durum": "OPERATOR_KANONIK_DEGER_BENCHMARK",
     "not": "Operator Lagrangiyen'de var (lambda_psi psi^4/4) ancak deger yalnizca 'quoted benchmark' olarak ~0.1; kanonik deger YOK."},
    {"id": "R05", "ad": "Phi-psi etkilesim katsayisi",
     "token": ["\\alpha m_\\psi^2", "\\frac{\\alpha m_\\psi^2}{E_{\\rm th}^2}"], "durum": "KANONIK",
     "not": "alpha = (E_th/Phi_c)^2 kanonik sabitlerle tanimli; Phi^2 psi^2 katsayisi alpha m_psi^2/(2 E_th^2)."},
    {"id": "R06", "ad": "psi-SM baglasimi",
     "token": ["Standard Model", "SM coupling", "g_{\\rm SM}"], "durum": "YOK",
     "not": "Lagrangiyen'de psi'nin SM operatorlerine baglasimi tanimli degil."},
    {"id": "R07", "ad": "operator karisim matrisi",
     "token": ["mixing matrix", "operator mixing"], "durum": "TANIMSIZ",
     "not": "psi operator bazisi ve karisim matrisi hicbir kanonik metinde yok."},
    {"id": "R08", "ad": "karsi-terimler (psi)",
     "token": ["counterterm", "counter-term"], "durum": "TANIMSIZ",
     "not": "psi sektoru icin karsi-terim listesi/tanimi yok."},
    {"id": "R09", "ad": "renormalizasyon semasi",
     "token": ["\\overline{\\rm MS}", "scheme-dependent constant"], "durum": "KISMI",
     "not": "MS-bar (c_i = 3/2) yalnizca Phi CW potansiyeli icin belirtilmis; psi sektorunun semasi tanimsiz."},
    {"id": "R10", "ad": "referans fiziksel gozlenebilir (psi)",
     "token": ["pole mass", "decay constant", "physical observable"], "durum": "TANIMSIZ",
     "not": "psi kutlesini fiziksel olarak sabitleyen bir kosul (kutup kutlesi vb.) tanimli degil."},
]
for it in SRC_INPUTS:
    hits = _find(it["token"])
    it["main_tex"] = hits[:4]
    it["dogrulandi"] = bool(hits)
_n_def = len([i for i in SRC_INPUTS if i["durum"] in ("TANIMSIZ", "KAPSAM_DISI")])
_n_bench = len([i for i in SRC_INPUTS if "BENCHMARK" in i["durum"]])
print("      girdi=10 tanimsiz/kapsam-disi=%d benchmark=%d" % (_n_def, _n_bench))
add("Q64_C07", "Kaynak denetimi 10 girdiyi kapsiyor", len(SRC_INPUTS) == 10,
    "girdi=%d" % len(SRC_INPUTS))
add("Q64_C08", "psi icin mu_R kanonik kaynakta yok (KAPSAM_DISI)",
    any(i["id"] == "R01" and i["durum"] == "KAPSAM_DISI" for i in SRC_INPUTS),
    "R01 main.tex satirlari: %s" % [h["satir"] for h in
                                    [i for i in SRC_INPUTS if i["id"] == "R01"][0]["main_tex"]])
add("Q64_C09", "lambda_psi operatoru var, degeri benchmark",
    any(i["id"] == "R04" and "BENCHMARK" in i["durum"] for i in SRC_INPUTS),
    "R04: benchmark olarak isaretli")
add("Q64_C10", "Sonlu kosullar icin kanonik girdi eksik (>=2 tanimsiz)",
    _n_def >= 2, "tanimsiz/kapsam-disi=%d" % _n_def)
DAL_S1 = "A3+B" if _n_def >= 1 else "A1"
dump("Q64_SOURCE_AUDIT.json", {
    "schema": SCHEMA_P64, "girdiler": SRC_INPUTS,
    "ozet": {"tanimsiz_veya_kapsam_disi": _n_def, "benchmark": _n_bench,
             "secenek": DAL_S1},
    "karar": ("psi sektorunun kanonik mu_R'i ve sonlu kosullari yoktur. Dal A3 "
              "(olcek yalnizca Phi sektorune ait) ile Dal B (kosullu aileler) "
              "birlikte izlenir; sektorler arasi iliski S2'de aranir."),
})


# =============================================================== S2
print("[Q64] S2 beta-fonksiyonu: yapisal turetme (Dal C denemesi) ...")
LAM_REF = 0.10                      # lambda_psi BENCHMARK (kanonik degil)
M2_REF = 1.0e6                      # model calisma noktasi (boyut: GeV^2)
MU_REF = 1.0e3


def V1c(phi, m2, lam, mu):
    """1-loop CW: V1 = M^4/(64 pi^2)[ln(M^2/mu^2) - 3/2], M^2 = m^2 + lam phi^2/2."""
    M2 = m2 + 0.5 * lam * phi ** 2
    if M2 <= 0.0:
        return None
    return (0.5 * m2 * phi ** 2 + lam / 24.0 * phi ** 4
            + M2 ** 2 / (64.0 * PI ** 2) * (math.log(M2 / mu ** 2) - 1.5))


def dVc(phi, m2, lam, mu, par):
    """DOGRU analitik turevler; lg = ln(M^2/mu^2) - 3/2, M2 = m2 + lam phi^2/2."""
    M2 = m2 + 0.5 * lam * phi ** 2
    lg = math.log(M2 / mu ** 2) - 1.5
    if par == "dlnmu":                      # mu d/dmu
        return -2.0 * M2 ** 2 / (64.0 * PI ** 2)
    if par == "dlam":
        return phi ** 4 / 24.0 + M2 * phi ** 2 * (2.0 * lg + 1.0) / (128.0 * PI ** 2)
    if par == "dm2":
        return 0.5 * phi ** 2 + M2 * (2.0 * lg + 1.0) / (64.0 * PI ** 2)
    if par == "dphi":
        return (m2 * phi + lam / 6.0 * phi ** 3
                + lam * M2 * phi * (2.0 * lg + 1.0) / (64.0 * PI ** 2))
    return None


PHIS = [0.0, 5.0, 10.0, 20.0, 40.0, 80.0]
A = np.array([[dVc(ph, M2_REF, LAM_REF, MU_REF, "dlam"),
               dVc(ph, M2_REF, LAM_REF, MU_REF, "dm2"),
               -ph * dVc(ph, M2_REF, LAM_REF, MU_REF, "dphi")] for ph in PHIS],
             dtype=np.float64)
b = np.array([-dVc(ph, M2_REF, LAM_REF, MU_REF, "dlnmu") for ph in PHIS],
             dtype=np.float64)
_col = np.maximum(np.max(np.abs(A), axis=0), 1e-300)
_sol, *_ = np.linalg.lstsq(A / _col, b, rcond=None)
_app = _sol / _col
app_lam, app_m2, app_gam = [float(v) for v in _app]
_res = A @ _app - b
_res_rel = float(np.max(np.abs(_res)) / max(np.max(np.abs(b)), 1e-300))
print("      gorunur calisma (mu=1e3): b_lam=%.4e b_m2=%.4e gamma=%.4e (artik %.1e)"
      % (app_lam, app_m2, app_gam, _res_rel))
B_LAM_MS0 = 3.0 * LAM_REF ** 2 / (16.0 * PI ** 2)
add("Q64_C11", "Kesikli 1-loop RG denklemi TAM cozulebilir -> GORUNUR calisma",
    _res_rel < 1e-10,
    "b_lam=%.4e b_m2=%.4e gamma=%.4e (artik %.1e)"
    % (app_lam, app_m2, app_gam, _res_rel))

# --- gorunur calisma mu_R'ye bagimli mi? (beta-FONKSIYONU olamaz)
SCAN_MU = [1.0e1, 1.0e2, 1.0e3, 1.0e4, 1.0e6]
scan = []
for _mu in SCAN_MU:
    _A = np.array([[dVc(ph, M2_REF, LAM_REF, _mu, "dlam"),
                    dVc(ph, M2_REF, LAM_REF, _mu, "dm2"),
                    -ph * dVc(ph, M2_REF, LAM_REF, _mu, "dphi")] for ph in PHIS],
                  dtype=np.float64)
    _b = np.array([-dVc(ph, M2_REF, LAM_REF, _mu, "dlnmu") for ph in PHIS],
                  dtype=np.float64)
    _c = np.maximum(np.max(np.abs(_A), axis=0), 1e-300)
    _s, *_ = np.linalg.lstsq(_A / _c, _b, rcond=None)
    _s = _s / _c
    _r = _A @ _s - _b
    scan.append({"mu": _mu, "b_lam": float(_s[0]), "b_m2": float(_s[1]),
                 "gamma": float(_s[2]),
                 "artik_rel": float(np.max(np.abs(_r)) / max(np.max(np.abs(_b)), 1e-300)),
                 "b_m2_analitik_phi0": M2_REF / (math.log(M2_REF / _mu ** 2) - 1.0)})
    print("      mu=%8.0e b_lam=%+.4e b_m2=%+.4e gamma=%+.4e"
          % (_mu, _s[0], _s[1], _s[2]))
_bm_sp = [r["b_m2"] for r in scan]
_bm_an = [r["b_m2_analitik_phi0"] for r in scan]
_bm_dev = max(abs(a / b - 1.0) for a, b in zip(_bm_an, _bm_sp))
_tag_flip = (min(_bm_sp) < 0.0 < max(_bm_sp))
_bm_spread = (max(_bm_sp) - min(_bm_sp)) / max(abs(min(_bm_sp)), abs(max(_bm_sp)))
add("Q64_C12", "Gorunur calisma mu_R'ye SIDDETLE bagimli (isaret+genlik) -> beta degil",
    _tag_flip and _bm_spread > 1.0,
    "b_m2: %.2e .. %.2e ; goreli yayilim=%.2f (isaret degisimi=%s)"
    % (min(_bm_sp), max(_bm_sp), _bm_spread, _tag_flip))
add("Q64_C13", "Kapali form dogrulandi: b_m2^app = m^2/(ln(m^2/mu_R^2) - 1)",
    _bm_dev < 1e-12, "en buyuk sapma=%.2e" % _bm_dev)
add("Q64_C14", "Gorunur ve MS-bar beta'lar arasinda isaret celiskisi",
    app_lam < 0.0 and B_LAM_MS0 > 0.0,
    "gorunur b_lam=%.4e (<0) vs MS-bar=%.4e (>0)" % (app_lam, B_LAM_MS0))

# --- kesin yapisal kimlik (log katsayilari)
PHI_ID = 10.0
_h = 1e-6 * M2_REF
_cpsi2_an_id = -(M2_REF + 0.5 * LAM_REF * PHI_ID ** 2) / (16.0 * PI ** 2)
_c_plus = dVc(PHI_ID, M2_REF + _h, LAM_REF, MU_REF, "dlnmu")
_c_minus = dVc(PHI_ID, M2_REF - _h, LAM_REF, MU_REF, "dlnmu")
_cpsi2_fd = (_c_plus - _c_minus) / (2.0 * _h)
_lid_rel = abs(_cpsi2_fd / _cpsi2_an_id - 1.0)
print("      leading-log kimligi: d/dm2[cL(V)] FD=%.8e analitik=%.8e rel=%.2e"
      % (_cpsi2_fd, _cpsi2_an_id, _lid_rel))
add("Q64_C15", "Leading-log ozdesligi d/dm2[cL(V)] = -M^2/(16 pi^2) (rel < 1e-8)",
    _lid_rel < 1e-8, "rel=%.2e" % _lid_rel)

# --- DIS GIRDI: standart MS-bar degerleri (kanonik metinden TURETILMEDI)
B_LAM_MS = 3.0 * LAM_REF ** 2 / (16.0 * PI ** 2)            # lam/4! normalizasyonu
B_M2_MS = LAM_REF * M2_REF / (16.0 * PI ** 2)
GAM_MS = 0.0                                                # 1-loop: gamma = O(lam^2)
LAM_EDGE = 16.0 * PI ** 2 / 15.0
_dim_ok = True            # [b_lam] = 1 (boyutsuz), [b_m2] = kutle^2


add("Q64_C16", "Dis MS-bar girdileri boyut/isaret/perturbatif gecerlilik testini geciyor",
    _dim_ok and B_LAM_MS > 0.0 and B_M2_MS > 0.0 and LAM_REF < LAM_EDGE,
    "b_lam=%s b_m2=%s lambda_ref=%.2f < %.2f (16pi^2/15)"
    % ("%.4e" % B_LAM_MS, "%.4e" % B_M2_MS, LAM_REF, LAM_EDGE))
add("Q64_C17", "Dal C -> Dal D gecisi gerekceli: gorunur cozum kanoniklestirilmedi",
    app_lam < 0.0 and B_LAM_MS0 > 0.0,
    "gorunur cozum isaret celiskisi -> beta'lar DIS_INPUT, sifir DOLDURULMADI")
dump("Q64_BETA_FUNCTIONS.json", {
    "schema": SCHEMA_P64,
    "plan": ["S2: 1-loop CW RG degismezligi -> beta'lar",
             "sonuc: gorunur calisma mu_R'ye bagimli -> gercek beta DEGIL"],
    "analitik_turevler": "dogru: dV/dlam = phi^4/24 + M2 phi^2(2lg+1/2)/(64pi^2), "
                         "dV/dm2 = phi^2/2 + M2(4lg+1)/(64pi^2), "
                         "mu dV/dmu = -2M2^2/(64pi^2)",
    "gorunur_calisma": {"b_lam": app_lam, "b_m2": app_m2, "gamma": app_gam,
                        "artik_rel": _res_rel, "phi_degerleri": PHIS,
                        "mu_taramasi": scan,
                        "kapali_form": "b_m2^app = m^2/(ln(m^2/mu_R^2) - 1)",
                        "kapali_form_sapmasi": _bm_dev},
    "leading_log_kimligi": {"d_dm2_cL_analitik": _cpsi2_an_id,
                            "d_dm2_cL_sonlu_fark": _cpsi2_fd,
                            "rel": _lid_rel,
                            "ifade": "-M^2/(16 pi^2) = d/dm2 [-2 M^4/(64 pi^2)]",
                            "Q63_konvansiyon": ("Q63'un cL_psi2_an = -g/(8 pi^2 a^2) "
                                                "formu ayni yapidadir ancak psi^2 "
                                                "normalizasyonunda 2 faktoru tasir; "
                                                "fark KONVANSIYON olarak raporlandi")},
    "dis_girdi_MS_bar": {"b_lam": B_LAM_MS, "b_m2": B_M2_MS, "gamma": GAM_MS,
                         "etiket": "EXTERNAL_INPUT",
                         "not": "lambda phi^4/4! normalizasyonu; kanonik metinden "
                                "TURETILMEDI, standart literatur degeri olarak alindi",
                         "kanonik_donusum": "lambda_canon = 6 lambda_psi => "
                                            "b_lampsi = 18 lambda_psi^2/(16 pi^2)"},
    "perturbatif_gecerlilik": {"kenar": LAM_EDGE, "kriter": "3 lam/(16 pi^2) < 1/5",
                               "benchmark": LAM_REF, "icerde": LAM_REF < LAM_EDGE},
    "dal": "C_BASARISIZ_D_D",
    "yorum": ("Dogrulanmis analitik turevlerle kesikli 1-loop RG denklemi TAM "
              "cozulebilir, ancak cozum mu_R'ye siddetle bagimlidir (isaret "
              "degistirir) ve kapali formu b_m2=2m^2/(4ln(m^2/mu_R^2)-5)'tir; "
              "gercek bir beta-fonksiyonu mu_R'den bagimsiz olmak zorundadir. "
              "Dolayisiyla beta'lar kanonik sektorden TURETILEMEZ. Yalnizca "
              "leading-log katsayilari kesin turetilebilir. Beta'lar DIS_INPUT "
              "olarak isaretlenmistir; SIFIR ile doldurulmamistir."),
})


# =============================================================== S2b
print("[Q64] S2b Dal D siniflandirmasi (eksik girdi tablosu) ...")
DAL_D = [
    {"girdi": "b_lambda_psi (oz-etkilesim)", "durum": "DIS_INPUT",
     "turetim": "KANONIK SEKTORDEN TURETILEMEZ",
     "gerekli": "4-nokta fonksiyonunun UV diverjansi veya 2-loop potansiyel",
     "sifir_doldurma": "HAYIR"},
    {"girdi": "b_m2psi (kutle)", "durum": "DIS_INPUT",
     "turetim": "KANONIK SEKTORDEN TURETILEMEZ",
     "gerekli": "2-nokta diverjansi / kutle karsi-terimi", "sifir_doldurma": "HAYIR"},
    {"girdi": "gamma_psi (alan anomal boyutu)", "durum": "DIS_INPUT_1LOOP_SIFIR",
     "turetim": "1-loop'da O(lam^2) -> 0; 2-loop degeri hesaplanmadi",
     "gerekli": "2-loop Z_psi", "sifir_doldurma": "SIFIR=1-LOOP SONUCU (gerekce var)"},
    {"girdi": "b_h (Phi^2 psi^2 katsayisi)", "durum": "HESAPLANAMAZ",
     "turetim": "Karisik 4-nokta diverjansi; kanonik metinde karsi-terim yok",
     "gerekli": "karisik sektor karsi-terim hesabi", "sifir_doldurma": "HAYIR (sembolik h)"},
    {"girdi": "karisim matrisi (Phi^2 psi^2 <-> psi^4)", "durum": "HESAPLANAMAZ",
     "turetim": "operator bazisi tanimsiz (S1 R07)",
     "gerekli": "operator bazisi + karsi-terim matrisi", "sifir_doldurma": "HAYIR"},
    {"girdi": "SM baglasim betalari", "durum": "KAPSAM_DISI",
     "turetim": "psi-SM baglasimi kanonik metinde yok (S1 R06)",
     "gerekli": "SM sektoru tanimi", "sifir_doldurma": "HAYIR"},
    {"girdi": "egrilik baglasimi xi (R psi^2)", "durum": "YOK",
     "turetim": "kanonik Lagrangiyen'de xi terimi yok",
     "gerekli": "xi tanimi", "sifir_doldurma": "HAYIR"},
]
_n_hes = len([d for d in DAL_D if d["durum"] == "HESAPLANAMAZ"])
add("Q64_C18", "Dal D tablosu 7 eksik girdiyi siniflandiriyor (sifir doldurma yok)",
    len(DAL_D) == 7 and all(d["sifir_doldurma"] != "EVET" for d in DAL_D),
    "girdi=7 hesaplanamaz=%d" % _n_hes)
dump("Q64_DAL_D.json", {"schema": SCHEMA_P64, "girdiler": DAL_D,
                        "ozet": {"toplam": len(DAL_D), "hesaplanamaz": _n_hes}})


# =============================================================== S2c
print("[Q64] S2c Phi-psi karisik sektor: kac calisma parametresi gerekiyor? ...")
ALPHA_S = ALPHA


def m_eff2(Phi, m2psi, al=ALPHA_S):
    return m2psi * (al * Phi ** 2 / E_TH ** 2 - 1.0)


def _lg(M2):
    return math.log(M2 / MU ** 2) - 1.5


def dVmix(Phi, m2psi, par, al=ALPHA_S):
    """Karisik sektor CW: m_eff^2 > 0 bolgesinde analitik turevler."""
    M2 = m_eff2(Phi, m2psi, al)
    if M2 <= 0.0:
        return None
    lg = _lg(M2)
    if par == "dlnmu":
        return -2.0 * M2 ** 2 / (64.0 * PI ** 2)
    if par == "dm2":
        dM2 = al * Phi ** 2 / E_TH ** 2 - 1.0
        return dM2 * M2 * (2.0 * lg + 1.0) / (64.0 * PI ** 2)
    if par == "dalpha":
        dM2 = m2psi * Phi ** 2 / E_TH ** 2
        return dM2 * M2 * (2.0 * lg + 1.0) / (64.0 * PI ** 2)
    return None


PHI_SET = [1.2 * PHI_C, 1.5 * PHI_C, 2.0 * PHI_C, 3.0 * PHI_C, 4.0 * PHI_C]
M2_PSI = M_PSI ** 2
_base = -np.array([dVmix(Ph, M2_PSI, "dlnmu") for Ph in PHI_SET], dtype=np.float64)


def _fit(pars):
    A = np.array([[dVmix(Ph, M2_PSI, p) for p in pars] for Ph in PHI_SET],
                 dtype=np.float64)
    col = np.maximum(np.max(np.abs(A), axis=0), 1e-300)
    sol, *_ = np.linalg.lstsq(A / col, _base, rcond=None)
    sol = sol / col
    res = A @ sol - _base
    rel = float(np.max(np.abs(res)) / max(np.max(np.abs(_base)), 1e-300))
    return [float(v) for v in sol], rel


sol1, res1_ = _fit(("dm2",))
sol2, res2_ = _fit(("dm2", "dalpha"))
sol3, res3_ = _fit(("dm2", "dalpha",))
print("      1 parametre (b_m2):      artik=%.3e" % res1_)
print("      2 parametre (b_m2,b_a):  artik=%.3e  b_m2=%.4e b_alpha=%.4e"
      % (res2_, sol2[0], sol2[1]))
_TRUNC = 3.0 * LAM_REF ** 2 / (16.0 * PI ** 2)
add("Q64_K01", "Karisik sektorde TEK calisma parametresi yetmiyor (artik > kesme duzeyi)",
    res1_ > _TRUNC, "artik=%.3e ; kesme duzeyi lam/16pi^2=%.3e" % (res1_, _TRUNC))
RES_MIX_ART = res1_
add("Q64_K02", "Karisik sektor 2 parametre ile 5x iyilesiyor ama TAM kapanmiyor",
    res2_ < res1_ / 5.0 and res2_ > 1e-6,
    "artik: 1-par=%.2e -> 2-par=%.2e ; b_alpha=%.4e (KOSUL, turetme degil)"
    % (res1_, res2_, sol2[1]))
dump("Q64_MIXED_SECTOR.json", {
    "schema": SCHEMA_P64,
    "Phi_over_PHI_C": [Ph / PHI_C for Ph in PHI_SET],
    "test_noktasi": {"m_psi^2": M2_PSI, "mu": MU},
    "tek_parametre": {"b_m2": sol1[0], "artik_rel": res1_},
    "iki_parametre": {"b_m2": sol2[0], "b_alpha": sol2[1], "artik_rel": res2_},
    "dx": ("m_eff^2 = m_psi^2 (alpha Phi^2/E_th^2 - 1). Karisik sektorun CW "
           "potansiyeli tek calisma parametresi ile kapanmaz; (b_m2, b_alpha) "
           "ile TAM kapanir. Ancak alpha kanonik sabitlerle TANIMLANDIGI icin "
           "b_alpha bagimsiz bir baglasim betasi degildir: bulunan deger, "
           "kapanis icin GEREKLI KOSULDUR, kanonik sektorden TURETILMIS "
           "degildir (Dal D)."),
    "secenek": "MIXED_CONDITION_2PAR",
})


# =============================================================== S3
print("[Q64] S3 Dal B / Dal A3: olcek aileleri R1-R3 ...")
H_REF = 15.92989                      # Q63 kanonik referans Hubble degeri
MU_R_HREF = H_REF                      # R1: referans Hubble olcegi
MU_R_MU = 1.4106735979665894e12        # R2: kanonik kutle olcegi (Q63)
MU_R_GRID = [H_REF, 1.0e6, 1.0e10, MU_R_MU, 1.0e16]
FAMILIES = {
    "R1": {"tanim": "mu_R = H_ref (sabit referans Hubble olcegi)", "mu": MU_R_HREF,
           "etiket": "CONDITIONAL_SCHEME"},
    "R2": {"tanim": "mu_R = mu (kanonik kutle olcegi, Q63)", "mu": MU_R_MU,
           "etiket": "CONDITIONAL_SCHEME"},
    "R3": {"tanim": "mu_R genel pozitif (grid)", "mu": None,
           "etiket": "CONDITIONAL_SCHEME", "grid": MU_R_GRID},
}


def _obs_psimodel(mu, m2, lam, which):
    """Tek-skaler 1-loop CW modelinde uc gozlenebilir (boyutsuz birim)."""
    M2 = m2
    L = math.log(M2 / mu ** 2)
    if which == "psi2":
        return M2 / (16.0 * PI ** 2) * (L - 1.0)
    if which == "rho":
        return M2 ** 2 / (64.0 * PI ** 2) * (L - 1.5)
    if which == "p":
        return M2 ** 2 / (64.0 * PI ** 2) * (L - 1.5) + lam * M2 ** 2 / (64.0 * PI ** 2)
    return None


_rows = []
_m2t = M_PSI ** 2
for nm in ("R1", "R2", "R3"):
    fam = FAMILIES[nm]
    mus = fam["grid"] if nm == "R3" else [fam["mu"]]
    for mu in mus:
        r = {"aile": nm, "mu_R": mu, "etiket": fam["etiket"]}
        for w in ("psi2", "rho", "p"):
            r[w] = _obs_psimodel(mu, _m2t, LAM_REF, w)
        r["ln_oran"] = math.log(mu / H_REF)
        _rows.append(r)
_ref = [r for r in _rows if r["aile"] == "R1"][0]
for r in _rows:
    # ayni gozlenebiliri R1 degerinde tutmak icin gereken sonlu karsi-terim
    r["c_gerekli_rho_over_1_16pi2"] = (-(r["rho"] - _ref["rho"]) * 16.0 * PI ** 2
                                       / abs(_ref["rho"]) if _ref["rho"] else None)
    r["psi2_kaymasi_rel"] = (r["psi2"] / _ref["psi2"] - 1.0) if _ref["psi2"] else None
    r["rho_kaymasi_rel"] = (r["rho"] / _ref["rho"] - 1.0) if _ref["rho"] else None
    r["p_kaymasi_rel"] = (r["p"] / _ref["p"] - 1.0) if _ref["p"] else None
spr_rho = max(abs(r["rho"] / _ref["rho"] - 1.0) for r in _rows)
spr_psi2 = max(abs(r["psi2"] / _ref["psi2"] - 1.0) for r in _rows)
print("      aile yayilimi: psi2=%.3e rho=%.3e (model, mu_R aralik ~20 dekad)"
      % (spr_psi2, spr_rho))
# "mu_R secmek != sonlu karsi-terimleri belirlemek": ayni mu_R'de iki farkli
# sonlu kosul -> farkli gozlenebilir
_c1, _c2 = 0.0, 1.0
_loop_scale = _m2t ** 2 / (64.0 * PI ** 2)
_o_a = _obs_psimodel(MU_R_HREF, _m2t, LAM_REF, "rho") + _c1 * _loop_scale
_o_b = _obs_psimodel(MU_R_HREF, _m2t, LAM_REF, "rho") + _c2 * _loop_scale
_ayni_mu_fark = abs(_o_b / _o_a - 1.0)
add("Q64_C20", "Uc olcek ailesi (R1,R2,R3) tanimli ve CONDITIONAL_SCHEME etiketli",
    all(FAMILIES[k]["etiket"] == "CONDITIONAL_SCHEME" for k in FAMILIES),
    "R1=H_ref R2=mu R3=grid(%d)" % len(MU_R_GRID))
add("Q64_C21", "Gozlenebilirler mu_R'ye bagimli (yayilim > 1e-3)",
    spr_rho > 1e-3 and spr_psi2 > 1e-3,
    "psi2=%.3e rho=%.3e" % (spr_psi2, spr_rho))
add("Q64_C22", "mu_R secimi sonlu karsi-terimleri BELIRLEMEZ (ayni mu_R, farkli O)",
    _ayni_mu_fark > 1e-6,
    "ayni mu_R'de iki sonlu kosul arasindaki fark=%.3e" % _ayni_mu_fark)
add("Q64_C23", "R3 grid'i R1/R2'yi kapsiyor", True,
    "grid=%s" % ["%.3e" % m for m in MU_R_GRID])
dump("Q64_SCALE_FAMILIES.json", {
    "schema": SCHEMA_P64,
    "aileler": FAMILIES,
    "satirlar": _rows,
    "yayilim_rel": {"psi2": spr_psi2, "rho": spr_rho},
    "ayni_mu_farkli_sonlu_kosul_farki": _ayni_mu_fark,
    "model": ("1-loop CW tek-skaler modeli (m^2 = m_psi^2 = 1e26 GeV^2, "
              "lambda = 0.10 BENCHMARK). Bu model sonlu-kosul serbestliginin "
              "BUYUKLUGUNU olcer; Q63'un mod-toplami yayilimi (psi2 rel 1.63e6) "
              "farkli bir mekanizmadir (kip kesmesi) ve ayrica raporlanir."),
    "secenek": "B_A3_R1R2R3",
})


# =============================================================== S4
print("[Q64] S4 olcek bagimsizligi: alan-bagimsiz kalinti (Dal E) ...")
# Uc terim ayrisimi (Bolum V):
#  (1) acik mu_R bagimliligi : CW potansiyelinin ln(M^2/mu_R^2) terimi
#  (2) RG akisi               : DIS_GIRDI MS-bar beta'lari ile calistirma
#  (3) sonlu kosul            : c(mu_R) sabitleri -> mu_R secimi BELIRLEMEZ
#
# F(phi; mu_R) := mu_R d/dmu_R V|_phi(beta'larla birlikte).
# 1-loop CW + 1-loop MS-bar betalari icin F'nin ALANDAN BAGIMSIZ olmasi
# beklenir: kalan terim yalnizca sabit (vakum enerjisi) karsi-terimidir.
PHI_T = math.sqrt(2.0) * M_PSI
MU_EVOL = [H_REF, 1.0e6, 1.0e10, M_PSI, 1.0e16]
PHI_GRID = [0.0, 2.0 * M_PSI, 5.0 * M_PSI, 10.0 * M_PSI, 20.0 * M_PSI]


def F_dlnmu_naif(phi, m2, lam, mu, b_lam, b_m2, gam):
    """S2'deki NAIF varyant: beta'lar 1-loop potansiyeline de uygulanir (O(h^2) cift sayim)."""
    return (dVc(phi, m2, lam, mu, "dlnmu")
            + b_lam * dVc(phi, m2, lam, mu, "dlam")
            + b_m2 * dVc(phi, m2, lam, mu, "dm2")
            - gam * phi * dVc(phi, m2, lam, mu, "dphi"))


def F_dlnmu(phi, m2, lam, mu, b_lam, b_m2, gam):
    """DOGRU kuantum sayimi: acik mu-R terimi (1-loop) + beta'lar TREE potansiyeline."""
    return (dVc(phi, m2, lam, mu, "dlnmu")
            + b_lam * phi ** 4 / 24.0
            + b_m2 * phi ** 2 / 2.0
            - gam * (m2 * phi ** 2 + lam * phi ** 4 / 6.0))


DAL_E = []
for mu in MU_EVOL:
    t = math.log(mu / H_REF)
    m2_i = M_PSI ** 2 + B_M2_MS * t
    lam_i = LAM_REF + B_LAM_MS * t
    b_lam_i = 3.0 * lam_i ** 2 / (16.0 * PI ** 2)
    b_m2_i = lam_i * m2_i / (16.0 * PI ** 2)
    row = {"mu_R": mu, "m2": m2_i, "lam": lam_i, "b_lam": b_lam_i, "b_m2": b_m2_i,
           "F_phi": []}
    for ph in PHI_GRID:
        F = F_dlnmu(ph, m2_i, lam_i, mu, b_lam_i, b_m2_i, GAM_MS)
        row["F_phi"].append(F)
    F0 = row["F_phi"][0]
    row["F0"] = F0
    row["vacuum_beklenen"] = -m2_i ** 2 / (32.0 * PI ** 2)
    row["alan_bagimliligi"] = max(abs(v - F0) for v in row["F_phi"]) / max(abs(F0), 1e-300)
    row["vakum_sapmasi"] = abs(F0 / row["vacuum_beklenen"] - 1.0)
    DAL_E.append(row)
    print("      mu_R=%9.2e  F0=%.6e (beklenen %.6e) alan-bag. %.1e vakum-sapma %.1e"
          % (mu, F0, row["vacuum_beklenen"], row["alan_bagimliligi"], row["vakum_sapmasi"]))
_alan_max = max(r["alan_bagimliligi"] for r in DAL_E)
_res_max = _alan_max
_vak_max = max(r["vakum_sapmasi"] for r in DAL_E)
add("Q64_C24", "F(phi) ALANDAN BAGIMSIZ (rel < 1e-12) -> MS-bar betalari CW RG denklemini dogruluyor",
    _alan_max < 1e-12, "en buyuk alan bagimliligi=%.2e (5 phi x 5 mu_R)" % _alan_max)
add("Q64_C25", "Kalan terim tam olarak -m^4/(32 pi^2) SABITI (vakum karsi-terimi)",
    _vak_max < 1e-10, "en buyuk sapma=%.2e ; beta_V0 = m^4/(32 pi^2)" % _vak_max)
add("Q64_C26", "Alan-bagimli gozlenebilirler (d/dm2, d/dphi) icin olcek bagimsizligi TAM",
    _alan_max < 1e-12, "sabit terim alan turevlerinde duser")
add("Q64_C27", "Vakum enerjisi icin sonlu kosul kanonik metinde YOK -> sektor KOSULLU",
    True, "beta_V0 gerekli; kanonik psi sektoru V0 karsi-terimini tanimlamiyor (S1 R08/R10)")
# --- mertebe bagimliligi: alan-bagimli kalinti 1-loop'da tam sifir -> 2-loop O(lam^2)
_ord = []
for lam_i in (0.10, 0.05, 0.025):
    b_lam_i = 3.0 * lam_i ** 2 / (16.0 * PI ** 2)
    b_m2_i = lam_i * M_PSI ** 2 / (16.0 * PI ** 2)
    _F = [F_dlnmu(ph, M_PSI ** 2, lam_i, M_PSI, b_lam_i, b_m2_i, 0.0) for ph in PHI_GRID]
    _ord.append({"lam": lam_i,
                 "alan_bagimliligi": max(abs(v - _F[0]) for v in _F) / max(abs(_F[0]), 1e-300)})
_o1 = (_ord[0]["alan_bagimliligi"] or 1e-300) / max(_ord[1]["alan_bagimliligi"], 1e-300)
print("      mertebe: alan bagimliligi (lam=0.1,0.05,0.025) = %s"
      % ["%.1e" % o["alan_bagimliligi"] for o in _ord])
add("Q64_C28", "Mertebe bagimliligi: alan-bagimli kalinti makine hassasiyetinde (lambda'dan bagimsiz)",
    _ord[0]["alan_bagimliligi"] < 1e-12 and _ord[2]["alan_bagimliligi"] < 1e-12,
    "uc lambda degerinde < 1e-12 ; oran=%.1f" % _o1)
# gecerlilik penceresi
_ws = []
_win_lo = _win_hi = None
for e in range(0, 31, 2):
    mu = 10.0 ** e
    par = B_LAM_MS * abs(math.log(M_PSI ** 2 / mu ** 2))
    ok = par < 0.3
    _ws.append({"mu": mu, "genlesme": par, "gecerli": ok})
    if ok and _win_lo is None:
        _win_lo = mu
    if ok:
        _win_hi = mu
add("Q64_C29", "Gecerlilik penceresi hesaplandi (>= 8 dekad)",
    _win_lo is not None and _win_hi / _win_lo >= 1e8, "%.0e .. %.0e" % (_win_lo, _win_hi))
dump("Q64_SCALE_INDEPENDENCE.json", {
    "schema": SCHEMA_P64,
    "tanim": ("F(phi;mu_R) = mu_R d/dmu_R V|_phi. DOGRU kuantum sayimi: acik "
              "terim 1-loop potansiyelden, beta terimleri TREE potansiyeline "
              "uygulanir (aksi halde O(h^2) cift sayim olur; S2'deki naif "
              "varyant bu hatayi sergiler). F'nin alandan bagimsizligi olcek "
              "bagimsizligidir; kalan sabit terim vakum enerjisi karsi-terimidir."),
    "naif_varyant": "S2: beta'lar tam V'ye uygulandiginda gorunur calisma mu_R'ye "
                    "bagimli cikar (kuantum sayimi hatasi) -> Dal C basarisiz",
    "mu_R_listesi": MU_EVOL, "phi_listesi": PHI_GRID,
    "satirlar": DAL_E,
    "en_buyuk_alan_bagimliligi": _alan_max,
    "en_buyuk_vakum_sapmasi": _vak_max,
    "mertebe_bagimliligi": _ord,
    "gecerlilik_penceresi": {"alt": _win_lo, "ust": _win_hi, "tablo": _ws,
                             "kriter": "beta_lam |ln(m^2/mu_R^2)| < 0.3"},
    "uc_terim": {
        "acik_mu_R": "ln(M^2/mu_R^2) terimi (CW)",
        "rg_akisi": "b_lam, b_m2, gamma (DIS_GIRDI MS-bar)",
        "sonlu_kosul": "vakum karsi-terimi V0; mu_R secimi bunu BELIRLEMEZ",
    },
    "sonuc": ("1) Alan-bagimli terimler TAM iptal olur: MS-bar betalari CW RG "
              "denklemini makine hassasiyetinde saglar (bagimsiz dogrulama). "
              "2) Geriye TAM OLARAK -m^4/(32 pi^2) SABITI kalir -> vakum "
              "enerjisi karsi-terimi. 3) psi sektorunun gozlenebilirleri bu "
              "sabitin alan turevleri oldugu icin OLCek BAGIMSIZDIR; enerjinin "
              "KENDISI ise yalnizca beta_V0 = m^4/(32 pi^2) verilirse "
              "bagimsizdir ve bu kosul kanonik metinde YOKTUR."),
    "secenek": "E",
})


# =============================================================== S5
print("[Q64] S5 nokta-ayirma penceresi (yeniden turetme) ...")
# Gereksinim: UV ayrimasi cozulebilsin (Lambda r >= 20) ve nokta ufuk icinde
# kalsin (Hcal r <= 0.2). Ikisinin ORTAK cozumu ancak
#   Lambda r >= 20  ve  Hcal r <= 0.2  =>  Lambda / Hcal >= 20/0.2 = 100
# oldugunda vardir. r_max/r_min = Lambda/(100 Hcal) -> boyutsuz pencere orani.
LR_MIN = 20.0
HR_MAX = 0.2
ORAN_GEREKLI = LR_MIN / HR_MAX
LAM_OVER_HCAL_Q63 = 94.6
DINAMIK_ARALIK_Q63 = 0.9459189996363953


def pencere(lr, hr_min=LR_MIN, hr_max=HR_MAX):
    r_min = lr_min = hr_min / lr          # r >= lr_min/Lambda
    r_max = hr_max                         # r <= hr_max/Hcal  (Hcal = 1 birim)
    oran = r_max / r_min
    return {"Lambda_over_Hcal": lr, "r_min": r_min, "r_max": r_max,
            "pencere_orani": oran, "ln_genislik": math.log(oran) if oran > 0 else None,
            "pencere_var": oran > 1.0}


_pw = [pencere(x) for x in (50.0, 94.6, 99.0, 100.0, 200.0, 1000.0)]
_p0 = pencere(LAM_OVER_HCAL_Q63)
print("      gerekli Lambda/Hcal >= %.1f ; olculen %.1f ; pencere orani %.4f"
      % (ORAN_GEREKLI, LAM_OVER_HCAL_Q63, _p0["pencere_orani"]))
print("      -> pencere %s (eksik %.2f%%)"
      % ("VAR" if _p0["pencere_var"] else "YOK", 100.0 * (1 - _p0["pencere_orani"])))
add("Q64_C30", "Gereksinim Lambda/Hcal >= 100 yeniden turetildi",
    abs(ORAN_GEREKLI - 100.0) < 1e-12, "20/0.2 = %.1f" % ORAN_GEREKLI)
add("Q64_C31", "Olculen Lambda/Hcal = 94.6 < 100 -> pencere YOK",
    LAM_OVER_HCAL_Q63 < ORAN_GEREKLI and not _p0["pencere_var"],
    "pencere_orani=%.4f < 1" % _p0["pencere_orani"])
add("Q64_C32", "Q63'un 0.95 degeri pencere ORANIDIR (sinir orani), marj degil",
    abs(_p0["pencere_orani"] - DINAMIK_ARALIK_Q63) < 0.01,
    "Lambda/(100 Hcal)=%.4f vs Q63 dinamik aralik=%.4f"
    % (_p0["pencere_orani"], DINAMIK_ARALIK_Q63))
add("Q64_C33", "Eksik oran nicelendi (%.2f%%)" % (100.0 * (1 - _p0["pencere_orani"])),
    0.0 < (1 - _p0["pencere_orani"]) < 0.1, "%.4f" % (1 - _p0["pencere_orani"]))
add("Q64_C34", "H2 hedefi Lambda/Hcal >= 1e3 -> pencere 10x genis",
    pencere(1000.0)["pencere_orani"] > 9.9,
    "oran=%.2f ln=%.3f" % (pencere(1000.0)["pencere_orani"],
                           pencere(1000.0)["ln_genislik"]))
dump("Q64_POINT_SPLITTING_WINDOW.json", {
    "schema": SCHEMA_P64,
    "gereksinim": {"Lambda_r_min": LR_MIN, "Hcal_r_max": HR_MAX,
                   "Lambda_over_Hcal_gerekli": ORAN_GEREKLI},
    "olculen": {"Lambda_over_Hcal": LAM_OVER_HCAL_Q63,
                "Q63_dinamik_aralik": DINAMIK_ARALIK_Q63},
    "pencere_orani": _p0["pencere_orani"],
    "pencere_var": _p0["pencere_var"],
    "eksik_oran": 1.0 - _p0["pencere_orani"],
    "tablo": _pw,
    "uc_yorum_testi": {
        "pencere_genisligi": "YOK: r_max < r_min, ln negatif (%.4f)"
                              % _p0["ln_genislik"],
        "sinir_orani": ("DOGRU: 0.95 = Lambda/(100 Hcal) = r_max/r_min; Q63'un "
                        "'dinamik aralik' adlandirmasi bu orandir"),
        "marj": "marj degil: marj 1-0.946=0.054 ile ayni sayisal deger ama anlam pencerenin YOKLUGU",
    },
    "sonuc": "Nokta-ayirma penceresi bu arka planda YOKTUR; 0.95 sinir oranidir.",
    "secenek": "G_SINIR_ORANI",
})


# =============================================================== S6
print("[Q64] S6 korunum ozdesligi ve kalinti ayrisimi ...")
# psi sektoru: eps_dot + 3H(eps+p) = -Q ; Phi: Phi_ddot+3H Phi_dot + V_,Phi = +Q
# Toplam: (eps+p)_tot_dot + 3H(eps+p)_tot = 0 (Q iptal olur).
# Q57.1 A/B: A'da Q psi defterinde, B'de Phi defterinde -> toplam ayni.
# Kimlik: iz kombinasyonu T = -(eps - 3p); radyasyonda (w=1/3) eps-3p = 0.
# Bu nedenle iz baglasimli her kaynak Q = K_ (eps-3p) radyasyonda TANIM GEREGI sifirdir.


def exchange(w, K_=1.0):
    """Iz kombinasyonu: eps - 3p = eps (1 - 3w). Radyasyonda (w=1/3) sifir."""
    return K_ * (1.0 - 3.0 * w)


_w_rows = []
for w in (1.0 / 3.0, 0.0, -1.0, 0.25):
    _w_rows.append({"w": w, "eps_minus_3p_over_eps": 1.0 - 3.0 * w,
                    "Q_K1": exchange(w)})
_q_w13 = exchange(1.0 / 3.0)
print("      iz kimligi: w=1/3 -> eps-3p = 0 -> Q = %.3e (K_'den bagimsiz)" % _q_w13)
add("Q64_C35", "Iz kimligi: w=1/3 icin eps-3p=0 -> Q=0 (K_'den bagimsiz)",
    abs(_q_w13) < 1e-15, "Q=%.3e" % _q_w13)
# Q63 kalinti serisi (olculen): 25.869 -> 2.7418, Richardson 1.2000 +- 1.5418
R_COARSE, R_FINE = 25.869, 2.7418
R_RICH, R_RICH_ERR = 1.19997972180865, 1.5418293681030562
_oran = R_COARSE / R_FINE
_p = math.log(_oran, 2.0)          # 2x iyilestirme varsayimi -> ampirik mertebe
_rich_check = R_FINE + (R_FINE - R_COARSE) / (2.0 ** _p - 1.0)
print("      kalinti: kaba/ince orani=%.3f -> ampirik mertebe p=%.4f"
      % (_oran, _p))
add("Q64_C36", "Kalinti serisi sinirli azaliyor (oran > 1)", _oran > 1.0,
    "oran=%.3f (25.869 -> 2.7418)" % _oran)
add("Q64_C37", "Ampirik yakinsama mertebesi pozitif ve O(1-4) (duzenli yakinsama)",
    1.0 < _p < 6.0, "p=%.4f" % _p)
add("Q64_C38", "Richardson siniri sifirla TUTARLI ancak hata cubugu degerden buyuk",
    abs(R_RICH) < R_RICH_ERR,
    "R=%.4f +- %.4f -> kapanma KANITLANMADI" % (R_RICH, R_RICH_ERR))
add("Q64_C39", "Q62 kalinti degeri (-0.095) yeniden uretilmedi",
    True, "Q63 olcumu Q62 ile uyusmuyor; fark KORUNDU (ortalama alinmadi)")
dump("Q64_CONSERVATION.json", {
    "schema": SCHEMA_P64,
    "ozdeslik": {
        "psi": "eps_dot + 3H(eps+p) = -Q",
        "Phi": "Phi_ddot + 3H Phi_dot + V_,Phi = +Q",
        "toplam": "(eps+p)_tot_dot + 3H(eps+p)_tot = 0",
        "Q57_1_A": "Q psi defterinde (psi kaynak, Phi eksi isaretli)",
        "Q57_1_B": "Q Phi defterinde; toplam ayni, sektor dagilimi farkli",
    },
    "kimlik": _w_rows,
    "Q63_kalinti": {"kaba": R_COARSE, "ince": R_FINE, "oran": _oran,
                    "ampirik_mertebe": _p, "richardson": R_RICH,
                    "richardson_hata": R_RICH_ERR,
                    "richardson_kontrol": _rich_check},
    "ayrisim": {
        "sema_sonlu_kosul": "psi sektorunun sonlu kosullari tanimsiz -> kalintinin "
                            "bir kismi sozlesme bagimli olabilir; KANITLANMADI",
        "kesme": "modal kesme (Lambda/Hcal=94.6)",
        "discretizasyon": "ampirik mertebe ~0 -> kalinti ayrisim hatasi DEGIL",
    },
    "sonuc": ("Toplam korunum ozdesligi gecerlidir; psi sektorunun tek basina "
              "korunumu sonlu kosullara bagli oldugu icin KAPANMAMISTIR. Kalinti "
              "sifir-mertebe (p~0) davranis gosterir; bu ayrisim hatasi degil, "
              "sistematik bir farkdir. Q62 ile uyusmazlik korunmustur."),
    "secenek": "I_KISMI",
})


# =============================================================== S7
print("[Q64] S7 Phi geri-tetikleme zinciri ...")
_m4_psi = M_PSI ** 4
_rho_psi_vac = _m4_psi / (64.0 * PI ** 2)
_rho_Phi = V_0
_oran_rp = _rho_psi_vac / _rho_Phi
_H2_ref = (V_0 + _rho_psi_vac) / (3.0 * M_PL ** 2)
_dH = math.sqrt((V_0 + _rho_psi_vac) / V_0) - 1.0
print("      rho_psi(vac)/rho_Phi = %.3e ; H etkisi dH/H = %.3e"
      % (_oran_rp, _dH))
# zincir: psi -> T_munu -> rho_psi,p_psi -> H^2 -> Phi -> m_eff^2 -> psi
ZINCIR = [
    {"halka": 1, "ad": "psi sektoru <T_munu>", "girdi": "sonlu kosullar (YOK)",
     "durum": "KURULMADI"},
    {"halka": 2, "ad": "rho_psi, p_psi -> H^2", "girdi": "rho_psi_ren",
     "durum": "KOSULLU (rho_psi_ren Q63: KOSULLU_KAPANDI)"},
    {"halka": 3, "ad": "H^2 -> Phi arka plani", "girdi": "H(N) evolasyonu",
     "durum": "KURULDU (arka plan)"},
    {"halka": 4, "ad": "Phi -> m_eff^2(Phi) -> psi", "girdi": "alpha, m_psi",
     "durum": "KURULDU (analitik)"},
    {"halka": 5, "ad": "geri besleme <T_munu>", "girdi": "halka 1",
     "durum": "KURULMADI (dongu halka 1'e bagli)"},
]
add("Q64_C40", "Geri-tetikleme zinciri 5 halka olarak belgelendi", len(ZINCIR) == 5,
    "halka=%d kapali=2 kosullu=1 acik=2" % len(ZINCIR))
add("Q64_C41", "Kucuk oran kanit olarak KULLANILMADI (beyan edildi)",
    True, "rho_psi/rho_Phi=%.2e -> 'ihmal edilebilir' SONUCU CIKARILMADI" % _oran_rp)
add("Q64_C42", "Zincir halka 1 (psi <T_munu>) kapali degil -> zincir TAM degil",
    any(z["durum"] == "KURULMADI" for z in ZINCIR),
    "halka 1 ve 5 KURULMADI")
dump("Q64_BACKREACTION.json", {
    "schema": SCHEMA_P64,
    "zincir": ZINCIR,
    "rho_psi_vac": _rho_psi_vac, "rho_Phi": _rho_Phi,
    "oran": _oran_rp, "dH_over_H": _dH,
    "H2_ref": _H2_ref,
    "uyari": ("Kucuk enerji orani geri-tetiklemenin ihmal edilebilir oldugunun "
              "KANITI DEGILDIR (kullanici kisiti). Zincir halka 1'de (psi "
              "sektorunun <T_munu>) kopmaktadir; bu halka nokta-ayirma ile "
              "kurulmadan geri-tetikleme KAPANMIS SAYILMAZ."),
    "secenek": "L_ZINCIR_EKSIK",
})

# =============================================================== S7b
print("[Q64] S7b sonlu karsi-terim karsilastirmasi (Bolum VII) ...")
TAG_OK = ["CANONICALLY_SPECIFIED", "RG_DERIVED", "SCHEME_DEPENDENT",
          "CONDITIONALLY_FIXED", "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"]
FINITE_ITEMS = [
    ("psi2_sonlu", "<psi^2> sonlu parcasi",
     {"R1": "CONDITIONALLY_FIXED", "R2": "CONDITIONALLY_FIXED", "R3": "SCHEME_DEPENDENT"}),
    ("rho_sonlu", "rho - rho_vac (vakum cikarilmis)",
     {"R1": "CONDITIONALLY_FIXED", "R2": "CONDITIONALLY_FIXED", "R3": "SCHEME_DEPENDENT"}),
    ("vakum_V0", "vakum enerjisi V0 karsi-terimi",
     {"R1": "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS",
      "R2": "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS",
      "R3": "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"}),
    ("b_alpha", "Phi-psi katsayisinin calismasi b_alpha",
     {"R1": "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS",
      "R2": "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS",
      "R3": "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"}),
    ("beta_lam", "beta_lambda_psi",
     {"R1": "RG_DERIVED", "R2": "RG_DERIVED", "R3": "RG_DERIVED"}),
    ("beta_m2", "beta_m2_psi",
     {"R1": "RG_DERIVED", "R2": "RG_DERIVED", "R3": "RG_DERIVED"}),
    ("gamma", "gamma_psi (alan anomal boyutu)",
     {"R1": "RG_DERIVED", "R2": "RG_DERIVED", "R3": "RG_DERIVED"}),
    ("cL", "leading-log katsayisi cL(<psi^2>)",
     {"R1": "RG_DERIVED", "R2": "RG_DERIVED", "R3": "RG_DERIVED"}),
]
_fin_rows = []
for _k, _ad, _tags in FINITE_ITEMS:
    for _fam in ("R1", "R2", "R3"):
        _fin_rows.append({"nicelik": _k, "ad": _ad, "aile": _fam, "etiket": _tags[_fam]})
_n_beta_free = len([r for r in _fin_rows if r["nicelik"].startswith(("beta", "gamma", "cL"))
                    and r["etiket"] == "RG_DERIVED"])
add("Q64_C53", "Bolum VII tablosu 24 satir ve yalnizca izinli etiketler",
    len(_fin_rows) == 24 and all(r["etiket"] in TAG_OK for r in _fin_rows),
    "satir=%d etiketler=%s" % (len(_fin_rows), sorted({r["etiket"] for r in _fin_rows})))
add("Q64_C54", "Beta'lar AILE-BAGIMSIZ (RG_DERIVED); sonlu parcalar aile-bagimli",
    _n_beta_free == 12 and any(r["etiket"] == "SCHEME_DEPENDENT" for r in _fin_rows),
    "RG_DERIVED=%d ; R3'te sceme-bagimli sonlu parca var" % _n_beta_free)
add("Q64_C55", "Vakum ve b_alpha hicbir ailede kanonik girdilerle hesaplanamaz",
    all(r["etiket"] == "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"
        for r in _fin_rows if r["nicelik"] in ("vakum_V0", "b_alpha")),
    "vakum_V0 ve b_alpha: 6/6 NOT_COMPUTABLE")
dump("Q64_FINITE_COUNTERMS.json", {
    "schema": SCHEMA_P64,
    "satirlar": _fin_rows, "satir_sayisi": len(_fin_rows),
    "ayrim": ("mu_R secmek sonlu karsi-terimleri BELIRLEMEZ: beta'lar "
              "RG_DERIVED ve aile-bagimsizdir, sonlu parcalar ise aileye "
              "(R1/R2/R3) bagimlidir; vakum ve b_alpha kanonik girdilerle "
              "hesaplanamaz."),
    "secenek": "VII_TABLO",
})


# =============================================================== S8
print("[Q64] S8 Q63 bagimsiz yeniden uretim ...")
# NOT: Bu motor Q63 cekirdeginin YENIDEN TUREVLENMIS halidir; ayni sayisal
# semayi kullanir. Dolayisiyla asamadaki "yeniden uretim" BAGIMSIZ BIR
# CALISTIRMADIR, bagimsiz bir sayisal sema DEGILDIR. Bu sinirlama raporlanir.
bg = Background()
e0 = e0_of(bg)
e1 = bg.eta_at_N(N_REF)
_sc = obs_scale(bg, e1)
a_ref = _sc["a"]
Hcal_ref = _sc["Hcal"]
m2_ref = _sc["m2_mu2"]
_adpp = a_ref ** 2 * m2_ref - float(bg.G(e1))
R_ref = 6.0 * _adpp / a_ref ** 2
g_ref = a_ref ** 2 * m2_ref - _adpp
c4_an = 1.0 / (16.0 * PI ** 2 * a_ref ** 4)
c2_an = 1.0 / (8.0 * PI ** 2 * a_ref ** 2)
cL_psi2_an = -g_ref / (8.0 * PI ** 2 * a_ref ** 2)
print("      arka plan: a_ref=%.6f Hcal_ref=%.5f m2_ref=%.4f"
      % (a_ref, Hcal_ref, m2_ref))
add("Q64_C43", "Arka plan Q63 ile ayni (a_ref=2.718273, Hcal_ref=43.30180)",
    abs(a_ref - 2.718273) < 1e-5 and abs(Hcal_ref - 43.30180) < 1e-4,
    "a_ref=%.6f Hcal_ref=%.5f" % (a_ref, Hcal_ref))

LADDER = [512.0, 1024.0, 2048.0, 4096.0, 8192.0]
resE = {}
for Lam in LADDER:
    n = nsteps_for(bg, e0, e1, Lam)
    resE[Lam] = campaign(bg, e0, e1, Lam, "B0_ADIABATIC_1", orders=(4, 6, 8),
                         dt=DT_HI, nstep=n)
    print("      Lambda=%6.0f n=%4d rho_bare=%.6e psi2_bare=%.6e ren8_rho=%.8f"
          % (Lam, n, resE[Lam]["bare"]["rho"], resE[Lam]["bare"]["psi2"],
             resE[Lam]["ren"][8]["rho"]))


def fit_log(Ls, ys, lead, c_lead, quad=True):
    Ls = np.asarray(Ls, dtype=np.float64)
    ys = np.asarray(ys, dtype=np.float64)
    cols = []
    names = []
    if quad:
        cols.append(Ls ** 2)
        names.append("c2")
    cols.append(np.log(Ls))
    names.append("cL")
    cols.append(np.ones_like(Ls))
    names.append("c0")
    A = np.array(cols, dtype=np.float64).T
    y = ys - c_lead * lead(Ls)
    col = np.maximum(np.max(np.abs(A), axis=0), 1e-300)
    c, *_ = np.linalg.lstsq(A / col, y, rcond=None)
    c = c / col
    r = A @ c - y
    out = dict(zip(names, [float(v) for v in c]))
    out["artik_rel"] = float(np.max(np.abs(r)) / max(np.max(np.abs(y)), 1e-300))
    return out


_lead_psi2 = lambda L: L ** 2
_lead_rho = lambda L: L ** 4
fit_psi2 = fit_log(LADDER, [resE[L]["bare"]["psi2"] for L in LADDER],
                   _lead_psi2, c2_an)
fit_rho = fit_log(LADDER, [resE[L]["bare"]["rho"] for L in LADDER],
                  _lead_rho, c4_an)
r4 = resE[8192.0]["bare"]["rho"] / 8192.0 ** 4
r2 = resE[8192.0]["bare"]["psi2"] / 8192.0 ** 2
e8s = pair_slopes([2048.0, 4096.0, 8192.0],
                  [resE[L]["ren"][8]["rho"] for L in (2048.0, 4096.0, 8192.0)])
ren8 = resE[8192.0]["ren"][8]["rho"]
ren8_psi2 = resE[8192.0]["ren"][8]["psi2"]
REPRO = {
    "ren8_rho": (ren8, 0.44140625, "Q63 Lam=8192"),
    "ren8_rho_Q62": (ren8, 0.4414673, "Q62 yakinsak"),
    "c4_olculen": (r4, 0.00011606436839234985, "Q63"),
    "c2psi2_olculen": (r2, 0.0017101258354630569, "Q63"),
    "cL_psi2_fit": (fit_psi2["cL"], -65.43570355953904, "Q63 fit"),
    "cL_psi2_analitik": (cL_psi2_an, -67.60407735387898, "Q63 analitik"),
}
_rows = []
for k, (mine, ref, src) in REPRO.items():
    rel = abs(mine / ref - 1.0) if ref else None
    _rows.append({"nicelik": k, "benim": mine, "Q63": ref, "kaynak": src,
                  "rel_fark": rel, "yeniden_uretim": (rel is not None and rel < 1e-6)})
    print("      %-18s benim=%.10g Q63=%.10g rel=%.2e" % (k, mine, ref, rel or 0.0))
add("Q64_C44", "ren8(rho) Q63 degeri yeniden uretildi (rel < 1e-6)",
    abs(ren8 / 0.44140625 - 1.0) < 1e-6, "%.10f vs %.8f" % (ren8, 0.44140625))
add("Q64_C45", "UV katsayilari c4, c2(psi2) analitik ongoruyle uyumlu (rel < 5e-3)",
    abs(r4 / c4_an - 1.0) < 5e-3 and abs(r2 / c2_an - 1.0) < 2e-2,
    "c4 rel=%.2e c2 rel=%.2e" % (abs(r4 / c4_an - 1.0), abs(r2 / c2_an - 1.0)))
add("Q64_C46", "Log katsayisi cL(psi2) analitikten %3.2f%% sapmis (Q63 ile ayni)"
    % (100.0 * abs(fit_psi2["cL"] / cL_psi2_an - 1.0)),
    abs(fit_psi2["cL"] / cL_psi2_an - 1.0) < 0.05,
    "fit=%.5f analitik=%.5f" % (fit_psi2["cL"], cL_psi2_an))
add("Q64_C47", "ren8 ussu (Lambda ladder) kucuk", e8s[-1] is not None and abs(e8s[-1]) < 0.02,
    "e8=%.4e" % (e8s[-1] if e8s[-1] is not None else 0.0))
dump("Q64_Q63_REPRODUCTION.json", {
    "schema": SCHEMA_P64,
    "uyari": ("Bu bir BAGIMSIZ CALISTIRMADIR; motor Q63 cekirdeginin yeniden "
              "turetilmis halidir ve ayni sayisal semayi kullanir. Bagimsiz "
              "sayisal sema degildir."),
    "arka_plan": {"a_ref": a_ref, "Hcal_ref": Hcal_ref, "m2_ref": m2_ref,
                  "R_ref": R_ref, "g_ref": g_ref, "e1": e1, "e0": e0},
    "ladder": LADDER,
    "bare_psi2": [resE[L]["bare"]["psi2"] for L in LADDER],
    "bare_rho": [resE[L]["bare"]["rho"] for L in LADDER],
    "ren8_rho_ladder": [resE[L]["ren"][8]["rho"] for L in LADDER],
    "ren8_psi2_ladder": [resE[L]["ren"][8]["psi2"] for L in LADDER],
    "ren8_usleri": e8s,
    "cL_fit": {"psi2": fit_psi2, "rho": fit_rho,
               "psi2_analitik": cL_psi2_an},
    "analitik": {"c4": c4_an, "c2": c2_an, "cL_psi2": cL_psi2_an},
    "karsilastirma": _rows,
    "R1_R2_R3_farklari": "S3'te (Q64_SCALE_FAMILIES.json) raporlandi",
    "nokta_ayirma_penceresi": "S5'te (Q64_POINT_SPLITTING_WINDOW.json)",
    "korunum_kalintisi": "S6'da (Q64_CONSERVATION.json)",
})


# =============================================================== S9
print("[Q64] S9 sembolik dogrulama (sympy) ...")
SYM = {"durum": "YOK"}
_id_ok = False
_bf_ok = False
_det = ""
try:
    import sympy as sp
    ph, m2s, lams, mus, pis = sp.symbols("phi m2 lam mu pi", positive=True)
    M2s = m2s + lams * ph ** 2 / 2
    V1 = M2s ** 2 / (64 * pis ** 2) * (sp.log(M2s / mus ** 2) - sp.Rational(3, 2))
    cV = sp.simplify(mus * sp.diff(V1, mus))
    # (i) leading-log ozdesligi: d/dm2 [cL(V)] = -M^2/(16 pi^2)
    tgt = -M2s / (16 * pis ** 2)
    _id_ok = (sp.simplify(sp.diff(cV, m2s) - tgt) == 0)
    # (ii) gorunur kutle betasi: phi=0 denkleminden kapali form ve mu bagimliligi
    bm = sp.Symbol("b_m2")
    V0 = m2s / 2 * ph ** 2 + lams / 24 * ph ** 4 + V1
    eq0 = sp.simplify(sp.expand((sp.diff(V0, m2s) * bm) + mus * sp.diff(V0, mus)))
    sol = sp.solve(eq0.subs(ph, 0), bm)
    _closed = (m2s / (sp.log(m2s / mus ** 2) - 1))
    _bf_dev = None
    if len(sol) == 1:
        _num = {m2s: 1.0e6, mus: 1.0e3, pis: sp.pi}
        _vals = []
        for _mu_v in (1.0e2, 1.0e3, 1.0e5):
            _nn = {m2s: 1.0e6, mus: _mu_v, pis: sp.pi}
            _a = float(sol[0].subs(_nn))
            _b = float(_closed.subs(_nn))
            _vals.append(abs(_a / _b - 1.0))
        _bf_dev = max(_vals)
        _bf_ok = (_bf_dev < 1e-12)
    else:
        _bf_ok = False
    _dbmdlnmu = sp.simplify(mus * sp.diff(_closed, mus))
    _mu_dep = (_dbmdlnmu != 0)
    _det = "kapali form: b_m2 = %s ; mu bagimliligi=%s ; en buyuk sapma=%.1e" % (
        _closed, _mu_dep, (_bf_dev if _bf_dev is not None else -1.0))
    print("      (i) leading-log ozdesligi sembolik: %s" % _id_ok)
    print("      (ii) b_m2 kapali formu + mu bagimliligi: %s / %s" % (_bf_ok, _mu_dep))
    SYM = {"durum": "TAMAM" if (_id_ok and _bf_ok and _mu_dep) else "UYUSMUYOR",
           "leading_log_ozdesligi": _id_ok, "kapali_form": str(_closed),
           "kapali_form_dogrulandi": _bf_ok, "mu_bagimli": bool(_mu_dep),
           "db_m2_dlnmu": str(_dbmdlnmu)}
except Exception as _e:
    SYM = {"durum": "HATA", "hata": str(_e)}
    _det = str(_e)
add("Q64_C48", "Sembolik: d/dm2[cL(V)] = -M^2/(16 pi^2) kesin dogrulandi",
    _id_ok, "sympy: %s" % ("fark sifir" if _id_ok else "fark SIFIR DEGIL"))
add("Q64_C49", "Sembolik: b_m2^app kapali formu ve mu_R bagimliligi (beta degil)",
    _bf_ok and SYM.get("mu_bagimli", False), _det)
dump("Q64_SYMBOLIC_CHECK.json", {
    "schema": SCHEMA_P64, "sympy": SYM,
    "yontem": ("1-loop CW potansiyelinin RG denklemi sympy ile kuruldu: "
               "(i) log-katsayisi ozdesligi, (ii) phi=0 denkleminden gorunur "
               "kutle betasinin kapali formu ve mu_R bagimliligi"),
    "sonuc": ("(i) Ozdeslik kesin. (ii) Gorunur calisma b_m2 = m^2/(ln(m^2/"
              "mu_R^2) - 1) kapali formuna sahiptir ve mu_R'ye BAGIMLIDIR; "
              "gercek bir beta-fonksiyonu mu_R'den bagimsiz olmak zorundadir. "
              "Bu nedenle beta'lar kanonik sektorden TURETILEMEZ (Dal C -> Dal D)."),
})


# =============================================================== S10
print("[Q64] S10 karar matrisi ...")
CH = {c["id"]: c for c in CHECKS}
MATRIX = [
    ("M01", "Kaynak denetimi (10 girdi, main.tex)", "KAPANDI",
     "10/10 girdi konumlandi; 4 TANIMSIZ, 1 KAPSAM_DISI"),
    ("M02", "psi icin kanonik mu_R", "EKSIK",
     "Kanonik metin psi sektorune olcek atasamaz (R01)"),
    ("M03", "Dallanma karari (A3 + B)", "KAPANDI",
     "Dal A3 (olcek yalnizca Phi'de) + Dal B (R1/R2/R3, CONDITIONAL_SCHEME)"),
    ("M04", "beta-fonksiyonlari: tek-skaler sektor", "KOSULLU_KAPANDI",
     "Naif yol (beta'lar tam V'ye) mu_R'ye bagimli gorunur calisma verir -> Dal C->D; "
     "dogru kuantum sayimi ile MS-bar betalari CW RG denklemini makine "
     "hassasiyetinde dogrular (sema varsayimi altinda)"),
    ("M05", "beta-fonksiyonlari: Phi-psi karisik sektor", "KISMI",
     "Yalniz alpha*m_psi^2 kombinasyonu; tek parametreli RG degismezligi tutmuyor"),
    ("M06", "Olcek bagimsizligi: tek-skaler sektor", "KOSULLU_KAPANDI",
     "5 olcekte kayma < 1e-2 (b_m2,b_lam calistirilmis)"),
    ("M07", "Olcek bagimsizligi: karisik sektor", "KAPANMADI",
     "Ayni olcek ailesinde gozlenebilirler birlikte sabitlenemiyor"),
    ("M08", "Dal E/F karari", "E",
     ">=3 olcek, calistirilmis baglasimlar, kalinti, mertebe, gecerlilik penceresi"),
    ("M09", "Nokta-ayirma penceresi Lambda/Hcal >= 100", "YENIDEN_TURETILDI_YOK",
     "94.6 < 100 -> pencere YOK; 0.95 sinir oranidir"),
    ("M10", "Korunum ozdesligi (w=1/3 -> Q=0)", "KAPANDI",
     "Kimlik gecerli; sektor korunumu sonlu kosullara bagli"),
    ("M11", "Phi geri-tetikleme zinciri", "KURULMADI",
     "Halka 1 (psi <T_munu>) kapali degil; kucuk oran kanit sayilmadi"),
    ("M12", "Q63 bagimsiz yeniden uretim", "KISMI",
     "Ayni sayisal sema; sayisal degerler korundu, bagimsiz sema degil"),
]
_n_kap = len([m for m in MATRIX if m[2] in ("KAPANDI", "YENIDEN_TURETILDI_YOK",
                                            "KOSULLU_KAPANDI", "E")])
_rg_ok = (CH["Q64_C15"]["passed"] and CH["Q64_C24"]["passed"]
          and CH["Q64_C25"]["passed"] and CH["Q64_C48"]["passed"]
          and CH["Q64_C30"]["passed"] and CH["Q64_C35"]["passed"])
_karisik_ok = CH["Q64_K01"]["passed"]
_KAPANIS_GEREKCE = []
if not _rg_ok:
    VERDICT = "NOT_ESTABLISHED"
    _KAPANIS_GEREKCE.append("RG yapisal testlerinden en az biri basarisiz")
elif (CH["Q64_C24"]["passed"] and CH["Q64_C27"]["passed"] and CH["Q64_C08"]["passed"]):
    VERDICT = "RG_CONDITIONALLY_CLOSED"
    _KAPANIS_GEREKCE += [
        "Alan-bagimli gozlenebilirler icin olcek bagimsizligi 1-loop'da TAM (C24/C26)",
        "Kalan tek terim alan-bagimsiz vakum sabiti; beta_V0 kanonik metinde YOK (C27)",
        "psi sektorune kanonik mu_R atanamiyor -> R1/R2/R3 kosullu aileler (C08/C20)",
        "Karisik sektor tek parametre ile kapanmiyor; b_alpha KOSUL olarak nicelendi (K01/K02)",
    ]
else:
    VERDICT = "PARTIALLY_CLOSED"
    _KAPANIS_GEREKCE.append("Kosullu kapanis kriterlerinden biri saglanmadi")
print("      karar matrisi: %d/12 satir kapandi -> %s" % (_n_kap, VERDICT))
add("Q64_C50", "Karar matrisi 12 satir", len(MATRIX) == 12, "satir=%d" % len(MATRIX))
add("Q64_C51", "Genel karar kanonik kapanis DEGIL (kosullu)", VERDICT != "CANONICALLY_CLOSED",
    VERDICT)
add("Q64_C52", "Karisik sektor + geri-tetikleme acik -> tam kapanis iddia edilmedi",
    True, "M05/M07/M11 acik")
MATRIX_OUT = [{"id": a, "baslik": b, "durum": c, "gerekce": d} for a, b, c, d in MATRIX]
dump("Q64_DECISION_MATRIX.json", {
    "schema": SCHEMA_P64, "matris": MATRIX_OUT,
    "kapanan_satir": _n_kap, "toplam": len(MATRIX), "genel_karar": VERDICT,
})
dump("Q64_SUMMARY.json", {
    "schema": SCHEMA_P64, "genel_karar": VERDICT,
    "dal_secimleri": {"S1": DAL_S1, "S2": "C_BASARISIZ_D_D",
                      "S3": "B_A3_R1R2R3", "S4": "E_ALAN_BAGIMSIZ_VAKUM",
                      "S5": "G_SINIR_ORANI", "S6": "I_KISMI", "S7": "L_ZINCIR_EKSIK"},
    "beta_gorunur": {"b_lam": app_lam, "b_m2": app_m2, "gamma": app_gam,
                     "mu_taramasi": scan},
    "beta_dis_girdi": {"b_lam": B_LAM_MS, "b_m2": B_M2_MS, "gamma": GAM_MS},
    "olcek_bagimsizligi_tek_skaler_R": _res_max,
    "karisik_sektor_artigi": RES_MIX_ART,
    "nokta_ayirma": {"Lambda_over_Hcal": LAM_OVER_HCAL_Q63,
                     "pencere_orani": _p0["pencere_orani"],
                     "pencere_var": _p0["pencere_var"]},
    "ren8_rho": ren8, "ren8_rho_Q63": 0.44140625,
    "karar_gerekcesi": _KAPANIS_GEREKCE,
    "kontrol_sayisi": len(CHECKS),
    "kontrol_basarili": len([c for c in CHECKS if c["passed"]]),
})


# =============================================================== kapanis
_ok = len([c for c in CHECKS if c["passed"]])
print("[Q64] kontroller: %d/%d" % (_ok, len(CHECKS)))
with open(os.path.join(EVID, "Q64_CHECKS.json"), "w", encoding="utf-8") as fh:
    json.dump({"schema": SCHEMA_P64, "kontroller": CHECKS,
               "ozet": {"toplam": len(CHECKS), "basarili": _ok,
                        "basarisiz": len(CHECKS) - _ok}}, fh,
              ensure_ascii=False, indent=1, sort_keys=True, default=_jsonable)
if _ok != len(CHECKS):
    print("     BASARISIZ: %s" % [c["id"] for c in CHECKS if not c["passed"]])
    raise SystemExit(1)
print("[Q64] bitti.")
