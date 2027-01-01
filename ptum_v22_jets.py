#!/usr/bin/env python3
"""Truncated power-series ("jet") arithmetic to order 4.

v2.2 needs the adiabatic frequency to order 4, which requires four time derivatives of the
background. Finite differences over the output grid are the accuracy bottleneck that stopped
v2.1 at order 2, so the derivatives here come from a quintic spline of the recorded trajectory
and the *algebra* is done in a Taylor algebra, not by differencing.

A jet is the tuple ``(f, f', f'', f''', f'''')`` at one time.
"""
from __future__ import annotations

import math


class Jet:
    __slots__ = ("c",)

    def __init__(self, c):
        c = tuple(float(x) for x in c)
        if len(c) < 5:
            c = c + (0.0,) * (5 - len(c))
        self.c = c

    # ---- constructors ---------------------------------------------------
    @staticmethod
    def const(x: float) -> "Jet":
        return Jet((x, 0.0, 0.0, 0.0, 0.0))

    @staticmethod
    def var(x: float) -> "Jet":
        """The variable itself: value x, first derivative 1."""
        return Jet((x, 1.0, 0.0, 0.0, 0.0))

    # ---- accessors ------------------------------------------------------
    @property
    def v(self) -> float:
        return self.c[0]

    def deriv(self) -> "Jet":
        return Jet((self.c[1], self.c[2], self.c[3], self.c[4], 0.0))

    # ---- arithmetic -----------------------------------------------------
    def __add__(self, o):
        o = o if isinstance(o, Jet) else Jet.const(o)
        return Jet(tuple(a + b for a, b in zip(self.c, o.c)))

    __radd__ = __add__

    def __neg__(self):
        return Jet(tuple(-a for a in self.c))

    def __sub__(self, o):
        return self + (-(o if isinstance(o, Jet) else Jet.const(o)))

    def __rsub__(self, o):
        return (o if isinstance(o, Jet) else Jet.const(o)) + (-self)

    def __mul__(self, o):
        o = o if isinstance(o, Jet) else Jet.const(o)
        a, b = self.c, o.c
        out = [0.0] * 5
        for n in range(5):
            out[n] = sum(a[i] * b[n - i] for i in range(n + 1))
        return Jet(out)

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = o if isinstance(o, Jet) else Jet.const(o)
        return self * o.inverse()

    def __rtruediv__(self, o):
        return (o if isinstance(o, Jet) else Jet.const(o)) * self.inverse()

    def inverse(self) -> "Jet":
        if self.c[0] == 0.0:
            raise ZeroDivisionError("jet inverse of zero")
        b0 = 1.0 / self.c[0]
        a = self.c
        # b_{n} = -b0 * sum_{i=1..n} a_i b_{n-i}
        b = [b0]
        for n in range(1, 5):
            b.append(-b0 * sum(a[i] * b[n - i] for i in range(1, n + 1)))
        return Jet(tuple(b))

    def sqrt(self) -> "Jet":
        f0 = self.c[0]
        if f0 <= 0.0:
            raise ValueError(f"jet sqrt of non-positive value {f0!r}")
        out = [math.sqrt(f0)]
        # u = (f - f0)/f0 ; sqrt = sqrt(f0) * sum_k C(1/2,k) u^k
        u = (self - f0) / f0
        binom = [1.0]
        for k in range(1, 5):
            binom.append(binom[-1] * (0.5 - (k - 1)) / k)
        acc = Jet.const(0.0)
        up = Jet.const(1.0)
        for k in range(5):
            acc = acc + up * binom[k]
            up = up * u
        return acc * math.sqrt(f0)

    def pow2(self) -> "Jet":
        return self * self

    def __pow__(self, n):
        if not isinstance(n, int) or n < 0:
            raise TypeError("jet powers are non-negative integers only")
        out = Jet.const(1.0)
        for _ in range(n):
            out = out * self
        return out

    def __repr__(self) -> str:  # pragma: no cover - debug aid
        return f"Jet({', '.join(f'{x:.6g}' for x in self.c)})"


def jet_from_derivatives(values) -> Jet:
    return Jet(values)


def spline_jets(t_eval, t_nodes, values, degree: int = 5) -> list[Jet]:
    """Quintic-spline jets of a sampled smooth function at ``t_eval``."""
    from scipy.interpolate import make_interp_spline

    spl = make_interp_spline(t_nodes, values, k=degree)
    derivs = [spl.derivative(n)(t_eval) for n in range(5)]
    return [Jet(tuple(float(d[i]) for d in derivs)) for i in range(len(t_eval))]
