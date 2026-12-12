"""Small card images for every card, keyed by full name, for the game review. cwd=work.
Usage: cardart.py (writes work/cardart.json; build_site.py copies it into the site)
Fetches each numbered Lorcast set once (one request per set, cached in work/cardart_cache.json,
refreshed weekly or when a new set appears) and writes cardart.json:
{"card name - version" (lower case, straight apostrophes, no accents): "<small image id>"}; the page builds the URL
https://cards.lorcast.io/card/digital/small/crd_<id>."""
import json, os, re, subprocess, sys, time, datetime, unicodedata


def norm(n):
    n = unicodedata.normalize('NFD', n.replace('\u2019', "'").replace('\u2018', "'")).lower()
    return ''.join(ch for ch in n if not unicodedata.combining(ch))

UA = 'lorcana-prep (personal deck tool)'
CACHE = 'cardart_cache.json'


def get(url):
    for t in range(4):
        r = subprocess.run(['curl', '-sS', '--max-time', '40', '-A', UA, '-w', '\n%{http_code}', url], capture_output=True, text=True)
        body, _, code = r.stdout.rpartition('\n')
        if code == '200': return json.loads(body)
        if code == '404': return None
        time.sleep(2 * (t + 1))
    return None


cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {'sets': {}, 'fetched': {}}
sets = get('https://api.lorcast.com/v0/sets') or {}
codes = [s['code'] for s in sets.get('results', []) if re.fullmatch(r'\d+', s.get('code', ''))]
today = datetime.date.today()
for code in codes:
    when = cache['fetched'].get(code)
    if when and (today - datetime.date.fromisoformat(when)).days < 7 and code in cache['sets']: continue
    j = get(f'https://api.lorcast.com/v0/cards/search?q=set:{code}')
    if j and j.get('results'):
        m = {}
        for c in j['results']:
            u = ((c.get('image_uris') or {}).get('digital') or {}).get('small', '')
            k = re.search(r'/crd_([0-9a-f]+\.avif\?\d+)', u)
            if not k: continue
            name = c['name'] + (' - ' + c['version'] if c.get('version') else '')
            m[name] = k.group(1)
        cache['sets'][code] = m; cache['fetched'][code] = today.isoformat()
    time.sleep(0.5)
json.dump(cache, open(CACHE, 'w'), separators=(',', ':'))
out = {}
for code in sorted(cache['sets'], key=int):      # newer sets overwrite older prints of the same card
    out.update({norm(k): v for k, v in cache['sets'][code].items()})
json.dump(out, open('cardart.json', 'w'), separators=(',', ':'), ensure_ascii=False)
print('cardart ok', len(out), 'cards from', len(cache['sets']), 'sets', file=sys.stderr)
