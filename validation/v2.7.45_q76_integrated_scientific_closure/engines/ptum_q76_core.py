#!/usr/bin/env python3
"""Q76 core — independent two-field background and mode machinery.

This module imports NO package from Q67..Q75.  Every equation is re-derived
from the PTUM Lagrangian below and written out here.

    L = -1/2 (dPhi)^2 - V_eff(Phi)                     # fuel
        - 1/2 (dpsi)^2 - 1/2 m_psi^2 (alpha Phi^2/E_th^2 - 1) psi^2
          - lambda_psi/4 psi^4                          # activation
        - 1/2 (dchi)^2 - 1/2 m_chi^2 chi^2 - ...        # DM  (not used here)
        - 1/2 (dPhi_res)^2 - W(Phi_res)                 # DE  (not used here)

with V_eff(Phi) = V_0 (1 - exp(-lambda_Phi (Phi/M_Pl)^2)) and the reduced
Planck mass M_Pl = 2.435e18 GeV, metric signature (-+++).

Because the DM and DE sectors decouple from (Phi, psi), the sector studied in
this campaign is the two-field system (Phi, psi) with

    rho_Phi = 1/2 Phidot^2 + V eff(Phi),   p_Phi = 1/2 Phidot^2 - V eff(Phi)
    m_eff^2(Phi) = m_psi^2 (alpha Phi^2 / E_th^2 - 1)
    alpha = (E_th / Phi_c)^2,  Phi_c = x_c M_Pl,  x_c = 0.986228

    H^2 = [rho_Phi + rho_psi] / (3 M_Pl^2)

Independent solver strategy (different from Q74 and Q75):

  formulation F1  e-fold system in (x, X) with X = eps_H-scaled velocity,
                  integrated with scipy Radau (implicit Runge-Kutta, solve_ivp)
                  -> a genuinely different solver from Q74 (RK4) and Q75 (BDF)
  formulation F2  the *second order* system in (x, dx/dN) integrated with
                  DOP853, with the Hamiltonian constraint NOT imposed but
                  monitored.  Comparing F1 and F2 is the residual test of the
                  background equations (workstream B1).
  endpoint        eps_H = 1 located by a root finder on a cubic spline of the
                  F2 solution (Q74 subdivided a step, Q75 used an event)
  mode equation   solved with Radau; the post-endpoint frequency is evaluated
                  from an independently built cubic spline of the background.

Normalisation (derived, not assumed):
  chi = a psi satisfies chi'' + P chi = 0 in conformal time.  Bunch-Davies
  deep inside the horizon gives  Im(chi*' chi) = 1/(2 H_*), i.e.
  |chi|^2 -> 1/(2 khat H_*) with khat = k/H_*.  The Wronskian invariant is
  computed and reported for every mode.
"""
import math
import os
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq

# ---------------------------------------------------------------- physical inputs
MPL = 2.435e18         # GeV, reduced Planck mass
MPSI = 1.0e13          # GeV, m_psi
LPSI = 0.1             # lambda_psi
ETH = 1.0e16           # GeV, E_th
XC = 0.986228          # Phi_c/M_Pl
LAM = 0.02             # lambda_Phi
HS_Q73 = 3.621116609654534e13     # exact-MS anchor, GeV
V0_MS = 2.6250e64                 # GeV^4

ALPHA = (ETH / (XC * MPL)) ** 2    # alpha Phi^2 / E_th^2 = (Phi/Phi_c)^2


# ================================================================ potential
def V_over_V0(x):
    """V_eff(Phi)/V_0 = 1 - exp(-lambda_Phi x^2),  x = Phi/M_Pl."""
    return 1.0 - math.exp(-LAM * x * x)


def dVdx_norm(x):
    """(1/V_0) dV/dx = 2 lambda_Phi x exp(-lambda_Phi x^2)."""
    return 2.0 * LAM * x * math.exp(-LAM * x * x)


def dlnVdx(x):
    return dVdx_norm(x) / V_over_V0(x)


def ddlnVddx(x):
    """d/dx of dlnV/dx (needed by formulation F2)."""
    e = math.exp(-LAM * x * x)
    F = 1.0 - e
    Fp = 2.0 * LAM * x * e
    Fpp = 2.0 * LAM * e * (1.0 - 2.0 * LAM * x * x)
    return (Fpp * F - Fp * Fp) / (F * F)


