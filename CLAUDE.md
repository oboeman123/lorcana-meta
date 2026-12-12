# Glimmer Lab

A static site (GitHub Pages) that helps one Disney Lorcana player choose a deck for a national event and
practice efficiently. Live: https://oboeman123.github.io/lorcana-meta/

## Training mode (coaching)

The player is training to compete at the top level and shares study material over time. Before giving
any gameplay, deck or practice advice, read `coach/principles.md`, and for card-specific questions
`coach/cards.md` (real card text; do not rely on memory for Set 10+ cards).

When the player shares new material (PDF, transcript, article, notes):
1. Read all of it.
2. Add a note in `coach/sources/YYYY-MM-DD-<topic>.md`: takeaways, the Lorcana translation, and what does
   not translate from other card games (counters, life, DON!!, power thresholds, open-mana bluffs).
3. Merge new ideas into `coach/principles.md` under the right heading. Update, do not duplicate.
4. Only if it changes practice, update `data/playbook.json` with a short rule and drill. No source lists
   in the site UI, and keep the UI uncluttered.
5. Tell the player what changed and what did not carry over.

Coach lab (`coach/lab/`, not on the site): check advice against data before giving it. `coach/lab/REPORT.md`
has the claim verdicts; follow them over older wording. Log every checkable prediction (events, matchups,
next week's meta) in the forecast ledger with a probability before the outcome is known, and resolve it
afterwards (`scripts/lab/forecast.py`). Rerun `node scripts/lab/my_lab.js` when the player uploads games
(results stay in git-ignored `my-games/lab/`). See `coach/lab/README.md`.

Lorcana facts that differ from other card games: win at 20 lore; one ink per turn; going first skips
the first draw; characters are drying the turn they are played; only exerted characters can be
challenged; damage stays; almost no interaction on the opponent's turn. Always say "ink" or "ink
drops", never "mana".

## Pipeline

`scripts/run.sh` (cwd `work/`): fetch → analyze (bo1, bo3) → inkborn → playhub → lorcast → render →
snapshot → community → history → build_site → shot. Quick rebuild:
`SKIP_FETCH=1 SKIP_SHOT=1 ./scripts/run.sh`. Pages are `web/*_body.html` wrapped by `build_site.py`.
Test pages at iPhone size with Playwright from a local `python3 -m http.server` in `site/`.

## Rules for this repo

- Keep the player's personal details and downloaded games out of the repo and out of requests to
  outside services. Never ask for or reuse API tokens in chat.
- Be polite to external APIs (cache, sleep between requests). Do not get around bot protection.
- Commit to main only when asked to publish; no pull requests.
