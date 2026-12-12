/* Coach lab: test coaching claims against the player's own duels.ink games.
   Reads my-games/logs/*.logs.gz and my-games/match-history.csv (git-ignored, private).
   Writes my-games/lab/my_games.json and my-games/lab/REPORT.md (also git-ignored).
   Run from the repo root:  node scripts/lab/my_lab.js            Not part of the site build. */
const vm = require('vm'), fs = require('fs'), zlib = require('zlib'), path = require('path');
const ROOT = path.resolve(__dirname, '../..'), web = ROOT + '/web', site = ROOT + '/site', G = ROOT + '/my-games';
const ctx = { console, module: { exports: {} } }; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(web + '/coach-core.js', 'utf8'), ctx); vm.runInContext(fs.readFileSync(web + '/analyze.js', 'utf8'), ctx);
const rd = f => JSON.parse(fs.readFileSync(site + '/data/' + f));
ctx.module.exports.setData(rd('cards.json'), rd('archetypes.json'));
const analyzeGame = vm.runInContext('analyzeGame', ctx), info = ctx.module.exports.info, canon = ctx.module.exports.canon;
const CARDS = rd('cards.json'), BYNAME = {}; for (const [id, c] of Object.entries(CARDS)) BYNAME[c[0]] = c;
const card = n => BYNAME[n] || null;

// --- match history (CSV with quoted fields) ---
function csv(t) {
  const rows = []; let r = [], f = '', q = false;
  for (let i = 0; i < t.length; i++) {
    const c = t[i];
    if (q) { if (c === '"') { if (t[i + 1] === '"') { f += '"'; i++ } else q = false } else f += c }
    else if (c === '"') q = true; else if (c === ',') { r.push(f); f = '' } else if (c === '\n') { r.push(f); rows.push(r); r = []; f = '' } else if (c !== '\r') f += c;
  }
  if (f || r.length) { r.push(f); rows.push(r) }
  const h = rows.shift(); return rows.filter(x => x.length === h.length).map(x => Object.fromEntries(h.map((k, i) => [k, x[i]])));
}
const H = {}; try { for (const r of csv(fs.readFileSync(G + '/match-history.csv', 'utf8'))) H[r.gamelog_filename] = r } catch (e) { }

// --- per-game features ---
const games = [];
for (const f of fs.readdirSync(G + '/logs').filter(x => x.endsWith('.gz') || x.endsWith('.json'))) {
  let b = fs.readFileSync(path.join(G, 'logs', f)); if (b[0] === 0x1f) b = zlib.gunzipSync(b);
  let raw; try { raw = JSON.parse(b) } catch (e) { continue }
  const h = H[f] || {};
  let A; try { A = analyzeGame(raw, { your_player: +h.your_player || 0 }, { LAD: {} }) } catch (e) { continue }
  if (!A || A.meta.win == null) continue;
  const toss = (A.mull && A.mull.toss) || [], drawn = (A.mull && A.mull.drawn) || [];
  const hand = (A.initial || []).slice(); toss.forEach(t => { const i = hand.indexOf(t); if (i >= 0) hand.splice(i, 1) }); hand.push(...drawn);
  const cs = hand.map(card).filter(Boolean);
  const own = A.rounds.filter(r => r.own), ok = own.filter(r => r.k <= 4);
  const inked = r => r.lines.some(l => l.startsWith('Inked'));
  const lore = r => (r.lore || '0-0').split('-').map(Number);
  const r4 = own.find(r => r.k === 4) || null, l4 = r4 ? lore(r4) : null;
  const poor = new Set(A.findings.filter(x => (x.kind === 'bad' || x.kind === 'warn') && x.strategy).map(x => x.strategy));
  games.push({
    id: f, date: A.meta.date, fmt: h.match_format || null, win: A.meta.win, first: A.meta.first, turns: A.meta.turns,
    mull: A.mull ? A.mull.n : null, inkable: cs.length === hand.length ? cs.filter(c => c[3]).length : null,
    cheap: cs.filter(c => c[1] <= 3 && c[2] !== 'location').length, big: cs.filter(c => c[1] >= 5).length,
    missEarly: ok.length >= 3 ? ok.filter(r => r.k <= 4 && !inked(r)).length : null,
    missT2: own.find(r => r.k === 2) ? !inked(own.find(r => r.k === 2)) : null,
    unspent: ok.length >= 3 ? ok.filter(r => r.k >= 2).reduce((s, r) => s + Math.max(0, (r.avail || 0) - (r.spent || 0)), 0) : null,
    loreLead4: l4 ? l4[0] - l4[1] : null, score: A.score, grade: A.grade, poor: [...poor],
    myColors: h.your_deck_colors || null, oppColors: h.opp_deck_colors || null,
  });
}

