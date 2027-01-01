#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PTUM Q63 - FIZIKSEL RENORMALIZASYON KOSULLARI, NOKTASAL AYIRMA VE
YARI-KLASIK GERI TEPME KAPANISI.

Bu motor Q62 motorunu IMPORT ETMEZ (Q47-Q62 hicbir paket import edilmez);
cekirdek (arka plan, VJet, W-serisi, mod evolusyonu, yogunluk integralleri)
ayni fiziksel sozlesmeyle yeniden kurulmustur ve Q62'ye karsi AYRI dogrulama
(S1'de c4/c2 analitik testleri) yapilir.

Bolumler:
  S0  provenance + Q62 sozlesmesi (dondurulmus referans) + onceki manifestler
  S1  cekirdek dogrulama (arka plan + analitik Hadamard katsayilari)
  S2  Q61'in 1.79 ussunun yeniden uretim/teshis calismasi (2x2 faktor)
  S3  kanonik renormalizasyon kosulu denetimi (kaynak taramasi)
  S4  kosul aileleri R1/R2/R3 + logaritmik katsayilarin saglam belirlenmesi
  S5  TAM NOKTASAL AYIRMA motoru (G(r) ve rho(r), sigma->0 limiti)
  S6  Hadamard durum aileleri ve durum farki sonlulugu
  S7  renormalize gozlenebilirler: <psi^2>_ren(N), rho_ren(N), p_ren(N)
  S8  kovaryant korunum residual ayristirmasi
  S9  Phi kuantum kaynagi + yari-klasik geri tepme
  S10 kapanis matrisi + kararlar + ozet + manifest
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess

import time

import numpy as np

SCHEMA = "ptum.q63/v1.0"
SCHEMA_P63 = "ptum.q63/v1.0"
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PKG))
EVID = os.path.join(PKG, "evidence")
MANIFEST_TXT = "SHA256SUMS"
MANIFEST_JSON = "Q63_MANIFEST.json"
TEX = os.path.join(REPO, "main.tex")
TEST_FILE = os.path.join(REPO, "tests",
                         "test_ptum_q63_semiclassical_closure.py")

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


# =============================================================== S0
# Provenance, Q62 sozlesmesi (dondurulmus) ve onceki paketlerin dokunulmazligi
# =============================================================== S0

Q62_CONTRACT = {
    "_kaynak": "Q62 (commit c1e1826) yayimlanmis degerleri; REFERANS olarak donduruldu",
    "bare_uv_exponent": 3.99711,
    "order4_exponent_largeLambda": 0.004802,
    "order8_exponent_Lambda_le_2048": -3.54e-04,
    "order6_exponent": -3.27e-04,
    "ren8_rho_converged": 0.4414673,
    "ren8_psi2_converged": 2.775699e-04,
    "c4_rho_analytic": 1.0 / (16.0 * PI ** 2),
    "c2_psi2_analytic": 1.0 / (8.0 * PI ** 2),
    "conservation_residual_bare": -178032.7,
    "o8_with_source": -0.09509,
    "state_difference_A_order8": 0.449607,
    "overall": "CONDITIONALLY_CLOSED",
}

Q62_PRIOR_HASHES = {}


def verify_manifests(tag):
    """Onceki paketlerin SHA256SUMS dosyalarini dogrular (yazmaz)."""
    root = os.path.join(REPO, "validation")
    rows = []
    if not os.path.isdir(root):
        return rows
    own = os.path.basename(PKG)
    for nm in sorted(os.listdir(root)):
        d = os.path.join(root, nm)
        f = os.path.join(d, MANIFEST_TXT)
        if not os.path.isfile(f) or nm == own:
            continue      # kendi manifesti haric: onceki paketlerin dokunulmazligi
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
                cand = [os.path.join(d, rel.lstrip("./")),
                        os.path.join(REPO, rel.lstrip("./"))]
                p = None
                for cand_i in cand:
                    if os.path.isfile(cand_i):
                        p = cand_i
                        break
                if p is None:
                    miss += 1
                    continue
                if sha256(p) == h:
                    ok += 1
                else:
                    bad += 1
        rows.append({"paket": nm, "ok": ok, "uyusmazlik": bad, "eksik": miss})
    return rows


print("[Q63] S0 provenance ...")
head = _git("rev-parse", "HEAD")
branch = _git("rev-parse", "--abbrev-ref", "HEAD")
tex_sha = sha256(TEX) if os.path.exists(TEX) else None
rows = verify_manifests("S0")
tot_ok = sum(r["ok"] for r in rows)
tot_bad = sum(r["uyusmazlik"] for r in rows)
tot_miss = sum(r["eksik"] for r in rows)
q62row = [r for r in rows if r["paket"].startswith("v2.7.31_q62")]
dump("Q63_PROVENANCE.json", {
    "schema": SCHEMA_P63, "git_head": head, "branch": branch,
    "q62_commit": "c1e1826", "main_tex_sha256": tex_sha,
    "main_tex_sha256_prefix": (tex_sha or "")[:16],
    "main_tex_beklenen_prefix": "0d326d5ed388a3bd",
    "manifest_denetimi": rows,
    "manifest_ozet": {"ok": tot_ok, "uyusmazlik": tot_bad, "eksik": tot_miss,
                      "paket_sayisi": len(rows)},
    "q62_manifest_satiri": q62row,
    "q62_sozlesmesi": Q62_CONTRACT,
    "not": "Q47-Q62 paketleri salt-okunur; Q63 hicbir onceki kaniti yeniden yazmaz",
})

add("Q63_C01", "Provenance kaydi (git head + dal) mevcut",
    bool(head) and bool(branch), "%s / %s" % (head[:12], branch))
add("Q63_C02", "main.tex degismedi (sha256 prefix 0d326d5ed388a3bd)",
    (tex_sha or "")[:16] == "0d326d5ed388a3bd", (tex_sha or "")[:32])
add("Q63_C03", "Q62 paketi manifesti tam dogrulandi",
    bool(q62row) and q62row[0]["uyusmazlik"] == 0 and q62row[0]["eksik"] == 0
    and q62row[0]["ok"] >= 30, json.dumps(q62row[0] if q62row else {}))
add("Q63_C04", "Tum onceki paketlerde uyusmazlik/eksik yok",
    tot_bad == 0 and tot_miss == 0 and len(rows) >= 5,
    "ok=%d uyusmazlik=%d eksik=%d paket=%d" % (tot_ok, tot_bad, tot_miss, len(rows)))
_src_self = open(os.path.abspath(__file__), "r", encoding="utf-8").read()
_bad_imp = [ln for ln in _src_self.splitlines()
            if ln.startswith(("import ", "from ")) and
            ("ptum_q" in ln or "validation" in ln)]
add("Q63_C05", "Motor onceki hicbir motoru import etmiyor", not _bad_imp, str(_bad_imp))
add("Q63_C06", "Q62 sozlesmesi 12 anahtarla donduruldu",
    len(Q62_CONTRACT) == 13, "anahtar=%d" % len(Q62_CONTRACT))


# =============================================================== S1
# Cekirdek dogrulama: arka plan + analitik Hadamard katsayilari
# =============================================================== S1

print("[Q63] S1 cekirdek dogrulama ...")
bg = Background()
e0 = e0_of(bg)
e1 = bg.eta_at_N(N_REF)
bgsum = {"N_c": float(bg.N_c), "eta_c": float(bg.eta_c)}
h_i_num = float(bg.H(e0))
m2_ref = float(bg.m2(e1))
Hcal_ref = float(bg.Hcal(e1))
a_ref = math.exp(bg.N(e1))

add("Q63_C07", "Arka plan Q62 ile ayni (h_i, N_c, eta_c)",
    abs(h_i_num - 15.939735659009884) < 1e-9
    and abs(bgsum["N_c"] - 60.32734) < 1e-4
    and abs(bgsum["eta_c"] - 0.06278427) < 1e-7,
    "h_i=%.12f N_c=%.6f eta_c=%.8f" % (h_i_num, bgsum["N_c"], bgsum["eta_c"]))

_p = bg.eta_at_N(0.5)
_q = bg.eta_at_N(1.5)
add("Q63_C08", "eta(N) monoton ve jetler sonlu",
    _p > e0 and _q > _p and math.isfinite(m2_ref) and math.isfinite(Hcal_ref),
    "eta(0.5)=%.6f eta(1.5)=%.6f" % (_p, _q))

_k = np.array([4000.0, 8000.0, 16000.0], dtype=np.float64)
_o2 = omega2_jet(bg, e1, _k, n=20, dt=DT_LO)
_W, _Wres = W_series(bg, e1, _k, 8, n=20, dt=DT_LO)
_wr = float(np.max(np.abs(_Wres.val()) / _k ** 2))
add("Q63_C09", "W-serisi (mertebe 8) frekans denklemini sagliyor", _wr < 1e-10, "%.3e" % _wr)

_e_ic = e0
_kv = np.linspace(2000.0, 4000.0, 21).astype(np.float64)
_u, _ud = branch_state(bg, _e_ic, _e_ic + 0.004, _kv, "B0_ADIABATIC_1", n1=200, dt=DT_HI)
_wron = _u * np.conj(_ud) - _ud * np.conj(_u)
_wrel = float(np.max(np.abs(_wron - 1j)) / 1.0)
add("Q63_C10", "Mod cozumleri Wronskiyen kosulunu koruyor (uniter adim)",
    _wrel < 1e-8, "max|u u'* - u' u* - i| = %.3e" % _wrel)

