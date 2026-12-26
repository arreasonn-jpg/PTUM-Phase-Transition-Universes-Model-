#!/usr/bin/env python3
"""v2.3 Taylor algebra — corrected Leibniz product.

**Why this module exists.** ``ptum_v22_jets.Jet.__mul__`` multiplies the *derivative vectors* of two
jets with a plain Cauchy convolution::

    out[n] = sum(a[i] * b[n-i] for i in range(n+1))

That is the product rule for *Taylor coefficients*, not for derivatives. The correct Leibniz rule is

    (fg)^{(n)} = sum_{i=0..n} C(n,i) f^{(i)} g^{(n-i)} .

The defect is invisible at first order (C(1,0) = C(1,1) = 1) and at the level of the value, so the
closed-form order-0/order-2 quantities of v2.2 — which never used the jet algebra — are unaffected.
It is *not* invisible at order >= 2::

    >>> f = Jet((1,1,0,0,0)); g = Jet((1,3,4,0,0)); (f*g).c[2]
    v2.2 gives 7.0 where the true value is 10.0.

Consequences, quantified in `validation/v2.3_hadamard_asymptotic_observable/`:
any v2.2 number that came from a jet of adiabatic order >= 4 is affected (`reference_w4`,
`reference_w4_final`, and therefore E1's order-4 envelope, `a3n_order4`, and the order-4 column of
the rho ladder). Those numbers are re-derived here.

This module does the arithmetic in Taylor-coefficient space, where the Cauchy convolution *is* the
correct product, and exposes the same public interface as v2.2 (``c`` = derivatives, ``.v``,
``deriv``, ``sqrt``, ``inverse``, ``__pow__``) so the two are drop-in interchangeable for testing.

``ptum_v22_jets.py`` is deliberately left untouched: the v2.2 evidence package must remain
reproducible byte for byte, and a silent change to the tool it was produced with would destroy the
audit trail. The defect is disclosed instead.
"""
from __future__ import annotations

import math

import numpy as np

ORDER = 4  # jets carry derivatives up to order 4


def _to_taylor(c) -> list[float]:
    return [c[i] / math.factorial(i) for i in range(ORDER + 1)]


def _to_derivatives(t) -> tuple[float, ...]:
    return tuple(t[i] * math.factorial(i) for i in range(ORDER + 1))


class Jet:
    """Truncated jet of a smooth function: ``c = (f, f', f'', f''', f'''')`` at one point."""

    __slots__ = ("c",)

    def __init__(self, c):
        c = tuple(float(x) for x in c)
        if len(c) < ORDER + 1:
            c = c + (0.0,) * (ORDER + 1 - len(c))
        self.c = c

    # ---- constructors ---------------------------------------------------
    @staticmethod
    def const(x: float) -> "Jet":
        return Jet((x, 0.0, 0.0, 0.0, 0.0))

    @staticmethod
    def var(x: float) -> "Jet":
        return Jet((x, 1.0, 0.0, 0.0, 0.0))

    # ---- accessors ------------------------------------------------------
    @property
    def v(self) -> float:
        return self.c[0]

    def deriv(self) -> "Jet":
        """d/dz: shift the derivative vector."""
        return Jet((self.c[1], self.c[2], self.c[3], self.c[4], 0.0))

    # ---- arithmetic (Taylor space) --------------------------------------
    @staticmethod
    def _mul_taylor(a, b):
        out = [0.0] * (ORDER + 1)
        for n in range(ORDER + 1):
            out[n] = sum(a[i] * b[n - i] for i in range(n + 1))
        return out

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
        return Jet(_to_derivatives(self._mul_taylor(_to_taylor(self.c), _to_taylor(o.c))))

    __rmul__ = __mul__

    def inverse(self) -> "Jet":
        """1/f, in Taylor space: b_0 = 1/a_0, b_n = -b_0 sum_{i=1..n} a_i b_{n-i}."""
        if self.c[0] == 0.0:
            raise ZeroDivisionError("jet inverse of zero")
        a = _to_taylor(self.c)
        b = [1.0 / a[0]]
        for n in range(1, ORDER + 1):
            b.append(-b[0] * sum(a[i] * b[n - i] for i in range(1, n + 1)))
        return Jet(_to_derivatives(b))

    def __truediv__(self, o):
        o = o if isinstance(o, Jet) else Jet.const(o)
        return self * o.inverse()

    def __rtruediv__(self, o):
        return (o if isinstance(o, Jet) else Jet.const(o)) * self.inverse()

    def sqrt(self) -> "Jet":
        f0 = self.c[0]
        if f0 <= 0.0:
            raise ValueError(f"jet sqrt of non-positive value {f0!r}")
        u = (self - f0) / f0           # Taylor-safe: (f - f0)/f0 has zero constant term
        ut = _to_taylor(u.c)
        binom = [1.0]
        for k in range(1, ORDER + 1):
            binom.append(binom[-1] * (0.5 - (k - 1)) / k)
        acc = [0.0] * (ORDER + 1)
        up = [1.0] + [0.0] * ORDER
        for k in range(ORDER + 1):
            acc = [acc[i] + binom[k] * up[i] for i in range(ORDER + 1)]
            up = self._mul_taylor(up, ut)
        return Jet(_to_derivatives([x * math.sqrt(f0) for x in acc]))

    def pow2(self) -> "Jet":
        return self * self

    def __pow__(self, n):
        if not isinstance(n, int) or n < 0:
            raise TypeError("jet powers are non-negative integers only")
        out = Jet.const(1.0)
        for _ in range(n):
            out = out * self
        return out

    def __repr__(self):  # pragma: no cover - debug aid
        return f"Jet({', '.join(f'{x:.6g}' for x in self.c)})"