// --- stats helpers ---
const wil = (w, n, z = 1.96) => { if (!n) return null; const p = w / n, d = 1 + z * z / n, c = (p + z * z / (2 * n)) / d, hh = z / d * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return [Math.round(100 * (c - hh)), Math.round(100 * (c + hh))] };
const W = a => { const w = a.filter(g => g.win).length; return { n: a.length, w, wr: a.length ? Math.round(100 * w / a.length) : null, ci: wil(w, a.length) } };
// play/draw-adjusted difference: weighted mean of (A-B) within each seat
function adj(A, B) {
  let s = 0, n = 0;
  for (const seat of [true, false]) {
    const a = A.filter(g => g.first === seat), b = B.filter(g => g.first === seat); if (a.length < 5 || b.length < 5) continue;
    const m = Math.min(a.length, b.length); s += m * (W(a).w / a.length - W(b).w / b.length); n += m;
  }
  return n ? Math.round(100 * s / n) : null;
}
const verdict = (A, B, expect) => {
  const a = W(A), b = W(B); if (a.n < 15 || b.n < 15) return 'too few games';
  const d = adj(A, B); if (d == null) return 'too few games';
  const sep = a.ci[0] > b.ci[1] || b.ci[0] > a.ci[1];
  if (Math.sign(d) === Math.sign(expect) && Math.abs(d) >= 3) return sep ? 'supported' : 'leans supported (not yet clear of noise)';
  if (Math.sign(d) === -Math.sign(expect) && Math.abs(d) >= 3) return sep ? 'contradicted' : 'leans against (not yet clear of noise)';
  return 'no clear difference';
};
const cmp = (id, claim, A, B, la, lb, expect) => ({ id, claim, a: { label: la, ...W(A) }, b: { label: lb, ...W(B) }, seat_adjusted_diff: adj(A, B), verdict: verdict(A, B, expect) });

const g = games, R = { games: g.length, from: g.map(x => x.date).sort()[0], to: g.map(x => x.date).sort().slice(-1)[0], overall: W(g), tests: [], by_grade: {}, findings: [] };
{const a = g.filter(x => x.first === true), b = g.filter(x => x.first === false), A = W(a), B = W(b), sep = A.ci && B.ci && (A.ci[0] > B.ci[1] || B.ci[0] > A.ci[1]);
 R.tests.push({ id: 'first-player', claim: 'Going first wins more often', a: { label: 'on the play', ...A }, b: { label: 'on the draw', ...B }, seat_adjusted_diff: A.wr - B.wr, verdict: A.wr - B.wr >= 3 ? (sep ? 'supported' : 'leans supported (not yet clear of noise)') : 'no clear difference' })}
