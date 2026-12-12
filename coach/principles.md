# Lorcana principles

The working playbook for coaching. Every source the player shares is distilled into this file,
translated to Lorcana, and merged by topic (no duplicates). Source notes live in `coach/sources/`.
Card text for the current meta decks is in `coach/cards.md`. Ladder numbers are on the site
(`site/data/bo1.json`, `bo3.json`) and in `work/data_*.json`.

Last merged source: `sources/2026-12-12-tcg-mastery-compendium.md`.

---

## 1. Rules that drive strategy

These are the mechanics most strategic advice hangs on. Check exact card wording in `cards.md`.

- **Win at 20 lore.** Questing is the main way to gain it. Count both clocks every turn from turn 4.
  Turns to win = ceil(lore still needed / lore per turn). Lore that does not take a full turn off your
  clock is often a trap; dropping from 4 turns to 3 is worth spending cards for.
- **Ink:** one card per turn into the inkwell, only cards with the inkwell symbol. Any inkable card can
  be ink, so the skill is choosing *which* card to ink. A missed drop compounds: missing turn 2 costs
  about 3× as much ink over a game as missing turn 6, and ink left unspent in turns 1–4 is the same as
  a missed drop. Set 14 adds
  **ink drops**: temporary ink you can remove to pay 1. "Mana" is always called ink or ink drops.
- **Going first skips the first draw.** The ladder average is about 55% on the play, 45% on the draw.
- **Mulligan:** once, put any number of cards on the bottom and draw that many.
- **Drying:** characters cannot quest, challenge or exert the turn they are played (Rush lets them challenge).
  Shift onto a dry character keeps it dry.
- **Challenging:** only exerted characters can be challenged (unless a card says otherwise). Both deal
  damage equal to strength; a character is banished when damage reaches its willpower. **Damage stays**
  between turns unless removed.
- **Every quest exposes the quester:** it is exerted on the opponent's turn and can be challenged.
  Every challenge exposes the challenger the same way.
- **Very little happens on the opponent's turn.** Unlike other card games, there is almost no
  instant-speed interaction, so open ink does not represent a trick. Read the opponent by what they will
  do on *their* turn, not by bluffs.
- Keywords that change the math: Evasive (only Evasive can challenge it), Bodyguard (must be challenged
  first, can enter exerted), Ward, Resist +N, Challenger +N, Reckless, Support, Rush, Singer N and songs
  (exert a character with enough cost instead of paying ink), Shift, Vanish, Boost, locations (lore at
  the start of your turn, moving costs ink).

## 2. Know the game plan (Knowledge)

- Know what your deck wins with and the 2 to 3 cards it most wants by turn 4. Build every turn around it.
- Start from a list that won an event (Tournament mode, PlayHub majors), learn why each card is there,
  then build your own version and test why the winning list is better.
- Learn what every top deck does and the 3 cards from each that punish you. Target: know nearly every
  card in the meta (see `cards.md`), so you can predict the opponent's next turn.
- **The triad.** Aggro becomes the storm (many cheap questers, wins before the opponent sets up);
  midrange rides it out (better cards on curve, wins the board in the middle turns); control weathers it
  (removal, card advantage, wins late). Even specialists should pilot the other two styles sometimes to
  learn their weak points.

## 3. Decide your role every turn

- Ask: who wins if the game goes long? If it is the opponent, you are the race; quest and pressure.
  If it is you, you are the control; remove their questers and protect your board.
- Count "cards in hand + characters on board" for both sides. About even: fight for the board
  (challenge their questers). Clearly ahead: ignore their board and quest to close. The role can flip
  mid-game; re-check at turn 4 and after every big swing.
- **Pivot triggers.** They land an engine you can't answer → you are the race now. They stumble on ink
  → be aggressive now. They are nearly out of cards and you hold the board → turn the corner and quest
  to close; every extra turn gives them another draw.
- **Early board, late cards.** Turns 1–4: board and lore beat cards, and spending two cards to keep
  pressure can be right. From about turn 6: cards beat tempo; draw engines and value characters
  ("when you play" or "when banished") decide games, and cheap "return to hand" effects lose value.
  Cheap removal only gains tempo if you spend the leftover ink the same turn.
