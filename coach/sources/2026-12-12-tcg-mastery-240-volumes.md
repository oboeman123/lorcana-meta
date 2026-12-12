# TCG Mastery Compendium, 240-volume "AI-agent edition"

Shared 2026-12-12 as markdown (about 97,000 words) and as JSON (the same content). Volumes 1–10 match
the 76-page PDF already merged (`2026-12-12-tcg-mastery-compendium.md`), so this note only covers what
the other 230 volumes added. Five readers each read a full range: 11–60, 61–100, 101–140, 141–180 and
181–240. Their findings were checked against `principles.md`; what was new is merged there.

## Overall verdict

- **About 70–75% is filler** for a Lorcana competitor. These parts have almost nothing usable:
  - AI and engine building (search, regret minimization, neural networks, self-play).
  - Physics and topology metaphors (Ising, Landauer, sheaves, homology, hyperbolic geometry).
  - Card finance (pricing, staking, taxes, sponsorship).
  - Draft, sealed, multiplayer and other formats.
  - Careers and media.
- **Every volume repeats one template:** a formula, an invented chart, a code snippet and three
  exercises. Nearly all percentage-point gains are invented.
- **Fake or doubtful citations,** e.g. an arXiv number dated in the future and a paper "hosted" on a
  blog. Treat numbers as illustrations unless recomputed.
- **Recomputed and correct:**
  - Best of 3 at 60% gives 64.8%; best of 5 at 60% gives 68.3%.
  - Two 4-ofs together by turn 4 is about 27–29%.
  - A 60% match-win player goes 4–5 or worse in about 27% of 9-round events.
  - A 5% error chance per round compounds to 54% over 15 rounds.
  - With 256 players and 9 rounds, about 23 finish 7-2 or better.
  - A 200-point Elo gap means about 76% expected wins.
- **Wrong:**
  - "Game loss costs 45–48 points": the book's own formula caps at about 29.6 points.
  - "Title odds ×12 from 52% → 60%": it is about 8.4×.
  - "Top-8 odds triple": it is about 2.3×.
  - Queueing theory misapplied to hand size.
  - Physiology numbers with false precision: caffeine timing, glucose "−10–15pp", "vagal tone restored
    in 45 seconds", taper "fatigue 74 → 18".
- **MTG-specific rules presented as universal:** OMW% with a 33% floor, MTG penalty levels (REL) and
  double-elimination brackets. Check Lorcana's own tournament rules.

## New takeaways, in Lorcana terms (merged into principles)

### In-game decisions
- **Risk depends on the score** (Vols. 12, 78, 89): when ahead, refuse gambles and shorten the game,
  and don't risk a key quester for one extra lore. When behind, high-variance lines are fine.
- **Plan backward from your winning turn** (Vols. 20, 32, 37): pick the turn you reach 20 and work out
  what must be ready by then.
  - "No-slack" plays delay the win if they slip, e.g. the turn-2 character a turn-3 Shift needs. Never
    spend those turns on a play that could wait.
  - Remove *their* no-slack piece.
- **Urgent first** (Vol. 39): answer engines and snowball characters now; value that will still be
  there next turn can wait.
- **Guaranteed lore** (Vol. 40): there is no blocking, so your own quests are certain. The real check is
  whether you still reach 20 next turn if they banish your one or two best exerted questers.
- **Plan ink 3 turns ahead** (Vols. 83, 86): plan ink and plays 3 turns ahead and re-plan after each
  opponent turn. A setup card (location, engine, ramp) is only worth playing if the game lasts long
  enough to pay it back.
- **Synergy decks** (Vols. 36, 94, 158): banish the enabler that powers several cards, and remove the
  second piece of their engine early.
- **Their actual list** (Vols. 24, 145): after 2–3 signature cards, assume the standard list and watch
  only for flex changes. Don't play around cards their deck doesn't run. Games 2 and 3 start with their
  list known.