const ik = g.filter(x => x.inkable != null);
R.tests.push(cmp('mull-ink', 'Kept hands with 3+ inkable cards win more than 0-2', ik.filter(x => x.inkable >= 3), ik.filter(x => x.inkable <= 2), '3+ inkable', '0-2 inkable', 1));
R.inkable_dist = Object.fromEntries([0,1,2,3,4,5,6,7].map(k => [k, W(ik.filter(x => x.inkable === k))]));
R.tests.push(cmp('mull-ink-high', 'Kept hands with 5+ inkable cards are fine (vs 3-4)', ik.filter(x => x.inkable >= 5), ik.filter(x => x.inkable >= 3 && x.inkable <= 4), '5+ inkable', '3-4 inkable', 0));
R.tests.push(cmp('mull-curve', 'Kept hands with 2+ plays costing 1-3 win more', ik.filter(x => x.cheap >= 2), ik.filter(x => x.cheap <= 1), '2+ cheap plays', '0-1 cheap plays', 1));
const me = g.filter(x => x.missEarly != null);
R.tests.push(cmp('ink-curve', 'Missing an ink drop in turns 1-4 loses games', me.filter(x => x.missEarly === 0), me.filter(x => x.missEarly >= 1), 'inked every turn 1-4', 'missed a drop', 1));
R.tests.push(cmp('ink-t2', 'Missing the turn-2 drop is costly', g.filter(x => x.missT2 === false), g.filter(x => x.missT2 === true), 'inked turn 2', 'missed turn 2', 1));
const us = g.filter(x => x.unspent != null);
R.tests.push(cmp('tempo-curve', 'Leaving 2+ ink unspent in turns 2-4 loses games', us.filter(x => x.unspent <= 1), us.filter(x => x.unspent >= 2), '0-1 unspent', '2+ unspent', 1));
const ll = g.filter(x => x.loreLead4 != null);
R.tests.push(cmp('stage-shift', 'Leading on lore after your turn 4 wins more (early board and lore matter)', ll.filter(x => x.loreLead4 > 0), ll.filter(x => x.loreLead4 < 0), 'ahead after T4', 'behind after T4', 1));
R.tests.push(cmp('mull-size', 'Bottoming 4+ cards is not worse than bottoming 0-3', g.filter(x => x.mull >= 4), g.filter(x => x.mull != null && x.mull <= 3), 'bottomed 4+', 'bottomed 0-3', 0));
for (const gr of ['A', 'B', 'C', 'D']) R.by_grade[gr] = W(g.filter(x => x.grade === gr));
// each "poor" coach finding: do flagged games actually lose more? (checks the analyzer's own advice)
const OUTC = new Set(['lore-race', 'review-why', 'turning-point', 'tilt']);
const ids = [...new Set(g.flatMap(x => x.poor))];
for (const s of ids) {
  const A = g.filter(x => x.poor.includes(s)), B = g.filter(x => !x.poor.includes(s));
  if (A.length < 15) continue;
  R.findings.push({ strategy: s, outcome_driven: OUTC.has(s), flagged: W(A), not_flagged: W(B), seat_adjusted_diff: adj(B, A), verdict: OUTC.has(s) ? 'outcome-driven (ignore)' : verdict(B, A, 1) });
}
R.findings.sort((a, b) => (b.seat_adjusted_diff || 0) - (a.seat_adjusted_diff || 0));

fs.mkdirSync(G + '/lab', { recursive: true });
fs.writeFileSync(G + '/lab/my_games.json', JSON.stringify(R, null, 1));
const L = [`# My games lab (private, not committed)`, ``, `${R.games} games, ${(R.from || '').slice(0, 10)} to ${(R.to || '').slice(0, 10)}. Overall ${R.overall.wr}% (${R.overall.ci.join('–')}).`, ``,
  `Differences are adjusted for play/draw. "Supported" means the 95% ranges do not overlap.`, ``, `| Claim | Group A | Group B | Diff | Verdict |`, `|---|---|---|---|---|`,
  ...R.tests.map(t => `| ${t.claim} | ${t.a.label}: ${t.a.wr}% (n=${t.a.n}) | ${t.b.label}: ${t.b.wr}% (n=${t.b.n}) | ${t.seat_adjusted_diff ?? '–'} | ${t.verdict} |`), ``,
  `## Inkable cards in the kept hand`, ``, ...Object.entries(R.inkable_dist).filter(([k, v]) => v.n).map(([k, v]) => `- ${k}: ${v.wr}% of ${v.n}`), ``, `## Coach grade vs result (grade partly reflects the result: outcome findings lower it)`, ``, ...Object.entries(R.by_grade).map(([k, v]) => `- ${k}: ${v.wr ?? '–'}% of ${v.n}`), ``,
  `## Analyzer findings: do flagged games lose more?`, ``, `| Finding | Flagged | Not flagged | Diff | Verdict |`, `|---|---|---|---|---|`,
  ...R.findings.map(f => `| ${f.strategy} | ${f.flagged.wr}% (n=${f.flagged.n}) | ${f.not_flagged.wr}% (n=${f.not_flagged.n}) | ${f.seat_adjusted_diff ?? '–'} | ${f.verdict} |`)];
fs.writeFileSync(G + '/lab/REPORT.md', L.join('\n') + '\n');
console.log('my lab ok', R.games, 'games');