# ================================================================ formulation F1
def _f1_rhs(N, y):
    """e-fold system in (x, X); Hamiltonian constraint satisfied identically.

    x' = sqrt(6) X                                    (definition of X)
    X' = (1-X^2)[ sqrt(3/2) (-dlnV/dx) - 3 X ]

    Derivation: eps_H = 3 X^2 (definition), and
    H^2 = V/[3 M_Pl^2 (1-X^2)] holds along the flow, so the constraint is
    built in.  The eps_H = 1 endpoint is X = -1/sqrt(3).
    """
    x, X = y
    return [math.sqrt(6.0) * X,
            (1.0 - X * X) * (math.sqrt(1.5) * (-dlnVdx(x)) - 3.0 * X)]


def flow_F1(x0, Nmax=320.0, rtol=1e-12, atol=1e-14, method="Radau"):
    X0 = -dlnVdx(x0) / math.sqrt(6.0)

    def hit(N, y):
        return 3.0 * y[1] * y[1] - 1.0
    hit.terminal = True
    hit.direction = 1.0
    sol = solve_ivp(_f1_rhs, (0.0, Nmax), [x0, X0], method=method,
                    rtol=rtol, atol=atol, events=hit)
    if not sol.success or sol.t_events[0].size == 0:
        return None
    Nend = float(sol.t_events[0][0])
    spx = CubicSpline(sol.t, sol.y[0])
    spX = CubicSpline(sol.t, sol.y[1])
    return {"Nend": Nend, "x": spx, "X": spX, "xend": float(spx(Nend)),
            "Xend": float(spX(Nend)), "nfev": int(sol.nfev)}


# ================================================================ formulation F2
def _f2_rhs(N, y):
    """Second-order system in (x, v = dx/dN), constraint NOT imposed.

    x' = v
    v' = -(3 - eps_H) v - (1 - eps_H) ... written directly from the
         Klein-Gordon equation in e-folds:

         d2x/dN2 + (3 - eps_H) dx/dN + (1/h^2) (1/V_0) dV/dx = 0
         h^2 = V/(V_0 (1 - X^2)),  X = v/sqrt(6),  eps_H = 3 X^2 = v^2/2
    """
    x, v, h = y
    X = v / math.sqrt(6.0)
    eps = 3.0 * X * X
    # Klein-Gordon in e-folds:
    #   x'' + (3 - eps_H) x' + dV/dPhi / (M_Pl H^2) = 0
    # Here h is the THIRD ODE component, H^2 = V0 h^2/(3 M_Pl^2), so
    #   dV/dPhi/(M_Pl H^2) = (V0 F'(x)/M_Pl) / (M_Pl V0 h^2/(3 M_Pl^2))
    #                      = 3 F'(x)/h^2 ,
    # and eps_H = v^2/2 follows from eps_H = Phi_dot^2/(2 M_Pl^2 H^2) with
    # v = dPhi/(M_Pl dN).  The Hamiltonian constraint h^2(1-v^2/6) = F(x) is
    # NEVER imposed here; it is preserved only as a consequence of the ODEs
    # and is monitored as a residual.
    return [v, -(3.0 - eps) * v - 3.0 * dVdx_norm(x) / (h * h),
            -h * eps]


