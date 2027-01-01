import numpy as np

import ptum_fisher_forecast as ff


def test_fisher_helper_selftest():
    ff.selftest()


def test_channel_noise_doubles_at_analytic_ell():
    fwhm = 1.4
    fr = fwhm * ff.ARCMIN
    x = 8.0 * np.log(2.0) ** 2 / fr ** 2
    ell = (-1.0 + np.sqrt(1.0 + 4.0 * x)) / 2.0
    n = ff.channel_noise(np.array([ell]), 1.0, fwhm)[0]
    assert abs(n / ff.ARCMIN ** 2 - 2.0) < 1e-9


def test_channel_noise_is_white_without_beam_and_monotonic():
    ell = np.array([10.0, 500.0, 3000.0])
    n0 = ff.channel_noise(ell, 1.0, 0.0)
    assert np.allclose(n0, ff.ARCMIN ** 2, rtol=1e-14)
    n1 = ff.channel_noise(ell, 1.0, 1.4)
    assert np.all(np.diff(n1) > 0.0)
    assert abs(n1[0] / ff.ARCMIN ** 2 - 1.0) < 1e-3


def test_combined_noise_is_inverse_variance():
    ell = np.array([100.0])
    a = ff.channel_noise(ell, 2.0, 1.0)[0]
    b = ff.channel_noise(ell, 3.0, 2.0)[0]
    c = ff.combined_noise(ell, [(2.0, 1.0), (3.0, 2.0)])[0]
    assert abs(c / (1.0 / (1.0 / a + 1.0 / b)) - 1.0) < 1e-12
