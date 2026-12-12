# TCG Mastery Compendium (10 volumes, 76 pages)

Shared 2026-12-12 as a PDF. It is game-agnostic, written mostly from Magic and Pokémon. It has many
formulas, worked exercises and charts. Below: the takeaways, how each one translates to Lorcana, and
what does not carry over. Merged into `principles.md`. Also changed the practice tools (see the end).

## Checked numbers

These were recomputed and hold:
- Wilson ranges: 13-7 gives 43–82%; 6-4 gives 31–83%; a real 55% edge needs about 500 games to prove.
- Best of 3: 3p² − 2p³. 52% → 53%, 55% → 57.5%, 60% → 65%.
- 60-card odds: a 4-of is in the opening 7 about 40% of the time, and by turn 3 on the play about 49%.

Treat these as illustrations, not measurements:
- "4–5× faster improvement" from structured drills.
- "90% vs 70% decision accuracy" late in an event.
- The 46.7% "popularity paradox" number.

Small slips:
- Vol. 1, exercise 5: the life-gain reasoning is muddled.
- Vol. 4: "never keep a 1-land hand" is stated with a rough probability.

## Takeaways by volume, with the Lorcana translation

**Vol. 1: Structure**
- *Perfect recall is a free edge.* Track what the opponent has shown, bottomed, mulliganed and inked.
  Lorcana: inked cards are face down, but you saw any you watched them play or reveal.
- *Missing an early ink drop compounds.* Missing turn 2 costs about 3× as much ink over the game as
  missing turn 6. Ink left unspent in turns 1–4 is the same as a missed drop.
  - Lorcana is a "dual-use" ink game: any inkable card can be ink. So the skill is choosing *which*
    card to ink, not drawing lands.
- *Clocks round up.* Turns to win = ceil(lore still needed / lore per turn). Lore that doesn't take a
  full turn off your clock is often a trap. Going from 4 turns to 3 is worth spending cards for.
  - As the control player, every turn you add to their clock past your turning point is worth a lot.
- *Play vs draw:* the first player gets an ink lead every early turn, and the second player has one
  extra card. Lorcana ladder data: about 55/45. The edge shrinks in long games.

**Vol. 2: Economy**
- *Card advantage vs tempo flips with game length.*
  - Turns 1–4: board and lore beat cards. Spending two cards to keep pressure can be right.
  - From about turn 6: cards beat tempo. Draw engines and value characters matter most, and cheap
    "return to hand" effects lose value.
- *Double-spell turns:* cheap removal plus a character on the same turn is what turns efficiency into a
  lead. Cheap removal followed by unspent ink gains nothing.
- *Value characters* ("when you play" or "when banished" effects) are +1 card even if answered one
  for one.
- *"Virtual" card advantage:* make their cards dead.
  - High willpower beats damage-based removal.
  - Ward, Resist and Evasive blank their answers.
  - Lorcana example: a Resist +2 or 6-willpower character against 2-damage removal.
- *Life as a resource → lore buffer.*
  - Lorcana has no life total; your "life" is how far they are from 20.
  - The safe buffer is (20 − their lore) − (the most lore they can make next turn, including lore from
    actions and locations).
  - While the buffer is comfortable, you can let a quester live and develop. Inside it, every quester
    must be answered.

**Vol. 3: Roles and card evaluation**
- *Role rule:* if time helps you, you are the control player; if it hurts you, you are the beatdown.
  This is already in principles §3.
- *Pivot triggers:*
  1. They land an engine you can't answer → you become the race.
  2. They stumble on ink → be aggressive now.
  3. They are nearly out of cards and you have the board → turn the corner and quest to close.
- *Four-situation card check* (Quadrant Theory): rate a card when developing, at parity, ahead and
  behind. Cards that only shine when ahead ("win-more") get cut. Flexible two-mode cards are worth a
  premium. A flex card must beat the card it replaces across the expected field, not just in its best
  game.

**Vol. 4: Deck math**
- *Hypergeometric odds,* above. Two-card combos are much less likely than people think: about 27% to
  have both of two 4-ofs by turn 4.
- *Mulligan as a comparison:* keep if this hand beats an average redraw in this matchup and seat.
  - Lorcana's mulligan bottoms any number and redraws, so partial mulligans are cheap.
  - Against fast decks, mulligan harder for early plays. In grindy mirrors, keep more.

**Vol. 5: Archetypes and sideboarding**
- *Linear vs modular decks:*
  - Linear decks have high synergy but are fragile: removing one key piece strands payoffs.
  - Modular decks (cards that each work alone) are steadier across long Swiss events.
- *Broad beats narrow:* value = share of the field × win-rate gain. A card that helps against 35% of
  the field by 4 points beats one that helps against 10% by 10 points.
  - Lorcana has no sideboard, so this applies to flex slots. It agrees with "keep the core".

**Vol. 6: Turn execution**
- *4-step lookahead* on key turns:
  1. My line.
  2. Their best punish from their 2–3 likeliest hands.
  3. My recovery.
  4. The resulting lore and board.
  Never commit before checking step 2.
- *Sequencing laws:*
  - Information first.
  - Commitment last: challenges and quests before new characters, unless the new character is needed.
  - Bait before bomb.
  - Already in §4; the "resource flexibility" law is minor in Lorcana.