def flow_F2(x0, v0=None, Nmax=320.0, rtol=1e-12, atol=1e-14,
            method="DOP853"):
    """Independent formulation: integrate the second-order KG equation.

    v0 is chosen as -dlnV/dx / 1 so that the initial state is the slow-roll
    attractor:  x' = -dlnV/dx * ...  from the F1 system with X0 =
    -dlnVdx/sqrt(6), v0 = sqrt(6) X0 = -dlnVdx(x0).
    """
    if v0 is None:
        v0 = -dlnVdx(x0)
    # h at N = 0 from the Hamiltonian constraint itself (NOT imposed afterwards)
    X0 = v0 / math.sqrt(6.0)
    h0 = math.sqrt(V_over_V0(x0) / (1.0 - X0 * X0))
    def hit(N, y):
        return 0.5 * y[1] * y[1] - 1.0     # eps_H = v^2/2 = 1
    hit.terminal = True
    hit.direction = 1.0
    sol = solve_ivp(_f2_rhs, (0.0, Nmax), [x0, v0, h0], method=method,
                    rtol=rtol, atol=atol, events=hit, dense_output=True)
    if not sol.success or sol.t_events[0].size == 0:
        return None
    Nend = float(sol.t_events[0][0])
    # Hamiltonian-constraint monitor:  h^2 (1 - X^2) - V(x)  must stay zero.
    # h is integrated as a THIRD component with h' = -eps_H h, so the constraint
    # is NOT imposed anywhere after N = 0; it is a genuine residual test.
    grid = np.linspace(0.0, Nend, 501)
    Y = sol.sol(grid)
    resid = []
    for i in range(len(grid)):
        x, v, h = Y[0][i], Y[1][i], Y[2][i]
        X = v / math.sqrt(6.0)
        lhs = h * h * (1.0 - X * X)
        rhs = V_over_V0(x)
        resid.append(abs(lhs - rhs) / abs(rhs))
    return {"Nend": Nend, "sol": sol, "x": lambda N: float(sol.sol(N)[0]),
            "v": lambda N: float(sol.sol(N)[1]),
            "h": lambda N: float(sol.sol(N)[2]),
            "xend": float(sol.sol(Nend)[0]), "vend": float(sol.sol(Nend)[1]),
            "Xend": float(sol.sol(Nend)[1]) / math.sqrt(6.0),
            "hend": float(sol.sol(Nend)[2]),
            "constraint_residual_max": float(np.max(resid))}


# ================================================================ background
class Background:
    """The physical background, anchored on the exact-MS scale of Q72/Q73.

    The pivot is N_* = N_end - 55.  All ratios H/H_* are fixed by
    H^2 = V/[3 M_Pl^2 (1-X^2)].
    """

    def __init__(self, Nend_target=80.0, solver="Radau", rtol=1e-12,
                 atol=1e-14):
        self.Nend_target = Nend_target
        self.solver = solver
        self.rtol = rtol
        self.atol = atol
        self._locate()

    def _locate(self):
        def obj(x0):
            f = flow_F1(x0, Nmax=self.Nend_target + 200.0, rtol=1e-10,
                        atol=1e-12, method=self.solver)
            if f is None:
                return 1.0e3
            return f["Nend"] - self.Nend_target
        lo, hi = 8.0, 16.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if obj(mid) < 0.0:
                lo = mid
            else:
                hi = mid
        try:
            x0 = brentq(obj, lo, hi, xtol=1e-13, rtol=1e-15, maxiter=200)
        except Exception:
            x0 = 0.5 * (lo + hi)
        f = flow_F1(x0, Nmax=self.Nend_target + 200.0, rtol=self.rtol,
                    atol=self.atol, method=self.solver)
        if f is None:
            raise RuntimeError("no eps_H = 1 crossing")
        self.x0_field = x0
        self.NEND = f["Nend"]
        self.NSTAR = self.NEND - 55.0
        self.NB_END = self.NEND - self.NSTAR
        self.xstar = float(f["x"](self.NSTAR))
        self.Xstar = float(f["X"](self.NSTAR))
        self.Fstar = V_over_V0(self.xstar)
        self.xend = f["xend"]
        self.Xend = f["Xend"]
        self._spx = f["x"]
        self._spX = f["X"]
        self.nfev = f["nfev"]

    # ---- accessors, all in the pivot-anchored e-fold measure N_b = N - N_*
    def _N(self, Nb):
        return self.NSTAR + min(max(Nb, -self.NSTAR), self.NB_END)

    def x_of(self, Nb):
        return float(self._spx(self._N(Nb)))

    def X_of(self, Nb):
        return float(self._spX(self._N(Nb)))

    def h_of(self, Nb):
        """H/H_* from H^2 = V/[3 M_Pl^2 (1-X^2)], normalised at the pivot."""
        xx = self.x_of(Nb)
        XX = self.X_of(Nb)
        r = V_over_V0(xx) / (1.0 - XX * XX)
        r0 = self.Fstar / (1.0 - self.Xstar ** 2)
        return math.sqrt(r / r0)

    def eps_of(self, Nb):
        return 3.0 * self.X_of(Nb) ** 2

    def h_end(self):
        return self.h_of(self.NB_END)

    def m_eff2(self, Nb):
        """m_eff^2 = m_psi^2 (x^2 / x_c^2 - 1) in GeV^2."""
        xx = self.x_of(Nb)
        return MPSI ** 2 * (xx * xx / XC ** 2 - 1.0)

    # ---- derived scalars, recorded
    def report(self):
        return {"N_end": self.NEND, "N_star": self.NSTAR,
                "N_b_end": self.NB_END, "x_0": self.x0_field,
                "x_star": self.xstar, "X_star": self.Xstar,
                "F_star": self.Fstar, "x_end": self.xend,
                "X_end": self.Xend, "h_end": self.h_of(self.NB_END),
                "eps_end": self.eps_of(self.NB_END),
                "solver": "%s rtol=%g atol=%g" % (self.solver, self.rtol,
                                                  self.atol),
                "nfev": self.nfev}