- **Lore buffer.** Your "life" is how far they are from 20. The safe buffer is (20 − their lore) − the
  most lore they can make next turn (questers, locations, lore from actions). While it is comfortable,
  you can let a quester live and develop; once you are inside it, every quester must be answered.
- Tall vs wide: one big character dies to one removal; a wide board quests fast but dies to a board wipe.
  Choose based on what the opponent's deck can answer.

## 4. Each turn, in order

1. **Pause** before touching a card. What is the worst thing the opponent can do next turn with their
   ink and the cards their deck plays? Which of their cards can banish which of yours, at what cost?
2. **Role:** race or control (section 3).
3. **Clock:** your turns to 20 versus theirs. Quest when your turns ≤ theirs and you are next;
   otherwise remove their questers. Only trade a character to stop lore if it changes their turns to 20
   (the Match-day card has a Lore race check). Before going for the win, ask whether you need to this turn.
   Before passing, count the most lore they can gain next turn (ready questers, Support, locations,
   actions).
4. **Sequence:** information first (draw and "look at the top" effects), then choose the ink, then
   removal and challenges (clear Bodyguards first), then play characters, then quest. Hold cards that do
   not change the board when holding them costs nothing.
5. **Exposure:** before questing or challenging with a key character, check what can challenge it back.
   Sometimes the right play is to keep it ready.
6. **Do not feed their engine:** do not banish a character whose "when banished" or discard value helps
   them more than it helps you, and do not overextend into a turn where they reach the ink for a sweeper.
7. **Baiting:** with two threats, play the second-best first so removal goes there.
8. **Key turns, look 4 steps ahead:** my line → their best punish from their 2–3 likeliest hands → my
   recovery → the resulting lore and board. Never commit before checking step 2. Work out your default
   line for your 3 likeliest draws during their turn.
9. **When behind:** play to your outs. Count the cards that still win, and make the play that gives them
   the best chance instead of a safe play that only delays the loss. You cannot play around everything:
   make them have it. When every safe line loses anyway, ignore the "miss" branch and pick the line that
   maximizes chance of hitting × chance of winning if you hit.

## 5. Reading the opponent

- At the start of their turn, decide what you would do with their board, ink and likely hand. Then watch
  what they do and ask why they chose that line.
- A skipped play or unused ink narrows what they hold. What they ink early tells you what they do not need.
- How they defend (what they challenge, what they leave alone) tells you what they fear.
- **Negative inference:** if they let your engine live through two of their turns with ink available,
  they probably have no answer for it. Push. Update one signal at a time; several weak signals in the
  same direction add up.
