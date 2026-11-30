import ptum_de_scan_reconstruction as m


def test_reconstruction_gives_quoted_shares_under_stated_assumptions():
    a, b, _ = m.shares(n=601)
    assert abs(a - 89.6) < 0.5 and abs(b - 95.1) < 0.5


def test_shares_are_sensitive_to_window_and_box():
    assert m.shares(hi=2.5, n=601)[0] < 87
    assert m.shares(hi=4.0, n=601)[0] > 93
    assert m.shares(box=(-3, 1), n=601)[0] < 80
