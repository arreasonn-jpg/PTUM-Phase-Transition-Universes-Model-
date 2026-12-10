# t3b.py  peaks 10-13 vs 6-9. Rule fixed before the run:
# ch = hi/lo - 1 ; > 0.10 RISING ; < -0.10 FALLING ;
# else SATURATED. Fewer than 13 peaks: no verdict.
import re
import sys
import numpy as np
src = open('/tmp/pt5.py').read()
pat = r'^setup\(\)\s*$'
parts = re.split(pat, src, maxsplit=1, flags=re.M)
if len(parts) != 2:
    print('ABORT: no setup() line')
    sys.exit(1)
exec(parts[0], globals())
setup()
F = 7.0/8.0*(4.0/11.0)**(4.0/3.0)
C = 0.191*np.pi
def formula(x, ntot):
    e = F*x/(1.0 + F*ntot)
    return float(np.degrees(C*e))
LM = {'l_max_scalars': 5000}
for dn in (0.1, 0.31):
    pp = {'N_ur': 3.044, 'Delta_N_fluid': dn}
    pf = {'N_ur': 3.044 + dn}
    pp.update(LM)
    pf.update(LM)
    a = run('/tmp/pc', 't3bp_%.2f' % dn, pp)
    b = run('/tmp/pc', 't3bf_%.2f' % dn, pf)
    fo = formula(dn, 3.046 + dn)
    print('---', dn, 'formula %.4f' % fo,
          'lmax', a[-1, 0], b[-1, 0], flush=True)
    for col, nm in ((1, 'TT'), (2, 'EE')):
        pa = peaks(a, col, 50, 14)
        pb = peaks(b, col, 50, 14)
        d = deg(pa, pb, pb)
        print(nm, 'peak l', np.round(pb, 0), flush=True)
        print(nm, np.round(d, 3), flush=True)
        if len(d) < 13:
            print(nm, 'only', len(d), 'peaks, no verdict')
            continue
        lo = float(np.mean(d[5:9]))/fo
        hi = float(np.mean(d[9:13]))/fo
        ch = hi/lo - 1.0
        if ch > 0.10:
            v = 'RISING'
        elif ch < -0.10:
            v = 'FALLING'
        else:
            v = 'SATURATED'
        print(nm, 'lo %.4f hi %.4f ch %.3f' % (lo, hi, ch), v,
              flush=True)
