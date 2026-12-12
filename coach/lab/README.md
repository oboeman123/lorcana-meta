# Coach lab

Checks whether the coaching advice actually holds up. Not part of the site.

## Parts

- `scripts/lab/ladder_lab.py`: backtests claims against duels.ink ladder history. It uses the weekly
  files the nightly fetch caches in `work/wk/`, so it sends no extra requests. It tests:
  - the going-first edge;
  - keep/bottom and ink-by-turn-3 win rates by card cost;
  - how far to trust last week's deck and matchup numbers (best shrinkage and recency);
  - whether share jumps continue;
  - whether field-weighted matchup EV beats raw win rate at ranking next week's decks.

  Output: `results/ladder.json`.
- `scripts/lab/mull_lab.js`: checks the Mulligan trainer. It reads the trainer's scoring straight from
  `web/mulligan_body.html`, replays each of the player's mulligans through it (private part, written to
  `my-games/lab/mulligan.json`) and pools ladder keep/put-back results by cost (`results/mulligan.json`). To try a
  scoring change, copy the page, edit `val()`, and run with `MULL_PAGE=<copy>`; keep the change only if
  "matched trainer" still wins clearly more than "off by a lot".
- `scripts/lab/my_lab.js`: tests claims on the player's own games in `my-games/` (git-ignored). It
  checks inkables kept, missed and unspent ink, the lore lead after turn 4 and mulligan size. It also
  checks whether games flagged by the analyzer's findings really lose more. Results stay private in
  `my-games/lab/`.
- `scripts/lab/forecast.py`: the forecast ledger `forecasts.jsonl`. Every checkable prediction gets a
  probability and is resolved later.
  - Yes/no forecasts are scored with the Brier score and a calibration table.
  - Ladder deck win rates are predicted for next week automatically and scored when that week's data
    arrives.
- `scripts/lab/report.py`: writes `REPORT.md`, with the claim status table and forecast record.

The nightly `run.sh` runs the ladder lab, the ladder forecasts, scoring and the report. These steps are
non-fatal.

## Workflow for the coach

1. Before giving advice, check `REPORT.md`. Mark advice whose claim is "untested" or "revised" as such.
2. When making a checkable prediction (event results, matchups, what the meta does next week), add it
   to the ledger with a probability and the basis, before the outcome is known.
3. After an event or week resolves, resolve the forecasts and run `score`. Adjust confidence if the
   calibration table drifts (e.g. "said 70%, happened 50%").
4. When the player uploads new games, rerun `my_lab.js` and `mull_lab.js`. Update the claim table when a verdict changes,
   and fix the analyzer if a finding does not separate wins from losses.
5. When new study material adds a claim, add a test for it here if the data can check it.

## Assumptions not yet tested

- **Swiss drift (Events page, Swiss odds):** each net win lowers your next-round win chance by 1.5 points,
  because Swiss pairs equal records (2nd-edition compendium, Vol. 10 erratum; it gives the method but no
  number). Check against a finished event's round-by-round results when one is cached in
  `data/playhub/live/` and adjust `DL` in `web/tournament_body.html`.
