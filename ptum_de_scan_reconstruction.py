"""Reconstruction (NOT the authors' script) of the DE viable-region shares of main.tex Sec. 'Dark-energy sector'.

ASSUMPTIONS (read from figures/fig_DE_viable_region.pdf, not stated in the text):
 - both parameters on a log grid 1e-2..1e1; x axis lambda_res, y axis kappa
 - field value restricted to the window [lo, hi] ~ [0.24, 3.0] (colour-bar range of the right panel)
 - slow-roll estimate 1+w ~ c (W'/W)^2 with c=1/3, M_Pl=1; the cos term of W is omitted
 - the field value is the clipped potential maximum Phi_max = sqrt(ln(1+lam/kap)/lam)
At Phi_max, W'=0 (unstable maximum), so a static field has 1+w=0 there.
SCOPE: reproduces only the two quoted shares, not the depth of the left panel; says nothing about trajectories.
"""
import numpy as np


def shares(lo=0.24, hi=3.0, c=1 / 3, n=1201, box=(-2, 1)):
    g = np.logspace(box[0], box[1], n)
    lam, kap = np.meshgrid(g, g)
    pm = np.sqrt(np.log1p(lam / kap) / lam)
    ph = np.clip(pm, lo, hi)
    v = c * (2 * ph * (lam / np.expm1(lam * ph ** 2) - kap)) ** 2
    return (float(100 * (v < 0.01).mean()), float(100 * (v < 0.05).mean()),
            float(100 * ((pm >= lo) & (pm <= hi)).mean()))


if __name__ == "__main__":
    print("text: 89.6 / 95.1")
    print("default:", shares())
    for hi in (2.5, 4.0):
        print("upper edge", hi, shares(hi=hi))
    print("box 1e-3..1e1:", shares(box=(-3, 1)))
    print("c=1:", shares(c=1.0))
