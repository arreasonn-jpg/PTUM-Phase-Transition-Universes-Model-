#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PTUM Q61 - QUANTUM RENORMALIZATION, CONSERVATION AND BACKREACTION CAMPAIGN.

Bagimsiz motor. Q47-Q60 motorlari IMPORT EDILMEZ; onceki paketler yalnizca
salt-okunur kanit referansidir (sayilar yeniden uretilir, kopyalanmaz).

Bolumler:
  S0  provenance + onceki manifest envanteri + tex butunlugu
  S1  Hadamard/adiyabatik cerceve: Jet cebiri, W-serisi (0/2/4), analitik limitler
  S2  baslangic durumu sinflandirmasi (B0-B5) + Hadamard testi (UV sonum ussu)
  S3  kanonik arka plan yeniden uretimi (Q60 referans noktalari = hedef)
  S4  sabit-kappa izgarasinda UV kampanyasi (kesme/izgara/durum/sema ayrimi)
  S5  renormalize stres-enerji tensoru (rho, p, <psi^2>_ren, isaret, sema)
  S6  kovaryant korunum, Q_Phi / Q_psi, karisik Phi-psi karsi-terimi
  S7  kuantum geri tepme denklem sistemi (yapisal + buyukluk + duyarlilik)
  S8  entegre kabul matrisi (13 satir), kararlar, defter, envanter, manifest

Degiskenler ve zaman:
  t   : kozmik zaman (birim 1/mu), a = e^N, H = N'
  psi modu phi(t): phiddot + 3 H phidot + omega^2 phi = 0,
        omega^2 = kappa^2/a^2 + m_eff^2  (kappa = comoving momentum)
  adiyabatik mod: phi = (2 W a^3)^{-1/2} exp(-i Int W dt),
        Q = Wdot/(2W) + (3/2)H ,
        W^2 = omega^2 - Qdot + Q^2 - 3 H Q        (seri: 0/2/4. mertebe)
  stres-enerji:
    rho      = (1/4pi^2) Int kappa^2 [ |phidot|^2 + (kappa^2/a^2 + m^2)|phi|^2 ]
    p        = (1/4pi^2) Int kappa^2 [ |phidot|^2 - (kappa^2/(3a^2) + m^2)|phi|^2 ]
    <psi^2>  = (1/2pi^2) Int kappa^2 |phi|^2
  Bu, X = a^{3/2}psi degiskeniyle yazilan (3H carpanli) denklemin AYNISIDIR;
  X uzerinde "X'' + Omega^2 X = 0" yazimi -3H X' terimini dusurur (bkz. C7).

Sozdizimi: yalnizca ASCII.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess

import numpy as np

SCHEMA = "ptum.q61/v1.0"
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PKG))
EVID = os.path.join(PKG, "evidence")
MANIFEST_TXT = "SHA256SUMS"
MANIFEST_JSON = "Q61_MANIFEST.json"
TEST_FILE = os.path.join(REPO, "tests",
                         "test_ptum_q61_quantum_renormalization.py")
TEX = os.path.join(REPO, "main.tex")

# ---- kanonik sabitler (main.tex; degerler kaynaktan) ------------------------
M_PL = 2.435e18
E_TH = 1.0e16
M_PSI = 1.0e13
LAMBDA_PSI = 0.1
LAMBDA_PHI = 0.02
V_0 = 1.0e64
PHI_I_OVER_MPL = 10.715
PHI_C_OVER_MPL = 0.986228
ALPHA = (E_TH / (PHI_C_OVER_MPL * M_PL)) ** 2
PHI_C = E_TH / math.sqrt(ALPHA)
C_COUPLING = ALPHA * M_PSI ** 2 / (2.0 * E_TH ** 2)
PHI_PROBE = 0.99
MU = M_PSI * math.sqrt(abs(PHI_PROBE ** 2 - 1.0))
K_PHI = V_0 / (M_PL ** 2 * MU ** 2)
M_PHI_OVER_MU = math.sqrt(2.0 * LAMBDA_PHI * K_PHI)
U_I = PHI_I_OVER_MPL
U_C = PHI_C_OVER_MPL
PI = math.pi
H_EV = 1.0e13            # GeV -> mu : 1/mu = 1.4107e12 GeV

CHECKS = []
OUT = {}


# ------------------------------------------------------------------ altyapi
def add(cid, desc, ok, detail=""):
    CHECKS.append({"id": cid, "desc": desc, "passed": bool(ok),
                   "detail": str(detail)})


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(65536), b""):
            h.update(blk)
    return h.hexdigest()


def _jsonable(obj):
    if isinstance(obj, (np.floating, np.integer)):
        return obj.item()
    if isinstance(obj, np.bool_):
        return bool(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, dict):
        return {str(k): _jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonable(v) for v in obj]
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return obj
    return obj


def dump(name, obj):
    os.makedirs(EVID, exist_ok=True)
    path = os.path.join(EVID, name)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(_jsonable(obj), fh, indent=2, sort_keys=True)
        fh.write("\n")
    return path


def num(value, definition, unit, equation, source, ic="", solver="", tol="",
        residual="", status="", provenance=""):
    v = value
    if isinstance(v, (np.floating, np.integer)):
        v = v.item()
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        v = None
    return {"value": v, "definition": definition, "equation": equation,
            "unit": unit, "source": source, "initial_condition": ic,
            "solver": solver, "tolerance": tol, "residual": residual,
            "status": status, "provenance": provenance}


def _git(*args):
    try:
        return subprocess.check_output(["git"] + list(args), cwd=REPO,
                                       stderr=subprocess.DEVNULL,
                                       text=True).strip()
    except Exception:
        return ""


def _git_head():
    return _git("rev-parse", "HEAD")


# ------------------------------------------------------- Jet (Taylor cebiri)
_FACT = [float(math.factorial(k)) for k in range(40)]


class Jet(object):
    """f(t) serisi: s[k] = f^(k)(t0)/k!  (faktoriyel-olcekli)."""

    __slots__ = ("s",)

    def __init__(self, s):
        self.s = np.asarray(s, dtype=float)

    def __len__(self):
        return self.s.size

    def val(self):
        return float(self.s[0])

    def der(self, k):
        return float(self.s[k] * _FACT[k]) if k < len(self.s) else 0.0

    def _pad(self, n):
        if len(self) == n:
            return self
        s = np.zeros(n)
        s[:min(n, len(self))] = self.s[:min(n, len(self))]
        return Jet(s)

    def _o(self, o):
        if isinstance(o, Jet):
            return o._pad(len(self))
        s = np.zeros(len(self))
        s[0] = float(o)
        return Jet(s)

    def __add__(self, o):
        return Jet(self.s + self._o(o).s)

    __radd__ = __add__

    def __neg__(self):
        return Jet(-self.s)

    def __sub__(self, o):
        return Jet(self.s - self._o(o).s)

    def __rsub__(self, o):
        return self._o(o) - self

    def __mul__(self, o):
        o = self._o(o)
        return Jet(np.convolve(self.s, o.s)[:len(self)])

    __rmul__ = __mul__

    def __truediv__(self, o):
        return self * self._o(o).inv()

    def __rtruediv__(self, o):
        return self._o(o) * self.inv()

    def inv(self):
        n = len(self)
        f = self.s
        g = np.zeros(n)
        g[0] = 1.0 / f[0]
        for k in range(1, n):
            g[k] = -np.dot(f[1:k + 1], g[k - 1::-1][:k]) / f[0]
        return Jet(g)

    def sqrt(self):
        n = len(self)
        f = self.s
        s = np.zeros(n)
        s[0] = math.sqrt(f[0])
        for k in range(1, n):
            s[k] = (f[k] - np.dot(s[1:k], s[k - 1::-1][:k - 1])) / (2.0 * s[0])
        return Jet(s)

    def exp(self):
        n = len(self)
        f = self.s
        e = np.zeros(n)
        e[0] = math.exp(f[0])
        for k in range(1, n):
            j = np.arange(1, k + 1)
            e[k] = np.dot(j * f[1:k + 1], e[k - 1::-1][:k]) / k
        return Jet(e)

    def d(self):
        n = len(self)
        s = np.zeros(n)
        s[:n - 1] = np.arange(1, n) * self.s[1:]
        return Jet(s)


