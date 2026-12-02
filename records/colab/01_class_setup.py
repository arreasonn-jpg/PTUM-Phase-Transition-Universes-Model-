# Colab cell 1: pinned PTUM CLASS build. Run in a fresh high-RAM runtime.
import hashlib
import os
import pathlib
import shutil
import subprocess
import sys

REPO = 'https://github.com/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-.git'
BRANCH = 'ptum/c-table3-covariant-2026-12-02'
CLASS_COMMIT = 'aa92943e4ab86b56970953589b4897adf2bd0f99'
PATCH_SHA256 = '370310fee44e4f84da2579960f5fa86549345d9fb6351b355aaae0276f6b71de'
ROOT = pathlib.Path('/content')
PTUM = ROOT / 'PTUM'
CLASS = ROOT / 'class_public'


def run(command, cwd=None):
    print('+', ' '.join(command), flush=True)
    subprocess.run(command, cwd=cwd, check=True)


if not PTUM.exists():
    run(['git', 'clone', '--branch', BRANCH, '--single-branch', REPO, str(PTUM)])
run(['git', 'fetch', 'origin', BRANCH], PTUM)
run(['git', 'checkout', BRANCH], PTUM)
run(['git', 'reset', '--hard', 'origin/' + BRANCH], PTUM)
if not CLASS.exists():
    run(['git', 'clone', 'https://github.com/lesgourg/class_public.git', str(CLASS)])
run(['git', 'checkout', CLASS_COMMIT], CLASS)
run(['git', 'reset', '--hard', CLASS_COMMIT], CLASS)
run(['git', 'clean', '-fdx', '-e', 'class'], CLASS)
patch = PTUM / 'class_patch/ptum_pfd_class_v3.2.0.patch'
digest = hashlib.sha256(patch.read_bytes()).hexdigest()
assert digest == PATCH_SHA256, digest
run(['git', 'apply', '--check', str(patch)], CLASS)
run(['git', 'apply', str(patch)], CLASS)
run(['make', '-j4', 'class'], CLASS)
run(['make', '-j4', 'libclass.a'], CLASS)
run([sys.executable, '-m', 'pip', 'install', '-q', 'cython'], CLASS)
shutil.copy2(CLASS / 'python/setup.py', CLASS / 'python/autosetup.py')
run([sys.executable, 'autosetup.py', 'install'], CLASS / 'python')
assert (CLASS / 'class').is_file()
print('PTUM_HEAD', subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=PTUM, text=True).strip())
print('CLASS_HEAD', subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=CLASS, text=True).strip())
print('PATCH_SHA256', digest)
print('CLASS_BUILD_OK')