- *Plan on their turn:* work out your default line for your 3 likeliest draws.
- *Playing to outs:* when every safe line loses anyway, ignore the "miss" branch and pick the line that
  maximizes P(hit) × P(win if hit). Don't play around what you can't beat.
- *Racing law:* quest when your turns-to-20 ≤ theirs and you are next. Otherwise remove their questers.
  Only trade a character to stop lore if it changes their turns-to-20.

**Vol. 7: Hand reading**
- *Update beliefs one signal at a time.* Strong signals multiply.
- *Negative inference:* if they let your engine live through two of their turns with ink available,
  they probably don't have removal for it. Push.
- *Ask "which card makes their odd play correct?"*
  - Lorcana example: they skip a clear challenge or leave ink unspent on their own turn. Suspect a
    sweeper or a big play next turn, or a hand that can't use the ink.

**Vol. 8: Practice and statistics**
- *Small samples are noise.* Never call a deck change proven while the 95% range still includes 50%.
- *Test mechanisms, not records:*
  - Open-hand rewind drills.
  - Mulligan-only reps: 30 hands against one matchup, 15 seconds each, say keep/bottom and the
    turn 1–3 plan.
  - Blind replay review about 24 hours later: write your move before revealing what you did.
- *Biases:*
  - Results-oriented thinking.
  - Pet cards.
  - Pilot skill mistaken for deck strength. Swap decks with a partner to separate the two.
- *Mistake buckets:* mulligan, role, sequencing, missed outs / playing not to lose, sideboard (not in
  Lorcana). Spend about 60% of practice on the top bucket until it shows up in fewer than 1 game in 5.

**Vol. 9: Metagame and event prep**
- *Field EV* = Σ share × matchup win rate. Weigh the early-round field separately from the top tables.
- *Popularity paradox:* the most played deck often underperforms because everyone prepares for it.
- *Best of 3 amplifies small edges,* by about 1.5× near 50–60%.
- *Familiarity:* a deck you know well usually beats an unfamiliar "better" deck. Switch late only for a
  big, clear edge (they suggest more than 6 points).
- *8-week plan:*
  - Weeks 8–7: map the meta.
  - Weeks 6–5: shortlist 3 decks against the top 4 decks; drop any deck with two matchups under 40%.
  - Weeks 4–3: lock the deck.
  - Week 2: tune flex slots.
  - Week 1: freeze the list and rest.
  This fits the existing "lock 2–3 weeks out" rule.

**Vol. 10: Swiss and event day**
- *Rounds and records:* rounds ≈ ceil(log2 players). The odds of finishing with X wins follow a
  binomial; with a 55% match win rate over 8 rounds, about 22% of runs end 6-2 or better.
- *Tiebreakers* reward early wins. Check the event's tiebreak rules.
- *Intentional draws:* take one only when you are mathematically locked into the cut.
- *Never* offer anything for a concession or decide a match randomly; that is a disqualification.
- *Time:* concede a hopeless game 1 early to save time for games 2 and 3.
- *Stamina:* water every round, protein and nuts instead of sugar, a short walk between rounds.
- *60-second reset:* after a bad-luck loss, put the cards down, breathe out slowly, call it "variance"
  if your process was sound, then start the next game fresh.

## What does not carry over to Lorcana

- **The stack, priority passing, APNAP ordering, instant-speed responses, "end of turn" plays and
  deferring to the last window.** Lorcana has almost no interaction on the opponent's turn. Triggered
  abilities resolve in a "bag", and the active player chooses the order.
- **Bluffing math (GTO bluff frequencies, minimum defense frequency) and "represent a trick with open
  mana".** Open ink represents nothing in Lorcana. What is left is predicting *their* next turn.
- **Combat tricks, blocking and chump blocks.** Lorcana has no blocking. Challenges are chosen by the
  attacker, and only exerted characters can be challenged. The nearest thing to "blocking" is keeping
  a character ready so it can't be challenged, or keeping removal for their questers.
- **Sideboarding, play/draw sideboard splits, transformational sideboards.** Lorcana has no sideboard.
  The ideas only apply to choosing flex slots.
- **Life totals, burn reach, life gain, mill as a win condition, graveyard recursion as a main
  axis.** Lorcana's only win is 20 lore (or the opponent running out of cards to draw).
- **Land screw/flood ratios for dedicated land cards.** Lorcana's version is counting inkable cards
  (about 3–4 in an opening seven) and uninkable count in the list.
- **Specific MTG/Pokémon numbers** (the 56.7% play/draw split, 24-land tables). Use Lorcana ladder data
  on the site instead.

## Changes to the practice tools

- **Journal:**
  - Win rates show a 95% "likely" range in Detailed mode.
  - Matchup colors only turn green or red when the whole range is above or below 50%.
  - The mistake box is now a practice target: top bucket, how often it came up, and the 1-in-5 goal.
  - New mistake type: "Playing not to lose".
- **Match-day card:** a Lore race check. Enter both lore totals and lore per turn. It says who wins the
  race and, if you're behind, how much lore per turn to take off their board or add to yours.
- **Mulligan trainer:** an optional 15-second clock for mulligan-only reps.
- **Playbook:**
  - Updated: race math, mistake types, reading the opponent, blind review, flex slots, ink and event
    rehearsal.
  - Added: sample size, mulligan reps, early board vs late cards, and Swiss/event-day rules.