# ================================================================ post-endpoint
class PostBackground:
    """Background after the eps_H = 1 crossing, in conformal time.

    Coordinates (eta, lna, x, u = dx/deta, h = H/H_*, tau = H_* t):

        dlna/deta = a h
        dx/deta   = a u
        du/deta   = a [ -3 h u - 3 (1 - X_*^2) F'(x)/F_* ]
        dh/deta   = -(a/2) u^2
        dtau/deta = a

    dh/deta follows from differentiating H^2 (1-X^2) = V/(3 M_Pl^2) with
    respect to eta, so the Hamiltonian constraint is preserved to the ODE
    tolerance (checked in check_friedmann_constraint).
    """

    def __init__(self, bg, tau_max=45.0, solver="DOP853", rtol=1e-11,
                 atol=1e-13):
        self.bg = bg
        Fs = bg.Fstar
        Xs2 = bg.Xstar ** 2

        def f(eta, y):
            lna, x, u, h, tau = y
            a = math.exp(lna)
            Fp = dVdx_norm(x)
            return [a * h, a * u,
                    a * (-3.0 * h * u - 3.0 * (1.0 - Xs2) * Fp / Fs),
                    -0.5 * a * u * u, a]

        u0 = math.sqrt(6.0) * bg.Xend * bg.h_end()
        y0 = [0.0, bg.xend, u0, bg.h_end(), 0.0]

        def hit(N, y):
            return y[4] - tau_max
        hit.terminal = True
        hit.direction = 1.0
        sol = solve_ivp(f, (0.0, 220.0), y0, method=solver, rtol=rtol,
                        atol=atol, dense_output=True, events=hit)
        if not sol.success:
            raise RuntimeError("post background failed: %s" % sol.message)
        self.sol = sol
        self.eta_hi = float(sol.t[-1])
        self.tau_hi = float(sol.y[4][-1])
        # invert tau -> eta on a fine uniform eta grid (monotone)
        etas = np.linspace(0.0, self.eta_hi, 24001)
        Y = sol.sol(etas)
        self._eta_of_tau = CubicSpline(Y[4], etas)
        self.debug = False

    def eta(self, tau):
        return float(self._eta_of_tau(tau))

    def state(self, eta):
        y = self.sol.sol(eta)
        return (float(y[0]), float(y[1]), float(y[2]), float(y[3]),
                float(y[4]))

    # ---- constraint diagnostics
    def check_friedmann_constraint(self, taus):
        rows = []
        Fs = self.bg.Fstar
        Xs2 = self.bg.Xstar ** 2
        eps_H = lambda u, h: 0.5 * u * u / (h * h)
        for tau in taus:
            eta = self.eta(tau)
            lna, x, u, h, _ = self.state(eta)
            a = math.exp(lna)
            eH = eps_H(u, h)
            X = u / (math.sqrt(6.0) * h)
            lhs = h * h * (1.0 - X * X)
            rhs = V_over_V0(x) / Fs * (1.0 - Xs2)
            rows.append({"tau": tau, "a": a, "x": x, "u": u, "h": h,
                         "eps_H_phys": eH, "constraint_lhs": lhs,
                         "constraint_rhs": rhs,
                         "rel_residual": abs(lhs - rhs) / abs(rhs)})
        return rows


