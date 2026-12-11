#!/usr/bin/env python3
"""Download your duels.ink match history + game logs (and optionally replays) with your personal API token.

Usage:
  export TOKEN=...            # from https://duels.ink/account  ->  API Tokens   (or omit: you'll be prompted)
  python3 tools/download_my_games.py                # last 90 days of matchmaking games
  python3 tools/download_my_games.py --days 30
  python3 tools/download_my_games.py --all --replays

Output (folder my-games/):  game-logs.zip  (logs + match-history.csv; drop this on the Replay coach page)
Re-running only downloads games you don't have yet. The token is only ever sent to duels.ink.
Needs: python3 and curl. No other packages.
"""
import argparse, csv, datetime, getpass, gzip, io, json, os, subprocess, sys, tempfile, time, zipfile
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

ap = argparse.ArgumentParser()
ap.add_argument('--days', type=int, default=90, help='how many days back (default 90)')
ap.add_argument('--all', action='store_true', help='whole history')
ap.add_argument('--source', default='matchmaking', help="comma list of matchmaking,private,bot (default matchmaking)")
ap.add_argument('--replays', action='store_true', help='also download .replay.gz files')
ap.add_argument('--out', default='my-games')
ap.add_argument('--base', default='https://duels.ink', help=argparse.SUPPRESS)
a = ap.parse_args()

token = os.environ.get('TOKEN') or os.environ.get('DUELS_TOKEN') or getpass.getpass('Paste your duels.ink API token (hidden): ').strip()
if not token:
    sys.exit('No token given.')
BASE = a.base.rstrip('/'); HOST = urlparse(BASE).netloc
OUT = a.out; LOGS = os.path.join(OUT, 'logs'); REPS = os.path.join(OUT, 'replays')
os.makedirs(LOGS, exist_ok=True)
if a.replays: os.makedirs(REPS, exist_ok=True)
# keep the token out of the process list: pass it to curl through a private header file
hf = tempfile.NamedTemporaryFile('w', delete=False, suffix='.hdr'); os.chmod(hf.name, 0o600)
hf.write(f'Authorization: Bearer {token}\n'); hf.close()
import atexit; atexit.register(lambda: os.path.exists(hf.name) and os.remove(hf.name))

def curl(url, method='GET', body=None, out=None, auth=None, tries=6):
    if auth is None: auth = urlparse(url).netloc == HOST          # never send the token elsewhere
    for i in range(tries):
        cmd = ['curl', '-sS', '-L', '--max-time', '120', '-D', '-', '-X', method, '-A', 'duels-games-downloader']
        if auth: cmd += ['-H', '@' + hf.name]
        if body is not None: cmd += ['-H', 'Content-Type: application/json', '--data-binary', '@-']
        if out: cmd += ['-o', out]
        cmd.append(url)
        r = subprocess.run(cmd, input=(json.dumps(body).encode() if body is not None else None), capture_output=True)
        head, _, payload = r.stdout.rpartition(b'\r\n\r\n') if not out else (r.stdout, b'', b'')
        if out: head = r.stdout
        status = 0
        for line in head.split(b'\r\n'):
            if line.startswith(b'HTTP/'): status = int(line.split()[1])
        if status == 429:
            wait = 5
            for line in head.split(b'\r\n'):
                if line.lower().startswith(b'retry-after:'):
                    try: wait = int(line.split(b':')[1]) + 1
                    except ValueError: pass
            print(f'  rate limited, waiting {wait}s'); time.sleep(wait); continue
        if r.returncode != 0 or status >= 500 or status == 0:
            time.sleep(2 * (i + 1)); continue
        if status == 401: sys.exit('401: the token was rejected. Create a fresh one at https://duels.ink/account (API Tokens).')
        if status >= 400: raise RuntimeError(f'HTTP {status} for {urlparse(url).path}')
        return payload
    raise RuntimeError('giving up on ' + urlparse(url).path)

# ---- 1. match history (incremental) ----
hist_path = os.path.join(OUT, 'history.jsonl')
rows = {}
if os.path.exists(hist_path):
    for line in open(hist_path):
        if line.strip():
            r = json.loads(line); rows[r['game_id']] = r
since = None
if not a.all:
    since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=a.days)).strftime('%Y-%m-%dT00:00:00Z')
if rows and not a.all:
    newest = max(r.get('ended_at') or '' for r in rows.values())
    if newest: since = max(since, (datetime.datetime.fromisoformat(newest.replace('Z', '+00:00')) - datetime.timedelta(days=1)).strftime('%Y-%m-%dT%H:%M:%SZ'))
cursor, new = None, 0
while True:
    q = f'format=json&limit=250&source={a.source}' + (f'&from={since}' if since else '') + (f'&cursor={cursor}' if cursor else '')
    page = json.loads(curl(f'{BASE}/api/me/match-history?{q.replace("|", "%7C")}'))
    for g in page['games']:
        if g['game_id'] not in rows: new += 1
        rows[g['game_id']] = g
    print(f'  history: {len(rows)} games ({new} new)')
    cursor = page.get('next_cursor')
    if not cursor: break
    time.sleep(3.2)                                                   # 20 requests / minute limit
with open(hist_path, 'w') as f:
    for g in rows.values(): f.write(json.dumps(g) + '\n')
games = [g for g in rows.values() if g.get('result') in ('win', 'loss', 'draw')]
print(f'{len(games)} finished games in history')

# ---- 2. manifests + downloads ----
def have(d, gid): return any(n.startswith(gid) for n in os.listdir(d)) if os.path.isdir(d) else False
def fetch(kind, ids, dest):
    got = 0
    for i in range(0, len(ids), 500):
        chunk = ids[i:i + 500]
        man = json.loads(curl(f'{BASE}/api/me/bulk-{kind}', 'POST', {'ids': chunk}))
        files = man.get('files', [])
        if man.get('missing'): print(f'  {len(man["missing"])} {kind} unavailable (expired or not ready)')
        def one(f):
            try: curl(f['url'], out=os.path.join(dest, os.path.basename(f['filename']))); return 1
            except Exception as e: print('  failed', f['filename'], e); return 0
        with ThreadPoolExecutor(3) as ex: got += sum(ex.map(one, files))     # concurrency cap is 3
        print(f'  {kind}: {got} downloaded')
        time.sleep(2.5)
    return got
need = [g['game_id'] for g in games if not have(LOGS, g['game_id'])]
print(f'downloading {len(need)} game logs'); fetch('gamelogs', need, LOGS) if need else None
if a.replays:
    rneed = [g['replay_id'] for g in games if g.get('replay_id') and not have(REPS, g['game_id'])]
    print(f'downloading {len(rneed)} replays'); fetch('replays', rneed, REPS) if rneed else None

# ---- 3. package for the Replay coach ----
cols = []
for g in games:
    for k in g:
        if k not in cols: cols.append(k)
csv_path = os.path.join(OUT, 'match-history.csv')
with open(csv_path, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
    for g in games: w.writerow({k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in g.items()})
zp = os.path.join(OUT, 'game-logs.zip')
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for n in sorted(os.listdir(LOGS)): z.write(os.path.join(LOGS, n), 'logs/' + n)
    z.write(csv_path, 'match-history.csv')
print(f'\nDone. Drop {zp} onto the Replay coach page.  ({len([n for n in os.listdir(LOGS)])} logs)')