- **Reads expire** (Vols. 74, 75): they draw every turn, so re-check "empty hand" reads. Count their key
  answers; after 4 are seen, the card is gone.
- **Equal lines** (Vol. 46): choose the one that gives them the hardest decision.
- **Player types** (Vols. 50, 165): after 2–3 consistent signals, tag the opponent greedy, scared or
  impatient. Race the greedy ones, quest freely into the scared ones, and let the impatient ones
  overextend. Return to normal play if they adjust.
- **Your own triggers:** when several go off together you choose the order. Resolve "look at the top"
  effects before draws (Vol. 128).

### At the table
- **Clock** (Vols. 26, 62, 84, 102): play routine turns fast and spend time on the 2–3 turns that swing
  the game. Four forced slow-downs:
  1. The mulligan.
  2. The first turn anyone could reach 20.
  3. Committing a wide board into sweeper ink.
  4. Switching from defense to racing.
- **Fixed scan** before each key action (Vol. 106): their ink next turn → discard → hand size → board
  (ready/exerted, damage, drying, Bodyguards, locations) → both lore totals.
- **Write things down** in paper play (Vol. 101), if event rules allow: lore on a tracker, and cards
  they have shown. Mark characters that have start-of-turn or end-of-turn triggers.
- **Protect the game state** (Vols. 113, 216, 230–231):
  - Count 60 against your registered list every round and check sleeves.
  - Shuffle well: riffle or mash; pile shuffling only counts cards (Vol. 79).
  - Cut or shuffle the opponent's deck.
  - Say lore aloud after each quest and say "pass turn" clearly.
  - Call a judge for anything odd and never accept the opponent's ruling. Floor rulings can be
    appealed to the head judge.
- **Concede a lost game 1 early** to save time, ideally before revealing flex cards. Never concede game 3
  (Vol. 31).

### Deck choice and the meta
- **Bo3 data for nationals** (Vol. 53): Bo1 ladder results favor proactive decks.
- **Small events** (Vol. 80): shares from a small CCQ are noisy; pull them toward ladder numbers.
- **One step ahead** (Vols. 21, 23, 91, 93, 96, 185):
  - Choose for next week's field, not last week's, but only one step ahead.
  - A share jump after one win is hype until its win rate shows up.
  - Wait for a surprise list to convert a second weekend before switching to it.
- **A dominant deck** (Vols. 92, 149): if it holds its win rate while everyone targets it, play it or
  master the mirror.
- **Mirror flex cards** (Vols. 22, 218): value = mirror share × mirror gain − the rest of the field ×
  cost. There is no sideboard, so a mirror card pays its cost every round.
  - In the mirror, the player on the play is the aggressor and the player on the draw is the control.
- **Variance vs edge** (Vols. 41, 78): a favored player wants a steady deck with no very bad matchups; an
  underdog can take a polarized deck.
- **One common answer** (Vol. 90): if one widely played card drops you badly, add a second way to win to
  the main 60.
- **Effective number of decks** (Vol. 157): 1 / Σ share². Give that many matchups deep prep and short
  notes to the rest.
- **Clean-slate test** (Vol. 198): "with no hours sunk into it, would I register this deck today?"
- **Cut size** (Vol. 215): a wide cut favors consistency; a tight cut from a big field favors a high
  ceiling.
- **Key-piece odds** (Vol. 71): judge a deck by the turn it has its key pieces in 80% of games. A card
  that finds either piece beats an extra copy of one piece.
- **Uninkables** (Vols. 35, 76): uninkable-heavy hands are usually also expensive, so count expensive
  uninkables. Bad-opening odds rise faster and faster as you cut inkables.
- **Card stats** (Vol. 99): "win rate when played" over-credits expensive finishers. Test cards with
  and without them.
- **Two-stage tuning** (Vol. 151): early, swap 6–8 card packages; late, change one card at a time.
- **Practice time** (Vol. 223): weight practice hours by meta share × uncertainty, so close matchups
  against top decks get more.