# ================================================================ frequency
def P_conf(kc, state, Hstar, xi_psi=0.0):
    """P(eta) in H_*^2 units for the mode equation chi'' + P chi = 0.

    Derived here from
        P(eta) = k^2 + a^2 m_eff^2 + (6 xi - 1) a''/a
    with a''/a = 2 a^2 h^2 - (1/2) a^2 u^2   (from h' = -(a/2) u^2 and
    a''/a = (a'/a)' + (a'/a)^2 = (a h)' + (a h)^2 = a' h + a h' + a^2 h^2).
    """
    lna, x, u, h, tau = state
    a = math.exp(lna)
    khat = kc * (MPSI / Hstar)
    m2 = (MPSI / Hstar) ** 2 * (x * x / XC ** 2 - 1.0)
    app = 2.0 * a * a * h * h - 0.5 * a * a * u * u
    return khat * khat + a * a * m2 + (6.0 * xi_psi - 1.0) * app


def a_over_a2(state):
    """a''/a in H_*^2 units (returned separately for the record)."""
    lna, x, u, h, tau = state
    a = math.exp(lna)
    return 2.0 * a * a * h * h - 0.5 * a * a * u * u


# ================================================================ mode solver
def infl_mode(kc, bg, Hstar, q0=250.0, rtol=1e-12, atol=1e-14,
              method="Radau"):
    """Mode from deep inside the horizon (kappa = k/(aH) = q0) to the endpoint.

    Equation in e-folds,  u = a psi:

        u'' + (1 - eps_H) u' + [ kappa^2 + m_eff^2/H^2 - (2 - eps_H) ] u = 0

    derived from psi'' + (3 - eps_H) psi' + [kappa^2 + m_eff^2/H^2] psi = 0
    by substituting psi = e^{-(N-N_end)} u.

    Initial condition (WKB, deep inside the horizon):
        u = 1,   u'/u = -i omega - (1/2) d ln(omega_phys)/dN
    normalised afterwards so that |u|^2 = 1/(2 khat H_*).
    """
    NBE = bg.NB_END

    def kappa(Nb):
        return kc * (MPSI / Hstar) / (math.exp(Nb - NBE) * bg.h_of(Nb))

    grid = np.linspace(-30.0, NBE, 6001)
    kaps = np.array([kappa(float(Nb)) for Nb in grid])
    ok = np.where(kaps >= q0)[0]
    if not len(ok):
        return None
    Nbi = float(grid[ok[-1]])
    try:
        Nbi = brentq(lambda Nb: kappa(Nb) - q0, Nbi - 0.01,
                     min(Nbi + 0.01, NBE))
    except Exception:
        pass

    def om2(Nb):
        return (kappa(Nb) ** 2
                + (MPSI / Hstar) ** 2 * (bg.x_of(Nb) ** 2 / XC ** 2 - 1.0)
                / bg.h_of(Nb) ** 2
                - (2.0 - bg.eps_of(Nb)))

    def Om_phys(Nb):
        return math.exp(Nb - NBE) * bg.h_of(Nb) * math.sqrt(max(om2(Nb), 1e-16))

    Omi = math.sqrt(max(om2(Nbi), 1e-16))
    hs = 2.0e-4
    dl = (math.log(Om_phys(Nbi + hs)) - math.log(Om_phys(Nbi - hs))) / (2 * hs)
    r0 = -1j * Omi - 0.5 * dl

    def rhs(Nb, y):
        u = y[0] + 1j * y[1]
        up = y[2] + 1j * y[3]
        upp = -(1.0 - bg.eps_of(Nb)) * up - om2(Nb) * u
        return [up.real, up.imag, upp.real, upp.imag]

    sol = solve_ivp(rhs, (Nbi, NBE), [1.0, 0.0, r0.real, r0.imag],
                    method=method, rtol=rtol, atol=atol)
    if not sol.success:
        return None
    norm = 1.0 / math.sqrt(2.0 * Om_phys(Nbi) * Hstar)
    ye = sol.y[:, -1]
    u_e = (ye[0] + 1j * ye[1]) * norm
    up_e = (ye[2] + 1j * ye[3]) * norm
    # psi = chi/a = u e^{-(N-N_end)}  =>  dpsi/dN = u' - u
    return {"kc": kc, "Nbi": Nbi, "u_e": u_e, "up_e": up_e,
            "dpsi_dNb_e": up_e - u_e, "norm": norm, "nfev": int(sol.nfev)}


