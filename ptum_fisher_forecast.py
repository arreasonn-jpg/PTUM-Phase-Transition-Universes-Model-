"""Fisher forecast helpers for the PTUM Delta_N_fluid check.

Noise model and Fisher matrix only; no CLASS input/output here.
Spectra: TT, TE, EE. C_ell in muK^2, noise in muK-arcmin.
"""
from __future__ import annotations

import sys

import numpy as np

ARCMIN = np.pi / 10800.0


def channel_noise(ell, noise_uk_arcmin, fwhm_arcmin):
    ell = np.asarray(ell, dtype=float)
    sig = fwhm_arcmin * ARCMIN / np.sqrt(8.0 * np.log(2.0))
    white = (noise_uk_arcmin * ARCMIN) ** 2
    return white * np.exp(ell * (ell + 1.0) * sig**2)


def combined_noise(ell, channels):
    ell = np.asarray(ell, dtype=float)
    inv = np.zeros(len(ell))
    for noise, fwhm in channels:
        inv += 1.0 / channel_noise(ell, noise, fwhm)
    return 1.0 / inv


def _stack(ell, tt, te, ee):
    m = np.zeros((len(ell), 2, 2))
    m[:, 0, 0] = tt
    m[:, 0, 1] = te
    m[:, 1, 0] = te
    m[:, 1, 1] = ee
    return m


def total_matrices(ell, cl, nl_t, nl_p):
    return _stack(ell, cl["TT"] + nl_t, cl["TE"], cl["EE"] + nl_p)


def deriv_matrices(ell, dcl):
    return _stack(ell, dcl["TT"], dcl["TE"], dcl["EE"])


def fisher_trace(ell, ct, dlist, fsky):
    ell = np.asarray(ell, dtype=float)
    inv = np.linalg.inv(ct)
    amat = [inv @ d for d in dlist]
    w = fsky * (2.0 * ell + 1.0) / 2.0
    p = len(dlist)
    f = np.zeros((p, p))
    for a in range(p):
        for b in range(a, p):
            t = np.einsum("nij,nji->n", amat[a], amat[b])
            f[a, b] = f[b, a] = np.sum(w * t)
    return f


def cov3(ct, ell, fsky):
    pairs = [(0, 0), (0, 1), (1, 1)]
    ell = np.asarray(ell, dtype=float)
    out = np.zeros((len(ell), 3, 3))
    for i, (x, y) in enumerate(pairs):
        for j, (w, z) in enumerate(pairs):
            num = ct[:, x, w] * ct[:, y, z] + ct[:, x, z] * ct[:, y, w]
            out[:, i, j] = num / ((2.0 * ell + 1.0) * fsky)
    return out


def fisher_cov(ell, ct, dlist, fsky):
    ell = np.asarray(ell, dtype=float)
    p = len(dlist)
    d3 = np.zeros((len(ell), 3, p))
    for k, d in enumerate(dlist):
        d3[:, 0, k] = d[:, 0, 0]
        d3[:, 1, k] = d[:, 0, 1]
        d3[:, 2, k] = d[:, 1, 1]
    cinv = np.linalg.inv(cov3(ct, ell, fsky))
    return np.einsum("nip,nij,njq->pq", d3, cinv, d3)


def selftest():
    rng = np.random.default_rng(1)
    ell = np.arange(30, 400, dtype=float)
    n = len(ell)
    ct = _stack(ell, 6.0 + rng.random(n), 0.3 * rng.random(n),
                5.5 + rng.random(n))
    dl = []
    for _ in range(3):
        dl.append(_stack(ell, rng.standard_normal(n),
                         rng.standard_normal(n), rng.standard_normal(n)))
    f1 = fisher_trace(ell, ct, dl, 0.4)
    f2 = fisher_cov(ell, ct, dl, 0.4)
    err = np.max(np.abs(f1 - f2)) / np.max(np.abs(f1))
    print("trace vs 3x3 covariance, max rel diff", err)
    assert err < 1e-10
    ct0 = _stack(ell, 1.0 + rng.random(n), 0.0 * ell, 1.0 + rng.random(n))
    f0 = fisher_trace(ell, ct0, [ct0], 0.4)[0, 0]
    exact = 0.4 * np.sum(2.0 * ell + 1.0)
    print("amplitude Fisher", f0, "analytic", exact)
    assert abs(f0 / exact - 1.0) < 1e-12
    one = combined_noise(np.array([2.0]), [(1.0, 0.0)])[0]
    two = combined_noise(np.array([2.0]), [(1.0, 0.0), (1.0, 0.0)])[0]
    print("noise 1 muK-arcmin / ARCMIN^2", one / ARCMIN**2)
    assert abs(one / ARCMIN**2 - 1.0) < 1e-12
    assert abs(two / one - 0.5) < 1e-12
    print("SELFTEST_OK")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
