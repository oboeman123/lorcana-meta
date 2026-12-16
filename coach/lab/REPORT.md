# Coach lab report

Generated 2026-12-16. Ladder: duels.ink Core, weeks 2026-10-04 to 2026-12-13.
How to use: before giving advice, check whether the claim behind it is supported here. Numbers are win rates in %.

## 1. Ladder backtests

### BO3

- **Going first:** 54.22% over 798,253 games. Supports "about 55/45".
- **Trusting a deck's win rate:** last week's raw number misses next week by 2.33 points (RMSE). Best rule: last week only, shrunk toward 50% as if adding 400 even games (RMSE 2.15).
- **Trusting a matchup:** last week's raw matchup misses by 5.24 points. Best rule: half-life 2 week(s), shrink with 50 even games (RMSE 4.43). A matchup with fewer than about 50 games is mostly noise.
- **Share jumps:** week-to-week share changes correlate 0.059 with the next week's change. After a jump of 1.5+ points, the next week moved -0.07 points on average and only 11 of 18 kept rising. Supports "a jump is hype until the win rate shows up".
- **Ranking decks for next week:** raw win rate ranks next week's decks with Spearman 0.724; field-weighted matchup EV gets 0.672. Raw win rate is the better ladder predictor; use matchup EV only when the expected field differs from the ladder (an event field).

Keep vs bottom, on the play (kept win % − bottomed win %, by card cost). Confounded: players keep expensive cards only in otherwise good hands, so this cannot test "bottom expensive cards first".

| Cost | Inkable | Keep rate | Kept − bottomed | Inked by T3 − in opener |
|---|---|---|---|---|
| 1 | yes | 70.6% | -0.8 | +1.1 |
| 2 | yes | 51.7% | -2.0 | +1.5 |
| 2 | no | 62.0% | +0.3 |  |
| 3 | yes | 39.1% | +0.0 | +0.6 |
| 3 | no | 54.4% | +1.7 |  |
| 4 | yes | 32.2% | +0.3 | +0.7 |
| 4 | no | 43.3% | +3.6 |  |
| 5 | yes | 20.5% | -1.8 | +0.3 |
| 5 | no | 20.6% | +0.1 |  |
| 6+ | yes | 16.6% | -0.6 | -0.7 |
| 6+ | no | 13.9% | -4.0 |  |

### BO1

- **Going first:** 56.94% over 1,356,934 games. Supports "about 55/45".
- **Trusting a deck's win rate:** last week's raw number misses next week by 1.44 points (RMSE). Best rule: last week only, shrunk toward 50% as if adding 400 even games (RMSE 1.36).
- **Trusting a matchup:** last week's raw matchup misses by 4.64 points. Best rule: half-life 1 week(s), shrink with 25 even games (RMSE 4.09). A matchup with fewer than about 25 games is mostly noise.
- **Share jumps:** week-to-week share changes correlate 0.108 with the next week's change. After a jump of 1.5+ points, the next week moved -0.45 points on average and only 7 of 17 kept rising. Supports "a jump is hype until the win rate shows up".
- **Ranking decks for next week:** raw win rate ranks next week's decks with Spearman 0.764; field-weighted matchup EV gets 0.728. Raw win rate is the better ladder predictor; use matchup EV only when the expected field differs from the ladder (an event field).

Keep vs bottom, on the play (kept win % − bottomed win %, by card cost). Confounded: players keep expensive cards only in otherwise good hands, so this cannot test "bottom expensive cards first".

| Cost | Inkable | Keep rate | Kept − bottomed | Inked by T3 − in opener |
|---|---|---|---|---|
| 1 | yes | 72.4% | +0.6 | +0.7 |
| 1 | no | 65.6% | +2.1 |  |
| 2 | yes | 53.4% | -0.9 | +1.1 |
| 2 | no | 63.4% | +1.2 |  |
| 3 | yes | 39.8% | +1.2 | +0.0 |
| 3 | no | 55.5% | +2.1 |  |
| 4 | yes | 33.2% | +1.4 | -0.4 |
| 4 | no | 43.3% | +4.1 |  |
| 5 | yes | 20.8% | +1.7 | -0.4 |
| 5 | no | 19.3% | +2.6 |  |
| 6+ | yes | 16.7% | +2.1 | -1.1 |
| 6+ | no | 12.0% | +0.5 |  |

## 2. Claim status

| Claim (principles / playbook) | Evidence | Status |
|---|---|---|
| Going first is worth about 10 points | Ladder 54.22% (Bo3), 56.94% (Bo1) | Supported |
| Small samples are noise; shrink matchups toward 50% | Shrinking beats raw numbers for next-week prediction in both formats | Supported |
| A share jump after one good week is hype | Weak momentum; most jumping decks did not keep rising | Supported (weak effect) |
| Choose decks by field-weighted matchup EV | For the ladder itself, raw win rate predicts better | Revised: EV only for a different field |
| Leading on lore after turn 4 wins more | Player's own games (private report) | Supported |
| Leaving ink unspent in turns 2-4 loses games | Player's own games | Leans supported |
| Missing an ink drop in turns 1-4 loses games | Player's own games: games with a skipped drop won slightly more | Not supported; skips are often deliberate. Do not flag a skip unless the hand had nothing better to do |
| Keep 3-4 inkable cards; 5+ is risky | Most kept hands have 5+ inkables (decks are ~77% inkable) and they win about as often | Revised: 5+ is normal; worry about 0-2 |
| Bottom expensive and uninkable cards first | Ladder keep/bottom data is confounded | Untested |
| Following the Mulligan trainer's choice wins more | Player's own games, each mulligan replayed through the trainer (`scripts/lab/mull_lab.js`): matching it won clearly more than being far off | Supported. The trainer's score of the final hand predicts little; trust its keep/put-back choice, not the number |
| One expensive card is fine on the draw, not on the play | Ladder: keeping a 5+ card looks about 6 points better on the draw than on the play (confounded). Adding this rule made the trainer agree less with the player's wins | Rejected for the trainer |
| Mulligan harder for early plays against fast decks | Player's own games against fast decks: small sample, leans supported | Leans supported; used only when an opponent is picked |
| Quest only when it is safe from a profitable challenge | Flagged games win far less in the player's games, but partly because losing positions create these spots | Leans supported (confounded) |

## 3. Forecast record

- **Yes/no forecasts:** 6 resolved, 0 open. Brier score 0.233 (0.25 = always saying 50%; lower is better).
  - Said 30%: happened 100% of 1
  - Said 55%: happened 100% of 1
  - Said 62%: happened 67% of 3
  - Said 75%: happened 100% of 1
- **Ladder win-rate forecasts:** 0 resolved, 84 open. Model RMSE – vs last-week-raw –.

## 4. Private

The player's own-game tests are in `my-games/lab/REPORT.md` (git-ignored). Regenerate with `node scripts/lab/my_lab.js`.