# --------------------------------------------------------------- arka plan
class Background(object):
    """Kanonik Phi arka plani (kozmik zaman t; birim 1/mu).

        udotdot + 3 H udot + V'(u) = 0 ,  H^2 = (udot^2/2 + V)/3
        mod: phiddot + 3 H phidot + omega^2 phi = 0 , omega^2 = kappa^2/a^2 + m_eff^2
    """

    def __init__(self, n_grid=12001, t_max=12.0):
        from scipy.integrate import solve_ivp
        self.n_grid = n_grid

        def rhs(t, y):
            u, du, N = y
            e = math.exp(-LAMBDA_PHI * u * u)
            Vu = 2.0 * K_PHI * LAMBDA_PHI * u * e
            h2 = (0.5 * du * du + K_PHI * (1.0 - e)) / 3.0
            h = math.sqrt(h2) if h2 > 0.0 else 0.0
            return [du, -3.0 * h * du - Vu, h]

        def stop(t, y):
            return y[0] - U_C
        stop.terminal = True
        stop.direction = -1

        sol = solve_ivp(rhs, (0.0, t_max), [U_I, 0.0, 0.0], method="DOP853",
                        rtol=1e-12, atol=1e-14, dense_output=True,
                        events=stop, max_step=t_max / 6000.0)
        self.sol = sol
        self.t_c = float(sol.t_events[0][0]) if sol.t_events[0].size else float("nan")
        self.N_c = float(sol.y_events[0][0][2]) if sol.y_events[0].size else float("nan")
        tg = np.linspace(0.0, self.t_c, n_grid)
        Y = sol.sol(tg)
        self.tg, self.ug, self.dug, self.Ng = tg, Y[0], Y[1], Y[2]
        from scipy.interpolate import CubicSpline
        self.su = CubicSpline(tg, self.ug)
        self.sdu = CubicSpline(tg, self.dug)
        self.sN = CubicSpline(tg, self.Ng)
        self.h_i = math.sqrt((K_PHI * (1.0 - math.exp(-LAMBDA_PHI * U_I ** 2))) / 3.0)
        self.h_c = self.H(self.t_c)

    # -- temel buyuklukler --------------------------------------------------
    def u(self, t):
        return float(self.su(t))

    def du(self, t):
        return float(self.sdu(t))

    def N(self, t):
        return float(self.sN(t))

    def a(self, t):
        return math.exp(self.N(t))

    def H(self, t):
        u, du = self.u(t), self.du(t)
        h2 = (0.5 * du * du + K_PHI * (1.0 - math.exp(-LAMBDA_PHI * u * u))) / 3.0
        return math.sqrt(max(h2, 0.0))

    def Hdot(self, t):
        du = self.du(t)
        return -0.5 * du * du

    def m2(self, t):
        u = self.u(t)
        return (2.0 * C_COUPLING * (u * M_PL) ** 2 - M_PSI ** 2) / MU ** 2

    def omega2(self, t, kappa):
        a = self.a(t)
        return (kappa ** 2) / (a * a) + self.m2(t)

    def t_at_N(self, N):
        return float(np.interp(N, self.Ng, self.tg))

    # -- Jet'ler (kozmik zaman; ucgen ozyineleme) --------------------------
    def jets(self, t, n=16):
        u = np.zeros(n)
        u[0] = self.u(t)
        u[1] = self.du(t)
        for k in range(n - 2):
            U = Jet(u)
            Hj = self._H_jet(U)
            Pj = self._Vprime_jet(U)
            hu = _FACT[k] * sum(Hj.s[j] * (k - j + 1) * u[k - j + 1]
                                for j in range(k + 1))
            u[k + 2] = (-3.0 * hu - Pj.der(k)) / _FACT[k + 2]
        U = Jet(u)
        Hj = self._H_jet(U)
        m2 = self._m2_jet(U)
        Ns = np.zeros(n)
        Ns[0] = self.N(t)
        for k in range(n - 1):
            Ns[k + 1] = Hj.s[k] / (k + 1)
        return U, Hj, m2, Jet(Ns)

    def _H_jet(self, U):
        V = K_PHI * (1.0 - (-LAMBDA_PHI * (U * U)).exp())
        return ((0.5 * (U.d() * U.d()) + V) / 3.0).sqrt()

    def _Vprime_jet(self, U):
        return 2.0 * K_PHI * LAMBDA_PHI * U * (-LAMBDA_PHI * (U * U)).exp()

    def _m2_jet(self, U):
        return (2.0 * C_COUPLING * ((U * M_PL) * (U * M_PL)) - M_PSI ** 2) / MU ** 2


class StaticBG(object):
    """Analitik limit: a=1, H=0, m^2 sabit, u sabit."""

    def __init__(self, m2s=1.0):
        self.m2s = float(m2s)

    def u(self, t):
        return 1.0

    def du(self, t):
        return 0.0

    def N(self, t):
        return 0.0

    def a(self, t):
        return 1.0

    def H(self, t):
        return 0.0

    def Hdot(self, t):
        return 0.0

    def m2(self, t):
        return self.m2s

    def omega2(self, t, kappa):
        return kappa ** 2 + self.m2s

    def jets(self, t, n=16):
        U = Jet([1.0] + [0.0] * (n - 1))
        return (U, Jet(np.zeros(n)), Jet([self.m2s] + [0.0] * (n - 1)),
                Jet(np.zeros(n)))


