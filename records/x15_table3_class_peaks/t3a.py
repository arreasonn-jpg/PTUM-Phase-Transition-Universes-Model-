# t3a.py  Table 3 test. Rule fixed before the run:
# ratio = mean(peaks 6-9 of pfd-fs shift) / formula
# supported if (max-min)/mean < 0.10 over 5 cases,
# TT and EE separately; refuted if > 0.10.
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
cases = []
for dn in (0.05, 0.1, 0.2, 0.31):
    cases.append(('dN%.2f' % dn, dn, 3.044, dn, 3.046+dn))
cases.append(('allnu', 3.044, 0.0, 3.046, 3.046))
res = {}
for tag, dn, nur, x, nt in cases:
    try:
        a = run('/tmp/pc', 't3p_'+tag,
                {'N_ur': nur, 'Delta_N_fluid': dn})
        b = run('/tmp/pc', 't3f_'+tag, {'N_ur': nur+dn})
    except SystemExit:
        print(tag, 'RUN FAILED', flush=True)
        continue
    fo = formula(x, nt)
    print('---', tag, 'formula deg %.4f' % fo, flush=True)
    r2 = []
    for col, nm in ((1, 'TT'), (2, 'EE')):
        pa = peaks(a, col)
        pb = peaks(b, col)
        d = deg(pa, pb, pb)
        w = float(np.mean(d[5:9]))
        print(nm, 'first peak l %.1f' % pb[0],
              'n', len(d), flush=True)
        print(nm, np.round(d, 3), flush=True)
        print(nm, 'mean6-9 %.4f ratio %.4f' % (w, w/fo),
              flush=True)
        r2.append(w/fo)
    res[tag] = (fo, r2[0], r2[1])
print('=== verdict')
for k, nm in ((1, 'TT'), (2, 'EE')):
    r = np.array([v[k] for v in res.values()])
    if len(r) < 5:
        print(nm, 'incomplete', len(r), 'cases, no verdict')
        continue
    sp = (r.max()-r.min())/r.mean()
    ok = 'SUPPORTED' if sp < 0.10 else 'REFUTED'
    print(nm, 'spread %.3f' % sp, ok)
