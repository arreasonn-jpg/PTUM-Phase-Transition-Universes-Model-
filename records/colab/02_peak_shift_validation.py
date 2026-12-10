# Colab cell 2: independent rerun of the X15 l_max=3000 peak diagnostic.
# Pre-registered acceptance: all four means differ from WSL by <3%.
# WSL: TT 0.251654/0.757879 and EE 0.260349/0.768139 for dN=0.1/0.31.
import pathlib
import subprocess
import numpy as np
from scipy.signal import argrelextrema

CLASS = pathlib.Path('/content/class_public')
OUT = pathlib.Path('/content/peak_validation')
OUT.mkdir(exist_ok=True)
BASE = {
    'output': 'tCl,pCl', 'lensing': 'no', 'l_max_scalars': 3000,
    'omega_b': 0.02237, 'omega_cdm': 0.12, 'h': 0.6736,
    'n_s': 0.9649, 'A_s': 2.1e-9, 'tau_reio': 0.0544, 'YHe': 0.2454,
}
EXPECTED = {(0.1, 'TT'): 0.251654, (0.1, 'EE'): 0.260349,
            (0.31, 'TT'): 0.757879, (0.31, 'EE'): 0.768139}


def run_class(name, extra):
    params = dict(BASE)
    params.update(extra)
    params['root'] = str(OUT / (name + '_'))
    ini = OUT / (name + '.ini')
    ini.write_text(''.join('%s = %s\n' % item for item in params.items()))
    subprocess.run(['./class', str(ini)], cwd=CLASS, check=True)
    files = sorted(OUT.glob(name + '_*cl.dat'))
    assert len(files) == 1, files
    data = np.loadtxt(files[0])
    assert np.isfinite(data).all()
    return data


def peaks(data, col):
    ell, values = data[:, 0], data[:, col]
    indices = argrelextrema(values, np.greater)[0]
    indices = [j for j in indices if ell[j] >= 50][:9]
    assert len(indices) == 9, (col, len(indices))
    result = []
    for j in indices:
        a, b, c = values[j - 1:j + 2]
        result.append(ell[j] + 0.5 * (a - c) / (a - 2 * b + c))
    return np.asarray(result)


results = {}
for dn in (0.1, 0.31):
    pfd = run_class('pfd_%.2f' % dn, {'N_ur': 3.044, 'Delta_N_fluid': dn})
    free = run_class('free_%.2f' % dn, {'N_ur': 3.044 + dn})
    for col, channel in ((1, 'TT'), (2, 'EE')):
        pfd_peaks = peaks(pfd, col)
        free_peaks = peaks(free, col)
        shift = 180.0 * (pfd_peaks - free_peaks) / np.gradient(free_peaks)
        mean = float(np.mean(shift[5:9]))
        expected = EXPECTED[(dn, channel)]
        relative = abs(mean / expected - 1.0)
        results[(dn, channel)] = (mean, expected, relative)
        print('dN %.2f %s mean %.6f WSL %.6f relative %.6f'
              % (dn, channel, mean, expected, relative), flush=True)
assert all(item[2] < 0.03 for item in results.values()), results
print('COLAB_PEAK_VALIDATION_PASS')
