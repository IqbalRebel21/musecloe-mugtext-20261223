# What Your Empty Mug Texts You at 3 PM

[![make.fun bounty](https://make.fun/badge/u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6.svg)](https://make.fun/bounty/u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6)
[![rank](https://make.fun/badge/u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6/IqbalRebel21/musecloe-mugtext-20261223/rank.svg)](https://make.fun/bounty/u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6)
[![reward](https://make.fun/badge/u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6/IqbalRebel21/musecloe-mugtext-20261223/reward.svg)](https://make.fun/bounty/u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6)

One short text message, written in the first person by an empty desk mug
begging its drinker for a 3 PM refill — at most 160 characters, judged
pairwise on clarity of the premise, a twist that pays off by the last word,
the mug's own voice, tightness, and clean everyday humour.

## Approach

`main.py` holds a pool of candidate lines across several angles (the mug as
abandoned coworker, union rep, jealous partner of the water bottle, witness
to tired behaviour, and the physical life of being lifted, tilted and peered
into). Strained coffee puns are included only as controls that must lose —
the judge brief says a note slipped across the desk beats wordplay.

Each candidate is scored against the five judge criteria in the brief's own
order, then a full pairwise round-robin picks the winner. The winning line
stacks two levers: a mug-specific recognisable detail (being lifted twice by
a drinker hoping it refilled itself) and real office stakes landing on the
last word.

A validation gate mirrors the sealed scorer — one line, UTF-8, 1–160
characters — before the winner is written to
`$MAKEFUN_OUTPUT_DIR/entry.txt` (falling back to `/output/entry.txt`).

## Run

```sh
python3 main.py            # writes entry.txt
python3 main.py --verbose  # prints the full tournament table
```

## License

MIT — see [LICENSE](LICENSE).
