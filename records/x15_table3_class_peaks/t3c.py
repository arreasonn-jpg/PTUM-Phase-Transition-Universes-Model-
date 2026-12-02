# t3c.py  Extend the X15 peak-position diagnostic to l_max=8000.
# Pre-run rule: report every detected peak and the 6-9, 10-13, 14-17
# window means. A window with fewer than four paired peaks is INCOMPLETE.
# No claim of saturation or Table 3 reproduction is made from one window.
import re
import sys
import numpy as np

src = open('/tmp/pt5.py').read()
parts = re.split(r'^setup\(\)\s*$', src, maxsplit=1, flags=re.M)
if len(parts) != 2:
    print('ABORT: no setup() line')
    sys.exit(1)
exec(parts[0], globals())
setup()
F = 7.0 / 8.0 * (4.0 / 11.0) ** (4.0 / 3.0)
C = 0.191 * np.pi


def formula(x, ntot):
    e = F * x / (1.0 + F * ntot)
    return float(np.degrees(C * e))


for dn in (0.1, 0.31):
    pp = {'N_ur': 3.044, 'Delta_N_fluid': dn, 'l_max_scalars': 8000}
    pf = {'N_ur': 3.044 + dn, 'l_max_scalars': 8000}
    a = run('/tmp/pc', 't3cp_%.2f' % dn, pp)
    b = run('/tmp/pc', 't3cf_%.2f' % dn, pf)
    fo = formula(dn, 3.046 + dn)
    print('---', dn, 'formula %.4f' % fo,
          'lmax', a[-1, 0], b[-1, 0], flush=True)
    for col, nm in ((1, 'TT'), (2, 'EE')):
        pa = peaks(a, col, 50, 20)
        pb = peaks(b, col, 50, 20)
        d = deg(pa, pb, pb)
        print(nm, 'peak l', np.round(pb, 1), flush=True)
        print(nm, 'shift deg', np.round(d, 4), flush=True)
        for first in (6, 10, 14):
            w = d[first - 1:first + 3]
            if len(w) < 4:
                print(nm, 'peaks %d-%d INCOMPLETE' % (first, first + 3),
                      flush=True)
                continue
            mean = float(np.mean(w))
            print(nm, 'peaks %d-%d mean %.6f ratio %.6f'
                  % (first, first + 3, mean, mean / fo), flush=True)
