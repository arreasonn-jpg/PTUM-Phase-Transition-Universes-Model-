#!/usr/bin/env python3
"""v2.4 shared library — package I/O, truncated series, high-order adiabatic recursion, symbols.

Nothing here modifies the v2.1/v2.2/v2.3 code or evidence; those modules are imported and used as
they stand. What is new:

``Series``                    truncated Taylor series in ordinary Taylor coefficients (the
                              representation in which the product is a plain convolution), in float or
                              in arbitrary precision;
``adiabatic_series``          the Riccati recursion ``W^2 = Omega^2 - W''/(2W) + (3/4)(W'/W)^2``
                              iterated *as a series*, so no numerical differentiation is needed and
                              high adiabatic orders become accessible;
``derivative_orders_needed``  the derivative order of ``Omega`` that each ``W_n`` needs, derived
                              symbolically (sympy). This is what limits the trustworthy adiabatic
                              order on a background known through four derivatives;
``de_sitter_omega_sq``        the analytic de Sitter model, whose derivatives are exact to any order.

Independence classes are those of v2.1-v2.3: IN, INDEPENDENT_FORMULA, INDEPENDENT_IMPL,
INDEPENDENT_ANALYTIC, SAME_IMPL, BOOKKEEPING.
"""
from __future__ import annotations

import math
from pathlib import Path

import ptum_v2_common as C

ROOT = Path("validation/v2.4_hadamard_taylor_certification")
RAW = ROOT / "raw"

BOUNDARIES = {
    "gate5": "NOT MET", "stage5": "CLOSED", "gate6": "NOT MET", "gate8": "OPEN",
    "pr36": "OPEN", "pr36_merged": False, "pr37": "DRAFT",
    "g6_relic_prediction": "NOT_AVAILABLE", "g8_physical_relic_chain": "OPEN",
    "maturity_percent": 87.5, "maturity_status": "HOLD", "maturity_delta": 0.0,
}


def package_write(name: str, payload: dict) -> str:
    ROOT.mkdir(parents=True, exist_ok=True)
    return C.write_json(ROOT / name, payload)


def raw_write(name: str, payload: dict) -> str:
    RAW.mkdir(parents=True, exist_ok=True)
    return C.write_json(RAW / name, payload)


def write_text(name: str, text: str) -> str:
    ROOT.mkdir(parents=True, exist_ok=True)
    path = ROOT / name
    path.write_text(text, encoding="utf-8")
    return C.sha256_file(path)


def rel(a, b) -> float:
    if b == 0.0:
        return float("inf")
    return abs(a / b - 1.0)


# --------------------------------------------------------------------------- #
# truncated Taylor series
# --------------------------------------------------------------------------- #
class Series:
    """Truncated Taylor series ``sum_{n<N} c[n] x^n``.

    The coefficients are *ordinary Taylor coefficients*: ``c[n] = f^{(n)}(0)/n!``. In this
    representation the product of two series is a plain Cauchy convolution, which is exactly the
    operation the v2.2 jet type applied to *derivative* vectors. Keeping the distinction explicit
    here is what makes the blast-radius analysis of §1 unambiguous.
    """

    __slots__ = ("c", "n", "zero", "one")

    def __init__(self, c, zero=0.0, one=1.0):
        self.c = list(c)
        self.n = len(self.c)
        self.zero, self.one = zero, one

    @classmethod
    def const(cls, x, n: int, zero=0.0, one=1.0) -> "Series":
        s = cls([zero] * n, zero, one)
        s.c[0] = x
        return s

    @classmethod
    def linear(cls, a, b, n: int, zero=0.0, one=1.0) -> "Series":
        """``a + b x``."""
        s = cls([zero] * n, zero, one)
        s.c[0], s.c[1] = a, b
        return s

    def copy(self) -> "Series":
        return Series(list(self.c), self.zero, self.one)

    # ---- algebra --------------------------------------------------------
    def _as(self, o) -> "Series":
        return o if isinstance(o, Series) else Series.const(o, self.n, self.zero, self.one)

    def __add__(self, o):
        o = self._as(o)
        return Series([a + b for a, b in zip(self.c, o.c)], self.zero, self.one)

    __radd__ = __add__

    def __neg__(self):
        return Series([-a for a in self.c], self.zero, self.one)

    def __sub__(self, o):
        return self + (-self._as(o))

    def __rsub__(self, o):
        return self._as(o) + (-self)

    def __mul__(self, o):
        o = self._as(o)
        out = [self.zero] * self.n
        for i, a in enumerate(self.c):
            if a == self.zero:
                continue
            for j in range(self.n - i):
                out[i + j] = out[i + j] + a * o.c[j]
        return Series(out, self.zero, self.one)

    __rmul__ = __mul__

    def scale(self, x) -> "Series":
        return Series([a * x for a in self.c], self.zero, self.one)

    def reciprocal(self) -> "Series":
        b0 = self.one / self.c[0]
        b = [b0]
        for m in range(1, self.n):
            acc = self.zero
            for i in range(1, m + 1):
                acc = acc + self.c[i] * b[m - i]
            b.append(-b0 * acc)
        return Series(b, self.zero, self.one)

    def __truediv__(self, o):
        return self * self._as(o).reciprocal()

    def sqrt(self) -> "Series":
        r0 = math.sqrt(self.c[0]) if isinstance(self.c[0], float) else self.c[0] ** 0.5
        u = (self * (self.one / (r0 * r0))) - self.one            # zero constant term
        acc = Series.const(self.one, self.n, self.zero, self.one)
        out = Series.const(r0, self.n, self.zero, self.one)
        uk = Series.const(self.one, self.n, self.zero, self.one)
        binom = 1.0
        for k in range(1, self.n):
            uk = uk * u
            binom = binom * (0.5 - (k - 1)) / k
            out = out + uk.scale(r0 * binom)
        del acc
        return out

    def deriv(self) -> "Series":
        """d/dx in Taylor-coefficient space: ``(f')_n = (n+1) f_{n+1}``."""
        out = [self.one * ((n + 1) * self.c[n + 1]) for n in range(self.n - 1)] + [self.zero]
        return Series(out, self.zero, self.one)

    def value(self):
        return self.c[0]


