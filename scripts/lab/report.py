"""Coach lab: write coach/lab/REPORT.md from results/ladder.json and results/forecasts.json.
The private my-games report (my-games/lab/REPORT.md) is never copied here. Run from the repo root."""
import json, os, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = f'{ROOT}/coach/lab/results'
lad = json.load(open(f'{R}/ladder.json'))
fc = json.load(open(f'{R}/forecasts.json')) if os.path.exists(f'{R}/forecasts.json') else None
L = [f"# Coach lab report", "", f"Generated {datetime.date.today()}. Ladder: duels.ink Core, weeks {lad['bo3']['weeks'][0]} to {lad['bo3']['weeks'][-1]}.",
     "How to use: before giving advice, check whether the claim behind it is supported here. Numbers are win rates in %.", ""]

L += ["## 1. Ladder backtests", ""]
for q in ('bo3', 'bo1'):
    r = lad.get(q)
    if not r: continue
    fp = r['first_player']; dp = r['deck_persistence']; mp = r['matchup_persistence']; sm = r['share_momentum']; ev = r['field_ev_vs_raw']
    L += [f"### {q.upper()}", "",
          f"- **Going first:** {fp['first_wr']}% over {fp['games']:,} games. Supports \"about 55/45\".",
          f"- **Trusting a deck's win rate:** last week's raw number misses next week by {dp['last_week_raw']} points (RMSE). Best rule: "
          f"{'last week only' if dp['best']['half_life_weeks'] is None else 'weight weeks with a half-life of ' + str(dp['best']['half_life_weeks']) + ' weeks'}, "
          f"shrunk toward 50% as if adding {dp['best']['shrink_games']} even games (RMSE {dp['best']['rmse']}).",
          f"- **Trusting a matchup:** last week's raw matchup misses by {mp['last_week_raw']} points. Best rule: half-life {mp['best']['half_life_weeks']} week(s), "
          f"shrink with {mp['best']['shrink_games']} even games (RMSE {mp['best']['rmse']}). A matchup with fewer than about {mp['best']['shrink_games']} games is mostly noise.",
          f"- **Share jumps:** week-to-week share changes correlate {sm['corr']} with the next week's change. After a jump of 1.5+ points, the next week moved {sm['after_jump_mean_next']:+} points on average and only {sm['after_jump_kept_rising']} of {sm['after_jump_n']} kept rising. Supports \"a jump is hype until the win rate shows up\".",
          f"- **Ranking decks for next week:** raw win rate ranks next week's decks with Spearman {ev['mean_raw_rho']}; field-weighted matchup EV gets {ev['mean_ev_rho']}. "
          + ("Raw win rate is the better ladder predictor; use matchup EV only when the expected field differs from the ladder (an event field)." if ev['mean_raw_rho'] >= ev['mean_ev_rho'] else "Matchup EV adds value over raw win rate."), ""]
    rows = r['opening']['cardsOnPlay']
    L += ["Keep vs bottom, on the play (kept win % − bottomed win %, by card cost). Confounded: players keep expensive cards only in otherwise good hands, so this cannot test \"bottom expensive cards first\".", "",
          "| Cost | Inkable | Keep rate | Kept − bottomed | Inked by T3 − in opener |", "|---|---|---|---|---|"]
    for x in rows:
        if x['opener'] < 20000: continue
        L.append(f"| {x['cost']} | {'yes' if x['ink'] == 'inkable' else 'no'} | {x['keep_rate']}% | {x['keep_minus_toss']:+} | {'' if x['inked_minus_opener'] is None or x['inked_t3_n'] < 500 else format(x['inked_minus_opener'], '+')} |")
    L.append("")

L += ["## 2. Claim status", "",
      "| Claim (principles / playbook) | Evidence | Status |", "|---|---|---|",
      f"| Going first is worth about 10 points | Ladder {lad['bo3']['first_player']['first_wr']}% (Bo3), {lad['bo1']['first_player']['first_wr']}% (Bo1) | Supported |",
      "| Small samples are noise; shrink matchups toward 50% | Shrinking beats raw numbers for next-week prediction in both formats | Supported |",
      "| A share jump after one good week is hype | Weak momentum; most jumping decks did not keep rising | Supported (weak effect) |",
      "| Choose decks by field-weighted matchup EV | For the ladder itself, raw win rate predicts better | Revised: EV only for a different field |",
      "| Leading on lore after turn 4 wins more | Player's own games (private report) | Supported |",
      "| Leaving ink unspent in turns 2-4 loses games | Player's own games | Leans supported |",
      "| Missing an ink drop in turns 1-4 loses games | Player's own games: games with a skipped drop won slightly more | Not supported; skips are often deliberate. Do not flag a skip unless the hand had nothing better to do |",
      "| Keep 3-4 inkable cards; 5+ is risky | Most kept hands have 5+ inkables (decks are ~77% inkable) and they win about as often | Revised: 5+ is normal; worry about 0-2 |",
      "| Bottom expensive and uninkable cards first | Ladder keep/bottom data is confounded | Untested |",
      "| Following the Mulligan trainer's choice wins more | Player's own games, each mulligan replayed through the trainer (`scripts/lab/mull_lab.js`): matching it won clearly more than being far off | Supported. The trainer's score of the final hand predicts little; trust its keep/put-back choice, not the number |",
      "| One expensive card is fine on the draw, not on the play | Ladder: keeping a 5+ card looks about 6 points better on the draw than on the play (confounded). Adding this rule made the trainer agree less with the player's wins | Rejected for the trainer |",
      "| Mulligan harder for early plays against fast decks | Player's own games against fast decks: small sample, leans supported | Leans supported; used only when an opponent is picked |",
      "| Quest only when it is safe from a profitable challenge | Flagged games win far less in the player's games, but partly because losing positions create these spots | Leans supported (confounded) |", ""]

L += ["## 3. Forecast record", ""]
if fc:
    b, l = fc['binary'], fc['ladder']
    L += [f"- **Yes/no forecasts:** {b['resolved']} resolved, {b['open']} open. Brier score {b['brier'] if b['brier'] is not None else '–'} (0.25 = always saying 50%; lower is better)."]
    for c in b['calibration']: L.append(f"  - Said {c['said']}%: happened {c['happened']}% of {c['n']}")
    L += [f"- **Ladder win-rate forecasts:** {l['resolved']} resolved, {l['open']} open. Model RMSE {l['rmse_model'] or '–'} vs last-week-raw {l['rmse_last_week_raw'] or '–'}.", ""]
L += ["## 4. Private", "", "The player's own-game tests are in `my-games/lab/REPORT.md` (git-ignored). Regenerate with `node scripts/lab/my_lab.js`.", ""]
open(f'{ROOT}/coach/lab/REPORT.md', 'w').write('\n'.join(L) + '\n'); print('report ok')
