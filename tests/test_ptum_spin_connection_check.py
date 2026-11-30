"""Symbolic check of the spinor-derivative sign in Eq. (sm_spinor_derivative).

Convention: {gamma^a,gamma^b}=-2 eta^{ab}, eta=diag(-1,1,1,1), gamma^{ab}=[gamma^a,gamma^b]/2,
omega_{mu ab}=eta_{ac} e^c_nu nabla_mu e_b^nu. Scope: diagonal vierbein diag(A,B,C,D)(t,x) only.
"""
import pytest

sp = pytest.importorskip("sympy")


def test_minus_quarter_is_the_covariantly_constant_sign():
    t, x, y, z = sp.symbols('t x y z', real=True)
    X = [t, x, y, z]
    h = [sp.Function(n)(t, x) for n in 'ABCD']
    eta = [-1, 1, 1, 1]
    gm = sp.diag(-h[0]**2, h[1]**2, h[2]**2, h[3]**2)
    gi = gm.inv()
    Einv = [[(1/h[a] if a == n else 0) for n in range(4)] for a in range(4)]

    def Gm(l, m, n):
        return sum(gi[l, s] * (sp.diff(gm[s, n], X[m]) + sp.diff(gm[s, m], X[n]) - sp.diff(gm[m, n], X[s])) for s in range(4)) / 2

    G = [[[sp.simplify(Gm(l, m, n)) for n in range(4)] for m in range(4)] for l in range(4)]
    s1 = sp.Matrix([[0, 1], [1, 0]])
    s2 = sp.Matrix([[0, -sp.I], [sp.I, 0]])
    s3 = sp.Matrix([[1, 0], [0, -1]])
    I2 = sp.eye(2)
    Z = sp.zeros(2)

    def blk(s):
        return sp.Matrix(sp.BlockMatrix([[Z, s], [-s, Z]]))

    gam = [sp.diag(I2, -I2), blk(s1), blk(s2), blk(s3)]
    for a in range(4):
        for b in range(4):
            assert (gam[a] * gam[b] + gam[b] * gam[a] - (-2 * eta[a] * (a == b)) * sp.eye(4)) == sp.zeros(4)
    gab = [[(gam[a] * gam[b] - gam[b] * gam[a]) / 2 for b in range(4)] for a in range(4)]

    def om(mu, a, b):
        s = 0
        for n in range(4):
            if a != n:
                continue
            s += h[a] * (sp.diff(Einv[b][n], X[mu]) + sum(G[n][mu][l] * Einv[b][l] for l in range(4)))
        return s

    OM = [[[eta[a] * om(mu, a, b) for b in range(4)] for a in range(4)] for mu in range(4)]
    assert all(sp.simplify(OM[mu][a][b] + OM[mu][b][a]) == 0 for mu in range(4) for a in range(4) for b in range(4))
    gc = [sum((Einv[a][n] * gam[a] for a in range(4)), sp.zeros(4)) for n in range(4)]

    def violations(sign):
        bad = 0
        for mu in range(4):
            Om = sp.zeros(4)
            for a in range(4):
                for b in range(4):
                    Om += sp.Rational(1, 4) * sign * OM[mu][a][b] * gab[a][b]
            for n in range(4):
                r = gc[n].diff(X[mu]) + sum((G[n][mu][l] * gc[l] for l in range(4)), sp.zeros(4)) + Om * gc[n] - gc[n] * Om
                if r.applyfunc(sp.simplify) != sp.zeros(4):
                    bad += 1
        return bad

    assert violations(-1) == 0
    assert violations(+1) > 0
