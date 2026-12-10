import functools
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import ptum_stress_tensor_check as st  # noqa: E402


@functools.lru_cache(maxsize=1)
def res():
    return st.run()


def test_relative_agreement_with_paper_tensors():
    o = res()
    assert o["gauge"] < 1e-6
    assert o["higgs"] < 1e-6
    assert o["ferm"] < 1e-6


def test_action_is_real():
    assert res()["im"] < 1e-10


def test_sign_controls_fail():
    o = res()
    for k in ("cg", "ch", "cf", "cfk"):
        assert o[k] > 0.1
