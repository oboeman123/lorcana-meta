/* Coach lab: does the mulligan trainer's scoring match what wins?
   1. Own games (private, my-games/): score the final hand with the trainer's val(); does a higher score win more?
      Replay each mulligan through the trainer: when you matched its best choice, did you win more?
   2. Ladder (work/wk): pooled win rate when a card was kept vs put back, by cost and inkable, on the play and draw.
   The trainer's val/ev/rng functions are read from web/mulligan_body.html so the test always checks the live code.
   Writes coach/lab/results/mulligan.json (ladder part only, public) and my-games/lab/mulligan.json (private).
   Run from the repo root: node scripts/lab/mull_lab.js */
const fs = require('fs'), zlib = require('zlib'), path = require('path'), vm = require('vm');
const ROOT = path.resolve(__dirname, '../..'), G = ROOT + '/my-games', WK = ROOT + '/work/wk';
const CARDS = JSON.parse(fs.readFileSync(ROOT + '/site/data/cards.json'));
const BYNAME = {}; for (const [id, c] of Object.entries(CARDS)) BYNAME[c[0]] = id;

// --- trainer functions, taken from the page ---
const page = fs.readFileSync(process.env.MULL_PAGE || ROOT + '/web/mulligan_body.html', 'utf8');
const i0 = page.indexOf('\nfunction val('), i1 = page.indexOf('\nconst sig=', i0); if (i0 < 0 || i1 < 0) throw new Error('trainer functions not found');
const T = {}; vm.createContext(T);
vm.runInContext(page.slice(i0, i1) + '\nthis.val=val;this.ev=ev;', T);
const ALL = 128;
function trainer(hand, rest, key) {
  const sig = m => hand.filter((_, i) => m >> i & 1).map(c => c.id).sort().join('|'), cache = {}, vs = []; let bv = -1e9;
  for (let m = 0; m < ALL; m++) { const g = sig(m); if (!(g in cache)) cache[g] = T.ev(hand, m, rest, key, 200); vs[m] = cache[g]; if (vs[m] > bv) bv = vs[m] }
  return { vs, bv };
}
const wil = (w, n, z = 1.96) => { if (!n) return null; const p = w / n, d = 1 + z * z / n, c = (p + z * z / (2 * n)) / d, h = z / d * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return [Math.round(100 * (c - h)), Math.round(100 * (c + h))] };
const W = a => { const w = a.filter(g => g.win).length; return { n: a.length, wr: a.length ? Math.round(100 * w / a.length) : null, ci: wil(w, a.length) } };
const seatAdj = (A, B) => { let s = 0, t = 0; for (const f of [true, false]) { const a = A.filter(g => g.first === f), b = B.filter(g => g.first === f); if (a.length < 5 || b.length < 5) continue; const wa = a.filter(g => g.win).length / a.length, wb = b.filter(g => g.win).length / b.length, k = Math.min(a.length, b.length); s += k * (wa - wb); t += k } return t ? Math.round(1000 * s / t) / 10 : null };

