"""Coach lab: backtest coaching claims against duels.ink ladder history.

Reads the weekly files the nightly fetch caches in work/wk/ (no new requests) and card data from
site/data/cards.json. Writes coach/lab/results/ladder.json. Run from the repo root:
    python3 scripts/lab/ladder_lab.py
Not part of the site build.
"""
import json, glob, math, os, re, statistics as st
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CARDS = json.load(open(f'{ROOT}/site/data/cards.json'))   # id -> [name, cost, type, inkable]
OUT = f'{ROOT}/coach/lab/results'
os.makedirs(OUT, exist_ok=True)


def weeks(q):
    fs = sorted(glob.glob(f'{ROOT}/work/wk/core-{q}_*.json'))
    return [(re.search(r'(\d{4}-\d\d-\d\d)', f).group(1), json.load(open(f))) for f in fs]


def wilson(w, n, z=1.96):
    if not n: return None
    p = w / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z / d * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * (c - h), 1), round(100 * (c + h), 1)]


def spearman(a, b):
    def rk(x):
        o = sorted(range(len(x)), key=lambda i: x[i]); r = [0] * len(x)
        for i, j in enumerate(o): r[j] = i
        return r
    if len(a) < 3: return None
    ra, rb = rk(a), rk(b)
    return round(st.correlation(ra, rb), 3)


def slugmap(W):
    return {p['id']: (p.get('archetypeSlug') or p['name']) for p in W['profiles']}


def deck_table(W):
    """slug -> [wins, games] for the week, merging variants of one archetype."""
    t = defaultdict(lambda: [0, 0])
    for p in W['profiles']:
        s = p.get('archetypeSlug') or p['name']
        t[s][0] += p['wins']; t[s][1] += p['gamesPlayed']
    return t


def mu_table(W):
    """(slugA, slugB) -> [winsA, games], both directions, mirrors dropped."""
    sm = slugmap(W); t = defaultdict(lambda: [0, 0])
    for r in W['archetypeMatchups']:
        a, b = sm.get(r['archetypeIdA']), sm.get(r['archetypeIdB'])
        if not a or not b or a == b: continue
        t[(a, b)][0] += r['winsA']; t[(a, b)][1] += r['games']
        t[(b, a)][0] += r['games'] - r['winsA']; t[(b, a)][1] += r['games']
    return t


def first_player(q, W8):
    rows = []
    for d, W in W8:
        s = W['activity'].get('playDrawStats') or {}
        if 'first' in s: rows.append((d, W['activity']['totalGames'], s['first']))
    n = sum(r[1] for r in rows)
    avg = sum(r[1] * r[2] for r in rows) / n if n else None
    return dict(weeks=len(rows), games=n, first_wr=round(avg, 2) if avg else None,
                by_week=[[d, round(f, 1)] for d, _, f in rows])


def bucket(cost):
    return str(cost) if cost < 6 else '6+'


def mulligan_and_ink(W8):
    """Keep-vs-bottom and inked-by-turn-3 win rates by card cost and inkability, on play and draw."""
    res = {}
    for side in ('cardsOnPlay', 'cardsOnDraw'):
        agg = defaultdict(lambda: defaultdict(float))
        for _, W in W8:
            for arch, cards in W['archetypeOpening'][side].items():
                for cid, s in cards.items():
                    c = CARDS.get(cid)
                    if not c: continue
                    key = (bucket(c[1]), 'inkable' if c[3] else 'uninkable')
                    A = agg[key]
                    for f in ('inOpenerN', 'inOpenerWonN', 'keptN', 'keptWonN', 'tossedN', 'tossedWonN',
                              'inkedByT3N', 'inkedByT3WonN', 'playedByT3N', 'playedByT3WonN'):
                        A[f] += s.get(f, 0) or 0
        rows = []
        for (b, ik), A in sorted(agg.items()):
            wr = lambda w, n: round(100 * A[w] / A[n], 1) if A[n] else None
            rows.append(dict(cost=b, ink=ik, opener=int(A['inOpenerN']),
                             keep_rate=round(100 * A['keptN'] / (A['keptN'] + A['tossedN']), 1) if A['keptN'] + A['tossedN'] else None,
                             kept_wr=wr('keptWonN', 'keptN'), tossed_wr=wr('tossedWonN', 'tossedN'),
                             inked_t3_wr=wr('inkedByT3WonN', 'inkedByT3N'), inked_t3_n=int(A['inkedByT3N']),
                             played_t3_wr=wr('playedByT3WonN', 'playedByT3N'), opener_wr=wr('inOpenerWonN', 'inOpenerN')))
        for r in rows:
            r['keep_minus_toss'] = round(r['kept_wr'] - r['tossed_wr'], 1) if r['kept_wr'] is not None and r['tossed_wr'] is not None else None
            r['inked_minus_opener'] = round(r['inked_t3_wr'] - r['opener_wr'], 1) if r['inked_t3_wr'] is not None and r['opener_wr'] is not None else None
        res[side] = rows
    return res


