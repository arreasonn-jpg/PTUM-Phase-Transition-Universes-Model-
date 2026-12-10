import os, subprocess as sp
import numpy as np
from scipy.signal import argrelextrema

OUT = '/tmp/pcout5'
os.makedirs(OUT, exist_ok=True)
CLEAN = '/mnt/d/ptum_docker/class_work/class_public_clean'
BASE = {'output': 'tCl,pCl', 'lensing': 'no',
 'l_max_scalars': 3000, 'omega_b': 0.02237,
 'omega_cdm': 0.12, 'h': 0.6736, 'n_s': 0.9649,
 'A_s': 2.1e-9, 'tau_reio': 0.0544, 'YHe': 0.2454}

def sh(cmd):
    return sp.run(cmd, shell=True,
                  capture_output=True, text=True)

def mk(d):
    c = 'make -j2 class > %s_make.log 2>&1' % d
    return sp.Popen(c, shell=True, cwd=d)

def setup():
    procs = []
    g = 'git -c safe.directory=* --no-optional-locks -C '
    if not os.path.exists('/tmp/pcc/class'):
        sh('rm -rf /tmp/pcc; mkdir /tmp/pcc')
        r = sh(g + CLEAN + ' archive HEAD | tar -x -C /tmp/pcc')
        print('archive rc', r.returncode)
        procs.append(mk('/tmp/pcc'))
    if not os.path.exists('/tmp/pcf/class'):
        sh('rm -rf /tmp/pcf; cp -a /tmp/pcl /tmp/pcf')
        fn = '/tmp/pcf/source/perturbations.c'
        s = open(fn).read()
        key = 'class_test(rho_r == 0.,'
        if s.count(key) != 1:
            raise SystemExit('anchor %d' % s.count(key))
        add = ('if (pba->Omega0_pfd > 0.) rho_r += '
               'ppw->pvecback[pba->index_bg_rho_pfd];\n    ')
        open(fn, 'w').write(s.replace(key, add + key))
        procs.append(mk('/tmp/pcf'))
    for p in procs:
        p.wait()
    for d in ('/tmp/pcc', '/tmp/pc', '/tmp/pcf'):
        ok = os.path.exists(d + '/class')
        print('binary', d, ok)
        if not ok:
            raise SystemExit('build failed: ' + d + '_make.log')

def run(cl, name, extra):
    par = dict(BASE)
    par.update(extra)
    par['root'] = OUT + '/' + name + '_'
    ini = OUT + '/' + name + '.ini'
    with open(ini, 'w') as f:
        for k, v in par.items():
            f.write('%s = %s\n' % (k, v))
    import glob
    for o in glob.glob(OUT + '/' + name + '_*'):
        os.remove(o)
    r = sp.run(['./class', ini], cwd=cl,
               capture_output=True, text=True)
    fl = sorted(glob.glob(OUT + '/' + name + '_*cl.dat'))
    fn = fl[0] if fl else OUT + '/' + name + '_cl.dat'
    if r.returncode != 0 or not os.path.exists(fn):
        print('CLASS FAILED', cl, name, r.returncode,
          os.listdir(OUT)[:10])
        t = (r.stdout + r.stderr).splitlines()
        print('\n'.join(t[-20:]))
        raise SystemExit(1)
    return np.loadtxt(fn)

def peaks(d, col, lmin=50, n=9):
    l = d[:, 0]
    y = d[:, col]
    idx = argrelextrema(y, np.greater)[0]
    idx = [j for j in idx if l[j] >= lmin][:n]
    out = []
    for j in idx:
        a, b, c = y[j-1], y[j], y[j+1]
        out.append(l[j] + 0.5*(a-c)/(a-2*b+c))
    return np.array(out)

def deg(pa, pb, pbase):
    n = min(len(pa), len(pb), len(pbase))
    sp_ = np.gradient(pbase[:n])
    return 180.0*(pa[:n]-pb[:n])/sp_

def rel(a, b, col):
    n = min(len(a), len(b))
    return np.max(np.abs(a[:n, col]/b[:n, col] - 1))

setup()
b0 = run('/tmp/pcc', 'c_base', {'N_ur': 3.044})
p0 = run('/tmp/pc', 'p_base', {'N_ur': 3.044})
print('patched(dN=0) vs clean v3.2.0: TT', rel(p0, b0, 1),
      'EE', rel(p0, b0, 2))
for dn in (0.1, 0.31):
    fs = run('/tmp/pcc', 'c_fs%s' % dn, {'N_ur': 3.044 + dn})
    ex = {'N_ur': 3.044, 'Delta_N_fluid': dn}
    a = run('/tmp/pc', 'p_pfd%s' % dn, ex)
    v = run('/tmp/pcf', 'f_pfd%s' % dn, ex)
    print('--- dN', dn)
    for col, nm in ((1, 'TT'), (2, 'EE')):
        pb = peaks(b0, col)
        pa, pv, pf = (peaks(x, col) for x in (a, v, fs))
        print(nm, 'orig - fs   ', np.round(deg(pa, pf, pb), 2))
        print(nm, 'ICfix - fs  ', np.round(deg(pv, pf, pb), 2))
        print(nm, 'ICfix - orig', np.round(deg(pv, pa, pb), 3))
    print('max |ICfix/orig-1|  TT', rel(v, a, 1), 'EE', rel(v, a, 2))