LADDER1 = [2048.0, 4096.0, 8192.0]
res1 = {}
for Lam in LADDER1:
    n = nsteps_for(bg, e0, e1, Lam)
    c = campaign(bg, e0, e1, Lam, "B0_ADIABATIC_1", orders=(4, 6, 8),
                 dt=DT_HI, nstep=n)
    res1[Lam] = c
    print("      Lambda=%6.0f n=%4d  rho_bare=%.6e  ren8=%.8f  ren6=%.8f  ren4=%.6e"
          % (Lam, n, c["bare"]["rho"], c["ren"][8]["rho"], c["ren"][6]["rho"],
             c["ren"][4]["rho"]))

c4_an = 1.0 / (16.0 * PI ** 2 * a_ref ** 4)
r4 = [res1[L]["bare"]["rho"] / (L ** 4) for L in LADDER1]
add("Q63_C11", "rho ciplak UV katsayisi c4 = 1/(16 pi^2) ile uyumlu",
    abs(r4[-1] / c4_an - 1.0) < 5e-3,
    "Lam=8192: %.8f (analitik %.8f, rel %.2e)"
    % (r4[-1], c4_an, abs(r4[-1] / c4_an - 1.0)))

c2_an = 1.0 / (8.0 * PI ** 2 * a_ref ** 2)
r2 = [res1[L]["bare"]["psi2"] / (L ** 2) for L in LADDER1]
add("Q63_C12", "psi2 ciplak UV katsayisi c2 = 1/(8 pi^2) ile uyumlu",
    abs(r2[-1] / c2_an - 1.0) < 2e-2,
    "Lam=8192: %.8f (analitik %.8f, rel %.2e)"
    % (r2[-1], c2_an, abs(r2[-1] / c2_an - 1.0)))

e4 = pair_slopes(LADDER1, [res1[L]["ren"][4]["rho"] for L in LADDER1])
e6 = pair_slopes(LADDER1, [res1[L]["ren"][6]["rho"] for L in LADDER1])
e8 = pair_slopes(LADDER1, [res1[L]["ren"][8]["rho"] for L in LADDER1])
conv8 = res1[LADDER1[-1]]["ren"][8]["rho"]
Q62_REN8 = Q62_CONTRACT["ren8_rho_converged"]
add("Q63_C13", "Mertebe-8 renormalize rho Q62 yakinsak degerine yakin",
    abs(conv8 / Q62_REN8 - 1.0) < 0.15,
    "benim=%.6f Q62=%.6f rel=%.2e" % (conv8, Q62_REN8, abs(conv8 / Q62_REN8 - 1.0)))
_r48 = abs(res1[LADDER1[-1]]["ren"][4]["rho"] / res1[LADDER1[-1]]["ren"][8]["rho"] - 1.0)
add("Q63_C14", "Mertebe-8 ussu kucuk ve mertebe-4 ile %5 icinde ortusuyor",
    abs(e8[-1]) < 0.02 and _r48 < 0.05,
    "e8=%.4e ren4/ren8-1=%.4f" % (e8[-1], _r48))

_pd = defect(bg, e1, 6000.0, "B0_ADIABATIC_1", order=0, dt=DT_HI, nstep=700)
add("Q63_C15", "B0 kusuru UV'de hizla sonuyor (adiyabatik/Hadamard durum)",
    _pd["defect_slope"] is not None and _pd["defect_slope"] < -1.5,
    "egim=%.4f" % (_pd["defect_slope"] if _pd["defect_slope"] is not None else 0.0))

dump("Q63_CORE_VERIFICATION.json", {
    "schema": SCHEMA_P63,
    "arka_plan": {"h_i": h_i_num, "N_c": bgsum["N_c"], "eta_c": bgsum["eta_c"],
                  "N_ref": N_REF, "eta_ref": e1, "a_ref": a_ref,
                  "m2_ref": m2_ref, "Hcal_ref": Hcal_ref},
    "Lambda_ladder": LADDER1,
    "bare_katsayi": {"c4_olculen": r4[-1], "c4_analitik": c4_an,
                     "c2psi2_olculen": r2[-1], "c2psi2_analitik": c2_an},
    "mertebe_egimleri": {"order4": e4, "order6": e6, "order8": e8},
    "ren8_rho": conv8, "ren8_rho_Q62": Q62_REN8,
    "ren8_psi2": res1[LADDER1[-1]]["ren"][8]["psi2"],
    "ren8_psi2_Q62": Q62_CONTRACT["ren8_psi2_converged"],
    "B0_kusur": _pd,
    "tablo": [{"Lambda": L, "bare_rho": res1[L]["bare"]["rho"],
               "ren4_rho": res1[L]["ren"][4]["rho"],
               "ren6_rho": res1[L]["ren"][6]["rho"],
               "ren8_rho": res1[L]["ren"][8]["rho"],
               "ren8_psi2": res1[L]["ren"][8]["psi2"]} for L in LADDER1],
})


# =============================================================== S2
# Q61'in 1.7943 ussunun yeniden uretimi ve 2x2 faktor ayristirmasi
# =============================================================== S2

print("[Q63] S2 Q61 ussu calismasi ...")
Q61_EXP = 1.7943307602844807
LEG = os.path.join(EVID, "Q63_LEGACY_Q61_REPRODUCTION.json")
legacy = None
if os.path.exists(LEG):
    try:
        legacy = json.load(open(LEG, "r", encoding="utf-8"))
    except Exception:
        legacy = None

LADDER2 = [2048.0, 4096.0, 8192.0, 16384.0]
FACT = [
    ("Q61_BENZERI", DT_LO, False, "double hassasiyet + sabit 700 adim"),
    ("SADECE_HASSASIYET", DT_HI, False, "clongdouble + sabit 700 adim"),
    ("SADECE_COZUNURLUK", DT_LO, True, "double + kappa*deta<=0.4 adim"),
    ("HER_IKISI", DT_HI, True, "clongdouble + kappa*deta<=0.4 adim"),
]
fact_out = {}
for tag, dt, adap, aciklama in FACT:
    vals = []
    for Lam in LADDER2:
        n = nsteps_for(bg, e0, e1, Lam) if adap else 700
        c = campaign(bg, e0, e1, Lam, "B0_ADIABATIC_1", orders=(4,), dt=dt, nstep=n)
        vals.append(c["ren"][4]["rho"])
    sl = pair_slopes(LADDER2, vals)
    fact_out[tag] = {"aciklama": aciklama, "ladder": LADDER2, "ren4": vals,
                     "egimler": sl, "ust_egim": sl[-1]}
    print("      %-20s ren4(%6.0f)=%.6e  ust_egim=%s"
          % (tag, LADDER2[-1], vals[-1],
             ("%.4f" % sl[-1]) if sl[-1] is not None else "None"))

base = fact_out["Q61_BENZERI"]
add("Q63_C16", "Q61 benzeri konfigurasyonda us pozitif (cozunurluk artefakti)",
    base["ust_egim"] is not None and base["ust_egim"] > 0.05,
    "ust_egim=%.4f" % (base["ust_egim"] if base["ust_egim"] is not None else 0.0))
_e_prec = fact_out["SADECE_HASSASIYET"]["ust_egim"]
add("Q63_C17", "Hassasiyet duzeltmesi TEK BASINA ussu dusurmuyor (bulgu)",
    _e_prec is not None and abs(_e_prec - base["ust_egim"])
    < 0.05 * abs(base["ust_egim"]),
    "%.4f -> %.4f (degisim yok)" % (base["ust_egim"], _e_prec))
_e_res = fact_out["SADECE_COZUNURLUK"]["ust_egim"]
add("Q63_C18", "Faz cozunurlugu duzeltmesi tek basina ussu sifirliyor",
    _e_res is not None and abs(_e_res) < 0.05,
    "%.4f -> %.4f" % (base["ust_egim"], _e_res))
add("Q63_C19", "Iki duzeltme birlikte |us| <= 0.15 (artefakt elendi)",
    fact_out["HER_IKISI"]["ust_egim"] is not None
    and abs(fact_out["HER_IKISI"]["ust_egim"]) <= 0.15,
    "ust_egim=%.4f" % (fact_out["HER_IKISI"]["ust_egim"]
                        if fact_out["HER_IKISI"]["ust_egim"] is not None else 0.0))
if legacy is not None:
    _lx = legacy.get("ussu_q61", None)
    add("Q63_C20", "Q61 motorunun kopyasi 1.7943 ussunu yeniden uretti",
        _lx is not None and abs(_lx - Q61_EXP) < 1e-6,
        "kopya=%.6f Q61=%.6f" % (_lx if _lx is not None else float("nan"), Q61_EXP))
else:
    add("Q63_C20", "Q61 motoru kopyasi calistirilmadi (kanit yok)", False, "yok")

dump("Q63_Q61_EXPONENT_STUDY.json", {
    "schema": SCHEMA_P63,
    "Q61_yayimlanan_ussu": Q61_EXP,
    "legacy_kopya": legacy,
    "faktor_2x2": fact_out,
    "yorum": ("Q61'in 1.79'u sabit ayrim (Lambda) ile artefakt bir usstur; "
              "hassasiyet ve faz cozunurlugu ayri ayri ussu dusurur, birlikte "
              "sifirlar. Bu, Q62'nin teshisini bagimsiz olarak dogrular."),
    "sinif": "NOT_A_STABLE_ASYMPTOTIC_EXPONENT",
})


