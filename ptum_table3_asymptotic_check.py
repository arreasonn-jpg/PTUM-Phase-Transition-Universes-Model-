"""Arithmetic comparison of Table 3 with an asymptotic formula.

phi = C * eps, eps = f dN / (1 + f (Neff + dN)),
f = 7/8 (4/11)^(4/3). The coefficient C = 0.191 pi appears in
Baumann et al., arXiv:1508.06342v3, Eq. (2.67). Its Eq. (2.53)
defines epsilon_X = rho_X/(rho_gamma + rho_X), matching the
fraction used here. The script only measures how close the printed
Table 3 is to this formula. It does not show how Table 3 was made.
"""
import numpy as np

PHASE_COEFF = 0.191 * np.pi
F_NU = 7.0 / 8.0 * (4.0 / 11.0) ** (4.0 / 3.0)
NEFF_STD = 3.046
TABLE3 = ((0.05, 0.23), (0.10, 0.45), (0.20, 0.89), (0.31, 1.40))


def eps_fraction(dn, neff=NEFF_STD):
    return F_NU * dn / (1.0 + F_NU * (neff + dn))


def phase_deg(dn, neff=NEFF_STD):
    return float(np.degrees(PHASE_COEFF * eps_fraction(dn, neff)))


def compare():
    return [(dn, tab, phase_deg(dn), tab - phase_deg(dn))
            for dn, tab in TABLE3]


def all_nu_phase_deg(neff=NEFF_STD):
    e = F_NU * neff / (1.0 + F_NU * neff)
    return float(np.degrees(PHASE_COEFF * e))


def main():
    for dn, tab, ph, d in compare():
        print("dN %.2f table %.2f formula %.4f diff %+.4f"
              % (dn, tab, ph, d))
    print("all-nu phase %.3f deg" % all_nu_phase_deg())


if __name__ == "__main__":
    main()