def shrink(w, n, k, prior=50.0):
    return (100 * w + prior * k) / (n + k)


def persistence(W8, table_fn, min_next=40):
    """How well does this week's win rate predict next week's? Compare ways of weighting the past."""
    T = [(d, table_fn(W)) for d, W in W8]
    ks = [0, 10, 25, 50, 100, 200, 400]
    halves = [None, 1, 2, 4]          # None = last week only; else exponential half-life in weeks
    err = defaultdict(lambda: [0.0, 0.0])
    for i in range(1, len(T) - 1):        # skip week 0 (release week) as a target too
        nxt = T[i + 1][1]
        for key, (wn, nn) in nxt.items():
            if nn < min_next: continue
            actual = 100 * wn / nn
            for h in halves:
                w = n = 0.0
                for j in range(i, -1, -1) if h else [i]:
                    wt = 0.5 ** ((i - j) / h) if h else 1
                    x = T[j][1].get(key)
                    if x: w += wt * x[0]; n += wt * x[1]
                for k in ks:
                    pred = shrink(w, n, k) if n + k else 50
                    e = err[(h, k)]; e[0] += nn * (pred - actual) ** 2; e[1] += nn
    tab = sorted(([h, k, round(math.sqrt(s / c), 2)] for (h, k), (s, c) in err.items() if c), key=lambda r: r[2])
    best = tab[0] if tab else None
    return dict(best=dict(half_life_weeks=best[0], shrink_games=best[1], rmse=best[2]) if best else None,
                last_week_raw=next((r[2] for r in tab if r[0] is None and r[1] == 0), None),
                table=tab[:10])


def share_momentum(W8):
    """Does a deck's share change one week predict its change the next week (trend) or reverse (hype)?"""
    sh = []
    for d, W in W8:
        t = deck_table(W); tot = sum(v[1] for v in t.values())
        sh.append({k: 100 * v[1] / tot for k, v in t.items()})
    a, b = [], []
    for i in range(1, len(sh) - 1):
        for k in sh[i]:
            if k in sh[i - 1] and k in sh[i + 1] and sh[i][k] >= 2:
                a.append(sh[i][k] - sh[i - 1][k]); b.append(sh[i + 1][k] - sh[i][k])
    big = [(x, y) for x, y in zip(a, b) if x >= 1.5]
    return dict(pairs=len(a), corr=round(st.correlation(a, b), 3) if len(a) > 2 else None,
                after_jump_n=len(big), after_jump_mean_next=round(st.mean(y for _, y in big), 2) if big else None,
                after_jump_kept_rising=sum(1 for _, y in big if y > 0))


def field_ev_vs_raw(W8, k_mu, min_games=150):
    """Does a field-weighted matchup EV from week w rank decks better for week w+1 than raw week-w win rate?"""
    out = []
    for i in range(1, len(W8) - 1):
        D = deck_table(W8[i][1]); M = mu_table(W8[i][1]); N = deck_table(W8[i + 1][1])
        tot = sum(v[1] for v in D.values()); share = {k: v[1] / tot for k, v in D.items()}
        decks = [k for k, v in D.items() if v[1] >= min_games and N.get(k, [0, 0])[1] >= min_games]
        if len(decks) < 5: continue
        raw = [100 * D[k][0] / D[k][1] for k in decks]
        ev = []
        for k in decks:
            s = w = 0.0
            for o, so in share.items():
                if o == k: continue
                x = M.get((k, o), [0, 0])
                s += so * shrink(x[0], x[1], k_mu); w += so
            ev.append(s / w if w else 50)
        nxt = [100 * N[k][0] / N[k][1] for k in decks]
        out.append(dict(week=W8[i + 1][0], decks=len(decks), raw_rho=spearman(raw, nxt), ev_rho=spearman(ev, nxt)))
    m = lambda f: round(st.mean(r[f] for r in out if r[f] is not None), 3) if out else None
    return dict(weeks=out, mean_raw_rho=m('raw_rho'), mean_ev_rho=m('ev_rho'))


def main():
    R = {}
    for q in ('bo1', 'bo3'):
        W8 = weeks(q)
        if len(W8) < 3: continue
        r = dict(weeks=[d for d, _ in W8])
        r['first_player'] = first_player(q, W8)
        r['opening'] = mulligan_and_ink(W8)
        r['deck_persistence'] = persistence(W8, deck_table, 100)
        r['matchup_persistence'] = persistence(W8, mu_table, 40)
        r['share_momentum'] = share_momentum(W8)
        kb = (r['matchup_persistence']['best'] or {}).get('shrink_games', 50)
        r['field_ev_vs_raw'] = field_ev_vs_raw(W8, kb)
        R[q] = r
    json.dump(R, open(f'{OUT}/ladder.json', 'w'), indent=1)
    print('ladder lab ok', {q: len(r['weeks']) for q, r in R.items()})


if __name__ == '__main__':
    main()
