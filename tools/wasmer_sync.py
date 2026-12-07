#!/usr/bin/env python3
"""Delta-sync site/out to a Wasmer Edge volume (S3 API). Only changed files are uploaded.
Env: WASMER_S3_ACCESS_KEY, WASMER_S3_SECRET, WASMER_S3_ENDPOINT, WASMER_S3_BUCKET.
Usage: wasmer_sync.py <out_dir> [--dry-run]"""
import hashlib, json, os, subprocess, sys, tempfile
out = sys.argv[1].rstrip('/')
dry = '--dry-run' in sys.argv
bucket = os.environ['WASMER_S3_BUCKET']
env = dict(os.environ,
  RCLONE_CONFIG_WASMER_TYPE='s3', RCLONE_CONFIG_WASMER_PROVIDER='Other',
  RCLONE_CONFIG_WASMER_ACCESS_KEY_ID=os.environ['WASMER_S3_ACCESS_KEY'],
  RCLONE_CONFIG_WASMER_SECRET_ACCESS_KEY=os.environ['WASMER_S3_SECRET'],
  RCLONE_CONFIG_WASMER_ENDPOINT=os.environ['WASMER_S3_ENDPOINT'], RCLONE_CONFIG_WASMER_ACL='private')
remote = 'wasmer:' + bucket
def rc(*a, check=True):
    return subprocess.run(['rclone', *a, '--retries', '3'], env=env, check=check, capture_output=True, text=True)
SKIP = {'CNAME', 'app.yaml', '.manifest.json'}
new = {}
for root, _, files in os.walk(out):
    for f in files:
        p = os.path.join(root, f); rel = os.path.relpath(p, out)
        if rel in SKIP: continue
        h = hashlib.sha256()
        with open(p, 'rb') as fh:
            for b in iter(lambda: fh.read(1 << 20), b''): h.update(b)
        new[rel] = h.hexdigest()
tmp = tempfile.mkdtemp()
old = {}
r = rc('copyto', remote + '/.manifest.json', tmp + '/old.json', check=False)
if r.returncode == 0 and os.path.exists(tmp + '/old.json'):
    old = json.load(open(tmp + '/old.json'))
changed = sorted(k for k, v in new.items() if old.get(k) != v)
# Self-healing: auch Dateien loeschen, die im Bucket liegen, aber im Manifest fehlen
# (z. B. wenn ein frueherer Lauf nach dem Manifest-Update teilweise fehlschlug).
r = rc('lsf', remote, '-R', '--files-only', check=False)
remote_files = set(r.stdout.splitlines()) if r.returncode == 0 else set(old)
deleted = sorted(k for k in (set(old) | remote_files) if k not in new and k not in SKIP)
print(f'files {len(new)}, changed/new {len(changed)}, deleted {len(deleted)}', flush=True)
if dry: sys.exit(0)
if changed:
    open(tmp + '/list.txt', 'w').write('\n'.join(changed) + '\n')
    rc('copy', out, remote, '--files-from', tmp + '/list.txt', ('--size-only' if not old else '--ignore-times'), '--no-traverse', '--transfers', '8', '--checkers', '8')
if deleted:
    open(tmp + '/del.txt', 'w').write('\n'.join(deleted) + '\n')
    rc('delete', remote, '--files-from', tmp + '/del.txt', '--transfers', '8', check=False)
if deleted:
    # Verify: nach dem Loeschen duerfen keine verbliebenen Dateien fehlen.
    r = rc('lsf', remote, '-R', '--files-only', check=False)
    if r.returncode == 0:
        left = [k for k in r.stdout.splitlines() if k not in new and k not in SKIP]
        if left:
            print(f'WARN: {len(left)} orphan files remain, retry delete', flush=True)
            open(tmp + '/del2.txt', 'w').write('\n'.join(left) + '\n')
            rc('delete', remote, '--files-from', tmp + '/del2.txt', '--transfers', '8', check=False)
json.dump(new, open(tmp + '/new.json', 'w'))
rc('copyto', tmp + '/new.json', remote + '/.manifest.json')
print('sync done', flush=True)
