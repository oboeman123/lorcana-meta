# Lorcana Core – nightly meta site

Every night GitHub Actions pulls duels.ink stats and public decklists, rebuilds the analysis, saves a daily snapshot in `data/snapshots/`, and republishes the site (GitHub Pages).

Pages: home, tournament mode (re-rank decks for your expected field + practice log), what changed, history, community trends, BO1/BO3 overviews, notes and decklists (HTML + PDF).

Run locally: `./scripts/run.sh` (needs python3, curl, node + `npm i playwright`). Output goes to `site/`.
Run it now in the cloud: Actions tab → "Nightly update" → Run workflow.
Data comes from unofficial duels.ink JSON endpoints; if the job ever fails, the site just keeps the last good version.
