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
keep = sorted(set(new) | SKIP)
print(f'files {len(new)}, changed/new {len(changed)}', flush=True)
if changed and not dry:
    open(tmp + '/list.txt', 'w').write('\n'.join(changed) + '\n')
    rc('copy', out, remote, '--files-from', tmp + '/list.txt', ('--size-only' if not old else '--ignore-times'), '--no-traverse', '--transfers', '8', '--checkers', '8')
    print('upload done', flush=True)
if dry: sys.exit(0)
# Heilung per purge mit Excludes: purge loescht beim Durchlaufen (streaming),
# haengt also nicht wie ein gepuffertes Gesamt-Listing. -vv/--stats macht
# Fortschritt und Fehler im Actions-Log sichtbar.
# rclone delete loescht nur Dateien, unterstuetzt Excludes und loescht beim
# Durchlaufen (kein gepuffertes Gesamt-Listing). -vv/--stats zeigt im Log,
# ob das Wasmer-Listing laeuft oder haengt.
del_cmd = ['rclone', 'delete', remote, '--retries', '1', '--low-level-retries', '2',
           '--contimeout', '10s', '--timeout', '45s', '--transfers', '32', '--checkers', '8',
           '-vv', '--stats', '15s', '--stats-one-line', '--rmdirs']
for k in keep:
    del_cmd += ['--exclude', k]
if old:
    gone = sorted(k for k in old if k not in set(new) and k not in SKIP)
    for i in range(0, len(gone), 500):
        p = os.path.join(tmp, f'delm{i//500}.txt')
        open(p, 'w').write('\n'.join(gone[i:i+500]) + '\n')
        rc('delete', remote, '--files-from', p, '--transfers', '32', check=False)
# Deterministische Liste (aus Repo-Historie rekonstruiert): loescht bekannte
# Alt-Pfade ohne Bucket-Listing. Nur im Maintenance-Modus aktiv.
maint = os.path.exists(os.path.join(os.path.dirname(out), 'MAINTENANCE'))
listf = os.path.join(os.path.dirname(out), 'maintenance-delpaths.txt')
if maint and os.path.exists(listf):
    dl = [l.strip() for l in open(listf) if l.strip() and l.strip() not in set(new) and l.strip() not in SKIP]
    print(f'maintenance list delete: {len(dl)} paths', flush=True)
    for i in range(0, len(dl), 500):
        p = os.path.join(tmp, f'dellist{i//500}.txt')
        open(p, 'w').write('\n'.join(dl[i:i+500]) + '\n')
        r = rc('delete', remote, '--files-from', p, '--no-traverse', '--transfers', '32', check=False)
        print(f'list batch {i//500} rc={r.returncode}', flush=True)
        if r.returncode != 0:
            print((r.stderr or '')[-1500:], flush=True)
proc = subprocess.run(del_cmd, env=env, capture_output=True, text=True)
sys.stderr.write(proc.stderr[-4000:])
print(f'delete rc={proc.returncode}', flush=True)
json.dump(new, open(tmp + '/new.json', 'w'))
rc('copyto', tmp + '/new.json', remote + '/.manifest.json')
print('sync done', flush=True)