// --- 1. own games ---
let own = null;
if (fs.existsSync(G + '/match-history.csv') && fs.existsSync(G + '/logs')) {
  const ctx = { console, module: { exports: {} } }; vm.createContext(ctx);
  vm.runInContext(fs.readFileSync(ROOT + '/web/coach-core.js', 'utf8'), ctx); vm.runInContext(fs.readFileSync(ROOT + '/web/analyze.js', 'utf8'), ctx);
  ctx.module.exports.setData(CARDS, JSON.parse(fs.readFileSync(ROOT + '/site/data/archetypes.json')));
  const analyzeGame = vm.runInContext('analyzeGame', ctx);
  const csv = t => { const rows = []; let r = [], f = '', q = false; for (let i = 0; i < t.length; i++) { const c = t[i]; if (q) { if (c === '"') { if (t[i + 1] === '"') { f += '"'; i++ } else q = false } else f += c } else if (c === '"') q = true; else if (c === ',') { r.push(f); f = '' } else if (c === '\n') { r.push(f); rows.push(r); r = []; f = '' } else if (c !== '\r') f += c } if (f || r.length) { r.push(f); rows.push(r) } const h = rows.shift(); return rows.filter(x => x.length === h.length).map(x => Object.fromEntries(h.map((k, i) => [k, x[i]]))) };
  const H = {}; for (const r of csv(fs.readFileSync(G + '/match-history.csv', 'utf8'))) H[r.gamelog_filename] = r;
  const mk = id => { const c = CARDS[id]; return c ? { id, name: c[0], cost: c[1], ink: !!c[3], type: c[2] } : null };
  const games = [];
  /* opponent speed from colours: share-weighted average card cost of ladder decks with those inks */
  const SP = {}; for (const x of JSON.parse(fs.readFileSync(ROOT + '/site/data/bo3.json')).decks) { const k = (x.colors || []).map(c => c.toLowerCase()).sort().join('/'); const o = SP[k] = SP[k] || { s: 0, w: 0 }; o.s += x.avgc * (x.share || 1); o.w += (x.share || 1) }
  const oppSpeed = col => { const k = String(col || '').toLowerCase().split('/').map(x => x.trim()).sort().join('/'), o = SP[k]; if (!o) return ''; const a = o.s / o.w; return a < 2.9 ? 'fast' : a > 3.6 ? 'slow' : '' };
  for (const f of fs.readdirSync(G + '/logs').filter(x => /\.(gz|json)$/.test(x))) {
    const h = H[f]; if (!h || !h.your_decklist) continue;
    let b = fs.readFileSync(path.join(G, 'logs', f)); if (b[0] === 0x1f) b = zlib.gunzipSync(b);
    let A; try { A = analyzeGame(JSON.parse(b), { your_player: +h.your_player || 0 }, { LAD: {} }) } catch (e) { continue }
    if (!A || A.meta.win == null || !A.mull || !A.initial || A.initial.length !== 7) continue;
    let dl; try { dl = JSON.parse(h.your_decklist) } catch (e) { continue }
    const deck = []; dl.forEach(x => { const c = mk(x.cardId); if (c) for (let k = 0; k < x.count; k++) deck.push(c) });
    const hand = A.initial.map(n => BYNAME[n] && mk(BYNAME[n])); if (hand.some(x => !x) || deck.length < 50) continue;
    const rest = deck.slice(); hand.forEach(c => { const i = rest.findIndex(x => x.id === c.id); if (i >= 0) rest.splice(i, 1) });
    let mask = 0; const used = new Set(); (A.mull.toss || []).forEach(t => { const i = hand.findIndex((c, j) => !used.has(j) && c.name === t); if (i >= 0) { used.add(i); mask |= 1 << i } });
    const final = hand.filter((_, i) => !(mask >> i & 1)).concat((A.mull.drawn || []).map(n => BYNAME[n] && mk(BYNAME[n])).filter(Boolean));
    const key = new Set(); key.first = A.meta.first; key.vs = oppSpeed(h.opp_deck_colors); const tr = trainer(hand, rest, key), regret = Math.max(0, tr.bv - tr.vs[mask]);
    const keepCards = hand.filter((_, i) => !(mask >> i & 1));
    games.push({ vs: key.vs, win: A.meta.win, first: A.meta.first, regret, put: (A.mull.toss || []).length, fval: final.length === 7 ? T.val(final, key) : null,
      ink: final.filter(c => c.ink).length, early: final.filter(c => c.cost >= 1 && c.cost <= 3).length, big: final.filter(c => c.cost >= 5).length,
      hand, mask, best: tr.vs.indexOf(tr.bv) });
  }
  const q = games.filter(g => g.fval != null).map(g => g.fval).sort((a, b) => a - b), cut = p => q[Math.floor(p * (q.length - 1))];
  const lo = cut(1 / 3), hi = cut(2 / 3);
  const A_ = games.filter(g => g.regret <= 1.5), D_ = games.filter(g => g.regret > 4);
  /* per-card disagreements: the trainer says keep, you put it back (and the other way), by cost */
  const dis = {}; games.forEach(g => g.hand.forEach((c, i) => { const you = g.mask >> i & 1, tb = g.best >> i & 1; if (you === tb) return; const b = (you ? 'trainer keep, you put back' : 'trainer put back, you kept') + ' · cost ' + (c.cost >= 5 ? '5+' : c.cost); (dis[b] = dis[b] || []).push(g) }));
  own = {
    n: games.length,
    final_hand_score: { low: W(games.filter(g => g.fval != null && g.fval <= lo)), mid: W(games.filter(g => g.fval > lo && g.fval < hi)), high: W(games.filter(g => g.fval != null && g.fval >= hi)), cut: [lo, hi] },
    matched_trainer: { matched: W(A_), off_by_a_lot: W(D_), seat_adjusted_gap: seatAdj(A_, D_) },
    ink_in_final: Object.fromEntries([[0, 2], [3, 3], [4, 4], [5, 5], [6, 7]].map(([a, b]) => [a === b ? '' + a : a + '-' + b, W(games.filter(g => g.ink >= a && g.ink <= b))])),
    early_in_final: Object.fromEntries([[0, 1], [2, 2], [3, 3], [4, 7]].map(([a, b]) => [a === b ? '' + a : a + '-' + b, W(games.filter(g => g.early >= a && g.early <= b))])),
    big_in_final: Object.fromEntries([[0, 0], [1, 1], [2, 7]].map(([a, b]) => [a === b ? '' + a : a + '+', W(games.filter(g => g.big >= a && g.big <= b))])),
    put_back: { you: +(games.reduce((s, g) => s + g.put, 0) / games.length).toFixed(2), trainer: +(games.reduce((s, g) => s + [...Array(7).keys()].filter(i => g.best >> i & 1).length, 0) / games.length).toFixed(2) },
    vs_fast_early: { '4+ early plays': W(games.filter(g => g.vs === 'fast' && g.early >= 4)), '0-3 early plays': W(games.filter(g => g.vs === 'fast' && g.early <= 3)) },
    vs_other_early: { '4+ early plays': W(games.filter(g => g.vs !== 'fast' && g.early >= 4)), '0-3 early plays': W(games.filter(g => g.vs !== 'fast' && g.early <= 3)) },
    big_by_seat: { 'play, 1+ expensive': W(games.filter(g => g.first && g.big >= 1)), 'play, none': W(games.filter(g => g.first && !g.big)), 'draw, 1 expensive': W(games.filter(g => !g.first && g.big === 1)), 'draw, none': W(games.filter(g => !g.first && !g.big)) },
    disagreements: Object.fromEntries(Object.entries(dis).sort().map(([k, v]) => [k, W(v)])),
  };
  fs.mkdirSync(G + '/lab', { recursive: true }); fs.writeFileSync(G + '/lab/mulligan.json', JSON.stringify(own, null, 1));
}