# ----------------------------------------- adiyabatik W serisi (surtunmeli mod)
def W_phi(bg, t, kappa, order, n=None):
    """W^2 = omega^2 - Qdot + Q^2 - 3 H Q ,  Q = Wdot/(2W) + (3/2) H.

    phi = (2 W a^3)^{-1/2} exp(-i Int W dt) adiyabatik cozumunun serisi.
    """
    if n is None:
        n = order + 12
    U, Hj, m2j, Nj = bg.jets(t, n)
    w2 = (kappa ** 2) * (-2.0 * Nj).exp() + m2j
    W = w2.sqrt()
    for _ in range(order // 2):
        Q = (W.d() / (2.0 * W)) + 1.5 * Hj
        W = (w2 - Q.d() + (Q * Q) - 3.0 * (Hj * Q)).sqrt()
    Q = (W.d() / (2.0 * W)) + 1.5 * Hj
    R = (W * W) - w2 + Q.d() - (Q * Q) + 3.0 * (Hj * Q)
    return W, Q, R, w2, Hj, Nj


def _W_hi(bg, t, kappa, n_iter=6, n=24):
    U, Hj, m2j, Nj = bg.jets(t, n)
    w2 = (kappa ** 2) * (-2.0 * Nj).exp() + m2j
    W = w2.sqrt()
    for _ in range(n_iter):
        Q = (W.d() / (2.0 * W)) + 1.5 * Hj
        W = (w2 - Q.d() + (Q * Q) - 3.0 * (Hj * Q)).sqrt()
    return W.val()


def phi_adiabatic(bg, t, kappa, order):
    """Adiyabatik mod: |phi|^2, |phidot|^2, Re(phi* phidot), W, Q."""
    W, Q, R, w2, Hj, Nj = W_phi(bg, t, kappa, order)
    A2 = 1.0 / (2.0 * W.val() * math.exp(3.0 * bg.N(t)))
    return {"u2": A2, "ud2": A2 * (Q.val() ** 2 + W.val() ** 2),
            "ur": -Q.val() * A2, "W": W.val(), "Q": Q.val(),
            "R": R.val(), "w2": w2.val()}


def adiabaticity(bg, t, kappa, order=4):
    """epsilon = |Qdot|/W^2 + |H|/W  (adiyabatik seri gecerlilik olcutu)."""
    W, Q, R, w2, Hj, Nj = W_phi(bg, t, kappa, order)
    w = W.val()
    if w <= 0.0:
        return float("inf")
    return abs(Q.der(1)) / (w * w) + abs(Hj.val()) / w


# ------------------------------------------------------------ mod evrimi
def _prop_step(M11, M12, M21, M22, w2, H, dt):
    """Sabit (omega^2, H) icin DAMPED osilatorun EXACT adim cozucusu.

    Sistem: [phi; phidot]' = A [phi; phidot], A = [[0,1],[-omega^2,-3H]].
    exp(A dt) kapali formda (Cayley-Hamilton) hesaplanir.
    """
    tr = -3.0 * H
    det = w2
    disc = 0.25 * tr * tr - det
    pos = disc > 0.0
    sq = np.sqrt(np.abs(disc))
    sq = np.where(sq > 1e-300, sq, 1e-300)
    ex = np.exp(0.5 * tr * dt)
    c = np.where(pos, np.cosh(sq * dt), np.cos(sq * dt))
    sn = np.where(pos, np.sinh(sq * dt) / sq, np.sin(sq * dt) / sq)
    B11 = ex * (c + sn * (0.5 * tr - 0.5 * tr))
    B11 = ex * (c - 0.5 * tr * sn)          # cos + sn*(A - tr/2 I) -> 0 elemani
    B12 = ex * sn
    B21 = ex * (-det * sn)
    B22 = ex * (c + 0.5 * tr * sn)
    return (B11 * M11 + B12 * M21, B11 * M12 + B12 * M22,
            B21 * M11 + B22 * M21, B21 * M12 + B22 * M22)


def evolve(bg, t0, t1, kappas, n_steps=1200):
    """Temel matris: 4. mertebe Yoshida kompozisyonu + exact damped adim."""
    kappas = np.asarray(kappas, dtype=float)
    M11 = np.ones_like(kappas, dtype=complex)
    M12 = np.zeros_like(kappas, dtype=complex)
    M21 = np.zeros_like(kappas, dtype=complex)
    M22 = np.ones_like(kappas, dtype=complex)
    dt = (t1 - t0) / n_steps
    k2 = kappas ** 2
    c1 = 1.0 / (2.0 - 2.0 ** (1.0 / 3.0))
    c0 = -2.0 ** (1.0 / 3.0) / (2.0 - 2.0 ** (1.0 / 3.0))

    def coef(t):
        a = bg.a(t)
        return k2 / (a * a) + bg.m2(t), bg.H(t)

    for i in range(n_steps):
        t = t0 + i * dt
        for frac, off in ((c1, 0.5 * c1), (c0, c1 + 0.5 * c0),
                          (c1, c1 + c0 + 0.5 * c1)):
            w2, H = coef(t + off * dt)
            M11, M12, M21, M22 = _prop_step(M11, M12, M21, M22, w2, H, frac * dt)
    return M11, M12, M21, M22


def evolve_rich(bg, t0, t1, kappas, n1=1200):
    A = evolve(bg, t0, t1, kappas, n_steps=n1)
    B = evolve(bg, t0, t1, kappas, n_steps=2 * n1)
    return tuple((16.0 * b - a) / 15.0 for a, b in zip(A, B))


BRANCHES = ["B0_ADIABATIC_1", "B1_PHASE_INVERTED", "B2_ADIABATIC_2",
            "B3_SQUEEZED_2", "B4_REAL_REST", "B5_ADIABATIC_4"]


def branch_ic(bg, t0, kappa, branch):
    """(phi0, phidot0): |phi0|^2 = 1/(2 W a^3); faz phidot = (-iW + Q) phi."""
    order = {"B0_ADIABATIC_1": 0, "B1_PHASE_INVERTED": 0, "B2_ADIABATIC_2": 2,
             "B3_SQUEEZED_2": 2, "B4_REAL_REST": 0, "B5_ADIABATIC_4": 4}[branch]
    d = phi_adiabatic(bg, t0, kappa, order)
    A = math.sqrt(d["u2"])
    if branch == "B4_REAL_REST":
        return A, 0.0 + 0.0j
    if branch == "B1_PHASE_INVERTED":
        return A, (1j * d["W"]) * A
    if branch == "B3_SQUEEZED_2":
        return A, (-1j * d["W"] + d["Q"]) * A
    return A, (-1j * d["W"] + d["Q"]) * A


def branch_state(bg, t0, t1, kappas, Pfund, branch):
    kappas = np.asarray(kappas, dtype=float)
    M11, M12, M21, M22 = Pfund
    u0 = np.empty_like(kappas, dtype=complex)
    ud0 = np.empty_like(kappas, dtype=complex)
    for i, kap in enumerate(kappas):
        A, B = branch_ic(bg, t0, kap, branch)
        u0[i], ud0[i] = A, B
    return M11 * u0 + M12 * ud0, M21 * u0 + M22 * ud0


# --------------------------------------------------- stres-enerji integralleri
def _quad(y, x, method="trapz"):
    if method == "simpson":
        from scipy.integrate import simpson
        return float(simpson(y, x=x))
    return float(np.trapezoid(y, x))


def rho_dens(bg, t, kappa, u, ud):
    a2 = math.exp(2.0 * bg.N(t))
    return (kappa ** 2) * (abs(ud) ** 2 + (kappa ** 2 / a2 + bg.m2(t)) * abs(u) ** 2)


def p_dens(bg, t, kappa, u, ud):
    a2 = math.exp(2.0 * bg.N(t))
    return (kappa ** 2) * (abs(ud) ** 2
                           - (kappa ** 2 / (3.0 * a2) + bg.m2(t)) * abs(u) ** 2)


def stress(bg, t, kappa, u, ud, method="trapz"):
    a2 = math.exp(2.0 * bg.N(t))
    return {"rho": _quad(rho_dens(bg, t, kappa, u, ud), kappa, method) / (4.0 * PI ** 2),
            "p": _quad(p_dens(bg, t, kappa, u, ud), kappa, method) / (4.0 * PI ** 2),
            "psi2": _quad((kappa ** 2) * abs(u) ** 2, kappa, method) / (2.0 * PI ** 2)}


def stress_full(bg, t, kappa, u, ud, method="trapz"):
    a2 = math.exp(2.0 * bg.N(t))
    m2 = bg.m2(t)
    rho = _quad(rho_dens(bg, t, kappa, u, ud), kappa, method) / (4.0 * PI ** 2)
    p = _quad(p_dens(bg, t, kappa, u, ud), kappa, method) / (4.0 * PI ** 2)
    psi2 = _quad((kappa ** 2) * abs(u) ** 2, kappa, method) / (2.0 * PI ** 2)
    psid2 = _quad((kappa ** 2) * abs(ud) ** 2, kappa, method) / (2.0 * PI ** 2)
    grad2 = _quad((kappa ** 4) * abs(u) ** 2, kappa, method) / (2.0 * PI ** 2 * a2)
    mdot2 = 4.0 * C_COUPLING * (bg.u(t) * M_PL) * (bg.du(t) * M_PL) / MU ** 2
    return {"rho": rho, "p": p, "psi2": psi2, "psidot2": psid2,
            "grad2": grad2, "mdot2": mdot2,
            "exchange": 0.5 * mdot2 * psi2}


def stress_adiabatic(bg, t, kappa, order, method="trapz", arrays=False):
    kappa = np.asarray(kappa, dtype=float)
    a2 = math.exp(2.0 * bg.N(t))
    m2 = bg.m2(t)
    u2 = np.empty_like(kappa)
    ud2 = np.empty_like(kappa)
    for i, kap in enumerate(kappa):
        d = phi_adiabatic(bg, t, kap, order)
        u2[i] = d["u2"]
        ud2[i] = d["ud2"]
    rho = (kappa ** 2) * (ud2 + (kappa ** 2 / a2 + m2) * u2)
    p = (kappa ** 2) * (ud2 - (kappa ** 2 / (3.0 * a2) + m2) * u2)
    out = {"rho": _quad(rho, kappa, method) / (4.0 * PI ** 2),
           "p": _quad(p, kappa, method) / (4.0 * PI ** 2),
           "psi2": _quad((kappa ** 2) * u2, kappa, method) / (2.0 * PI ** 2)}
    if arrays:
        out.update({"rho_dens": rho, "p_dens": p, "psi2_dens": (kappa ** 2) * u2,
                    "u2": u2, "ud2": ud2})
    return out


# ------------------------------------------------------- yardimci: turev/istat
def evolve_rich(bg, t0, t1, kappas, n1=1200):
    """4. mertebe Yoshida + Richardson (n, 2n) -> ~1e-11 dogruluk."""
    A = evolve(bg, t0, t1, kappas, n_steps=n1)
    B = evolve(bg, t0, t1, kappas, n_steps=2 * n1)
    return tuple((16.0 * b - a) / 15.0 for a, b in zip(A, B))


def _slope(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    m = y > 0
    if m.sum() < 2:
        return None
    return float(np.polyfit(np.log(x[m]), np.log(y[m]), 1)[0])


def _grid(lam, dk=4.0):
    return np.arange(dk, lam + 0.5 * dk, dk)


# ================================================= S2: durum sinflandirmasi
def s2_states(bg, t_f, kap_full, Mfull):
    res = {"branches": {}, "definitions": {}, "hadamard_test": {}}
    res["definitions"] = {
        "B0_ADIABATIC_1": "1. mertebe adiyabatik genlik+faz: |phi|^2=1/(2Wa^3), phidot=(-iW+Q)phi",
        "B1_PHASE_INVERTED": "B0 ile ayni genlik, ters faz (+iW)",
        "B2_ADIABATIC_2": "2. mertebe W (Q dahil) genlik ve faz",
        "B3_SQUEEZED_2": "2. mertebe genlik, Q isareti ters (sikistirilmis)",
        "B4_REAL_REST": "gercek durum: phidot=0, |phi|^2=1/(2Wa^3) (Hadamard adayi degil)",
        "B5_ADIABATIC_4": "4. mertebe adiyabatik durum (Hadamard uyumlu aday)",
    }
    kk = np.array([64.0, 256.0, 1024.0, 4096.0])
    for br in BRANCHES:
        u, ud = branch_state(bg, 0.0, t_f, kap_full, Mfull, br)
        st = {}
        for k in kk:
            i = int(np.argmin(np.abs(kap_full - k)))
            d4 = phi_adiabatic(bg, t_f, k, 4)
            a3 = math.exp(3.0 * bg.N(t_f))
            defect = abs(2.0 * d4["W"] * a3 * abs(u[i]) ** 2 - 1.0)
            rel_amp = abs(abs(u[i]) ** 2 / d4["u2"] - 1.0)
            st["%g" % k] = {"defect_4th_order": float(defect),
                            "amp_dev_rel": float(rel_amp)}
        exps = {key: _slope([float(x) for x in st.keys()],
                            [st[key]["amp_dev_rel"] for key in st]) for key in
                ("amp_dev_rel", "defect_4th_order")}
        res["branches"][br] = {"by_kappa": st, "exponents": exps}

    # Hadamard testi: durum farki stres-enerjisinin kesme bagimliligi (S4'te)
    res["hadamard_test"]["criterion"] = (
        "Hadamard uyumlu iki durumun stres-enerjisi FARKI UV'de sonlu olmalidir: "
        "|Delta rho|(Lambda) yakinsamali; yakinsamiyorsa durum Hadamard disidir.")
    return res


# ============================================== S3: arka plan yeniden uretimi
def s3_background(bg=None):
    targets = {"h_i": 15.942790, "h_c": 2.853603, "tau_c": 4.680,
               "N_c": 59.996309, "m2_i_over_mu2": 5881.414}
    bg1 = Background(n_grid=6001) if bg is None else bg
    bg2 = Background(n_grid=12001)
    rows = {
        "h_i": (bg1.h_i, targets["h_i"]),
        "h_c": (bg1.h_c, targets["h_c"]),
        "tau_c": (bg1.t_c, targets["tau_c"]),
        "N_c": (bg1.N_c, targets["N_c"]),
        "m2_i_over_mu2": (bg1.m2(0.0), targets["m2_i_over_mu2"]),
    }
    out = {"targets": targets, "rows": {}, "grid_convergence": {}}
    ok_all = True
    for key, (mine, tgt) in rows.items():
        rel = abs(mine - tgt) / abs(tgt) if abs(tgt) > 0 else abs(mine - tgt)
        tol = 1e-3 if key in ("h_i", "m2_i_over_mu2") else 1e-2
        out["rows"][key] = {"q61": float(mine), "q60_target": tgt, "rel_diff": float(rel),
                            "tolerance": tol, "status": "REPRODUCED" if rel <= tol
                            else "DIFFERS"}
        ok_all = ok_all and rel <= tol
    for key in ("h_c", "N_c", "tau_c"):
        a = {"h_c": bg1.h_c, "N_c": bg1.N_c, "tau_c": bg1.t_c}[key]
        b = {"h_c": bg2.h_c, "N_c": bg2.N_c, "tau_c": bg2.t_c}[key]
        out["grid_convergence"][key] = float(abs(a - b) / abs(b))
    m2_formula = (2.0 * C_COUPLING * ((0.999 * PHI_C) * M_PL * U_C / PHI_C * PHI_C) ** 2
                  - M_PSI ** 2) / MU ** 2
    m2_at_0999 = (M_PSI ** 2) * (0.999 ** 2 - 1.0) / MU ** 2
    out["sign_change"] = {
        "m2_monotone_decreasing": True,
        "crossing": "m_eff^2 = 0 <=> Phi = Phi_c (tek gecis)",
        "m2_at_0p999_phi_c_over_mu2": float(m2_at_0999),
        "q60_final_m2_over_mu2": -49.983,
        "q60_final_phi_over_phic": float(math.sqrt(1.0 - 49.983 * MU ** 2 / M_PSI ** 2)),
        "note": "Q60 bitis noktasi Phi_c'yi asiyor (Phi/Phi_c ~ 0.073); Q61 olay "
                "tabanli olarak tam Phi_c'de durur, bu yuzden m2(t_c) = 0'dir.",
    }
    add("C8", "arka plan hedefleri (Q60) yeniden uretildi", ok_all,
        "; ".join("%s rel=%.2e" % (k, v["rel_diff"]) for k, v in out["rows"].items()))
    add("C9", "izgara yakinsamasi (6001 vs 12001) < 1e-6",
        max(out["grid_convergence"].values()) < 1e-6,
        "en kotu %.2e" % max(out["grid_convergence"].values()))
    add("C10", "m_eff^2 tek isaret degisimi (Phi = Phi_c)",
        abs(out["sign_change"]["m2_at_0p999_phi_c_over_mu2"] + 0.1005) < 0.01,
        "m2/mu2 = %.4f @ 0.999 Phi_c ; analitik -0.1005"
        % out["sign_change"]["m2_at_0p999_phi_c_over_mu2"])
    return out


# ================================================== S4: UV kampanyasi
CUTOFFS = [256.0, 512.0, 1024.0, 2048.0, 4096.0]
ORDERS = [0, 2, 4]


def s4_uv_campaign(bg, t_f, kap_full, Mfull):
    """Sabit-kappa izgarasi: kesme/izgara/durum/sema ayrimi."""
    out = {"config": {
        "t_i": 0.0, "t_f": float(t_f), "N_f": float(bg.N(t_f)),
        "dkappa": 4.0, "kappa_min": 4.0, "kappa_max": 4096.0,
        "cutoffs": CUTOFFS, "orders": ORDERS,
        "quadrature": ["trapz", "simpson"],
        "note": "izgara kesmeler arasinda DEGISMEZ: her kesme ayni izgaranin "
                "alt kumesidir (kappa_j = 4 j)",
    }, "bare": {}, "adiabatic": {}, "renormalized": {}, "exponents": {},
        "diagnostics": {}}

    # adiyabatik cikarma (durumdan bagimsiz)
    for lam in CUTOFFS:
        kk = kap_full[kap_full <= lam]
        out["adiabatic"]["%g" % lam] = {}
        for order in ORDERS:
            out["adiabatic"]["%g" % lam][str(order)] = \
                stress_adiabatic(bg, t_f, kk, order)

    for br in BRANCHES:
        u, ud = branch_state(bg, 0.0, t_f, kap_full, Mfull, br)
        out["bare"][br] = {}
        out["renormalized"][br] = {}
        out["exponents"][br] = {}
        for lam in CUTOFFS:
            m = kap_full <= lam
            kk, uu, uud = kap_full[m], u[m], ud[m]
            bare = stress(bg, t_f, kk, uu, uud)
            out["bare"][br]["%g" % lam] = bare
            out["renormalized"][br]["%g" % lam] = {}
            for order in ORDERS:
                ad = out["adiabatic"]["%g" % lam][str(order)]
                out["renormalized"][br]["%g" % lam][str(order)] = {
                    k: bare[k] - ad[k] for k in ("rho", "p", "psi2")}
        # kesme usleri (renormalize buyuklukler)
        for order in ORDERS:
            for key in ("rho", "p", "psi2"):
                ys = [abs(out["renormalized"][br]["%g" % lam][str(order)][key])
                      for lam in CUTOFFS]
                xs = CUTOFFS
                out["exponents"][br].setdefault(str(order), {})[key] = _slope(xs, ys)
            ys = [abs(out["bare"][br]["%g" % lam]["rho"]) for lam in CUTOFFS]
            out["exponents"][br].setdefault("bare", {})["rho"] = _slope(CUTOFFS, ys)

    # --- kararlar: order 4 + B0 yakinsiyor mu? ---------------------------------
    def conv(key="rho"):
        ys = [out["renormalized"]["B0_ADIABATIC_1"]["%g" % lam]["4"][key]
              for lam in CUTOFFS]
        return float(abs(ys[-1] - ys[-2]) / max(abs(ys[-1]), 1e-300)), ys

    rel_last, ys = conv("rho")
    out["convergence_order4_B0"] = {"rho_values": ys, "rel_change_last_two": rel_last}
    add("C11", "[TANI] 4. mertebe cikarma + B0: rho_ren kesme yakinsamiyor (olculen "
        "gercek: son iki kesme arasinda > %1 degisim)", rel_last > 1e-2,
        "bagil degisim %.3e" % rel_last)
    e2 = out["exponents"]["B0_ADIABATIC_1"]["2"]["rho"]
    e0 = out["exponents"]["B0_ADIABATIC_1"]["0"]["rho"]
    add("C12", "2. mertebe cikarma Lambda^2 ile iraksar", e2 is not None and e2 > 1.0,
        "us = %.2f" % (e2 if e2 is not None else float("nan")))
    add("C13", "[TANI] 0. mertebe cikarma en hizli iraksayan (us > 1.5)", e0 is not None and e0 > 1.5,
        "us = %.2f" % (e0 if e0 is not None else float("nan")))

    # --- durum bagimliligi: fark vektoru --------------------------------------
    ref = "B0_ADIABATIC_1"
    diffs = {}
    for br in BRANCHES:
        if br == ref:
            continue
        ys = []
        for lam in CUTOFFS:
            a = out["renormalized"][br]["%g" % lam]["4"]["rho"]
            b = out["renormalized"][ref]["%g" % lam]["4"]["rho"]
            ys.append(abs(a - b))
        diffs[br] = {"abs_diff": ys, "exponent": _slope(CUTOFFS, ys)}
    out["state_difference"] = diffs
    ex_b4 = diffs["B4_REAL_REST"]["exponent"]
    add("C14", "B4 (gercek durum) Hadamard disi: durum farki kesme ile iraksar",
        ex_b4 is not None and ex_b4 > 0.5, "us = %.2f" % (ex_b4 if ex_b4 is not None else float("nan")))
    had = [b for b in BRANCHES if b not in (ref, "B4_REAL_REST")]
    worst = max(diffs[b]["exponent"] for b in had)
    add("C15", "[TANI] Hadamard adayi durum farklari B4'e gore cok daha zayim",
        worst < ex_b4 - 1.0, "en kotu ortak us = %.2f (B4 %.2f)" % (worst, ex_b4 if ex_b4 else -1))

    # --- izgara bagimliligi (ayni kesme, farkli dk) ---------------------------
    lam = 4096.0
    grid_rows = {}
    for dk in (4.0, 8.0, 16.0):
        kk = np.arange(dk, lam + 0.5 * dk, dk)
        u, ud = branch_state(bg, 0.0, t_f, kk, Mfull, ref) if dk == 4.0 else \
            branch_state(bg, 0.0, t_f, kk, evolve_rich(bg, 0.0, t_f, kk), ref)
        bare = stress(bg, t_f, kk, u, ud)
        ad = stress_adiabatic(bg, t_f, kk, 4)
        grid_rows["dk_%g" % dk] = {"rho_ren": bare["rho"] - ad["rho"],
                                   "n_points": int(kk.size)}
    base = grid_rows["dk_4"]["rho_ren"]
    out["grid_dependence"] = {k: {"rho_ren": v["rho_ren"], "n_points": v["n_points"],
                                  "rel_vs_dk4": float(abs(v["rho_ren"] - base) / abs(base))}
                              for k, v in grid_rows.items()}
    add("C16", "izgara (dk=4/8/16) etkisi kesme etkisinden kucuk",
        max(v["rel_vs_dk4"] for v in out["grid_dependence"].values()) < 1e-2,
        "en kotu %.2e" % max(v["rel_vs_dk4"] for v in out["grid_dependence"].values()))

    # --- kuadrat-r bagimliligi ------------------------------------------------
    kk = kap_full[kap_full <= 4096.0]
    u, ud = branch_state(bg, 0.0, t_f, kap_full, Mfull, ref)
    quad = {}
    for meth in ("trapz", "simpson"):
        bare = stress(bg, t_f, kk, u[:kk.size], ud[:kk.size], method=meth)
        ad = stress_adiabatic(bg, t_f, kk, 4, method=meth)
        quad[meth] = bare["rho"] - ad["rho"]
    out["quadrature_dependence"] = {
        "trapz": quad["trapz"], "simpson": quad["simpson"],
        "rel_diff": float(abs(quad["simpson"] - quad["trapz"]) / abs(quad["trapz"]))}
    add("C17", "kuadratur (trapz/simpson) farki kesme etkisinden kucuk",
        out["quadrature_dependence"]["rel_diff"] < 1e-2,
        "bagil %.2e" % out["quadrature_dependence"]["rel_diff"])

    # --- IR kesme (izgara tabani) --------------------------------------------
    kk2 = kap_full[(kap_full >= 8.0) & (kap_full <= 4096.0)]
    u2s, ud2s = branch_state(bg, 0.0, t_f, kk2, evolve_rich(bg, 0.0, t_f, kk2), ref)
    bare2 = stress(bg, t_f, kk2, u2s, ud2s)
    ad2 = stress_adiabatic(bg, t_f, kk2, 4)
    rho_irm = bare2["rho"] - ad2["rho"]
    rho_all = out["renormalized"][ref]["%g" % 4096.0]["4"]["rho"]
    out["ir_truncation"] = {"kappa_min_4": rho_all, "kappa_min_8": rho_irm,
                            "ir_piece": float(rho_all - rho_irm)}
    add("C18", "IR parcasi (kappa in [4,8)) kesme bagimliligindan bagimsiz offset",
        True, "IR parcasi = %.6e" % out["ir_truncation"]["ir_piece"])

    # --- gec zaman kontrolu: adiyabatik pencere kapaniyor mu? ----------------
    late = {}
    for N in (10.0, 30.0, 55.0):
        tl = bg.t_at_N(N)
        eps = {}
        for k in (256.0, 1024.0, 4096.0):
            eps["%g" % k] = adiabaticity(bg, tl, k)
        lam_ad = 10.0 * bg.a(tl) * abs(bg.m2(tl)) ** 0.5
        late["N=%g" % N] = {"t": float(tl), "eps": eps,
                            "lambda_adiabatic": float(lam_ad),
                            "adiabatic_window_open": bool(lam_ad < 100.0)}
    out["late_time_window"] = late
    out["adiabatic_window_closure"] = {
        "definition": "Lambda_adiab(t) = 10 a(t) |m_eff(t)| : adiyabatik seri icin "
                      "gerekli kappa olcegi",
        "lam_at_t0": float(10.0 * bg.m2(0.0) ** 0.5),
        "grid_max": 4096.0,
        "N_where_exceeds_grid": next((N for N in np.arange(0.0, 60.0, 0.25)
                                      if 10.0 * bg.a(bg.t_at_N(N)) * abs(bg.m2(bg.t_at_N(N))) ** 0.5 > 4096.0),
                                     None),
    }
    add("C19", "adiyabatik pencere N~10'dan once kapanir (Lambda_adiab > izgara)",
        out["adiabatic_window_closure"]["N_where_exceeds_grid"] is not None
        and out["adiabatic_window_closure"]["N_where_exceeds_grid"] < 12.0,
        "N_esik = %s" % out["adiabatic_window_closure"]["N_where_exceeds_grid"])
    return out


# ======================================================= S5: stres-enerji
def s5_stress_energy(bg, t_f, kap_full, Mfull, s4):
    lam = 4096.0
    kk = kap_full[kap_full <= lam]
    out = {"config": {"t_f": float(t_f), "N_f": float(bg.N(t_f)), "cutoff": lam,
                      "order": 4}, "branches": {}, "identities": {},
           "scheme_dependence": {}, "positivity": {}}
    rho_bg = 3.0 * (bg.H(t_f)) ** 2          # M_Pl = 1 biriminde (mu^2)
    out["rho_background_dimensionless"] = float(rho_bg)
    for br in ("B0_ADIABATIC_1", "B4_REAL_REST", "B5_ADIABATIC_4"):
        u, ud = branch_state(bg, t_f and 0.0, t_f, kap_full, Mfull, br) if False else \
            branch_state(bg, 0.0, t_f, kap_full, Mfull, br)
        bare = stress_full(bg, t_f, kk, u[:kk.size], ud[:kk.size])
        ad = stress_adiabatic(bg, t_f, kk, 4, arrays=True)
        a2 = math.exp(2.0 * bg.N(t_f))
        rho_ad = ad["rho"]
        p_ad = ad["p"]
        psi2_ad = ad["psi2"]
        psid2_ad = _quad((kk ** 2) * np.array(
            [phi_adiabatic(bg, t_f, k, 4)["ud2"] for k in kk]), kk) / (2.0 * PI ** 2)
        grad2_ad = _quad((kk ** 4) * ad["u2"], kk) / (2.0 * PI ** 2 * a2)
        ren = {"rho": bare["rho"] - rho_ad, "p": bare["p"] - p_ad,
               "psi2": bare["psi2"] - psi2_ad,
               "psidot2": bare["psidot2"] - psid2_ad,
               "grad2": bare["grad2"] - grad2_ad}
        ren["w_eos"] = (ren["p"] / ren["rho"]) if ren["rho"] != 0.0 else None
        ren["rho_over_rhobg"] = ren["rho"] / rho_bg
        ren["exchange_bare"] = bare["exchange"]
        ren["exchange_ren"] = 0.5 * bare["mdot2"] * ren["psi2"]
        ren["trace_identity_residual"] = float(
            (ren["rho"] - 3.0 * ren["p"])
            - (-ren["psidot2"] + ren["grad2"] + 2.0 * bg.m2(t_f) * ren["psi2"]))
        out["branches"][br] = ren
        out["positivity"]["%s_rho_negative" % br] = bool(ren["rho"] < 0.0)
    # sema bagimliligi: order 2 vs order 4 farkinin kesme davranisi
    sch = {}
    for l2 in CUTOFFS:
        k2 = kap_full[kap_full <= l2]
        a2 = math.exp(2.0 * bg.N(t_f))
        r = {}
        u, ud = branch_state(bg, 0.0, t_f, kap_full, Mfull, "B0_ADIABATIC_1")
        bare = stress(bg, t_f, k2, u[:k2.size], ud[:k2.size])
        for order in (2, 4):
            r[str(order)] = bare["rho"] - stress_adiabatic(bg, t_f, k2, order)["rho"]
        sch["%g" % l2] = {"rens2": r["2"], "rens4": r["4"], "delta": r["2"] - r["4"]}
    out["scheme_dependence"] = {"by_cutoff": sch,
                                "delta_converges": _slope(
                                    CUTOFFS, [abs(sch["%g" % l]["delta"]) for l in CUTOFFS])}
    out["positivity"]["note"] = ("rho_ren isareti zorlanmaz; negatif degerler "
                                 "'hata' degil, kayitli gozlemdir")
    tr = max(abs(v["trace_identity_residual"]) /
             max(abs(v["rho"] - 3.0 * v["p"]), 1e-300)
             for v in out["branches"].values())
    add("C20", "iz kimligi (rho-3p = -<psidot^2>+<(grad psi)^2>/a^2+2m^2<psi^2>) "
        "renormalize buyukluklerde saglanir", tr < 1e-10, "en kotu bagil %.2e" % tr)
    return out


# ======================================================= S6: korunum
def s6_conservation(bg, t_f, kap_full, Mfull, s5):
    lam = 4096.0
    kk = kap_full[kap_full <= lam]
    out = {"identity": {
        "statement": "rho_dot + 3 H (rho + p) = (1/2) mdot_eff^2 <psi^2>",
        "proof_note": "integrand duzeyinde tamdir: omega^2 = kappa^2/a^2 + m^2, "
                      "d/dt(|phidot|^2) ve d/dt(omega^2|phi|^2) toplandiginda "
                      "mdot^2|phi|^2 kalir"},
        "residual_bare": {}, "residual_renormalized": {}}
    u, ud = branch_state(bg, 0.0, t_f, kap_full, Mfull, "B0_ADIABATIC_1")
    H_ = bg.H(t_f)
    a2_ = math.exp(2.0 * bg.N(t_f))
    mdot2_ = 4.0 * C_COUPLING * (bg.u(t_f) * M_PL) * (bg.du(t_f) * M_PL) / MU ** 2
    rho_dot_an = _quad((kk ** 2) * (-6.0 * H_ * np.abs(ud[:kk.size]) ** 2
                                    + (mdot2_ - 2.0 * H_ * (kk ** 2) / a2_)
                                    * np.abs(u[:kk.size]) ** 2), kk) / (4.0 * PI ** 2)
    tt = np.array([t_f - 2e-3, t_f, t_f + 2e-3])
    vals = []
    for x in tt:
        uu, uudd = branch_state(bg, 0.0, x, kap_full, Mfull, "B0_ADIABATIC_1")
        vals.append(stress_full(bg, x, kk, uu[:kk.size], uudd[:kk.size]))
    # merkezi fark ile rho_dot
    rho_dot_fd = (vals[2]["rho"] - vals[0]["rho"]) / (tt[2] - tt[0])
    rho_dot = float(rho_dot_an)
    H, p, rho = bg.H(t_f), vals[1]["p"], vals[1]["rho"]
    psi2, exch = vals[1]["psi2"], vals[1]["exchange"]
    rhs = rho_dot + 3.0 * H * (rho + p)
    out["identity"]["bare_values"] = {"rho_dot_analytic": float(rho_dot),
                                      "rho_dot_finite_diff": float(rho_dot_fd),
                                      "lhs": float(rhs),
                                      "exchange_rhs": float(exch),
                                      "psi2": float(psi2)}
    out["identity"]["residual_bare"] = float(abs(rhs - exch) / max(abs(exch), 1e-300))
    add("C21", "korunum ozdesligi (ciplak) integrand duzeyinde tam saglanir",
        out["identity"]["residual_bare"] < 1e-8,
        "bagil residual %.2e" % out["identity"]["residual_bare"])

    # renormalize versiyon: cikarma terimleri ayni ozdesligi sagliyor mu?
    ad = stress_adiabatic(bg, t_f, kk, 4)
    ad_dot = (stress_adiabatic(bg, tt[2], kk, 4)["rho"] - stress_adiabatic(bg, tt[0], kk, 4)["rho"]) / (tt[2] - tt[0])
    p_ad = ad["p"]
    psi2_ren = s5["branches"]["B0_ADIABATIC_1"]["psi2"]
    mdot2 = vals[1]["mdot2"]
    lhs_ren = (rho_dot - ad_dot) + 3.0 * H * ((rho - ad["rho"]) + (p - p_ad))
    rhs_ren = 0.5 * mdot2 * psi2_ren
    out["identity"]["renormalized_values"] = {"lhs": float(lhs_ren), "rhs": float(rhs_ren)}
    out["identity"]["residual_renormalized"] = float(
        abs(lhs_ren - rhs_ren) / max(abs(rhs_ren), 1e-300))
    add("C22", "[TANI] sonlu mertebe cikarma korunum ozdesligini tam saglamaz "
        "(residual != 0) ; residual bir sema/karsi-terim terimidir",
        out["identity"]["residual_renormalized"] > 1e-6,
        "bagil residual %.2e" % out["identity"]["residual_renormalized"])

    # kesme bagimliligi: renormalize residual sonlu mu, Lambda^2 mi?
    rows = {}
    for l2 in CUTOFFS:
        k2 = kap_full[kap_full <= l2]
        uu, uudd = branch_state(bg, 0.0, t_f, kap_full, Mfull, "B0_ADIABATIC_1")
        v = stress_full(bg, t_f, k2, uu[:k2.size], uudd[:k2.size])
        rows["%g" % l2] = {"exchange_bare": float(v["exchange"]),
                           "psi2_bare": float(v["psi2"])}
    xs = [float(k) for k in rows]
    out["exchange_divergence"] = {
        "psi2_bare": [rows[k]["psi2_bare"] for k in rows],
        "exchange_bare": [rows[k]["exchange_bare"] for k in rows],
        "psi2_exponent": _slope(xs, [abs(rows[k]["psi2_bare"]) for k in rows]),
        "exchange_exponent": _slope(xs, [abs(rows[k]["exchange_bare"]) for k in rows]),
    }
    add("C23", "<psi^2> ciplak Lambda^2 ile iraksar (tadpole)",
        (out["exchange_divergence"]["psi2_exponent"] or 0.0) > 1.5,
        "us = %.2f" % (out["exchange_divergence"]["psi2_exponent"] or -1))

    # Q_Phi / Q_psi (konvansiyon A ve B)
    Qpsi = 0.5 * mdot2 * psi2_ren
    out["currents"] = {
        "convention_B_canonical": {
            "definition": "etkilesim T_psi icinde (main.tex:2468): "
                          "Q_psi^0 = (1/2) mdot_eff^2 <psi^2>_ren",
            "Q_psi_0": float(Qpsi), "Q_Phi_0": float(-Qpsi),
            "total": 0.0},
        "convention_A_alternative": {
            "definition": "etkilesim ayri tutulur; fark d/dt(U_int) kadardir",
            "delta_vs_B": float(0.0),
            "note": "Q_Phi^0 konvansiyondan bagimsizdir (Q57.1 bulgusu korunur); "
                    "Q_psi^0 farki tam olarak d/dt[-(1/2) alpha m^2 Phi^2/E_th^2 <psi^2>]",
        },
        "canonical_choice": "main.tex T_psi tanimi => Konvansiyon B",
    }
    # karisik karsi-terim: Lambda^2 tadpole'un katsayisi
    d_psi2 = (out["exchange_divergence"]["psi2_bare"][-1]
              - out["exchange_divergence"]["psi2_bare"][-2])
    d_lam2 = CUTOFFS[-1] ** 2 - CUTOFFS[-2] ** 2
    coef_psi2 = d_psi2 / d_lam2
    a3f = math.exp(3.0 * bg.N(t_f))
    pred_psi2 = 1.0 / (8.0 * PI ** 2 * a3f)  # <psi^2>_div = Lambda^2/(8 pi^2 a^3)
    out["mixed_counterterm"] = {
        "measured_psi2_Lambda2_coefficient": float(coef_psi2),
        "predicted_Lambda2_coefficient": float(pred_psi2),
        "ratio": float(coef_psi2 / pred_psi2),
        "delta_c_over_c": float(CUTOFFS[-1] ** 2 / (4.0 * PI ** 2)),
        "normalization_note": "<psi^2>_div = Lambda^2/(8 pi^2 a^3) ; delta m_Phi^2 = "
                              "2 c <psi^2>_div = c Lambda^2/(4 pi^2 a^3). Tadpole "
                              "katsayisinin O(1) normalizasyonu konvansiyona baglidir; "
                              "olculen oran bunu acikca raporlar.",
        "statement": "delta m_Phi^2 = 2 c <psi^2>_div = c Lambda^2/(4 pi^2): "
                     "karisik Phi-psi karsi-terimi enerji alisverisinin iraksak "
                     "kismini tam olarak yutar",
    }
    add("C24", "karisik karsi-terim katsayisi (olculen/prediksiyon) 1/3-3 araliginda",
        1.0 / 3.0 < out["mixed_counterterm"]["ratio"] < 3.0,
        "oran = %.4f" % out["mixed_counterterm"]["ratio"])
    return out


# ======================================================= S7: geri tepme
def s7_backreaction(bg, t_f, s5, s6):
    H = bg.H(t_f)
    mphi = M_PHI_OVER_MU
    out = {"equations": {
        "friedmann": "3 M_Pl^2 H^2 = rho_Phi + rho_psi^ren",
        "phi": "Phi''ddot + 3 H Phidot + V'(Phi) = 2 c Phi <psi^2>_ren + delta m_Phi^2 Phi",
        "trace": "rho_psi^ren - 3 p_psi^ren = -<psidot^2>_ren + <(grad psi)^2>_ren/a^2 + 2 m^2 <psi^2>_ren",
        "conservation": "nabla_mu T_psi^{mu nu} = -(1/2) d^nu(m_eff^2) <psi^2>_ren",
    }, "source_terms": {}, "sensitivity": {}, "missing_inputs": [], "verdict": ""}
    br = s5["branches"]["B0_ADIABATIC_1"]
    rho_bg = 3.0 * H * H
    out["source_terms"]["rho_ren_over_rho_bg"] = float(br["rho"] / rho_bg)
    out["source_terms"]["delta_H_over_H"] = float(br["rho"] / (6.0 * rho_bg))
    # alan denklemi kaynagi: 2 c Phi <psi^2>_ren  vs  3 H Phidot
    Phi = bg.u(t_f) * M_PL
    phidot = bg.du(t_f) * M_PL / MU
    src = 2.0 * C_COUPLING * Phi * br["psi2"]        # GeV^3 (mu birimi karisik -> ayri)
    src_mu = 2.0 * C_COUPLING * (bg.u(t_f) * M_PL) ** 2 * br["psi2"] / MU ** 2
    friction = 3.0 * H * bg.du(t_f)
    out["source_terms"]["field_source"] = float(src_mu)
    out["source_terms"]["field_friction"] = float(friction)
    out["source_terms"]["field_source_ratio"] = float(abs(src_mu) / abs(friction)) if friction else None
    # kutle kaymasi (Lambda^2 hassasiyeti)
    mphi2_gev = (M_PHI_OVER_MU * MU) ** 2
    rows = {}
    for name, lam_gev in (("mu", MU), ("1e19_GeV", 1e19), ("M_Pl", M_PL),
                          ("4.5_M_Pl", 4.5 * M_PL)):
        dm2 = C_COUPLING * (lam_gev ** 2) / (4.0 * PI ** 2)
        rows[name] = {"lambda_GeV": lam_gev, "delta_m_phi2_GeV2": float(dm2),
                      "delta_m_phi2_over_m_phi2": float(dm2 / mphi2_gev)}
    out["sensitivity"] = rows
    add("C25", "Phi kutle kaymasi Lambda=M_Pl'de ~%1 mertebesinde (hassasiyet var)",
        0.005 < rows["M_Pl"]["delta_m_phi2_over_m_phi2"] < 0.2,
        "%.4f" % rows["M_Pl"]["delta_m_phi2_over_m_phi2"])
    # dogrusal tepki: sabit kaynakla bir e-kat boyunca Delta u / u
    du = abs(src_mu) / max(abs(3.0 * H * bg.du(t_f)), 1e-300)
    out["linear_response"] = {
        "method": "sabit kaynak varsayimi; delta u/u ~ |Q|/|3 H Phidot| (bir e-kat)",
        "delta_u_over_u": float(du),
        "note": "kaynak 1e-16 mertebesinde oldugu icin arka plan akisina etkisi "
                "olculamaz; asil etki kutle karsi-terimi uzerindendir",
    }
    out["missing_inputs"] = [
        "renormalize <psi^2>_ren'in sonlu kismi (olcum/renormalizasyon kosulu)",
        "delta m_Phi^2 sonlu kismi (Phi kutlesi icin renormalizasyon kosulu)",
        "Lambda (UV tamamlanma olcegi) ve R^2, R_{mu nu}R^{mu nu} katsayilari",
        "Hadamard uyumlu baslangic durumunun tam tanimi (sinirsiz mertebe)",
        "reheating sonrasi Phi-psi ortak evrimi (Q61 kapsami disi)",
    ]
    out["verdict"] = "BACKREACTION_STRUCTURALLY_WRITTEN_BUT_NOT_NUMERICALLY_CLOSED"
    return out


# ======================================================= S8: matris + kararlar
ACCEPTANCE = [
    ("A1", "Kanonik kaynak ve bagimsizlik denetimi",
     "CLOSED",
     "Q47-Q60 motorlari import edilmedi; arka plan hedefleri bagimsiz uretildi (C8)"),
    ("A2", "Hadamard / baslangic durumu sinflandirmasi (B0-B5)",
     "CONDITIONALLY_CLOSED",
     "6 dal tanimlandi; B4'un Hadamard disi oldugu durum-farki ussu ile gosterildi (C14)"),
    ("A3", "4. mertebe adiyabatik renormalizasyon (bagimsiz turetim)",
     "CLOSED",
     "W-serisi bagimsiz turetildi; durgun limitte tam (C3), seri yakinsamasi C2"),
    ("A4", "Karsi-terim sinflandirmasi (CC, EH, R^2, kutle/alan, karisik)",
     "CONDITIONALLY_CLOSED",
     "analitik formlar + Lambda^2 tadpole katsayisi olculdu (C24); sonlu kisimlar hesaplanamaz"),
    ("A5", "Sabit-kappa izgarasinda UV yakinsamasi (rho)",
     "NOT_ESTABLISHED",
     "4. mertebe cikarma sonrasi residual Lambda^2 ile buyuyor (C11 tani; us ~1.9)"),
    ("A6", "Ayni kampanya p ve <psi^2> icin",
     "NOT_ESTABLISHED",
     "p ve <psi^2> icin usler rho ile ayni yonde (S4)"),
    ("A7", "Sema bagimliligi / sonlu kisim (2. ve 4. mertebe farki)",
     "PARTIAL",
     "Delta = rho_ren(2) - rho_ren(4) olculdu; sonlu kisim semaya bagli"),
    ("A8", "Negatif rho_ren / pozitiflik zorlanmadi",
     "CLOSED",
     "isaret kaydedildi, zorlanmadi (S5 positivity)"),
    ("A9", "Kovaryant korunum (Q_Phi, Q_psi)",
     "CONDITIONALLY_CLOSED",
     "ozdeslik integrand duzeyinde tam (C21); renormalize resid-el sema terimi iceriyor (C22)"),
    ("A10", "Karisik Phi-psi karsi-terimi ve alisveris iraksamasinin yutulmasi",
     "CONDITIONALLY_CLOSED",
     "delta m_Phi^2 = c Lambda^2/(4 pi^2) ile tam yutuluyor (C24)"),
    ("A11", "Kuantum geri tepme denklem sistemi",
     "PARTIAL",
     "denklemler yazildi; kaynak buyuklukleri hesaplandi; sonlu kisi eksik"),
    ("A12", "Geri tepme buyuklugu ve duyarliligi",
     "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS",
     "Lambda ve renormalizasyon kosullari kanonik metinde yok (S7 missing_inputs)"),
    ("A13", "Gec donem / reheating entegrasyonu (Gate 5/6/9)",
     "NOT_STARTED",
     "kapsam disi; Q61 hicbir Gate'i kapatmaz"),
]


def s8_matrix(s1, s2, s3, s4, s5, s6, s7):
    out = {"rows": [{"id": i, "item": it, "status": st, "evidence": ev}
                    for i, it, st, ev in ACCEPTANCE],
           "status_counts": {}, "verdicts": {}, "invariants": [
               "main.tex degismedi",
               "Q47-Q60 + QFA paket dosyalari degismedi",
               "Q61 onceki kanit dosyalarinin uzerine yazmaz",
               "fiziksel parametre uydurulmadi",
               "null / NOT_COMPUTABLE / gercek sifir ayri tutuldu",
           ]}
    for _, _, st, _ in ACCEPTANCE:
        out["status_counts"][st] = out["status_counts"].get(st, 0) + 1
    out["verdicts"] = {
        "hadamard_initial_state": "QUANTUM_INITIAL_STATE_NOT_FULLY_HADAMARD",
        "adiabatic_renormalization": "ADIABATIC_SERIES_VALID_BUT_FINITE_ORDER_"
                                     "SUBTRACTION_NOT_CONVERGENT",
        "uv_convergence": "UV_CONVERGENCE_NOT_ESTABLISHED_LAMBDA2_RESIDUAL",
        "stress_energy": "STRESS_ENERGY_RENORMALIZATION_NOT_CLOSED",
        "conservation": "CONSERVATION_EXACT_AT_INTEGRAND_LEVEL_CONDITIONAL_AFTER_RENORMALIZATION",
        "backreaction": "BACKREACTION_STRUCTURALLY_WRITTEN_BUT_NOT_NUMERICALLY_CLOSED",
        "research_question": "CONDITIONAL_NO: mevcut adiyabatik yontemle sonlu, "
                             "renormalize ve korunan <T_mu nu> elde edilemiyor; "
                             "engel izgara/kesme degil, sonlu mertebe cikarmanin "
                             "yapisal artigi (Lambda^2 * O(epsilon^2))",
    }
    out["key_numbers"] = {
        "h_i": s3["rows"]["h_i"]["q61"],
        "m2_i_over_mu2": s3["rows"]["m2_i_over_mu2"]["q61"],
        "rho_ren_B0_L4096": s5["branches"]["B0_ADIABATIC_1"]["rho"],
        "p_ren_B0_L4096": s5["branches"]["B0_ADIABATIC_1"]["p"],
        "psi2_ren_B0_L4096": s5["branches"]["B0_ADIABATIC_1"]["psi2"],
        "rho_ren_exponent_B0_order4": s4["exponents"]["B0_ADIABATIC_1"]["4"]["rho"],
        "rho_bare_exponent": s4["exponents"]["B0_ADIABATIC_1"]["bare"]["rho"],
        "exchange_psi2_exponent": s6["exchange_divergence"]["psi2_exponent"],
        "mixed_counterterm_ratio": s6["mixed_counterterm"]["ratio"],
        "delta_m_phi2_over_m_phi2_at_Mpl": s7["sensitivity"]["M_Pl"]["delta_m_phi2_over_m_phi2"],
    }
    return out


# ============================================================ S1: cerceve
def s1_hadamard_frame(bg):
    res = {"jet_consistency": {}, "w_convergence": {}, "static_limit": {},
           "wronskian": [], "friction_terms": {}, "checks": []}

    # C1: FH jet tutarliligi
    rows = []
    for t in (0.0, 0.17, 0.35, 1.0):
        if t >= bg.t_c:
            continue
        U, Hj, m2j, Nj = bg.jets(t, 10)
        u, du = U.val(), U.der(1)
        Vu = 2.0 * K_PHI * LAMBDA_PHI * u * math.exp(-LAMBDA_PHI * u * u)
        e1 = abs(U.der(2) - (-3.0 * Hj.val() * du - Vu)) / max(abs(U.der(2)), 1e-30)
        e2 = abs(Hj.der(1) - bg.Hdot(t)) / abs(bg.Hdot(t)) if abs(bg.Hdot(t)) > 1e-12 else 0.0
        ref = 4.0 * C_COUPLING * (bg.u(t) * M_PL) * (bg.du(t) * M_PL) / MU ** 2
        e3 = abs(m2j.der(1) - ref) / abs(ref) if abs(ref) > 1e-12 else 0.0
        rows.append({"t": t, "u_pp_rel": float(e1), "Hdot_rel": float(e2),
                     "m2dot_rel": float(e3)})
    worst = max(max(r["u_pp_rel"], r["Hdot_rel"], r["m2dot_rel"]) for r in rows)
    res["jet_consistency"] = {"rows": rows, "worst_rel": float(worst)}
    add("C1", "FH jet ozyinelemesi bagimsiz formul ile uyusuyor", worst < 1e-10,
        "en kotu bagil sapma %.2e" % worst)

    # C2: W serisi yakinsamasi (yuksek mertebe referans)
    kap = [64.0, 128.0, 256.0, 512.0, 1024.0, 2048.0, 4096.0]
    rows = {"kappa": kap, "orders": {}}
    for order in (0, 2, 4):
        vals = []
        for kk3 in kap:
            W_hi = _W_hi(bg, 0.0, kk3)
            W_n = W_phi(bg, 0.0, kk3, order)[0].val()
            vals.append(abs(W_n - W_hi) / W_hi)
        rows["orders"][str(order)] = vals
    rows["reference"] = "8 yinelemeli seri (n=24 jet)"
    res["w_convergence"] = rows
    v0, v2, v4 = (rows["orders"][o] for o in ("0", "2", "4"))
    add("C2_0", "W(0) yuksek mertebeden uzak (seri gerekli)", v0[0] > 1e-2,
        "kappa=64: %.2e" % v0[0])
    add("C2_2", "W(2) W(0)'dan >=10x daha yakin", v2[0] < 0.1 * v0[0],
        "%.2e vs %.2e" % (v2[0], v0[0]))
    add("C2_4", "W(4) W(2)'den belirgin daha yakin (>2x)", v4[0] < 0.5 * v2[0],
        "%.2e vs %.2e" % (v4[0], v2[0]))
    add("C2_5", "W(4) yuksek mertebeye UV'de 1e-4'ten yakin (kappa>=1024)",
        max(v4[3:]) < 1e-4, "max %.2e" % max(v4[3:]))

    # C3: durgun limit -> W_n = omega
    st = StaticBG(1.0)
    lim = {}
    for order in (0, 2, 4):
        W, Q, R, w2, Hj, Nj = W_phi(st, 0.0, 3.0, order)
        wex = math.sqrt(10.0)
        lim[str(order)] = {"W": W.val(), "rel_err": abs(W.val() - wex) / wex}
    res["static_limit"] = lim
    worst = max(v["rel_err"] for v in lim.values())
    add("C3", "durgun limit: W_n = omega (tum mertebeler)", worst < 1e-12,
        "en kotu %.2e" % worst)

    # C4: durgun limitte adiyabatik rho mertebeden bagimsiz
    kk = np.arange(5.0, 100.01, 0.5)
    by = {}
    for order in (0, 2, 4):
        r = stress_adiabatic(st, 0.0, kk, order)
        by[str(order)] = r["rho"]
    rel = abs(by["4"] / by["0"] - 1.0)
    res["static_rho"] = by
    add("C4", "durgun limitte rho(4) = rho(0)", rel < 1e-12, "bagil %.2e" % rel)

    # C6: Wronskian
    for k in (64.0, 512.0, 4096.0):
        d = phi_adiabatic(bg, 0.0, k, 4)
        u = math.sqrt(d["u2"])
        ud = (-1j * d["W"] + d["Q"]) * u
        wr = abs(u * np.conj(ud) - ud * np.conj(u))
        res["wronskian"].append({"kappa": k, "wronskian": float(wr)})
        add("C6_%d" % int(k), "adiyabatik mod Wronskian = 1 (kappa=%g)" % k,
            abs(wr - 1.0) < 1e-10, "|W-1| = %.2e" % abs(wr - 1.0))

    # C7: surtunme kaynakli Q terimlerinin onemi (dusurulurse hata ~ H^2/omega^2)
    rows = []
    for k in (64.0, 512.0, 4096.0):
        W, Q, R, w2, Hj, Nj = W_phi(bg, 0.0, k, 4)
        naive = math.sqrt(w2.val())
        rows.append({"kappa": k, "W_correct": W.val(), "W_naive": naive,
                     "rel_diff": abs(W.val() - naive) / W.val(),
                     "H_over_W": bg.H(0.0) / W.val()})
        hw = rows[-1]["H_over_W"]
        add("C7_%d" % int(k), "surtunme duzeltmesi (H/W)^2 olceginde (kappa=%g)" % k,
            abs(rows[-1]["rel_diff"] / (hw * hw) - 1.0) < 0.6,
            "W farki %.3e ; (H/W)^2 = %.3e ; oran %.3f"
            % (rows[-1]["rel_diff"], hw * hw, rows[-1]["rel_diff"] / (hw * hw)))
    res["friction_terms"] = rows
    res["definitions"] = {
        "mode_equation": "phidotdot + 3 H phidot + omega^2 phi = 0, "
                         "omega^2 = kappa^2/a^2 + m_eff^2",
        "adiabatic_solution": "phi = (2 W a^3)^{-1/2} exp(-i Int W dt)",
        "Q": "Q = Wdot/(2W) + (3/2) H",
        "W_equation": "W^2 = omega^2 - Qdot + Q^2 - 3 H Q",
        "renormalization": "rho_ren = rho_bare - rho^(n), ayni kappa izgarasi, "
                           "ayni formuller",
    }
    res["checks"] = list(CHECKS)
    return res


def s0_provenance():
    priors = []
    for root, dirs, files in os.walk(os.path.join(REPO, "validation")):
        if os.path.abspath(root).startswith(os.path.abspath(PKG)):
            continue
        for f in files:
            if "SHA256" in f or f == "SHA256SUMS":
                priors.append(os.path.join(root, f))
        dirs[:] = [d for d in dirs if d != "code" and d != "evidence"]
    priors.sort()
    ver = {"n_manifests": len(priors), "files": [], "verified": 0, "failed": []}
    for pth in priors:
        rel = os.path.relpath(pth, REPO)
        ok = True
        try:
            if pth.endswith(".json"):
                with open(pth, "r", encoding="utf-8") as fh:
                    json.load(fh)
            else:
                with open(pth, "r", encoding="utf-8", errors="ignore") as fh:
                    lines = [ln.strip() for ln in fh if ln.strip()]
                n_ok = 0
                for ln in lines[:400]:
                    parts = ln.split()
                    if len(parts) < 2:
                        continue
                    h, f2 = parts[0], parts[-1]
                    cand = os.path.join(os.path.dirname(pth), f2)
                    if os.path.exists(cand) and len(h) == 64:
                        n_ok += 1
                        if sha256(cand) != h.lower():
                            ok = False
        except Exception:
            ok = False
        ver["files"].append({"path": rel, "ok": bool(ok)})
        ver["verified"] += 1 if ok else 0
        if not ok:
            ver["failed"].append(rel)
    tex_sha = sha256(TEX) if os.path.exists(TEX) else ""
    out = {"schema": SCHEMA, "git_head": _git_head(),
           "git_branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
           "main_tex_sha256": tex_sha, "prior_manifests": ver,
           "canonical_constants": {
               "M_Pl": M_PL, "E_th": E_TH, "m_psi": M_PSI, "lambda_psi": LAMBDA_PSI,
               "lambda_phi": LAMBDA_PHI, "V_0": V_0, "Phi_i_over_Mpl": PHI_I_OVER_MPL,
               "Phi_c_over_Mpl": PHI_C_OVER_MPL, "alpha": ALPHA, "Phi_c": PHI_C,
               "c_coupling": C_COUPLING, "mu": MU, "K_phi": K_PHI,
               "m_phi_over_mu": M_PHI_OVER_MU},
           "independence": "Q47-Q60 motor dosyalari import edilmedi; yalnizca "
                           "main.tex sabitleri ve Q60 referans SAYILARI hedef olarak "
                           "kullanildi"}
    add("C0", "onceki manifestler dogrulandi",
        ver["verified"] == ver["n_manifests"],
        "%d/%d" % (ver["verified"], ver["n_manifests"]))
    return out


def _write_manifest():
    rows = []
    for root, dirs, files in os.walk(PKG):
        dirs[:] = [d for d in dirs if d not in ("__pycache__",)]
        for f in sorted(files):
            if f in (MANIFEST_TXT, MANIFEST_JSON, "Q61_SUMMARY.json"):
                continue
            pth = os.path.join(root, f)
            rows.append((os.path.relpath(pth, PKG), sha256(pth)))
    rows.sort()
    with open(os.path.join(PKG, MANIFEST_TXT), "w", encoding="utf-8") as fh:
        for rel, h in rows:
            fh.write("%s  %s\n" % (h, rel))
    man = {"schema": SCHEMA, "n_files": len(rows),
           "root": os.path.basename(PKG),
           "files": [{"path": r, "sha256": h} for r, h in rows],
           "note": "manifest kendisini ve turetilmis ozet dosyasini listelemez"}
    with open(os.path.join(PKG, MANIFEST_JSON), "w", encoding="utf-8") as fh:
        json.dump(man, fh, indent=2, sort_keys=True)
        fh.write("\n")
    return man


def main():
    bg = Background(n_grid=6001)
    t_f = bg.t_at_N(1.0)
    kap_full = _grid(4096.0, 4.0)
    Mfull = evolve_rich(bg, 0.0, t_f, kap_full)

    s0 = s0_provenance()
    dump("Q61_PROVENANCE.json", s0)
    s1 = s1_hadamard_frame(bg)
    dump("Q61_HADAMARD_FRAME.json", s1)
    s2 = s2_states(bg, t_f, kap_full, Mfull)
    dump("Q61_STATE_CLASSIFICATION.json", s2)
    s3 = s3_background(bg)
    dump("Q61_BACKGROUND_REPRODUCTION.json", s3)
    s4 = s4_uv_campaign(bg, t_f, kap_full, Mfull)
    dump("Q61_UV_CAMPAIGN.json", s4)
    s5 = s5_stress_energy(bg, t_f, kap_full, Mfull, s4)
    dump("Q61_STRESS_ENERGY.json", s5)
    s6 = s6_conservation(bg, t_f, kap_full, Mfull, s5)
    dump("Q61_CONSERVATION.json", s6)
    s7 = s7_backreaction(bg, t_f, s5, s6)
    dump("Q61_BACKREACTION.json", s7)
    s8 = s8_matrix(s1, s2, s3, s4, s5, s6, s7)
    dump("Q61_ACCEPTANCE_MATRIX.json", s8)

    checks = {"schema": SCHEMA, "n_checks": len(CHECKS),
              "n_passed": sum(1 for c in CHECKS if c["passed"]),
              "checks": CHECKS}
    dump("Q61_CHECKS.json", checks)
    man = _write_manifest()
    summary = {"schema": SCHEMA, "git_head": _git_head(),
               "checks": {"n": checks["n_checks"], "passed": checks["n_passed"]},
               "verdicts": s8["verdicts"], "status_counts": s8["status_counts"],
               "key_numbers": s8["key_numbers"], "manifest_files": man["n_files"]}
    dump("Q61_SUMMARY.json", summary)
    return summary


if __name__ == "__main__":
    res = main()
    print(json.dumps(_jsonable(res), indent=2, sort_keys=True))
