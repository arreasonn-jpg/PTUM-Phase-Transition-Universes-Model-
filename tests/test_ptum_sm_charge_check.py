from fractions import Fraction as F

import ptum_sm_charge_check as m


def test_manuscript_table_is_anomaly_free_and_yukawa_neutral():
    assert all(v == 0 for v in m.anomaly_sums().values())
    assert m.witten_count() % 2 == 0
    assert all(v == 0 for v in m.yukawa_hypercharges().values())
    assert all(c == 0 for comp in m.component_charges() for c in comp)


def test_checks_detect_a_wrong_hypercharge():
    bad = dict(m.FIELDS)
    nc, nw, y, c = bad["u"]
    bad["u"] = (nc, nw, F(1, 2), c)
    assert any(v != 0 for v in m.anomaly_sums(bad).values())
    assert m.yukawa_hypercharges(bad)["QbarHtildeu"] != 0
