import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_slow_roll_vs_hubble_flow_gap_ranges_quoted_in_manuscript():
    d = json.load(open(ROOT / "ptum_inflation_scan.json"))
    dns = [abs(r["n_s_slow_roll"] - r["n_s_hubble_flow_1st_order"]) for r in d]
    drr = [abs(r["r_slow_roll"] - r["r_hubble_flow_1st_order"]) / r["r_hubble_flow_1st_order"] for r in d]
    assert len(d) == 8
    assert 4.9e-4 < min(dns) < 5.0e-4 and 5.7e-4 < max(dns) < 5.9e-4
    assert 0.0130 < min(drr) and max(drr) < 0.0150