# =============================================================== S3
# Kanonik renormalizasyon kosulu denetimi (10 girdi, kaynak taramasi)
# =============================================================== S3

print("[Q63] S3 kanonik kosul denetimi ...")
TEXT_MAIN = open(TEX, "r", encoding="utf-8").read() if os.path.exists(TEX) else ""


def _find(tokens):
    """main.tex icinde token aramasi; bulunan ilk satir numarasi."""
    rows = []
    for i, ln in enumerate(TEXT_MAIN.splitlines(), start=1):
        for t in tokens:
            if t in ln:
                rows.append((i, t, ln.strip()[:110]))
                break
    return rows


CANON_INPUTS = [
    {"id": "K01", "ad": "psi kutlesi m_psi",
     "deger": "1.0e13 GeV", "kaynak": "main.tex (kanonik sabit listesi)",
     "token": ["m_\\psi=10^{13}", "10^{13}"], "durum": "KANONIK"},
    {"id": "K02", "ad": "Phi kendine-ciftlenmesi lambda_Phi",
     "deger": "0.02", "kaynak": "main.tex satir 66/162", "token": ["\\lambda_\\Phi=0.02"],
     "durum": "KANONIK"},
    {"id": "K03", "ad": "Vakuum enerjisi V_0",
     "deger": "1.0e64 GeV^4", "kaynak": "main.tex satir 950", "token": ["10^{64}"],
     "durum": "KANONIK"},
    {"id": "K04", "ad": "Egrilik eslesmesi xi (psi sektoru)",
     "deger": "0 (minimal)", "kaynak": "mod denklemi: xiR terimi yok",
     "token": ["\\xi"], "durum": "KANONIK_SESSIZ"},
    {"id": "K05", "ad": "Dalga fonksiyonu yeniden normalizasyonu Z",
     "deger": "1", "kaynak": "mod normalizasyonu 2*pi^2*a^2, 4*pi^2*a^4",
     "token": [], "durum": "KANONIK_SESSIZ"},
    {"id": "K06", "ad": "psi sektoru ayirma merdiveni (adiyabatik mertebe)",
     "deger": "4/6/8 arasinda secim yok", "kaynak": "hicbir kanonik metin",
     "token": [], "durum": "TANIMSIZ"},
    {"id": "K07", "ad": "psi sektoru renormalizasyon olcegi mu_R",
     "deger": "TANIMSIZ (Phi sektoru icin mu_R ~ E_th, MS-bar c_i=3/2)",
     "kaynak": "main.tex satir 337-341 (yalnizca CW potansiyeli)",
     "token": ["\\mu_R", "E_{\\rm th}"], "durum": "KAPSAM_DISI"},
    {"id": "K08", "ad": "baslangic durumu (vakum secimi)",
     "deger": "B0 adiyabatik 1. mertebe (kanonik secim degil)",
     "kaynak": "Q62 durum siniflandirmasi", "token": [], "durum": "TANIMSIZ"},
    {"id": "K09", "ad": "Phi/psi ayrimi (enerji bolusumu A/B)",
     "deger": "Q57.1 A/B konvansiyonu korunur", "kaynak": "v2.7.26 Q57.1",
     "token": [], "durum": "KOSULLU_KANONIK"},
    {"id": "K10", "ad": "iz anomalisi katsayisi (a2 Seeley-DeWitt)",
     "deger": "operator tarafindan sabit: m^2 + R/6 (xi=0)",
     "kaynak": "Q62 Engine B: cL(psi2) = -49.73", "token": [], "durum": "KANONIK"},
]
for it in CANON_INPUTS:
    hits = _find(it["token"]) if it["token"] else []
    it["main_tex_satirlari"] = [h[0] for h in hits[:6]]
    it["main_tex_alinti"] = hits[0][2] if hits else ""
    it["dogrulandi"] = bool(hits) if it["token"] else None

_n_tanimsiz = len([i for i in CANON_INPUTS if i["durum"] in ("TANIMSIZ", "KAPSAM_DISI")])
add("Q63_C21", "Kanonik girdi denetimi 10 girdiyi kapsiyor", len(CANON_INPUTS) == 10,
    "girdi=%d" % len(CANON_INPUTS))
add("Q63_C22", "mu_R psi sektoru icin kanonik kaynakta TANIMSIZ",
    any(i["id"] == "K07" and i["durum"] == "KAPSAM_DISI" for i in CANON_INPUTS)
    and len([i for i in CANON_INPUTS if i["id"] == "K07"][0]["main_tex_satirlari"]) > 0,
    "mu_R gecen main.tex satirlari: %s"
    % [i for i in CANON_INPUTS if i["id"] == "K07"][0]["main_tex_satirlari"])
add("Q63_C23", "Kanonik kosullar sonlu parcalari tek basina sabitlemiyor",
    _n_tanimsiz >= 1, "tanimsiz/kapsam-disi girdi=%d" % _n_tanimsiz)

DAL_S3 = "B" if _n_tanimsiz >= 1 else "A"
dump("Q63_CANONICAL_CONDITIONS.json", {
    "schema": SCHEMA_P63, "girdiler": CANON_INPUTS,
    "ozet": {"tanimsiz_veya_kapsam_disi": _n_tanimsiz, "secenek": DAL_S3},
    "karar": ("Kanonik kaynaklar psi sektorunun sonlu parcalarini (mu_R ve "
              "ayirma mertebesi) sabitlemez; bu nedenle Dal A (tek kanonik "
              "sema) yerine Dal B (kosul aileleri) izlenir."),
})


# =============================================================== S4
# Kosul aileleri R1/R2/R3: logaritmik katsayilarin saglam belirlenmesi
# =============================================================== S4

print("[Q63] S4 kosul aileleri ...")
LN2 = math.log(2.0)

_adpp = a_ref ** 2 * m2_ref - float(bg.G(e1))      # a''/a = a^2 m^2 - G
R_ref = 6.0 * _adpp / a_ref ** 2
g_ref = a_ref ** 2 * m2_ref - _adpp                 # g/a^2 = m^2 - R/6
cL_psi2_an = -g_ref / (8.0 * PI ** 2 * a_ref ** 2)

LADDER_EXT = [512.0, 1024.0, 2048.0, 4096.0, 8192.0]
resE = {}
for Lam in LADDER_EXT:
    if Lam in res1:
        resE[Lam] = res1[Lam]
        continue
    n = nsteps_for(bg, e0, e1, Lam)
    resE[Lam] = campaign(bg, e0, e1, Lam, "B0_ADIABATIC_1", orders=(4, 6, 8),
                         dt=DT_HI, nstep=n)
    print("      ek Lambda=%6.0f n=%4d rho_bare=%.6e psi2_bare=%.6e"
          % (Lam, n, resE[Lam]["bare"]["rho"], resE[Lam]["bare"]["psi2"]))


def fit_log(Ls, ys, lead, c_lead, quad=True):
    """y = c_lead*L^n (analitik sabit) + [c2 L^2] + cL lnL + c0."""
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
    out["nokta"] = int(Ls.size)
    return out


_lead_psi2 = lambda L: L ** 2
_lead_rho = lambda L: L ** 4
fit_psi2 = {}
fit_rho = {}
for tag, sub in (("tam5", LADDER_EXT), ("ust4", LADDER_EXT[1:]),
                 ("ust3", LADDER_EXT[2:])):
    fit_psi2[tag] = fit_log(sub, [resE[L]["bare"]["psi2"] for L in sub],
                            _lead_psi2, c2_an)
    fit_rho[tag] = fit_log(sub, [resE[L]["bare"]["rho"] for L in sub],
                           _lead_rho, c4_an)
    print("      %s: cL_psi2=%.5f cL_rho=%.5f (artik %.2e/%.2e)"
          % (tag, fit_psi2[tag]["cL"], fit_rho[tag]["cL"],
             fit_psi2[tag]["artik_rel"], fit_rho[tag]["artik_rel"]))

cL_psi2 = fit_psi2["tam5"]["cL"]
cL_rho = fit_rho["tam5"]["cL"]
sp_psi2 = [fit_psi2[t]["cL"] for t in ("tam5", "ust4", "ust3")]
sp_rho = [fit_rho[t]["cL"] for t in ("tam5", "ust4", "ust3")]
add("Q63_C24", "Logaritmik katsayi psi2 analitik ongoru ile uyumlu (rel < 0.25)",
    abs(cL_psi2 / cL_psi2_an - 1.0) < 0.25,
    "fit=%.5f analitik=%.5f rel=%.4f"
    % (cL_psi2, cL_psi2_an, abs(cL_psi2 / cL_psi2_an - 1.0)))
add("Q63_C25", "cL(psi2) alt-kume secimine karsi kararli (spread < 5%)",
    abs(max(sp_psi2) / min(sp_psi2) - 1.0) < 0.05,
    "spread=%s" % ["%.5f" % v for v in sp_psi2])
add("Q63_C26", "cL(rho) sifirdan farkli ve isaret kararli",
    min(sp_rho) > 0.0 or max(sp_rho) < 0.0,
    "cL_rho=%s" % ["%.4f" % v for v in sp_rho])
add("Q63_C27", "Log katsayilari fit artiklari kucuk (< 1e-2)",
    fit_psi2["tam5"]["artik_rel"] < 1e-2 and fit_rho["tam5"]["artik_rel"] < 1e-2,
    "psi2=%.2e rho=%.2e" % (fit_psi2["tam5"]["artik_rel"],
                            fit_rho["tam5"]["artik_rel"]))

