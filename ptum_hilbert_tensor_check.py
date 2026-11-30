"""Minisuperspace check of the gauge and Higgs parts of main.tex Eq. (sm_hilbert_tensor).

SCOPE: diagonal metric diag(-p0,g1,g2,g3), homogeneous abelian field B_1(t) and a real
scalar h(t) (H=(0,h/sqrt2)), diagonal components only. Compares
T^{ab} = (2/sqrt(-g)) d(sqrt(-g) L)/d g_{ab} with the closed formula of the manuscript.
It does NOT check fermions, the spin connection, non-abelian terms or off-diagonal parts.
"""
import sympy as sp

p0, g1, g2, g3 = sp.symbols("p0 g1 g2 g3", positive=True)
hd, Ad, V = sp.symbols("hd Ad V", real=True)


def mismatches(c=sp.Rational(1, 4)):
    """Return diagonal differences (variational - formula); c = coefficient of the -c g B^2 term."""
    G = sp.diag(-p0, g1, g2, g3)
    Gi = G.inv()
    sqrtg = sp.sqrt(p0 * g1 * g2 * g3)
    B = sp.zeros(4, 4)
    B[0, 1], B[1, 0] = Ad, -Ad
    Bup = Gi * B * Gi
    B2 = sum(B[i, j] * Bup[i, j] for i in range(4) for j in range(4))
    dphi = sp.Matrix([hd, 0, 0, 0])
    dup = Gi * dphi
    ds2 = (dphi.T * dup)[0]
    L = -sp.Rational(1, 4) * B2 - sp.Rational(1, 2) * ds2 - V
    T_formula = (Bup * (Gi * B).T - c * Gi * B2) + (dup * dup.T - Gi * (ds2 / 2 + V))
    out = []
    for i, (var, sgn) in enumerate([(p0, -1), (g1, 1), (g2, 1), (g3, 1)]):
        t_var = sgn * 2 / sqrtg * sp.diff(sqrtg * L, var)
        out.append(sp.simplify(t_var - T_formula[i, i]))
    return out


def main():
    res = mismatches()
    print("mismatches:", res)
    assert all(r == 0 for r in res)
    bad = mismatches(sp.Rational(1, 2))
    print("negative control (c=1/2):", bad)
    assert any(r != 0 for r in bad)
    print("OK")


if __name__ == "__main__":
    main()