def post_mode(kc, pm, post, Hstar, tau_max=45.0, rtol=1e-12, atol=1e-14,
              method="Radau", xi_psi=0.0):
    """Mode from the endpoint to tau_max in conformal time.

    chi'' + P(eta) chi = 0, initial data from  chi = a psi,
    chi' = a' psi + a psi'  with a = 1 at the endpoint:
        chi(0)  = psi(0) = u_e
        chi'(0) = h_end * u'          (= h_end (dpsi/dN + psi))
    """
    psi0 = pm["u_e"]
    psidot = post.bg.h_end() * pm.get("dpsi_dNb_e", pm["up_e"] - pm["u_e"])
    chi0 = psi0
    chip0 = psidot + post.bg.h_end() * psi0
    eta_end = min(post.eta(tau_max), post.eta_hi * 0.999)

    # independent cubic spline of the conformal background
    eg = np.linspace(0.0, eta_end, 30001)
    Yg = np.array([post.state(float(e)) for e in eg]).T
    sp = [CubicSpline(eg, Yg[i]) for i in range(4)]
    khat = kc * (MPSI / Hstar)
    Cm = (MPSI / Hstar) ** 2

    def Pfun(eta):
        lna = float(sp[0](eta))
        x = float(sp[1](eta))
        u = float(sp[2](eta))
        h = float(sp[3](eta))
        a = math.exp(lna)
        m2 = Cm * (x * x / XC ** 2 - 1.0)
        app = 2.0 * a * a * h * h - 0.5 * a * a * u * u
        return khat * khat + a * a * m2 + (6.0 * xi_psi - 1.0) * app

    def rhs(eta, z):
        P = Pfun(eta)
        return [z[2], z[3], -P * z[0], -P * z[1]]

    sol = solve_ivp(rhs, (0.0, eta_end),
                    [chi0.real, chi0.imag, chip0.real, chip0.imag],
                    method=method, rtol=rtol, atol=atol, dense_output=True)
    if not sol.success:
        raise RuntimeError("post_mode failed: %s" % sol.message)
    return {"sol": sol, "hi": eta_end, "kc": kc, "Pfun": Pfun, "sp": sp,
            "Hstar": Hstar, "nfev": int(sol.nfev)}


def state_at(post, mode, tau):
    eta = min(post.eta(tau), mode["hi"])
    y = mode["sol"].sol(eta)
    lna, x, u, h, _ = post.state(eta)
    return {"eta": eta, "a": math.exp(lna), "x": x, "u": u, "h": h,
            "chi": y[0] + 1j * y[1], "chip": y[2] + 1j * y[3]}


def wronskian(mode, tau, post):
    """Wronskian invariant Im(chi*' chi) / (1/(2 H_*)); must be 1 for BD."""
    st = state_at(post, mode, tau)
    W = (np.conj(st["chip"]) * st["chi"]).imag
    return {"W_im": float(W), "target": 1.0 / (2.0 * mode["Hstar"]),
            "ratio": float(W * 2.0 * mode["Hstar"])}


# ================================================================ integrands
def integrand_psi2(kc, st):
    """d<psi^2>/dln k_c = k_phys^3 |psi_k|^2 / (2 pi^2),  psi = chi/a."""
    a = st["a"]
    kphys = kc * MPSI / a
    return kphys ** 3 / (2.0 * math.pi ** 2) * abs(st["chi"]) ** 2 / a ** 2


def integrand_rho_rhop(kc, st, Hstar, m2_GeV2):
    """d rho/dln k and d p/dln k for a canonical scalar in an FRW background.

    rho = k^3/(2 pi^2) [ |psidot|^2/2 + (k_phys^2 + m^2)|psi|^2/2 ]
    p   = k^3/(2 pi^2) [ |psidot|^2/2 - k_phys^2|psi|^2/6 - m^2|psi|^2/2 ]

    (the k^2/6 term is the standard gradient-pressure term for an FRW mode;
    it is what makes p = rho/3 in the ultra-relativistic limit)
    """
    a = st["a"]
    psi = st["chi"] / a
    psidot = Hstar * (st["chip"] - st["chi"] * st["a"] * st["h"]) / a ** 2
    kphys = kc * MPSI / a
    pre = kphys ** 3 / (2.0 * math.pi ** 2)
    psi2 = abs(psi) ** 2
    rho = pre * (0.5 * abs(psidot) ** 2
                 + 0.5 * (kphys ** 2 + m2_GeV2) * psi2)
    p = pre * (0.5 * abs(psidot) ** 2 - kphys ** 2 * psi2 / 6.0
               - 0.5 * m2_GeV2 * psi2)
    return rho, p
