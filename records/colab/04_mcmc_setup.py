# Colab cell 4: independent Cobaya MCMC setup, after cells 1-2.
# Before running, upload the author's packages directory and covmat to Drive:
#   /content/drive/MyDrive/PTUM/packages
#   /content/drive/MyDrive/PTUM/ptum_full_prod.covmat
# The packages directory is the author's 321 MB likelihood/data installation.
# This cell does not start a long chain until all inputs pass validation.
import pathlib
import shutil
import subprocess
import sys

import yaml
import numpy as np

ROOT = pathlib.Path('/content')
DRIVE = ROOT / 'drive/MyDrive/PTUM'
CLASS = ROOT / 'class_public'
WORK = ROOT / 'mcmc_independent'
PACKAGES = WORK / 'packages'
COVMAT = WORK / 'ptum_full_prod.covmat'

subprocess.run([sys.executable, '-m', 'pip', 'install', '-q',
                'cobaya==3.6.2', 'getdist==1.7.7'], check=True)
if not (DRIVE / 'packages').is_dir():
    raise FileNotFoundError('Upload packages to ' + str(DRIVE / 'packages'))
if not (DRIVE / 'ptum_full_prod.covmat').is_file():
    raise FileNotFoundError('Upload covmat to ' + str(DRIVE / 'ptum_full_prod.covmat'))
WORK.mkdir(exist_ok=True)
if not PACKAGES.exists():
    shutil.copytree(DRIVE / 'packages', PACKAGES)
shutil.copy2(DRIVE / 'ptum_full_prod.covmat', COVMAT)

info = {
    'packages_path': str(PACKAGES),
    'theory': {'classy': {
        'path': str(CLASS / 'python'),
        'ignore_obsolete': True,
        'extra_args': {
            'N_ur': 3.046, 'YHe': 0.2454,
            'non_linear': 'halofit', 'lensing': 'yes',
            'sBBN file': str(CLASS / 'bbn/sBBN_2017.txt'),
        },
    }},
    'likelihood': {
        'planck_2018_highl_plik.TTTEEE_lite': None,
        'planck_2018_lowl.EE': None,
        'planck_2018_lensing.native': None,
        'bao.sixdf_2011_bao': None,
        'bao.sdss_dr7_mgs': None,
        'bao.sdss_dr12_consensus_bao': None,
        'sn.pantheonplus': None,
    },
    'params': {
        'omega_b': {'prior': {'min': 0.018, 'max': 0.026},
                    'ref': 0.02237, 'proposal': 0.00020},
        'omega_cdm': {'prior': {'min': 0.08, 'max': 0.16},
                      'ref': 0.1200, 'proposal': 0.0015},
        'H0': {'prior': {'min': 55, 'max': 85}, 'ref': 67.36, 'proposal': 0.6},
        'logA': {'prior': {'min': 2.6, 'max': 3.5},
                 'ref': 3.044, 'proposal': 0.015, 'drop': True},
        'A_s': {'value': 'lambda logA: 1e-10*np.exp(logA)'},
        'n_s': {'prior': {'min': 0.90, 'max': 1.10},
                'ref': 0.9649, 'proposal': 0.004},
        'tau_reio': {'prior': {'min': 0.01, 'max': 0.12},
                     'ref': 0.054, 'proposal': 0.007},
        'Delta_N_fluid': {'prior': {'min': 0.0, 'max': 0.5},
                          'ref': 0.02, 'proposal': 0.010},
    },
    'sampler': {'mcmc': {
        'covmat': str(COVMAT), 'learn_proposal': True,
        'max_samples': 15000, 'burn_in': 300,
        'Rminus1_stop': 0.02, 'Rminus1_cl_stop': 0.15,
        'seed': 2024,
    }},
    'output': str(WORK / 'chains/ptum_independent_chain1'),
    'stop_at_error': True,
    'resume': False,
}
(WORK / 'chains').mkdir(exist_ok=True)
with open(WORK / 'ptum_independent_chain1.yaml', 'w') as stream:
    yaml.safe_dump(info, stream, sort_keys=False)

from cobaya.model import get_model
model = get_model(info)
point = {'omega_b': 0.02237, 'omega_cdm': 0.12, 'H0': 67.36,
         'logA': 3.044, 'n_s': 0.9649, 'tau_reio': 0.054,
         'Delta_N_fluid': 0.02}
logposterior = model.logposterior(point)
print('INITIAL_LOGPOSTERIOR', logposterior)
assert np.isfinite(float(logposterior.logpost)), logposterior
print('MCMC_SETUP_OK; start with: cobaya-run ' +
      str(WORK / 'ptum_independent_chain1.yaml'))