// --- 2. ladder: kept vs put back by cost / inkable, pooled over decks and weeks ---
const lad = {};
for (const f of fs.readdirSync(WK).filter(x => x.startsWith('core-')).sort().slice(-8)) {
  const d = JSON.parse(fs.readFileSync(path.join(WK, f))), ao = d.archetypeOpening || {};
  for (const [seat, key] of [['play', 'cardsOnPlay'], ['draw', 'cardsOnDraw']]) for (const per of Object.values(ao[key] || {})) for (const [id, s] of Object.entries(per)) {
    const c = CARDS[id]; if (!c || !s.keptN || !s.tossedN) continue;
    const b = seat + ' · ' + (c[1] >= 6 ? '6+' : c[1]) + (c[3] ? '' : ' · cannot ink'), x = lad[b] = lad[b] || { kn: 0, kw: 0, tn: 0, tw: 0, diff: 0, wt: 0 };
    x.kn += s.keptN; x.kw += s.keptWonN; x.tn += s.tossedN; x.tw += s.tossedWonN;
    const k = 1 / (1 / s.keptN + 1 / s.tossedN); x.diff += k * (s.keptWonN / s.keptN - s.tossedWonN / s.tossedN); x.wt += k;
  }
}
const ladder = Object.fromEntries(Object.entries(lad).sort().map(([k, x]) => [k, { kept_rate: Math.round(100 * x.kn / (x.kn + x.tn)), keep_minus_putback: Math.round(1000 * x.diff / x.wt) / 10, n: x.kn + x.tn }]));
fs.mkdirSync(ROOT + '/coach/lab/results', { recursive: true });
fs.writeFileSync(ROOT + '/coach/lab/results/mulligan.json', JSON.stringify({ note: 'Win rate when a card was kept minus when it was put back, same deck and card, pooled. Confounded: a card is kept more often in hands that are good anyway.', ladder }, null, 1));
console.log(JSON.stringify({ own: own && Object.fromEntries(Object.entries(own).filter(([k]) => k !== 'disagreements')), disagreements: own && own.disagreements, ladder }, null, 1));