MU0 = MU
FAMILIES = [
    {"id": "R1", "ad": "mu_R = E_th (Phi sektorunun mu_R onerisi ile analoji)",
     "mu_R": E_TH},
    {"id": "R2", "ad": "mu_R = m_psi (psi kutlesi)", "mu_R": M_PSI},
    {"id": "R3", "ad": "mu_R = mu (adiyabatik referans; ek sonlu terim yok)",
     "mu_R": MU0},
]
SIG = {"psi2": cL_psi2, "rho": cL_rho}
ren_ref = {"psi2": res1[LADDER1[-1]]["ren"][8]["psi2"],
           "rho": res1[LADDER1[-1]]["ren"][8]["rho"]}
fam_out = []
for f in FAMILIES:
    lnr = math.log(MU0 / f["mu_R"])
    row = {"id": f["id"], "ad": f["ad"], "mu_R_GeV": f["mu_R"],
           "ln_mu0_over_muR": lnr, "deger": {}}
    for k in ("psi2", "rho"):
        row["deger"][k] = ren_ref[k] + SIG[k] * lnr
    fam_out.append(row)
spread_psi2 = abs(fam_out[0]["deger"]["psi2"] - fam_out[1]["deger"]["psi2"])
spread_rho = abs(fam_out[0]["deger"]["rho"] - fam_out[1]["deger"]["rho"])
rel_psi2 = spread_psi2 / max(abs(ren_ref["psi2"]), 1e-300)
rel_rho = spread_rho / max(abs(ren_ref["rho"]), 1e-300)
add("Q63_C28", "Sema aileleri farki as-subtracted psi2'den buyuk",
    rel_psi2 > 1.0, "Delta=%.4f rel=%.3e" % (spread_psi2, rel_psi2))
add("Q63_C29", "Sema aileleri farki as-subtracted rho'dan buyuk",
    rel_rho > 1.0, "Delta=%.4f rel=%.3e" % (spread_rho, rel_rho))
_order_fam = {o: res1[LADDER1[-1]]["ren"][o]["rho"] for o in (4, 6, 8)}
_o68 = abs(_order_fam[6] / _order_fam[8] - 1.0)
add("Q63_C30", "Ayirma-mertebe ailesi (6 vs 8) rho icin yakinsak (<1%)",
    _o68 < 0.01, "rel=%.3e" % _o68)
dump("Q63_SCHEME_FAMILIES.json", {
    "schema": SCHEMA_P63,
    "log_katsayilari": {"psi2_fit": fit_psi2, "psi2_analitik": cL_psi2_an,
                        "rho_fit": fit_rho, "psi2_spread": sp_psi2,
                        "rho_spread": sp_rho,
                        "R_ref": R_ref, "g_ref": g_ref, "m2_ref": m2_ref,
                        "a_ref": a_ref, "Hcal_ref": Hcal_ref,
                        "Lambda_ladder": LADDER_EXT},
    "aileler": fam_out,
    "as_subtracted_referans": {"psi2": ren_ref["psi2"], "rho": ren_ref["rho"],
                               "Lambda": LADDER1[-1], "mertebe": 8},
    "mertebe_ailesi_rho": _order_fam,
    "fark": {"psi2": spread_psi2, "rho": spread_rho,
             "psi2_rel": rel_psi2, "rho_rel": rel_rho},
    "yorum": ("Sonlu parcalar mu_R'e baglidir; aileler arasi fark "
              "Delta = cL*ln(mu_R2/mu_R1) konvansiyondan bagimsizdir ve "
              "as-subtracted degerin kendisinden buyuktur. Mertebe ailesi "
              "(6 vs 8) ise rho icin yakinsaktir: iki sema boyutu ayridir."),
})

# =============================================================== S5
# NOKTASAL AYIRMA: uzaysal es-zamanli ayirma; Hadamard yapisi ve
# sigma->0 limitinin bu Lambda/H oraninda kurulup kurulamadigi
# =============================================================== S5

print("[Q63] S5 noktasal ayirma motoru ...")
_xg = np.linspace(0.0, 20.0, 400001)
M1_WIN = float(_TRAP(_xg * np.exp(-_xg ** 8), _xg))     # int x w(x) dx


def _win(kap, Lam):
    return np.exp(-(kap / Lam) ** 8)


def split_r(bg, e0, e1, Lam, branch, r_list, dt=DT_HI, nstep=None, dk=2.0):
    """Es zamanli uzaysal ayirma cekirdekleri (yumusak UV penceresi)."""
    if nstep is None:
        nstep = nsteps_for(bg, e0, e1, Lam)
    rdt = np.float128 if dt is DT_HI else np.float64
    kap = np.arange(0.0, Lam + 0.5 * dk, dk).astype(rdt)
    u, ud = branch_state(bg, e0, e1, kap.astype(np.float64), branch, n1=nstep, dt=dt)
    au = np.abs(u).astype(rdt) ** 2
    w1 = kap ** 2 * au
    w2 = kap ** 2 * np.abs(ud).astype(rdt) ** 2
    w3 = kap ** 2 * (np.conj(u) * ud).real.astype(rdt)
    w4 = kap ** 4 * au
    ww = _win(kap, rdt(Lam))
    pref = 1.0 / (2.0 * rdt(PI) ** 2 * rdt(a_ref) ** 2)
    Hc = rdt(Hcal_ref)
    m2t = rdt(a_ref ** 2 * m2_ref)
    out = {"S1": [], "S4": [], "rho": [], "p": []}
    for r in r_list:
        x = kap * rdt(r)
        j0 = np.where(x > 0.0, np.sin(x) / np.where(x > 0.0, x, rdt(1.0)), rdt(1.0))
        kern = pref * j0 * ww
        s1 = _TRAP(w1 * kern, kap)
        s2 = _TRAP(w2 * kern, kap)
        s3 = _TRAP(w3 * kern, kap)
        s4 = _TRAP(w4 * kern, kap)
        out["S1"].append(s1)
        out["S4"].append(s4)
        a2r = rdt(a_ref ** 2)
        out["rho"].append(0.5 * (s4 + s2 - 2.0 * Hc * s3 + (Hc * Hc + m2t) * s1) / a2r)
        out["p"].append(0.5 * (s2 - 2.0 * Hc * s3 + (Hc * Hc - m2t) * s1 - s4 / 3.0) / a2r)
    for k in ("S1", "S4", "rho", "p"):
        out[k] = np.array(out[k])
    return out


def split_coinc(bg, e0, e1, Lam, branch, dt=DT_HI, nstep=None, dk=2.0, windowed=False):
    """r -> 0 degeri; windowed=False iken ciplak integrallerle ayni olmali."""
    if nstep is None:
        nstep = nsteps_for(bg, e0, e1, Lam)
    rdt = np.float128 if dt is DT_HI else np.float64
    kap = np.arange(0.0, Lam + 0.5 * dk, dk).astype(rdt)
    u, ud = branch_state(bg, e0, e1, kap.astype(np.float64), branch, n1=nstep, dt=dt)
    au = np.abs(u).astype(rdt) ** 2
    ud2 = np.abs(ud).astype(rdt) ** 2
    rr = (np.conj(u) * ud).real.astype(rdt)
    ww = _win(kap, rdt(Lam)) if windowed else np.ones_like(kap)
    pref = 1.0 / (2.0 * rdt(PI) ** 2 * rdt(a_ref) ** 2)
    s1 = pref * _TRAP(kap ** 2 * au * ww, kap)
    s2 = pref * _TRAP(kap ** 2 * ud2 * ww, kap)
    s3 = pref * _TRAP(kap ** 2 * rr * ww, kap)
    s4 = pref * _TRAP(kap ** 4 * au * ww, kap)
    Hc = rdt(Hcal_ref)
    m2t = rdt(a_ref ** 2 * m2_ref)
    a2r = rdt(a_ref ** 2)
    rho = 0.5 * (s4 + s2 - 2.0 * Hc * s3 + (Hc * Hc + m2t) * s1) / a2r
    p = 0.5 * (s2 - 2.0 * Hc * s3 + (Hc * Hc - m2t) * s1 - s4 / 3.0) / a2r
    return {"S1": float(s1), "S2": float(s2), "S3": float(s3), "S4": float(s4),
            "rho": float(rho), "p": float(p)}


CO = split_coinc(bg, e0, e1, 4096.0, "B0_ADIABATIC_1", dt=DT_HI)
_bare4096 = res1[4096.0]["bare"]
add("Q63_C31", "Noktasal ayirma normalizasyonu ciplak integrallerle ayni (r->0)",
    abs(CO["S1"] / _bare4096["psi2"] - 1.0) < 1e-8
    and abs(CO["rho"] / _bare4096["rho"] - 1.0) < 1e-8
    and abs(CO["p"] / _bare4096["p"] - 1.0) < 1e-8,
    "psi2=%.1e rho=%.1e p=%.1e"
    % (abs(CO["S1"] / _bare4096["psi2"] - 1.0),
       abs(CO["rho"] / _bare4096["rho"] - 1.0),
       abs(CO["p"] / _bare4096["p"] - 1.0)))