- For any odd play, ask "which card makes this correct?" (a skipped challenge or unspent ink on their own
  turn often means a sweeper or a big play next turn, or a hand that can't use the ink).
- **Perfect recall is free:** track what they have shown, bottomed, mulliganed and played.

## 6. Practice (from the practice-method videos)

- **Session goal, not game goal.** One game is noise. Pick one goal per session (one skill or one
  matchup) and judge it across the whole session.
- **One matchup per session**, 2 to 3 hours, from both seats (on the play and on the draw).
- **Practice favored matchups first.** Being favored on paper does not convert at events unless you know
  why you are favored.
- **Play both sides.** After many games as deck A you only see A's strong moves. Piloting B shows when A
  is low on answers.
- **Open-hand games** with a partner for learning (show hands, stop and discuss disagreements). Closed-hand
  only when the goal is hand reading. A third player as an observer who asks "why that order?" exposes
  autopilot.
- **Scenario drills:** stack the opponent's best opening and play your normal shuffled hands into it;
  rebuild a mid-game board that keeps going wrong and replay it, changing one decision at a time.
- **Stress-test:** play out bad hands in practice instead of conceding; practice extending the game one
  more turn (keep a blocker, remove a quester) to learn how long your deck can stall before it must race.
- **Three phases:** Discovery (play the deck, log games, write questions: what is plan A, which cards feel
  clunky, misplay or weak card?), Repetition (answer them with volume plus review and outside views),
  Recognition (scenario drills for the board states that keep coming up). Practice is done when the
  questions are answered and trouble scenarios have plans.
- **Simulators (duels.ink)** are great for volume and mulligans but breed autopilot; mix in tabletop or
  open-hand sessions, and remember online opponents are often weaker than event opponents.
- **Mindless grinding memorizes wrong habits:** the same line can be safe at one lore total and losing at
  another. Always check the context that made a play right.
- **Mulligan-only reps:** 30 hands against one matchup, 15 seconds each; say keep/bottom and your turn
  1–3 plan (Mulligan trainer has a 15-second clock). Mulligan harder for early plays against fast decks;
  keep more in grindy mirrors. Bottoming any number makes partial mulligans cheap.
- **Small samples are noise.** 6-4 means anything from about 31% to 83%; 13-7 still includes losing
  matchups; proving a real 55% edge takes about 500 games. Use practice to find *why* a line wins
  (open-hand rewinds, scenarios), not to count wins. Swap decks with a partner to separate pilot skill
  from deck strength.
- **Coaching / watching:** prefer people who explain why, not just what. When watching a stronger player,
  predict their play before it happens.

## 7. Review

- Assume there was a way to win; never blame the cards. Review wins as hard as losses.
- Tag each mistake: mulligan, sequencing, role, reading the opponent, playing not to lose, mental game.
  Spend about 60% of practice on the top bucket until it shows up in fewer than 1 game in 5.
- **Blind review:** about a day later, stop the replay before each real decision, write your move,
  then reveal what you did.
- Beware results-oriented thinking (judging a line by the topdeck) and pet cards (remembering the one
  game a card won, forgetting the nine it sat in hand).
- Judge decisions by what was likely given what you knew, not by the result. Change a card only after the
  same problem has shown up three times.
- Keep the match log (the site's Practice tab). Its main job is perspective: after a 4 or 5 game losing
  streak, the long-term numbers stop you scrapping a deck that is still good.

## 8. Deck choice and event prep

- Choose on four things: card quality, synergy, meta positioning (ladder and PlayHub majors), and your
  comfort. A deck you know deeply often beats a stronger one you picked up late.
- **Lock the deck 2 to 3 weeks before a big event**, with about 48 core cards; use the last weeks to test
  the 10 to 12 flex slots. Freeze the exact list about 72 hours before.
- **Field EV** = Σ share × matchup win rate. The early-round field is wider than the top tables. The most
  played deck often underperforms because everyone prepares for it. Best of 3 amplifies small edges
  about 1.5× near 50–60% (55% games → 57.5% matches). Switch to an unfamiliar deck late only for a big,
  clear edge.
- **Flex slots: broad beats narrow.** Value ≈ share of field helped × win-rate gain. Rate each candidate
  when developing, at parity, ahead and behind; cut cards that only shine when ahead. Two-mode cards earn
  a premium. Linear (high-synergy) decks are strong but fragile to their key piece being removed;
  modular decks are steadier over long Swiss events.
- Tune flex slots to your own tendencies, not blindly to a pro's ratios. Cut cards that only help when
  already winning. Lorcana has no sideboard, so flex slots are your plan for the field.
- Nerves are normal: expect them in your first events and judge yourself on learning, not record.
- Event day: eat and drink steadily (water every round, protein instead of sugar), walk away between
  rounds, do not replay losses out loud. After a bad-luck loss, put the cards down, breathe out slowly,
  call it variance if your process was sound, and start fresh.
- **Swiss:** rounds ≈ ceil(log2 players); with a 55% match win rate over 8 rounds, about 1 run in 5 ends
  6-2 or better. Early wins help tiebreakers. Take an intentional draw only when you are mathematically
  locked into the cut. Never offer anything for a concession or decide a match randomly. Concede a
  hopeless game 1 early to leave time for games 2 and 3.
- Take real breaks when the game stops being fun (not the week before an event). Other strategy games
  (chess, deckbuilders) keep the thinking sharp.
- Feedback: separate yourself from your list. When a teammate questions a card, settle it with test
  games, not arguments.

## 9. Skill ladder

1. Knowledge: rules, every card in the meta, every top list.
2. Experience: reps, sequencing, calm under pressure.
3. to 5. Mastery of aggro, midrange and control fundamentals.
6. Adaptation: able to pilot any top deck (useful for testing partners: "run the gauntlet" of the top
   3 to 5 lists).
7. Innovation: building lists that attack the meta from an unexpected angle.
