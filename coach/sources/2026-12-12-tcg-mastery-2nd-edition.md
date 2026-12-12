# TCG Mastery Compendium, 2nd edition (240 volumes, JSON), 2026-12-12

Same 240 volumes and 12 pillars as the 1st edition (`2026-12-12-tcg-mastery-240-volumes.md`). Compared
string by string: about 91% of the text is unchanged. The additions are, per volume, a short code
sample, an input/output "interface" label, a cross-reference paragraph, and 12 errata.

## What changed that matters for Lorcana

- **Swiss odds (Vol. 10, ERR-001).** The plain binomial ("each round is a coin flip at your win rate")
  overstates the chance of a great record, because Swiss pairs equal records and opponents get stronger
  as you win. Fix: lower the round win chance as net wins grow. Applied on the Events page (1.5 points
  per net win, an assumption logged in `coach/lab/README.md`). For a 55% player over 9 rounds, 7-2 or
  better falls from about 15% to 11%.

## What did not change or does not carry over

- No new play, mulligan, deck-building or practice advice. The rest of the errata fix math notation,
  division-by-zero guards in solver code (CFR, MCTS, replicator dynamics), Shapley sampling, a
  multi-asset Kelly formula for staking, and draft wheel odds.
- Staking/bankroll, draft and multiplayer sections do not apply to Constructed Lorcana.
- Tiebreaker wording (OMW% floored at 33%, then game-win %) is from Magic. Check the current Lorcana
  tournament rules before relying on a tiebreaker order.
