import math


def test_hc_over_mu_matches_quoted_kinetic_inclusive_ratio():
    v = 3.50  # 3 H_{c,V}/(2 mu), potential only, quoted in the manuscript
    full = v * math.sqrt(1.5)  # eps_H=1 -> K=V/2 -> rho=1.5 V -> H scales by sqrt(3/2)
    assert round(full, 2) == 4.29
    assert round(2 * 4.29 / 3, 2) == 2.86
    assert round(2 * 4.29 / 3, 2) != 2.84
