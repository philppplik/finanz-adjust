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
# Streaming-Heilung: Listing und Loeschung laufen in Baendern parallel, damit
# auch bei sehr grossem Bucket (Listing allein kann das Step-Timeout sprengen)
# jeder Lauf realen Fortschritt macht und der naechste Lauf fortsetzt.
known = set(new) | SKIP
remote_seen = set()
orphan_count = 0
batch = []
def flush_delete(batch, tmp, tag):
    if not batch: return
    p = os.path.join(tmp, tag + '.txt')
    open(p, 'w').write('\n'.join(batch) + '\n')
    rc('delete', remote, '--files-from', p, '--transfers', '32', check=False)
print(f'files {len(new)}, changed/new {len(changed)}', flush=True)
if changed and not dry:
    open(tmp + '/list.txt', 'w').write('\n'.join(changed) + '\n')
    rc('copy', out, remote, '--files-from', tmp + '/list.txt', ('--size-only' if not old else '--ignore-times'), '--no-traverse', '--transfers', '8', '--checkers', '8')
    print('upload done', flush=True)
if dry: sys.exit(0)
proc = subprocess.Popen(['rclone', 'lsf', remote, '-R', '--files-only', '--fast-list', '--retries', '3'],
                        env=env, stdout=subprocess.PIPE, text=True)
bn = 0
for line in proc.stdout:
    k = line.rstrip('\n')
    if not k: continue
    remote_seen.add(k)
    if k not in known:
        orphan_count += 1
        batch.append(k)
        if len(batch) >= 500:
            bn += 1
            flush_delete(batch, tmp, f'del{bn}')
            print(f'deleted batch {bn} (500)', flush=True)
            batch = []
proc.wait()
if proc.returncode != 0:
    print('WARN: lsf abgebrochen, Loeschen der bisherigen Baende bleibt wirksam', flush=True)
flush_delete(batch, tmp, f'del{bn+1}')
# Manifest-basierte Reste (aeltere Manifeste), falls Listing unvollstaendig war
rest = sorted(k for k in set(old) if k not in known and k not in remote_seen)
if rest:
    print(f'{len(rest)} orphans from old manifest only, deleting', flush=True)
    for i in range(0, len(rest), 500):
        flush_delete(rest[i:i+500], tmp, f'delm{i//500}')
print(f'orphans deleted this run: {orphan_count + len(rest)}', flush=True)
json.dump(new, open(tmp + '/new.json', 'w'))
rc('copyto', tmp + '/new.json', remote + '/.manifest.json')
print('sync done', flush=True)
