# Colab cell 3: own simplified HD Fisher forecast, lensed ell<=20000.
# This is NOT a reproduction of the author's 0.012 forecast.
# Fixed YHe=0.2454, TT/TE/EE, one 0.5 muK-arcmin / 0.35 arcmin channel.
import math
import pathlib
import subprocess
import sys
import time

import numpy as np

ROOT = pathlib.Path('/content')
CLASS = ROOT / 'class_public'
PTUM = ROOT / 'PTUM'
OUT = ROOT / 'fisher_hd20'
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(PTUM))
import ptum_fisher_forecast as ff

FID = {'omega_b': 0.02237, 'omega_cdm': 0.12, 'theta': 1.0411,
       'tau': 0.0544, 'n_s': 0.9649, 'lnA': 3.044, 'dn': 0.0}
STEP = {'omega_b': 0.0003, 'omega_cdm': 0.002, 'theta': 0.0005,
        'tau': 0.005, 'n_s': 0.005, 'lnA': 0.02}
PN = list(STEP)
KEYS = ('TT', 'TE', 'EE')
TCMB = 2.7255e6


def make_runs():
    runs = {'fid': dict(FID)}
    for key, step in STEP.items():
        for sign, tag in ((1, 'p'), (-1, 'm')):
            params = dict(FID)
            params[key] += sign * step
            runs[key + '_' + tag] = params
    for dn in (0.05, 0.1, 0.2):
        params = dict(FID)
        params['dn'] = dn
        runs['dn_' + str(dn)] = params
    return runs


def run_class(name, params):
    output = OUT / (name + '_00_cl_lensed.dat')
    if not output.exists():
        values = {
            '100*theta_s': '%.8f' % params['theta'],
            'omega_b': '%.8f' % params['omega_b'],
            'omega_cdm': '%.8f' % params['omega_cdm'],
            'A_s': '%.10e' % (math.exp(params['lnA']) * 1e-10),
            'n_s': '%.8f' % params['n_s'],
            'tau_reio': '%.8f' % params['tau'],
            'N_ur': 3.044, 'YHe': 0.2454,
            'output': 'tCl,pCl,lCl', 'lensing': 'yes',
            'l_max_scalars': 20000,
            'Delta_N_fluid': '%.6f' % params['dn'],
            'root': str(OUT / (name + '_')),
        }
        ini = OUT / (name + '.ini')
        ini.write_text(''.join('%s = %s\n' % item for item in values.items()))
        start = time.time()
        with open(OUT / (name + '.log'), 'w') as log:
            subprocess.run(['./class', str(ini)], cwd=CLASS,
                           stdout=log, stderr=subprocess.STDOUT, check=True)
        print(name, 'seconds %.1f' % (time.time() - start), flush=True)
    data = np.loadtxt(output)
    assert data.shape[0] >= 19999 and np.isfinite(data).all(), data.shape
    ell = data[:, 0]
    factor = 2.0 * np.pi / (ell * (ell + 1.0)) * TCMB**2
    return {'ell': ell, 'TT': data[:, 1] * factor,
            'EE': data[:, 2] * factor, 'TE': data[:, 3] * factor}


def combine(terms):
    return {key: sum(coefficient * spectrum[key]
                     for coefficient, spectrum in terms) for key in KEYS}


runs = make_runs()
spectra = {name: run_class(name, params) for name, params in runs.items()}
fid = spectra['fid']
derivatives = {}
for key in PN:
    step = STEP[key]
    derivatives[key] = combine([(0.5 / step, spectra[key + '_p']),
                                (-0.5 / step, spectra[key + '_m'])])
s05, s10, s20 = (spectra['dn_' + str(x)] for x in (0.05, 0.1, 0.2))
dn_derivatives = {
    'f.05': combine([(20.0, s05), (-20.0, fid)]),
    'f.10': combine([(10.0, s10), (-10.0, fid)]),
    'f.20': combine([(5.0, s20), (-5.0, fid)]),
    'q.05': combine([(-30.0, fid), (40.0, s05), (-10.0, s10)]),
    'q.10': combine([(-15.0, fid), (20.0, s10), (-5.0, s20)]),
}
for lmax in (12000, 14000, 20000):
    mask = (fid['ell'] >= 30) & (fid['ell'] <= lmax)
    ell = fid['ell'][mask]
    cl = {key: fid[key][mask] for key in KEYS}
    noise = ff.combined_noise(ell, [(0.5, 0.35)])
    total = ff.total_matrices(ell, cl, noise, 2.0 * noise)
    for variant, dn_derivative in dn_derivatives.items():
        all_derivatives = [derivatives[key] for key in PN] + [dn_derivative]
        matrices = [ff.deriv_matrices(ell, {key: d[key][mask] for key in KEYS})
                    for d in all_derivatives]
        fisher = ff.fisher_trace(ell, total, matrices, 0.5)
        fisher[3, 3] += 1.0 / 0.007**2
        sigma = float(np.sqrt(np.linalg.inv(fisher)[-1, -1]))
        print('HD lensed lmax %d %s sigma_dN %.8f' % (lmax, variant, sigma),
              flush=True)
print('FISHER_HD20_COMPLETE')
