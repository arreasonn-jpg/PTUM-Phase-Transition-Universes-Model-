import pathlib
import sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import ptum_fermion_kinetic_check as fk  # noqa: E402


def test_clifford_and_hermiticity():
    assert fk.clifford(fk.G) < 1e-12
    assert np.max(np.abs(fk.G[0] - fk.G[0].conj().T)) < 1e-12
    for i in (1, 2, 3):
        assert np.max(np.abs(fk.G[i] + fk.G[i].conj().T)) < 1e-12


def test_kinetic_term_real_for_gamma0_adjoint():
    rng = np.random.default_rng(7)
    assert fk.lag_imag(1.0, rng) < 1e-12


def test_kinetic_term_not_real_for_i_gamma0_adjoint():
    rng = np.random.default_rng(7)
    assert fk.lag_imag(1j, rng) > 0.1


def test_dirac_equation_mass_shell():
    rng = np.random.default_rng(7)
    assert fk.dirac_resid(fk.G, 1.3, rng) < 1e-12
    gi = [1j * g for g in fk.G]
    assert fk.dirac_resid(gi, 1.3, rng) > 1.0


def test_spin_generator_antihermiticity_and_anticommutator():
    for a in range(4):
        for b in range(a + 1, 4):
            s = fk.gab(a, b)
            x = fk.G[0] @ s.conj().T @ fk.G[0] + s
            assert np.max(np.abs(x)) < 1e-12
            for c in range(4):
                ac = fk.G[c] @ s + s @ fk.G[c]
                m = float(np.max(np.abs(ac)))
                if c in (a, b):
                    assert m < 1e-12
                else:
                    assert m > 0.1
