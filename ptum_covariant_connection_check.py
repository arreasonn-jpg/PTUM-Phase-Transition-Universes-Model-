"""Numerical checks of the Sec. 3.5.3 conventions (numpy only).

1. Clifford algebra {g^a, g^b} = -2 eta^{ab}.
2. Torsion-free spin connection of Eq. (sm_spinor_derivative),
   omega_{mu ab} = eta_ac e^c_nu nabla_mu e_b^nu,
   Omega_mu = -1/4 omega_{mu ab} gamma^{ab}. Tested through the
   covariant constancy of gamma^nu for random non-diagonal
   vierbeins at a point (first derivatives are arbitrary there).
3. Non-abelian field strength: [D_mu, D_nu] = -i g F^I t^I for
   D = d - i g W^I t^I, F^I = dW - dW + g f^{IJK} W^J W^K.

Not covered: the fermion action itself, its stress tensor, the
Higgs-B coupling, curvature (second derivatives), quantum effects.
"""
import numpy as np

ETA = np.diag([-1.0, 1.0, 1.0, 1.0])


def pauli():
    return [
        np.array([[0, 1], [1, 0]], dtype=complex),
        np.array([[0, -1j], [1j, 0]]),
        np.array([[1, 0], [0, -1]], dtype=complex),
    ]


def gamma_matrices():
    i2 = np.eye(2)
    z2 = np.zeros((2, 2))
    g0 = np.block([[i2, z2], [z2, -i2]]).astype(complex)
    return [g0] + [np.block([[z2, s], [-s, z2]]) for s in pauli()]


def clifford_residual():
    gam = gamma_matrices()
    worst = 0.0
    for a in range(4):
        for b in range(4):
            ac = gam[a] @ gam[b] + gam[b] @ gam[a]
            d = ac + 2.0 * ETA[a, b] * np.eye(4)
            worst = max(worst, float(np.abs(d).max()))
    return worst


def spin_connection_trial(rng):
    gam = gamma_matrices()
    g0 = gam[0]
    gab = np.array([[0.5 * (gam[a] @ gam[b] - gam[b] @ gam[a])
                     for b in range(4)] for a in range(4)])
    e0 = np.eye(4) + 0.3 * rng.standard_normal((4, 4))
    de = 0.3 * rng.standard_normal((4, 4, 4))
    ei = np.linalg.inv(e0)
    dei = np.array([-ei @ de[m] @ ei for m in range(4)])
    g = e0.T @ ETA @ e0
    dg = np.array([de[m].T @ ETA @ e0 + e0.T @ ETA @ de[m]
                   for m in range(4)])
    gi = np.linalg.inv(g)
    chr_ = np.zeros((4, 4, 4))
    for n in range(4):
        for m in range(4):
            for k in range(4):
                s = 0.0
                for r in range(4):
                    s += gi[n, r] * (dg[m, r, k] + dg[k, r, m]
                                     - dg[r, m, k])
                chr_[n, m, k] = 0.5 * s
    nab = np.zeros((4, 4, 4))
    for m in range(4):
        for n in range(4):
            for b in range(4):
                nab[m, n, b] = dei[m, n, b] + sum(
                    chr_[n, m, k] * ei[k, b] for k in range(4))
    om = np.einsum("ac,cn,mnb->mab", ETA, e0, nab)
    asym = float(np.abs(om + om.transpose(0, 2, 1)).max())
    gv = [sum(ei[n, a] * gam[a] for a in range(4))
          for n in range(4)]
    dgv = [[sum(dei[m, n, a] * gam[a] for a in range(4))
            for n in range(4)] for m in range(4)]
    lam = np.einsum("mab,abij->mij", om, gab)
    res = {}
    for name, sgn in (("minus", -0.25), ("plus", 0.25)):
        worst = 0.0
        for m in range(4):
            omg = sgn * lam[m]
            for n in range(4):
                r = dgv[m][n] + omg @ gv[n] - gv[n] @ omg
                for k in range(4):
                    r = r + chr_[n, m, k] * gv[k]
                worst = max(worst, float(np.abs(r).max()))
        res[name] = worst
    herm = 0.0
    for m in range(4):
        omg = -0.25 * lam[m]
        h = omg.conj().T @ g0 + g0 @ omg
        herm = max(herm, float(np.abs(h).max()))
    scale = max(float(np.abs(dgv[m][n]).max())
                for m in range(4) for n in range(4))
    return asym, res["minus"], res["plus"], herm, scale