def jet_from_derivatives(values) -> Jet:
    return Jet(values)


def spline_jets(t_eval, t_nodes, values, degree: int = 5) -> list[Jet]:
    """Quintic-spline jets (true derivatives, from ``spl.derivative(n)``) of a sampled function."""
    from scipy.interpolate import make_interp_spline

    spl = make_interp_spline(t_nodes, values, k=degree)
    derivs = [spl.derivative(n)(t_eval) for n in range(ORDER + 1)]
    return [Jet(tuple(float(d[i]) for d in derivs)) for i in range(len(t_eval))]


# --------------------------------------------------------------------------- #
# self-test: analytic derivatives of a product, a quotient and a square root
# --------------------------------------------------------------------------- #
def self_test() -> dict:
    """Compare jet algebra against closed-form derivatives of polynomial compositions."""
    z = 0.37
    # f = 1 + z + z^2, g = 2 - 3z + 0.5 z^2  (evaluated at z as a Taylor expansion around 0.37)
    f = Jet((1 + z + z**2, 1 + 2 * z, 2.0, 0.0, 0.0))
    g = Jet((2 - 3 * z + 0.5 * z**2, -3 + z, 1.0, 0.0, 0.0))
    fg = f * g
    # (fg)'' = f''g + 2f'g' + fg''
    want2 = 2.0 * g.c[0] + 2.0 * f.c[1] * g.c[1] + f.c[0] * g.c[2]
    want3 = 3.0 * f.c[1] * g.c[2] + 3.0 * f.c[2] * g.c[1] + f.c[0] * g.c[3]
    quot = f / g
    # (f/g)'' = f''/g - 2 f'g'/g^2 - f g''/g^2 + 2 f g'^2/g^3
    q2 = (f.c[2] / g.c[0] - 2 * f.c[1] * g.c[1] / g.c[0] ** 2 - f.c[0] * g.c[2] / g.c[0] ** 2
          + 2 * f.c[0] * g.c[1] ** 2 / g.c[0] ** 3)
    # sqrt of f^2 must return f
    root = (f * f).sqrt()
    return {"product_d2": (fg.c[2], want2), "product_d3": (fg.c[3], want3),
            "quotient_d2": (quot.c[2], q2),
            "sqrt_d2": (root.c[2], f.c[2]),
            "max_abs_error": max(abs(fg.c[2] - want2), abs(fg.c[3] - want3),
                                 abs(quot.c[2] - q2), abs(root.c[2] - f.c[2]))}


if __name__ == "__main__":
    import json

    print(json.dumps(self_test(), indent=1))
    # and the defect of the v2.2 algebra, for the record
    import ptum_v22_jets as old

    f_old = old.Jet((1.0, 1.0, 0.0, 0.0, 0.0))
    g_old = old.Jet((1.0, 3.0, 4.0, 0.0, 0.0))
    print("v2.2 (fg)'' =", (f_old * g_old).c[2], "v2.3 (fg)'' =",
          (Jet((1.0, 1.0, 0.0, 0.0, 0.0)) * Jet((1.0, 3.0, 4.0, 0.0, 0.0))).c[2],
          "analytic = 10.0")
