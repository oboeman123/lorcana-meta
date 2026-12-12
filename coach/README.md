# Coaching knowledge base

Training mode: the player shares material (videos, articles, guides, game theory), and it is distilled
here so every session coaches from the same knowledge.

- `principles.md`: the working playbook, organized by topic and translated to Lorcana. Start here.
- `cards.md`: rules text and stats for every card in the current top decklists, grouped by deck with each
  deck's shape. Regenerate with `cd work && python3 ../scripts/cardref.py ../coach/cards.md`.
- `sources/`: one note per shared source: takeaways, the Lorcana translation, and what does not translate.

The site's Playbook (`data/playbook.json`) carries only short rules and drills, without source lists.