def run_spin_connection(n_trials=20, seed=12345):
    rng = np.random.default_rng(seed)
    rows = np.array([spin_connection_trial(rng)
                     for _ in range(n_trials)])
    return {
        "asym_max": float(rows[:, 0].max()),
        "minus_max": float(rows[:, 1].max()),
        "plus_min": float(rows[:, 2].min()),
        "herm_max": float(rows[:, 3].max()),
        "scale_min": float(rows[:, 4].min()),
    }


def su2_generators():
    return [0.5 * s for s in pauli()]


def gell_mann_generators():
    lm = np.zeros((8, 3, 3), dtype=complex)
    lm[0][0, 1] = lm[0][1, 0] = 1
    lm[1][0, 1] = -1j
    lm[1][1, 0] = 1j
    lm[2][0, 0] = 1
    lm[2][1, 1] = -1
    lm[3][0, 2] = lm[3][2, 0] = 1
    lm[4][0, 2] = -1j
    lm[4][2, 0] = 1j
    lm[5][1, 2] = lm[5][2, 1] = 1
    lm[6][1, 2] = -1j
    lm[6][2, 1] = 1j
    lm[7] = np.diag([1.0, 1.0, -2.0]) / np.sqrt(3.0)
    return [0.5 * m for m in lm]


def structure_constants(t):
    n = len(t)
    f = np.zeros((n, n, n))
    for a in range(n):
        for b in range(n):
            com = t[a] @ t[b] - t[b] @ t[a]
            for c in range(n):
                f[a, b, c] = float((-2j * np.trace(com @ t[c])).real)
    return f


def field_strength_residual(t, f, g, sign, seed=7):
    rng = np.random.default_rng(seed)
    n = len(t)
    w = rng.standard_normal((4, n))
    dw = rng.standard_normal((4, 4, n))
    worst = 0.0
    for m in range(4):
        for nu in range(4):
            wm = np.einsum("a,aij->ij", w[m], t)
            wn = np.einsum("a,aij->ij", w[nu], t)
            dd = np.einsum("a,aij->ij", dw[m, nu] - dw[nu, m], t)
            comm = (-1j * g * dd
                    + (-1j * g) ** 2 * (wm @ wn - wn @ wm))
            fa = (dw[m, nu] - dw[nu, m]
                  + sign * g * np.einsum("abc,b,c->a", f, w[m], w[nu]))
            rhs = -1j * g * np.einsum("a,aij->ij", fa, t)
            worst = max(worst, float(np.abs(comm - rhs).max()))
    return worst


def main():
    print("clifford residual %.3e" % clifford_residual())
    r = run_spin_connection()
    print("omega antisym max     %.3e" % r["asym_max"])
    print("postulate -1/4 max    %.3e" % r["minus_max"])
    print("postulate +1/4 min    %.3e" % r["plus_min"])
    print("psibar-psi inv max    %.3e" % r["herm_max"])
    print("scale d(gamma) min    %.3e" % r["scale_min"])
    for name, t in (("SU2", su2_generators()),
                    ("SU3", gell_mann_generators())):
        f = structure_constants(t)
        for sgn in (1.0, -1.0):
            res = field_strength_residual(t, f, 0.65, sgn)
            print("%s F sign %+.0f residual %.3e" % (name, sgn, res))
    f3 = structure_constants(gell_mann_generators())
    print("f123 %.12f f147 %.12f f458 %.12f"
          % (f3[0, 1, 2], f3[0, 3, 6], f3[3, 4, 7]))


if __name__ == "__main__":
    main()
