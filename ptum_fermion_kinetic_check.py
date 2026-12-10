"""Fermion kinetic term check, convention of main.tex.

{g^a,g^b} = -2 eta^{ab}, eta = diag(-1,1,1,1).
Criteria written before the first run:
P1 Clifford residual < 1e-12
P2 g0 hermitian, gi antihermitian, residual < 1e-12
P3 fbar = f^dag g0: (i/2)(fbar g^a df - dfbar g^a f) real,
   max |Im| < 1e-12
P4 negative control fbar = f^dag (i g0): max |Im| > 0.1
P5 M = -g^mu k_mu, k^2 = -m^2: |M M - m^2| < 1e-12;
   negative control g' = i g: residual > 1
P6 g0 (g^ab)^dag g0 = -g^ab, residual < 1e-12
P7 {g^c,g^ab} = 0 for c=a or c=b (< 1e-12), nonzero
   (> 0.1) when c,a,b are all different
Not checked: curved-space action, stress tensor, curvature.
"""
import numpy as np

ETA = np.diag([-1.0, 1.0, 1.0, 1.0])
I2 = np.eye(2)
Z2 = np.zeros((2, 2))
SIG = [np.array([[0, 1], [1, 0]], dtype=complex),
       np.array([[0, -1j], [1j, 0]]),
       np.array([[1, 0], [0, -1]], dtype=complex)]
G = [np.block([[I2, Z2], [Z2, -I2]]).astype(complex)]
for s_ in SIG:
    G.append(np.block([[Z2, s_], [-s_, Z2]]))
E4 = np.eye(4)


def mx(a):
    return float(np.max(np.abs(a)))


def clifford(g):
    r = 0.0
    for a in range(4):
        for b in range(4):
            ac = g[a] @ g[b] + g[b] @ g[a]
            r = max(r, mx(ac + 2.0 * ETA[a, b] * E4))
    return r


def gab(a, b):
    return 0.5 * (G[a] @ G[b] - G[b] @ G[a])


def lag_imag(phase, rng, n=200):
    w = 0.0
    g0 = phase * G[0]
    for _ in range(n):
        f = rng.normal(size=4) + 1j * rng.normal(size=4)
        d = rng.normal(size=4) + 1j * rng.normal(size=4)
        fb = f.conj() @ g0
        db = d.conj() @ g0
        for a in range(4):
            v = 0.5j * (fb @ G[a] @ d - db @ G[a] @ f)
            w = max(w, abs(v.imag))
    return w


def dirac_resid(g, m, rng):
    k = rng.normal(size=3)
    om = np.sqrt(k @ k + m * m)
    kl = [-om, k[0], k[1], k[2]]
    M = -sum(g[i] * kl[i] for i in range(4))
    return mx(M @ M - m * m * E4)


def main():
    rng = np.random.default_rng(2026)
    p1 = clifford(G)
    p2 = max(mx(G[0] - G[0].conj().T),
             max(mx(G[i] + G[i].conj().T) for i in (1, 2, 3)))
    p3 = lag_imag(1.0, rng)
    p4 = lag_imag(1j, rng)
    p5 = dirac_resid(G, 1.3, rng)
    p5n = dirac_resid([1j * g for g in G], 1.3, rng)
    p6 = 0.0
    p7z = 0.0
    p7n = 1e9
    for a in range(4):
        for b in range(4):
            if a == b:
                continue
            X = G[0] @ gab(a, b).conj().T @ G[0] + gab(a, b)
            p6 = max(p6, mx(X))
            for c in range(4):
                A = G[c] @ gab(a, b) + gab(a, b) @ G[c]
                if c in (a, b):
                    p7z = max(p7z, mx(A))
    for a in range(4):
        for b in range(a + 1, 4):
            for c in range(4):
                if c not in (a, b):
                    A = G[c] @ gab(a, b) + gab(a, b) @ G[c]
                    p7n = min(p7n, mx(A))
    ok = [("P1 clifford", p1, p1 < 1e-12),
          ("P2 herm", p2, p2 < 1e-12),
          ("P3 Im part", p3, p3 < 1e-12),
          ("P4 control i*g0", p4, p4 > 0.1),
          ("P5 dirac M^2-m^2", p5, p5 < 1e-12),
          ("P5 control g'=i g", p5n, p5n > 1.0),
          ("P6 g0 gab^dag g0", p6, p6 < 1e-12),
          ("P7 c in (a,b)", p7z, p7z < 1e-12),
          ("P7 c,a,b distinct min", p7n, p7n > 0.1)]
    for name, v, f in ok:
        print("%-24s %.3e %s" % (name, v, "PASS" if f else "FAIL"))
    allp = all(f for _, _, f in ok)
    print("ALL PASS" if allp else "SOME FAIL")
    return 0 if allp else 1


if __name__ == "__main__":
    raise SystemExit(main())