### Practice and review
- **Mistakes to drills** (Vol. 107): each real mistake becomes a board state you revisit after 1, 3, 7
  and 14 days. Recall matchup plans from a blank sheet instead of rereading notes.
- **Leak order** (Vols. 57, 59, 224):
  - Fix the big leaks (mulligan, role, outs) before small quibbles.
  - Code a bad decision even in a won game.
  - Work on 1–2 mistake types a week.
  - Ask "which single card or ink change would flip this decision?" (Vol. 178).
- **Review order** (Vol. 88): look at turns 1–3 first; many turn-7 losses started there.
- **Loss turns** (Vol. 77): log the turn each loss was decided per matchup, and aim answers at the
  opponent's peak lore turns.
- **Micro-drill first** (Vol. 225): open each session with 20 minutes on your top leak. Drills:
  - Turns 1–3 only, choosing ink and sequence.
  - Keep rules for every top matchup from memory in 4 minutes.
- **Estimate first** (Vol. 222): write your own matchup estimates before reading ladder numbers or a
  teammate's view.
- **Test partners** (Vols. 58, 69, 169):
  - Each partner tests a different matchup.
  - A "red team" partner tries to break your deck each week.
- **Keep secret tech private** (Vol. 186): ladder games show your list, so test surprise flex cards in
  private games.
- **Calibration** (Vol. 175): write your expected win chance before a match, then compare.
- **Practice from behind** (Vols. 164, 167): scenario drills that start slightly behind, plus "lethal
  this turn?" lore puzzles.

### Event week and mental game
- **Taper** (Vol. 227): heaviest testing 14–21 days out, about half the volume in the last 5–7 days, a
  day off if you are irritable and making silly early errors. Get the paper 60 and spare sleeves 10–14
  days out (Vol. 191).
- **If-then scripts** (Vol. 228): rehearse 3, e.g. "if they hit 15 lore by turn 5, I breathe twice and
  play to my outs". Practise under pressure: a timer, a watcher, win-and-in stakes. Record a few
  practice matches (Vol. 115).
- **Phone and sleep** (Vols. 108, 116): phone in airplane mode during rounds. Sleep beats last-minute
  tweaks; lock the list the evening before.
- **After a loss** (Vol. 110): sign, walk, water, one factual sentence, full review after the event. Check
  what record still makes the cut.
- **Variance** (Vol. 27): a 60% player goes 4–5 or worse in about a quarter of 9-round events. Grade
  events on result and decision quality separately.
- **Post-mortem** (Vols. 236, 237): a one-page review the Monday after an event, matchup pages readable
  in 90 seconds, and 2 card-free weeks after nationals.

## Does not carry over

- **Instant-speed play and bluffing:** stack, priority, responses, combat tricks, open-mana bluffs,
  timing tells, "Main Phase 2".
- **Blocking and life totals:** chump blocks, life as a resource, burn.
- **Sideboards:** every post-board section, Bo5 sideboard resets, counting 15. In Lorcana the previous
  game's loser chooses play or draw, and that is the only change between games.
- **Other formats:** coloured mana, splashes and pips. Draft, sealed, cube, multiplayer, Two-Headed
  Giant, team formats, Pauper, singleton, eternal formats, double elimination.
- **Off-topic:** card finance, AI and bot engineering, careers and media.

## Changes to the site

- **Events:**
  - Swiss odds: players, rounds and cut give the record needed and the bubble; your match win rate
    gives your odds, plus how often a strong player still has a losing event.
  - The expected-field card now shows the effective number of decks.
- **Match-day card:**
  - New "Before and during each round" checklist: deck count, shuffling, scan order, slow-down moments,
    lore callouts, judge calls, after-loss reset.
  - The Lore race check now says to play safe when ahead and take risks when behind.
- **Playbook:** see `data/playbook.json` (no source lists in the UI).