def exp_neg_2s(n: int, zero=0.0, one=1.0) -> Series:
    """``exp(-2 s)`` as a series to ``n`` terms."""
    s = Series([zero] * n, zero, one)
    for i in range(n):
        s.c[i] = (one * ((-2) ** i)) / math.factorial(i)
    return s


def de_sitter_omega_sq(k_over_a: float, m: float, n: int, zero=0.0, one=1.0) -> Series:
    """``Omega^2(s) = (k/a)^2 e^{-2s} + m^2`` with ``a = e^{s}`` (so ``H = 1``): exact derivatives."""
    return exp_neg_2s(n, zero, one).scale(k_over_a ** 2) + Series.const(m ** 2, n, zero, one)


def adiabatic_series(omega_sq: Series, n_orders: int) -> list:
    """``[W_0, W_2, ..., W_{2 n_orders}]`` by iterating ``W^2 = Omega^2 - W''/(2W) + (3/4)(W'/W)^2``
    in the series representation (no numerical differentiation)."""
    w = omega_sq.sqrt()
    out = [w]
    for _ in range(n_orders):
        w1 = w.deriv()
        inv = w.reciprocal()
        rhs = omega_sq - w1.deriv() * inv.scale(0.5) + (w1 * w1).scale(0.75) * (inv * inv)
        if rhs.c[0] <= 0.0:
            # the asymptotic series has no real solution here: the radicand of W_{n} goes negative.
            # This is a property of the expansion at low k (it also stops the v2.3 jet recursion),
            # not a numerical failure; the remaining orders are reported as unavailable.
            out.append(None)
            break
        w = rhs.sqrt()
        out.append(w)
    return out


# --------------------------------------------------------------------------- #
# symbolic structure: which derivative orders does W_n need?
# --------------------------------------------------------------------------- #
def derivative_orders_needed(max_half_order: int = 4) -> dict:
    """``{2n: {"max_derivative_used": m, ...}}`` for ``W_0 .. W_{2 max_half_order}``.

    Derived symbolically with sympy, treating ``Omega`` as an arbitrary smooth function, so the
    answer is structural and independent of any background. It is what decides the highest
    trustworthy adiabatic order when the background is known through four derivatives.
    """
    import sympy as sp

    t = sp.Symbol("t", real=True)
    Om = sp.Function("Omega")
    subs = {}
    for m in range(0, 2 * max_half_order + 2):
        subs[sp.Derivative(Om(t), (t, m))] = sp.Symbol(f"d{m}", real=True)
    subs[Om(t)] = sp.Symbol("d0", real=True)
    w = Om(t)
    out = {}
    for n in range(0, max_half_order + 1):
        expr = sp.expand(w.xreplace(subs) if hasattr(w, "xreplace") else w)
        used = sorted({int(str(a)[1:]) for a in expr.free_symbols
                       if str(a).startswith("d") and str(a)[1:].isdigit()})
        out[2 * n] = {"max_derivative_used": max(used) if used else 0, "derivatives_used": used,
                      "expression_size": int(sp.count_ops(expr))}
        w1 = sp.diff(w, t)
        rhs = Om(t) ** 2 - sp.diff(w, t, 2) / (2 * w) + sp.Rational(3, 4) * (w1 / w) ** 2
        w = sp.sqrt(rhs)
    return out


def mp_series(coefficients, mp) -> Series:
    """A ``Series`` whose coefficients are ``mpmath`` numbers."""
    return Series([mp(str(x)) for x in coefficients], mp.mpf(0), mp.mpf(1))
