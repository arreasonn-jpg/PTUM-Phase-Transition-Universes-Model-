"""Arithmetic consistency checks of the SM quantum numbers in main.tex Eq. (sm_representations).

SCOPE: checks hypercharge/anomaly sums, Yukawa-operator neutrality and component electric
charges for the table of representations only. It does NOT check full gauge invariance of
the action, the Hilbert tensor (Eq. sm_hilbert_tensor) or the spin-connection sign.
"""
from fractions import Fraction as F

# name: (SU(3) dim, SU(2) dim, hypercharge, chirality +1 left / -1 right); Q_em = T3 + Y
FIELDS = {
    "Q": (3, 2, F(1, 6), 1), "u": (3, 1, F(2, 3), -1), "d": (3, 1, F(-1, 3), -1),
    "L": (1, 2, F(-1, 2), 1), "e": (1, 1, F(-1), -1),
}
Y_H = F(1, 2)


def anomaly_sums(fields=FIELDS):
    def tot(fn):
        return sum(c * fn(nc, nw, y) for nc, nw, y, c in fields.values())
    return {
        "grav_U1": tot(lambda nc, nw, y: nc * nw * y),
        "U1_cubed": tot(lambda nc, nw, y: nc * nw * y**3),
        "SU3sq_U1": tot(lambda nc, nw, y: (F(1, 2) if nc == 3 else 0) * nw * y),
        "SU2sq_U1": tot(lambda nc, nw, y: (F(1, 2) if nw == 2 else 0) * nc * y),
    }


def witten_count(fields=FIELDS, generations=3):
    return generations * sum(nc for nc, nw, y, c in fields.values() if nw == 2 and c == 1)


def yukawa_hypercharges(fields=FIELDS, y_h=Y_H):
    y = {k: v[2] for k, v in fields.items()}
    return {
        "QbarHd": -y["Q"] + y_h + y["d"],
        "QbarHtildeu": -y["Q"] - y_h + y["u"],
        "LbarHe": -y["L"] + y_h + y["e"],
    }


def component_charges(fields=FIELDS, y_h=Y_H):
    t3 = [F(1, 2), F(-1, 2)]
    y = {k: v[2] for k, v in fields.items()}
    out = []
    for t in t3:
        qQ, qH, qHt, qL = t + y["Q"], t + y_h, t - y_h, t + y["L"]
        out.append((-qQ + qH + y["d"], -qQ + qHt + y["u"], -qL + qH + y["e"]))
    return out


def main():
    for k, v in anomaly_sums().items():
        print(k, v)
        assert v == 0, k
    w = witten_count()
    print("Witten LH doublets", w)
    assert w % 2 == 0
    for k, v in yukawa_hypercharges().items():
        print(k, v)
        assert v == 0, k
    for comp in component_charges():
        print("component charges", comp)
        assert all(c == 0 for c in comp)
    print("OK")


if __name__ == "__main__":
    main()
