# Story files

A story file is a YAML plan for a whole novel: cast, theme, and a chapter → scene → beat outline.
`ai-author plan` writes one from a premise; you can also write or edit one by hand. Run
`ai-author check <file>` after every edit. `stories/hampshire_marrow.yaml` is a complete example.

## Layout

```yaml
title: The Sourdough Affair
premise: A pompous mayor enters his wife's sourdough starter in a national science fair...
setting: A small English market town, 1930s          # optional
timeline: One weekend                                 # optional
theme:                                                # optional
  central_question: Can a man who must always be right admit he is wrong about yeast?
  thesis: Dignity at any price
  antithesis: Honest humiliation
  motif: A jar that keeps rising however hard it is pushed down
cast:
  - name: Mayor Alistair Pumble
    archetype: Pompous small-town mayor
    voice: Grand pronouncements that never quite land
    vulnerability: Terror of looking foolish in public
    status: 7                     # 1 (servant, nobody) .. 10 (duke, tycoon); drives status reversals
    max_words_per_turn: 25        # optional
    catchphrases: ["One must consider the long view."]   # optional, 0-2 is best
    contradiction: ""             # optional
objects:                          # optional: things that can be hidden, broken or mistaken
  starter jar: A stoneware jar that burps at the worst moments
running_jokes: []                 # optional
chapters:
  - number: 1
    title: The Unsanctioned Incubation
    premise: What happens in this chapter, in 2-3 sentences.
    secrets: []                   # things the reader knows that some characters don't
    callbacks: []                 # phrases or objects to bring back
    scenes:
      - title: The Smuggle
        setting: The mayor's study
        characters: [Mayor Alistair Pumble, Miss Penelope Finch]
        objective: Hide the jar before his wife comes home
        comic_opportunity: The jar will not stay quiet
        # optional: props, payoff, opposition, choice, emotional_movement,
        #           information_asymmetry, thematic_function, consequence, setup_payoff
        beats:
          - mechanism: PHYSICAL_COMPLICATION
            type: narrative       # narrative | dialogue
            objective: Get the jar behind the bookcase
            setup: The jar is heavier than it looks
            escalation: The bookcase is load-bearing
            payoff: The mayor ends up holding the bookcase while the jar sits serenely on the desk
          - mechanism: DEADPAN_REACTION
            type: dialogue
            participants: [Mayor Alistair Pumble, Miss Penelope Finch]
            objective: Penelope comments without comment
            payoff: '"Shall I tell Mrs Pumble you are rearranging the library, sir?"'
            # optional: reactions {name: reaction}, callback "exact phrase", length (tokens, default 180/220)
```

Rules that `ai-author check` enforces:

- Chapters are numbered 1..N without gaps.
- Every scene character, dialogue speaker and reaction belongs to the cast.
- Dialogue speakers are present in their scene.
- Beat ids are unique (they are generated as `ch1_s1_b1` unless you give an `id`).

It also warns about chapters planned under about 1,500 words, beats without a payoff, scenes
without dialogue, characters without a voice, and more than three catchphrases.

## The ten comic mechanisms

| Mechanism | What it does |
| --- | --- |
| `ESCALATION` | Each step makes the problem worse |
| `MISUNDERSTANDING` | Characters act on different beliefs about the same thing |
| `VERBAL_WIT` | Wordplay, sharp lines, comic similes |
| `DEADPAN_REACTION` | An understated response to something outrageous |
| `PHYSICAL_COMPLICATION` | Objects and bodies misbehave |
| `STATUS_REVERSAL` | The high are brought low, or the low gain the upper hand |
| `SOCIAL_EMBARRASSMENT` | A public humiliation that must be smoothed over |
| `DIALOGUE_SUBTEXT` | What is said is not what is meant |
| `DRAMATIC_IRONY` | The reader knows what a character does not |
| `CALLBACK` | An earlier joke, phrase or object returns with a twist |

A good beat names a concrete **payoff**: the line, image or event that lands the joke. "Something
funny happens" gives the writer model nothing to aim at.