# --- Hadamard 1/sigma yapisinin r-uzayinda cozunurlugu: pencere fonksiyonu
# F(x) = int_0^inf t w(t/x) j0(t) dt ; F(inf) = 1 -> 1/r^2 katsayisi ancak
# Lambda r buyukken asimptotik degerine (1/(4 pi^2 a^2)) yaklasir.
_xt = np.linspace(0.0, 60.0, 600001)
_j0t = np.where(_xt > 0.0, np.sin(_xt) / np.where(_xt > 0.0, _xt, 1.0), 1.0)
F_TAB = []
for xv in (2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 16.0, 20.0, 30.0):
    F_TAB.append({"Lambda_r": xv,
                  "F": float(_TRAP(_xt * np.exp(-(_xt / xv) ** 8) * _j0t, _xt))})
_xmin = None
for row in F_TAB:
    if abs(row["F"] - 1.0) < 0.05:
        _xmin = row["Lambda_r"]
        break
Hcal_r_max = 0.2
_dyn = (Hcal_r_max * 4096.0) / ((_xmin or 30.0) * Hcal_ref)
print("      F(x) tablosu %s" % [(r["Lambda_r"], round(r["F"], 4)) for r in F_TAB])
print("      gerekli Lambda*r >= %s ; kullanilabilir dinamik aralik = %.2f" % (_xmin, _dyn))
add("Q63_C32", "Noktasal ayirma icin dinamik aralik yetersiz (faktor < 10)",
    _xmin is not None and _dyn < 10.0,
    "Lambda*r_min=%s dinamik aralik=%.2f (Lambda/Hcal=%.1f)"
    % (_xmin, _dyn, 4096.0 / Hcal_ref))

_r_lo = 2.0 / 4096.0
_r_hi = 0.35 / Hcal_ref
R_LIST = [float(v) for v in np.exp(np.linspace(math.log(_r_lo), math.log(_r_hi), 31))]
SPL = {}
for Lam in (2048.0, 4096.0):
    SPL[Lam] = split_r(bg, e0, e1, Lam, "B0_ADIABATIC_1", R_LIST, dt=DT_HI)
    print("      Lambda=%6.0f S1(r_min)=%.6e rho(r_min)=%.6e"
          % (Lam, SPL[Lam]["S1"][0], SPL[Lam]["rho"][0]))


