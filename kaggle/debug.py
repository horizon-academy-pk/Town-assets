#!/usr/bin/env python3
"""debug.py - quick Kaggle state dump for Claude (runs in Actions -> kaggle-debug)."""
import subprocess, os
U = os.environ['KAGGLE_USERNAME']
for a in (['datasets', 'list', '--mine'], ['datasets', 'status', f'{U}/town-job'], ['datasets', 'status', f'{U}/town-assets-4k'],
          ['datasets', 'files', f'{U}/town-job', '--page-size', '200'], ['datasets', 'files', f'{U}/town-assets-4k', '--page-size', '50'],
          ['datasets', 'metadata', f'{U}/town-job', '-p', '/tmp/md'], ['kernels', 'status', f'{U}/town-render'], ['kernels', 'list', '--mine']):
    r = subprocess.run(['kaggle', *a], capture_output=True, text=True); print('=====', ' '.join(a)); print((r.stdout + r.stderr)[-3000:])
if os.path.exists('/tmp/md'):
    for f in os.listdir('/tmp/md'): print(f, open(f'/tmp/md/{f}').read()[:1500])
