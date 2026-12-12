"""Coach lab: forecast ledger. Every checkable prediction the coach makes goes in
coach/lab/forecasts.jsonl with a probability, then gets resolved and scored (Brier score and calibration).

  python3 scripts/lab/forecast.py add '{"q": "...", "p": 0.6, "topic": "ccq-980288", "resolve_by": "2026-12-14", "how": "..."}'
  python3 scripts/lab/forecast.py resolve <id> 1|0          # 1 = happened
  python3 scripts/lab/forecast.py ladder                    # predict next week's ladder deck win rates (auto-resolved later)
  python3 scripts/lab/forecast.py score                     # resolve ladder forecasts that can be, write results/forecasts.json

Run from the repo root. Not part of the site build.
"""
import json, sys, os, glob, re, math, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LEDGER = f'{ROOT}/coach/lab/forecasts.jsonl'
OUT = f'{ROOT}/coach/lab/results'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def load():
    if not os.path.exists(LEDGER): return []
    return [json.loads(l) for l in open(LEDGER) if l.strip()]


def save(rows):
    with open(LEDGER, 'w') as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')


def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='minutes')


def add(spec):
    rows = load(); r = json.loads(spec)
    assert 0 < r['p'] < 1 and r.get('q'), 'need q and 0<p<1'
    r.setdefault('kind', 'binary'); r['id'] = f"f{len(rows) + 1:04d}"; r['made'] = now(); r['outcome'] = None
    rows.append(r); save(rows); print('added', r['id'])


def resolve(fid, val):
    rows = load()
    for r in rows:
        if r['id'] == fid:
            r['outcome'] = int(val); r['resolved'] = now(); save(rows); print('resolved', fid, val); return
    sys.exit('no such id ' + fid)


def ladder():
    """Predict next week's win rate for each deck with 300+ games, using the rule the ladder lab found best."""
    import ladder_lab as L
    res = json.load(open(f'{OUT}/ladder.json'))
    rows = load(); have = {(r.get('queue'), r.get('week'), r.get('deck')) for r in rows if r.get('kind') == 'ladder-wr'}
    for q in ('bo1', 'bo3'):
        W = L.weeks(q)
        if not W: continue
        last = W[-1][0]; target = (datetime.date.fromisoformat(last) + datetime.timedelta(days=7)).isoformat()
        best = res[q]['deck_persistence']['best'] or {'shrink_games': 0}
        T = L.deck_table(W[-1][1])
        for deck, (w, n) in T.items():
            if n < 300 or (q, target, deck) in have: continue
            pred = L.shrink(w, n, best['shrink_games'])
            rows.append(dict(kind='ladder-wr', id=f"f{len(rows) + 1:04d}", made=now(), queue=q, week=target, deck=deck,
                             q=f"{deck} {q} win rate in week of {target}", pred=round(pred, 2), naive=round(100 * w / n, 2), outcome=None))
    save(rows); print('ladder forecasts', sum(1 for r in rows if r.get('kind') == 'ladder-wr'))


def score():
    import ladder_lab as L
    rows = load()
    tables = {}
    for r in rows:
        if r.get('kind') == 'ladder-wr' and r['outcome'] is None:
            key = (r['queue'], r['week'])
            if key not in tables:
                f = f"{ROOT}/work/wk/core-{r['queue']}_{r['week']}.json"
                # only score a week once it is over (the file exists and the week has ended)
                done = os.path.exists(f) and datetime.date.fromisoformat(r['week']) + datetime.timedelta(days=7) <= datetime.date.today()
                tables[key] = L.deck_table(json.load(open(f))) if done else None
            T = tables[key]
            if T and T.get(r['deck'], [0, 0])[1] >= 100:
                w, n = T[r['deck']]; r['outcome'] = round(100 * w / n, 2); r['n'] = n; r['resolved'] = now()
    save(rows)
    B = [r for r in rows if r.get('kind', 'binary') == 'binary' and r['outcome'] is not None]
    bins = {}
    for r in B:
        b = min(9, int(r['p'] * 10)); x = bins.setdefault(b, [0, 0, 0.0]); x[0] += 1; x[1] += r['outcome']; x[2] += r['p']
    Lw = [r for r in rows if r.get('kind') == 'ladder-wr' and r['outcome'] is not None]
    rm = lambda f: round(math.sqrt(sum((r[f] - r['outcome']) ** 2 for r in Lw) / len(Lw)), 2) if Lw else None
    S = dict(
        binary=dict(resolved=len(B), open=sum(1 for r in rows if r.get('kind', 'binary') == 'binary' and r['outcome'] is None),
                    brier=round(sum((r['p'] - r['outcome']) ** 2 for r in B) / len(B), 3) if B else None,
                    brier_if_always_50=0.25,
                    calibration=[dict(bucket=f"{10 * b}-{10 * b + 10}%", n=x[0], said=round(100 * x[2] / x[0]), happened=round(100 * x[1] / x[0])) for b, x in sorted(bins.items())]),
        ladder=dict(resolved=len(Lw), open=sum(1 for r in rows if r.get('kind') == 'ladder-wr' and r['outcome'] is None),
                    rmse_model=rm('pred'), rmse_last_week_raw=rm('naive')))
    json.dump(S, open(f'{OUT}/forecasts.json', 'w'), indent=1); print(json.dumps(S))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    c = sys.argv[1] if len(sys.argv) > 1 else 'score'
    if c == 'add': add(sys.argv[2])
    elif c == 'resolve': resolve(sys.argv[2], sys.argv[3])
    elif c == 'ladder': ladder()
    else: score()