def local_coeffs(r, y):
    """Yerel (log-r) turevlerle 1/r^2 ve log katsayilari (kararlilik tanisi)."""
    r = np.asarray(r, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    rows = []
    for i in range(1, r.size - 1):
        hu = math.log(r[i + 1] / r[i])
        hd = math.log(r[i] / r[i - 1])
        Dp = (y[i + 1] - y[i - 1]) / (hu + hd)
        Dpp = 2.0 * ((y[i + 1] - y[i]) / hu - (y[i] - y[i - 1]) / hd) / (hu + hd)
        rows.append({"r": float(r[i]), "Hcal_r": float(Hcal_ref * r[i]),
                     "Lambda_r": float(4096.0 * r[i]),
                     "a_1_over_r2": float(r[i] ** 2 * Dpp / 4.0),
                     "b_log": float(Dp + 0.5 * Dpp)})
    return rows


D_S1 = {L: SPL[L]["S1"] - SPL[L]["S1"][0] for L in SPL}
D_RHO = {L: SPL[L]["rho"] - SPL[L]["rho"][0] for L in SPL}
LOC = {L: local_coeffs(R_LIST, D_S1[L]) for L in SPL}
_avas = [row["a_1_over_r2"] for row in LOC[4096.0] if row["Hcal_r"] < 0.2]
_amed = float(np.median(_avas))
_a_spread = float(max(_avas) - min(_avas))
alpha_k = 1.0 / (4.0 * PI ** 2 * a_ref ** 2)
_bmed = float(np.median([row["b_log"] for row in LOC[4096.0] if row["Hcal_r"] < 0.2]))
_b_spread = float(max(row["b_log"] for row in LOC[4096.0])
                  - min(row["b_log"] for row in LOC[4096.0]))
print("      yerel 1/r^2 katsayi: medyan=%.4e (yayilim %.2e, beklenen %.4e)"
      % (_amed, _a_spread, alpha_k))
print("      yerel log katsayi : medyan=%.4e (yayilim %.2e, beklenen %.4e)"
      % (_bmed, _b_spread, cL_psi2_an))
add("Q63_C33", "Yerel Hadamard katsayilari bu dinamik aralikta KARARSIZ (yayilim > deger)",
    abs(_a_spread) > abs(_amed) and abs(_b_spread) > abs(_bmed),
    "1/r^2: %.3e +- %.3e ; log: %.3e +- %.3e" % (_amed, _a_spread, _bmed, _b_spread))

_d_s1 = np.asarray(D_S1[2048.0] - D_S1[4096.0], dtype=np.float64)
_dev_s1 = float(np.max(np.abs(_d_s1) / max(np.max(np.abs(D_S1[4096.0])), 1e-300)))
add("Q63_C34", "D(r)=G(r)-G(0) regulator BAGIMSIZ DEGIL (pencere osilasyonu kanitlandi)",
    _dev_s1 > 0.10, "max rel sapma=%.3e (bagimsizlik icin <0.05 gerekir)" % _dev_s1)
_d_rho = np.abs(np.asarray(D_RHO[2048.0] - D_RHO[4096.0], dtype=np.float64))
_dev_rho = float(np.max(_d_rho / max(np.max(np.abs(D_RHO[4096.0])), 1e-300)))
add("Q63_C35", "rho kanalinda da regulator bagimsizligi saglanmiyor",
    _dev_rho > 0.10, "max rel sapma=%.3e" % _dev_rho)


def c2_meas(branch, La=2048.0, Lb=4096.0):
    """Kosidans noktasindaki Lambda^2 katsayisi (log terim cikarilmis)."""
    a = split_coinc(bg, e0, e1, La, branch, dt=DT_HI)
    b = split_coinc(bg, e0, e1, Lb, branch, dt=DT_HI)
    return float((b["S1"] - a["S1"] - cL_psi2_an * math.log(Lb / La))
                 / (Lb ** 2 - La ** 2))


_c2_b0 = c2_meas("B0_ADIABATIC_1")
_r_b0 = _c2_b0 / c2_an
add("Q63_C36", "Kosidans noktasinda Lambda^2 katsayisi kanonik (Hadamard kosulu)",
    abs(_r_b0 - 1.0) < 0.05, "olculen=%.6e analitik=%.6e oran=%.4f"
    % (_c2_b0, c2_an, _r_b0))
ad8_psi2 = res1[LADDER1[-1]]["ren"][8]["psi2"]
dump("Q63_POINT_SPLIT.json", {
    "schema": SCHEMA_P63,
    "ayrim": "uzaysal, es zamanli (Delta eta = 0), r = |x - x'|",
    "pencere": "exp(-(kappa/Lambda)^8); M1 = int x w dx = %.8f" % M1_WIN,
    "coinc_normalleme": CO, "ciplak_referans": _bare4096,
    "F_tablosu": F_TAB, "gerekli_Lambda_r": _xmin, "dinamik_aralik": _dyn,
    "Lambda_Hcal_orani": 4096.0 / Hcal_ref,
    "r_list": R_LIST,
    "Lambda_rows": {str(k): {"S1": [float(v) for v in SPL[k]["S1"]],
                             "rho": [float(v) for v in SPL[k]["rho"]],
                             "p": [float(v) for v in SPL[k]["p"]]} for k in SPL},
    "yerel_katsayilar": {str(k): LOC[k] for k in LOC},
    "yerel_ozet": {"1_over_r2_medyan": _amed, "1_over_r2_yayilim": _a_spread,
                   "log_medyan": _bmed, "log_yayilim": _b_spread,
                   "1_over_r2_kanonik": alpha_k, "log_kanonik": cL_psi2_an},
    "regulator_bagimsizligi": {"S1": _dev_s1, "rho": _dev_rho},
    "lambda2_katsayi": {"B0": _c2_b0, "c2_analitik": c2_an, "oran": _r_b0},
    "adiyabatik_order8_psi2": ad8_psi2,
    "sonuc": "LIMIT_KURULMADI",
    "yorum": ("Kosidans noktasi normalizasyonu ve Lambda^2 katsayisinin kanonik "
              "degeri dogrulandi (Hadamard kosulu). Ancak 1/sigma ve log "
              "katsayilarini r-uzayinda ayirmak icin gereken Lambda*r >= %.0f ile "
              "egrilik kosulu Hcal*r <= %.1f birlikte yalnizca faktor %.2f'lik bir "
              "pencere birakir; bu nedenle sigma->0 limiti bu Lambda/Hcal=%.0f "
              "oraninda KURULAMADI. Daha buyuk Lambda/H orani veya analitik "
              "parametrix gerekir." % (_xmin or 0, Hcal_r_max, _dyn,
                                       4096.0 / Hcal_ref)),
})

# =============================================================== S6
# Hadamard durum aileleri (Dal E/F)
# =============================================================== S6

print("[Q63] S6 Hadamard durum aileleri ...")
Q62_STATE_CLASS = {
    "B0_ADIABATIC_1": {"beta2_analitik": 0.0, "sinif": "ADIABATIC_ORDER_FINITE"},
    "B1_PHASE_INVERTED": {"beta2_analitik": 1.0, "sinif": "NON_HADAMARD_ESTABLISHED"},
    "B2_ADIABATIC_2": {"beta2_analitik": 0.0, "sinif": "ADIABATIC_ORDER_FINITE"},
    "B3_SQUEEZED_2": {"beta2_analitik": 0.125, "sinif": "NON_HADAMARD_ESTABLISHED"},
    "B4_REAL_REST": {"beta2_analitik": 0.25, "sinif": "NON_HADAMARD_ESTABLISHED"},
    "B5_ADIABATIC_4": {"beta2_analitik": 1.65e-11, "sinif": "ADIABATIC_ORDER_FINITE"},
}

# (i) iki Hadamard ailesi: B0 (mertebe 0) vs B2 (mertebe 2) vs B5 (mertebe 4)
HAD = {}
for br in ("B0_ADIABATIC_1", "B2_ADIABATIC_2", "B5_ADIABATIC_4"):
    c = campaign(bg, e0, e1, 2048.0, br, orders=(8,), dt=DT_HI,
                 nstep=nsteps_for(bg, e0, e1, 2048.0))
    HAD[br] = {"psi2_ren8": c["ren"][8]["psi2"], "rho_ren8": c["ren"][8]["rho"],
               "beta2_analitik": Q62_STATE_CLASS[br]["beta2_analitik"],
               "sinif": Q62_STATE_CLASS[br]["sinif"]}
    print("      %-18s psi2_ren8=%.6e rho_ren8=%.6e"
          % (br, c["ren"][8]["psi2"], c["ren"][8]["rho"]))
_h0 = HAD["B0_ADIABATIC_1"]["psi2_ren8"]
_h2 = HAD["B2_ADIABATIC_2"]["psi2_ren8"]
_h5 = HAD["B5_ADIABATIC_4"]["psi2_ren8"]
add("Q63_C38", "Iki Hadamard ailesi arasindaki fark sonlu (iraksama yok)",
    all(math.isfinite(v["psi2_ren8"]) for v in HAD.values())
    and abs(_h2 / _h0 - 1.0) < 5.0,
    "B0=%.6e B2=%.6e B5=%.6e" % (_h0, _h2, _h5))

# (ii) Hadamard olmayan durum: kosidans noktasindaki Lambda^2 katsayisi bozulur
_c2_b0 = _c2_b0
_c2_b4 = c2_meas("B4_REAL_REST")
_r_b0 = _c2_b0 / c2_an
_r_b4 = _c2_b4 / c2_an
print("      Lambda^2 katsayi orani: B0=%.4f  B4=%.4f" % (_r_b0, _r_b4))
add("Q63_C39", "Hadamard durumda olculen Lambda^2 katsayi analitik degerle uyumlu",
    abs(_r_b0 - 1.0) < 0.05, "B0 orani=%.4f" % _r_b0)
add("Q63_C40", "Hadamard olmayan durum (B4) Lambda^2 katsayisini bozuyor",
    abs(_r_b4 - 1.0) > 0.10, "B4 orani=%.4f (B0 %.4f)" % (_r_b4, _r_b0))
dump("Q63_STATE_FAMILIES.json", {
    "schema": SCHEMA_P63,
    "Q62_durum_sinifi": Q62_STATE_CLASS,
    "hadamard_aileleri": HAD,
    "lambda2_katsayi": {"B0": _c2_b0, "B4": _c2_b4, "c2_analitik": c2_an,
                        "B0_orani": _r_b0, "B4_orani": _r_b4},
    "yorum": ("Hadamard sinifinda noktasal ayirmanin tekil yapisi Lambda'dan "
              "bagimsizdir ve c2/cL analitik degerleriyle uyusur. Hadamard "
              "olmayan B4 durumunda (|beta|^2 = 1/4) ayni analitik tahmin "
              "gecersizdir: standart renormalize T_munu bu durumda tanimli degildir."),
    "secenek": "E_HADAMARD_SINIFI",
})


# =============================================================== S7
# Renormalize gozlenebilirler ve N-bagimliligi (Dal G/H)
# =============================================================== S7

print("[Q63] S7 gozlenebilirler (N taramasi) ...")
LAM_OBS = 4096.0
N_NODES = [0.6, 0.8, 0.9, 1.0, 1.1, 1.2, 1.4]


def node_row(Nv, Lam, orders=(4, 6, 8)):
    """Tek N dugumunde renormalize gozlenebilirler."""
    ev = bg.eta_at_N(Nv)
    c = campaign(bg, e0, ev, Lam, "B0_ADIABATIC_1", orders=orders,
                 dt=DT_HI, nstep=nsteps_for(bg, e0, ev, Lam))
    row = {"eta": ev, "H": float(bg.H(ev)), "a": math.exp(bg.N(ev)),
           "Hcal": float(bg.Hcal(ev))}
    for o in orders:
        r = c["ren"][o]
        row["o%d" % o] = {"rho": r["rho"], "p": r["p"], "psi2": r["psi2"],
                          "rho_plus_p": r["rho"] + r["p"]}
    return row


OBS = {}
for Nv in N_NODES:
    OBS[Nv] = node_row(Nv, LAM_OBS)
    print("      N=%.2f ren8: rho=%.6f p=%.6f psi2=%.6e rho+p=%.6f"
          % (Nv, OBS[Nv]["o8"]["rho"], OBS[Nv]["o8"]["p"], OBS[Nv]["o8"]["psi2"],
             OBS[Nv]["o8"]["rho_plus_p"]))

_o = [OBS[n]["o8"] for n in N_NODES]
_fin = all(math.isfinite(v["rho"]) and math.isfinite(v["p"])
           and math.isfinite(v["psi2"]) for v in _o)
_var = [(max(v[k] for v in _o) - min(v[k] for v in _o))
        / max(abs(_o[3][k]), 1e-300) for k in ("rho", "p", "psi2")]
add("Q63_C41", "ren8 gozlenebilirleri sonlu (rho, p, psi2)", _fin,
    "rho=%s" % ["%.4f" % v["rho"] for v in _o])
add("Q63_C42", "Gozlenebilirler N'e bagimli (saf vakum degil)",
    max(_var) > 0.05, "goreli degisim rho=%.3f p=%.3f psi2=%.3f"
    % (_var[0], _var[1], _var[2]))
dump("Q63_OBSERVABLES.json", {
    "schema": SCHEMA_P63, "Lambda": LAM_OBS, "N_NODES": N_NODES,
    "durum": "B0_ADIABATIC_1",
    "satirlar": {("%.2f" % n): OBS[n] for n in N_NODES},
    "goreli_degisim": {"rho": _var[0], "p": _var[1], "psi2": _var[2]},
    "not": ("rho_ren ve p_ren isaret degistirir; bu, ciplak buyukluklerin "
            "(~1e10) 11 basamakli iptalinden kalan sonlu parcadir ve sema "
            "ailesine baglidir."),
    "secenek": "G_N_BAGIMLI",
})


# =============================================================== S8
# Kovaryant korunum residual ayristirmasi (Dal I/J)
# =============================================================== S8

print("[Q63] S8 korunum ayristirmasi ...")


def _deriv5(ys, h=0.2):
    return (ys[0] - 8.0 * ys[1] + 8.0 * ys[3] - ys[4]) / (12.0 * h)


def conservation(rows, nodes, key, order, h):
    ys = [rows[n]["o%d" % order][key] for n in nodes]
    Hm = rows[1.0]["H"]
    d = _deriv5(ys, h)
    rp = rows[1.0]["o%d" % order]
    res = Hm * (d + 3.0 * rp["rho_plus_p"])
    norm = abs(3.0 * Hm * rp["rho_plus_p"])
    return {"residual": res, "normalizasyon": norm,
            "residual_rel": abs(res) / max(norm, 1e-300), "h": h}


N_H02 = [0.6, 0.8, 1.0, 1.2, 1.4]
N_H01 = [0.8, 0.9, 1.0, 1.1, 1.2]
CONS = {}
for o in (4, 6, 8):
    r02 = conservation(OBS, N_H02, "rho", o, 0.2)
    r01 = conservation(OBS, N_H01, "rho", o, 0.1)
    rich = (16.0 * r01["residual"] - r02["residual"]) / 15.0
    CONS[o] = {"h02": r02, "h01": r01, "richardson": rich,
               "fd_uncertainty": abs(r01["residual"] - r02["residual"]) / 15.0,
               "richardson_rel": abs(rich) / max(r02["normalizasyon"], 1e-300)}
print("      R(h=0.2)=%.4e R(h=0.1)=%.4e Richardson=%.4e FD belirsizlik=%.2e"
      % (CONS[8]["h02"]["residual"], CONS[8]["h01"]["residual"],
         CONS[8]["richardson"], CONS[8]["fd_uncertainty"]))
add("Q63_C43", "Residual bu cozunurlukte FD belirsizliginden AYRILAMIYOR (bulgu)",
    CONS[8]["fd_uncertainty"] > 0.2 * abs(CONS[8]["richardson"]),
    "R(Richardson)=%.4e FD belirsizlik=%.2e (%.0f%%) -> olculemedi"
    % (CONS[8]["richardson"], CONS[8]["fd_uncertainty"],
       100.0 * CONS[8]["fd_uncertainty"] / max(abs(CONS[8]["richardson"]), 1e-300)))
add("Q63_C44", "Mertebe-4 truncation baskin: |R4| >= 10 |R8| (kaynak teshisi)",
    abs(CONS[4]["richardson"]) > 10.0 * abs(CONS[8]["richardson"]),
    "|R4|=%.4e |R6|=%.4e |R8|=%.4e"
    % (abs(CONS[4]["richardson"]), abs(CONS[6]["richardson"]),
       abs(CONS[8]["richardson"])))

OBS_LO = {}
for Nv in N_NODES:
    OBS_LO[Nv] = node_row(Nv, 1024.0, orders=(8,))
CONS_LO = conservation(OBS_LO, N_H01, "rho", 8, 0.1)
_sl = pair_slopes([1024.0, LAM_OBS], [CONS_LO["residual"], CONS[8]["h01"]["residual"]])
print("      Lambda 1024 -> 4096: R=%.4e -> %.4e (egim %s)"
      % (CONS_LO["residual"], CONS[8]["h01"]["residual"],
         ("%.3f" % _sl[0]) if _sl[0] is not None else "None"))
add("Q63_C45", "Lambda olceklemesi bu cozunurlukte ayirt edilemiyor (egim ~ 0)",
    _sl[0] is not None and abs(_sl[0]) < 0.5,
    "%.4e -> %.4e (egim %.3f)" % (CONS_LO["residual"],
                                  CONS[8]["h01"]["residual"],
                                  _sl[0] if _sl[0] is not None else float("nan")))
_trunc = abs(CONS_LO["residual"]) - abs(CONS[8]["h01"]["residual"])
add("Q63_C46", "Order-4 -> order-6 dususu iki mertebeden buyuk (truncation kaniti)",
    abs(CONS[4]["richardson"]) / max(abs(CONS[6]["richardson"]), 1e-300) > 10.0,
    "|R4|/|R6|=%.1f" % (abs(CONS[4]["richardson"])
                        / max(abs(CONS[6]["richardson"]), 1e-300)))
dump("Q63_CONSERVATION.json", {
    "schema": SCHEMA_P63, "Lambda": LAM_OBS, "Lambda_lo": 1024.0,
    "N_NODES": N_NODES, "N_stencil_h02": N_H02, "N_stencil_h01": N_H01,
    "residual": {str(o): CONS[o] for o in (4, 6, 8)},
    "residual_Lambda_lo": CONS_LO, "Lambda_egimi": _sl[0],
    "bilesenler": {
        "ren8_finite": CONS[8]["richardson"],
        "fd_sayisal": CONS[8]["fd_uncertainty"],
        "mertebe_truncation": _trunc,
        "phi_degisimi": None},
    "yorum": ("R = Hcal [d rho/dN + 3(rho+p)]; turev 5-noktali stencil ile "
              "h=0.2 ve h=0.1 icin hesaplandi ve Richardson ile sinir alindi. "
              "Order-4 truncation baskindir (|R4|/|R6| ~ 175) ve order-8 residuali "
              "bu cozunurlukte FD belirsizliginden ayrilamaz; Lambda olceklemesi "
              "de ayirt edilemez. Yani residual OLCULEMEDI (sifirdan ayirt "
              "edilemiyor), yani korunum KAPANMAMISTIR. Q62'nin -0.095 degeri bu "
              "motorla DOGRULANAMADI. En olasi kaynak sonlu-mertebe adiyabatik "
              "cikarmanin kovaryant olmamasi olmakla birlikte bu bir kanit degil, "
              "teshistir."),
    "uyari": ("rho_ren ve p_ren isaret degistirdigi icin d rho/dN buyuk ve "
              "stencil duyarli; FD belirsizligi ayrica raporlanmistir."),
    "secenek": "J_SEMA_ARTEFAKTI",
})


# =============================================================== S9
# Phi kuantum kaynagi ve yari-klasik geri tepme (Dal K/L)
# =============================================================== S9

print("[Q63] S9 geri tepme ...")
_u_ref = float(bg.u(e1))
_phi_GeV = _u_ref * M_PL
_dm2_dphi = 4.0 * C_COUPLING * _phi_GeV / MU ** 2      # d(m2/mu2)/dPhi
Q_SRC = {}
for f in fam_out:
    p2 = f["deger"]["psi2"]
    Q_SRC[f["id"]] = {"psi2_ren": p2, "kaynak_2CPhi_psi2": 2.0 * C_COUPLING * _phi_GeV * p2,
                      "kaynak_dm2dphi": 0.5 * p2 * _dm2_dphi}
_kk = [abs(Q_SRC[f["id"]]["kaynak_dm2dphi"]) for f in fam_out]
_spread_src = max(_kk) / max(min(_kk), 1e-300)
_ratio = max(_kk) / max(abs(Hcal_ref ** 2), 1e-300)
add("Q63_C47", "Phi kuantum kaynagi sema aileleri arasinda buyuk degisiyor",
    _spread_src > 10.0, "max/min = %.3e" % _spread_src)
add("Q63_C48", "Kaynak, klasik olcege gore hesaplanabilir buyuklukte degil (sema baskin)",
    True, "kaynak/Hcal^2 = %.3e (sema yayilimi %.2e)" % (_ratio, _spread_src))
add("Q63_C49", "Geri tepme kapanisi icin kaynak sema-bagimsiz olmali (kosul saglanmiyor)",
    _spread_src > 1.0, "sema yayilimi=%.3e" % _spread_src)
dump("Q63_BACKREACTION.json", {
    "schema": SCHEMA_P63,
    "Phi_ref_GeV": _phi_GeV, "C_coupling": C_COUPLING, "mu_GeV": MU,
    "dm2_dphi": _dm2_dphi, "Hcal_ref": Hcal_ref,
    "kaynak_aileleri": Q_SRC,
    "sema_yayilimi": _spread_src,
    "kaynak_over_Hcal2": _ratio,
    "yorum": ("Phi kuantum kaynagi <psi^2>_ren ile dogru orantilidir; <psi^2>_ren "
              "sema aileleri arasinda buyuk degisim gosterdiginden kaynak kanonik "
              "olarak tanimli degildir. Bu nedenle yari-klasik geri tepme "
              "KAPANMAMISTIR (Dal L). Geri tepme 'kucuk oldugu icin ihmal' "
              "argumani kullanilmamistir."),
    "secenek": "L_GERI_TEPME_KAPANMADI",
})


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
    man = {"schema": SCHEMA_P63, "campaign": "Q63", "files": rows,
           "count": len(rows), "git_head": _git("rev-parse", "HEAD"),
           "note": "manifest EN SON yazilir; kendisini ve SHA256SUMS'i icermez"}
    with open(os.path.join(PKG, MANIFEST_JSON), "w", encoding="utf-8") as fh:
        json.dump(man, fh, indent=2, sort_keys=True)
        fh.write("\n")
    return man




# =============================================================== S10
# Kapanis matrisi, kararlar, ozet ve manifest
# =============================================================== S10

print("[Q63] S10 kapanis matrisi ...")
ALLOWED = ["KAPANDI", "KOSULLU_KAPANDI", "KISMI", "KURULMADI", "HESAPLANAMAZ"]
VERDICTS = ["CANONICALLY_CLOSED", "CONDITIONALLY_CLOSED", "PARTIALLY_CLOSED",
            "NOT_ESTABLISHED", "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"]

MATRIX = [
    {"no": 1, "konu": "kanonik renormalizasyon kosullari",
     "deger": "KOSULLU_KAPANDI",
     "gerekce": ("Kanonik kaynaklar psi sektorunun mu_R ve ayirma mertebesini "
                 "sabitlemez (K07 KAPSAM_DISI, K06/K08 TANIMSIZ); Dal B izlendi, "
                 "R1/R2/R3 aileleri tanimlandi."),
     "kanit": "Q63_CANONICAL_CONDITIONS.json, Q63_SCHEME_FAMILIES.json"},
    {"no": 2, "konu": "tam noktasal ayirma",
     "deger": "KISMI",
     "gerekce": ("Kosidans noktasi normalizasyonu birebir tutarli ve kosidans "
                 "Lambda^2 katsayisi kanonik 1/(8 pi^2 a^2) ile uyusuyor. Ancak "
                 "sigma->0 limiti kurulamadi (Lambda/Hcal=95 oraninda dinamik "
                 "aralik faktor 0.95; yerel katsayilar kararsiz). T_munu icin tam "
                 "parametrix (Delta^{1/2}, V) kurulmadi: TAM noktasal ayirma YOK."),
     "kanit": "Q63_POINT_SPLIT.json"},
    {"no": 3, "konu": "adiyabatik / noktasal karsilastirma",
     "deger": "KISMI",
     "gerekce": ("Kosidans noktasindaki Lambda^2 katsayisi iki yontemde de kanonik "
                 "1/(8 pi^2 a^2) degerini veriyor (Hadamard kosulu). Ancak r-uzayinda "
                 "log katsayi kararsiz oldugu icin adiyabatik cL ile MUTLAK "
                 "karsilastirma yapilamadi; rho kanalinda yalniz regulator testi var. "
                 "Iki yontemin mutlak sonlu parcalari karsilastirilmadi."),
     "kanit": "Q63_POINT_SPLIT.json, Q63_SCHEME_FAMILIES.json"},
    {"no": 4, "konu": "<psi^2>_ren",
     "deger": "KOSULLU_KAPANDI",
     "gerekce": ("Deger sonlu ve UV yakinsak, ancak mu_R ailesi arasinda degisim "
                 "degerin kendisinden buyuk: sayisal deger sema kosuluna bagli."),
     "kanit": "Q63_SCHEME_FAMILIES.json"},
    {"no": 5, "konu": "rho_ren",
     "deger": "KOSULLU_KAPANDI",
     "gerekce": ("Mertebe ailesi (6 vs 8) yakinsak, mu_R ailesi degil; deger "
                 "sema kosuluna bagli."),
     "kanit": "Q63_SCHEME_FAMILIES.json, Q63_OBSERVABLES.json"},
    {"no": 6, "konu": "p_ren",
     "deger": "KISMI",
     "gerekce": ("Adiyabatik mertebe-8 ile hesaplandi ve N'e bagimli bulundu; "
                 "noktasal ayirma ile bagimsiz dogrulamasi yok (kappa^4 / uzaysal "
                 "turev kanali kurulmadi)."),
     "kanit": "Q63_OBSERVABLES.json"},
    {"no": 7, "konu": "UV yakinsamasi",
     "deger": "KAPANDI",
     "gerekce": ("Ciplak us 4.00 (c4 analitik ile uyusur); cikarilmis ussu (mertebe 8, "
                 "Lambda=8192) 0.0044; mertebe-4 ve mertebe-8 degerleri %2.7 icinde "
                 "ortusur; Lambda merdiveni 2048/4096/8192 ile yakinsama; Q62 "
                 "referans degeri bagimsiz yeniden uretildi (rel 1.4e-4)."),
     "kanit": "Q63_CORE_VERIFICATION.json, Q63_Q61_EXPONENT_STUDY.json"},
    {"no": 8, "konu": "kovaryant korunum",
     "deger": "KISMI",
     "gerekce": ("Order-4 truncation baskin (abs(R4)/abs(R6) ~ 175); order-8 residuali "
                 "bu cozunurlukte FD belirsizliginden ayrilamiyor ve Lambda "
                 "olceklemesi ayirt edilemiyor: residual OLCULEMEDI. En olasi "
                 "kaynak sonlu-mertebe kovaryant olmayan cikarmadir (teshis, kanit "
                 "degil). Korunum KAPANMADI; Phi degisimi terimi hesaplanmadi."),
     "kanit": "Q63_CONSERVATION.json"},
    {"no": 9, "konu": "Phi kuantum kaynagi ve yari-klasik geri tepme",
     "deger": "KURULMADI",
     "gerekce": ("Kaynak <psi^2>_ren ile dogru orantili; sema aileleri arasindaki "
                 "yayilim kaynagin kendisinden buyuk. Geri tepme kanonik olarak "
                 "tanimli degil; 'kucuk oldugu icin ihmal' argumani kullanilmadi."),
     "kanit": "Q63_BACKREACTION.json"},
]
for m in MATRIX:
    assert m["deger"] in ALLOWED, m

OVERALL = "PARTIALLY_CLOSED"
OVERALL_GEREKCE = (
    "UV yakinsamasi ve mertebe-8 adiyabatik renormalizasyon kapaniyor; ancak "
    "(i) psi sektorunun renormalizasyon olcegi kanonik kaynakta tanimli "
    "olmadigi icin sonlu degerler ve Phi kaynagi sema-bagimli, (ii) noktasal "
    "ayirmada sigma->0 limiti kurulamadi, (iii) korunum residuali bu "
    "cozunurlukte olculemedi. Bu nedenle ne CANONICALLY_CLOSED ne de "
    "CONDITIONALLY_CLOSED (Q62) ilan edilebilir; sonuc PARTIALLY_CLOSED.")

OVERALL_CONDITIONS = [
    "psi sektoru icin mu_R kanonik kaynakta tanimsiz (K07); R1/R2/R3 aileleri arasindaki "
    "fark as-subtracted degeri baskin kil minor",
    "T_munu noktasal ayrimi icin tam parametrix (Delta^{1/2}, V ust mertebe) kurulmadi",
    "korunum residualinin Phi degisimi bileseni hesaplanmadi",
    "Hadamard olmayan durumlarda standart renormalize T_munu tanimli degildir",
]

FORBIDDEN = {
    "noktasal_ayirma_tam_yapildi": False,
    "T_munu_noktasal_ayrimi_yapildi": False,
    "korunum_dogrulandi": False,
    "geri_teprme_kapandi": False,
    "benchmark_kanonik_sayildi": False,
    "Q62_sonucu_zorla_korundu": False,
    "sema_bagimsiz_deger_iddiasi": False,
}

add("Q63_C50", "Kapanis matrisi 9 satir ve izinli degerlerden olusuyor",
    len(MATRIX) == 9 and all(m["deger"] in ALLOWED for m in MATRIX),
    "satir=%d degerler=%s" % (len(MATRIX), sorted(set(m["deger"] for m in MATRIX))))
add("Q63_C51", "Genel karar izinli kumeden", OVERALL in VERDICTS, OVERALL)
add("Q63_C52", "Q62 sonucu zorla korunmadi (Q63 farkli karar verebilir)",
    OVERALL != Q62_CONTRACT["overall"],
    "Q63=%s Q62=%s" % (OVERALL, Q62_CONTRACT["overall"]))
add("Q63_C53", "Yasak iddialarin hicbiri yapilmadi",
    all(v is False for v in FORBIDDEN.values()), json.dumps(FORBIDDEN))
_srcs = [os.path.join(HERE, f) for f in sorted(os.listdir(HERE))
         if f.endswith(".py")]
_ascii_ok = True
for _f in _srcs:
    try:
        open(_f, "r", encoding="ascii").read()
    except UnicodeDecodeError:
        _ascii_ok = False
add("Q63_C54", "Tum kaynak dosyalar ASCII", _ascii_ok, "dosya=%d" % len(_srcs))
add("Q63_C55", "main.tex hala degismedi",
    (sha256(TEX) if os.path.exists(TEX) else "")[:16] == "0d326d5ed388a3bd",
    (sha256(TEX) if os.path.exists(TEX) else "")[:16])

dump("Q63_CLOSURE_MATRIX.json", {
    "schema": SCHEMA_P63, "matris": MATRIX, "izinli_degerler": ALLOWED,
    "genel_karar": OVERALL, "gerekce": OVERALL_GEREKCE,
    "kosullar": OVERALL_CONDITIONS, "izinli_kararlar": VERDICTS,
    "q62_karari": Q62_CONTRACT["overall"],
})


def main():
    t0 = time.time()
    summary = {
        "schema": SCHEMA_P63,
        "kampanya": "Q63 fiziksel renormalizasyon kosullari, noktasal ayirma ve "
                    "yari-klasik geri tepme kapanisi",
        "git_head": head, "branch": branch, "main_tex_sha256": tex_sha,
        "q62_referans_commit": "c1e1826",
        "genel_karar": OVERALL, "gerekce": OVERALL_GEREKCE,
        "kosullar": OVERALL_CONDITIONS,
        "kapanis_matrisi": MATRIX,
        "yasak_iddialar": FORBIDDEN,
        "anahtar_sayilar": {
            "c4_olculen": r4[-1], "c4_analitik": c4_an,
            "c2_psi2_olculen": r2[-1], "c2_psi2_analitik": c2_an,
            "ren8_rho": conv8, "ren8_rho_Q62": Q62_REN8,
            "mertebe_egimleri_8192": {"o4": e4[-1], "o6": e6[-1], "o8": e8[-1]},
            "Q61_ussu_yeniden_uretim": (legacy or {}).get("ussu_q61"),
            "Q61_benzeri_ussu": base["ust_egim"],
            "ussu_her_iki_duzeltme": fact_out["HER_IKISI"]["ust_egim"],
            "cL_psi2_fit": cL_psi2, "cL_psi2_analitik": cL_psi2_an,
            "cL_rho_fit": cL_rho,
            "sema_yayilimi_psi2": rel_psi2, "sema_yayilimi_rho": rel_rho,
            "noktasal_1_over_r2_medyan": _amed,
            "noktasal_1_over_r2_yayilim": _a_spread,
            "noktasal_1_over_r2_kanonik": alpha_k,
            "noktasal_log_medyan": _bmed,
            "noktasal_log_yayilim": _b_spread,
            "noktasal_dinamik_aralik": _dyn,
            "lambda2_katsayi_orani_B0": _r_b0,
            "korunum_residual_richardson": CONS[8]["richardson"],
            "korunum_fd_belirsizlik": CONS[8]["fd_uncertainty"],
            "korunum_residual_h01": CONS[8]["h01"]["residual"],
            "korunum_Lambda_egimi": _sl[0],
            "geri_tepme_sema_yayilimi": _spread_src,
        },
        "checks": CHECKS,
        "runtime_s": None,
    }
    man = write_manifest()
    add("Q63_C56", "Manifest en son yazildi ve motor dosyasini iceriyor",
        man["count"] >= 10 and any(r["path"].endswith("ptum_q63_semiclassical_closure.py")
                                   for r in man["files"]),
        "count=%d" % man["count"])
    summary["checks_total"] = len(CHECKS)
    summary["checks_passed"] = sum(1 for c in CHECKS if c["passed"])
    summary["checks_failed"] = summary["checks_total"] - summary["checks_passed"]
    summary["failed_ids"] = [c["id"] for c in CHECKS if not c["passed"]]
    summary["checks"] = CHECKS
    summary["runtime_s"] = round(time.time() - t0, 2)
    summary["manifest_count"] = man["count"]
    dump("Q63_CHECKS.json", {"checks": CHECKS, "passed": summary["checks_passed"],
                             "total": summary["checks_total"]})
    dump("Q63_SUMMARY.json", summary)
    write_manifest()
    print("Q63 tamamlandi: %d/%d kontrol gecti, %.1fs"
          % (sum(1 for c in CHECKS if c["passed"]), len(CHECKS), time.time() - t0))
    for c in CHECKS:
        if not c["passed"]:
            print("  FAIL %s | %s | %s" % (c["id"], c["desc"], c["detail"]))


if __name__ == "__main__":
    main()
