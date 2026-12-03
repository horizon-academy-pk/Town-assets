#!/usr/bin/env python3
"""auth.py - Kaggle login for GitHub Actions that forgives mixed-up secrets.
Reads secrets KAGGLE_USERNAME / KAGGLE_KEY / KAGGLE_API_TOKEN from env S_USER / S_KEY / S_TOKEN (any of them may hold
the token, the old 32-hex key or the username), works out the username itself if needed, and writes
KAGGLE_USERNAME + KAGGLE_API_TOKEN (or KAGGLE_KEY) to $GITHUB_ENV. Never prints secret values."""
import os, re, subprocess, json, sys
SFX = os.environ.get('AUTH_SUFFIX', '')   # '' = main account, '2' = second account (secrets KAGGLE_USERNAME2 / KAGGLE_KEY2 / KAGGLE_API_TOKEN2)
CD = os.path.expanduser('~/.kaggle' + SFX)
vals = [os.environ.get(k, '').strip() for k in ('S_USER', 'S_KEY', 'S_TOKEN')]
token = next((v for v in vals if v.startswith('KGAT')), '') or next((v for v in vals if v.startswith('{') and 'key' in v), '')
user = ''
if token.startswith('{'):   # a whole kaggle.json pasted
    j = json.loads(token); user, key, token = j.get('username', ''), j.get('key', ''), ''
else: key = next((v for v in vals if re.fullmatch(r'[0-9a-f]{32}', v)), '')
user_typed = next((v for v in vals if re.fullmatch(r'[A-Za-z0-9_-]{2,40}', v) and not re.fullmatch(r'[0-9a-f]{32}', v)), '')
if SFX and not any(vals): print(f'account {SFX}: no secrets, skipped'); sys.exit(0)
if not token and not key: sys.exit('::error::No Kaggle token found in the secrets (KAGGLE_KEY should hold the token from kaggle.com -> Settings -> API)')
env = dict(os.environ); env['KAGGLE_CONFIG_DIR'] = CD
for v in ('KAGGLE_API_TOKEN', 'KAGGLE_KEY'): env.pop(v, None)
if token:
    env['KAGGLE_API_TOKEN'] = token; os.makedirs(CD, exist_ok=True)
    p = f'{CD}/access_token'; open(p, 'w').write(token); os.chmod(p, 0o600)
else: env['KAGGLE_KEY'] = key
env.pop('KAGGLE_USERNAME', None)
if token:   # the API knows whose token it is (more reliable than a typed username)
    r = subprocess.run([sys.executable, '-c', "from kaggle.api.kaggle_api_extended import KaggleApi as K;a=K();a.authenticate();print('USER=' + str(a.config_values.get('username')))"],
                       capture_output=True, text=True, env=env)
    m = re.search(r'USER=([A-Za-z0-9_-]+)', r.stdout)
    if m and m.group(1) != 'None': user = m.group(1)
    else: print('token introspection gave no username:', (r.stdout + r.stderr)[-300:].replace(token, '***'))
user = user or user_typed
if not user: sys.exit('::error::Kaggle token found but the username could not be worked out: put your Kaggle username in KAGGLE_USERNAME')
env['KAGGLE_USERNAME'] = user
chk = subprocess.run(['kaggle', 'datasets', 'list', '--mine'], capture_output=True, text=True, env=env)
if chk.returncode: sys.exit('::error::Kaggle login failed: ' + (chk.stdout + chk.stderr)[-400:].replace(token or key, '***'))
print(f'kaggle login ok (account {SFX or 1}), user', user, '| auth', 'api token' if token else 'legacy key')
with open(os.environ['GITHUB_ENV'], 'a') as f:
    f.write(f'KAGGLE_USERNAME{SFX}={user}\nKAGGLE_CONFIG_DIR{SFX}={CD}\n' + (f'KAGGLE_API_TOKEN{SFX}={token}\n' if token else f'KAGGLE_KEY{SFX}={key}\n'))
