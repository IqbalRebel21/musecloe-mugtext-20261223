# What Your Empty Mug Texts You at 3 PM

[![make.fun bounty](https://make.fun/badge/u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6.svg)](https://make.fun/bounty/u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6)
[![rank](https://make.fun/badge/u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6/IqbalRebel21/musecloe-mugtext-20261223/rank.svg)](https://make.fun/bounty/u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6)
[![reward](https://make.fun/badge/u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6/IqbalRebel21/musecloe-mugtext-20261223/reward.svg)](https://make.fun/bounty/u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-what-your-empty-mug-texts-you-at-3-pm-bb82c7d6)

One short text message, written in the first person by an empty desk mug
begging its drinker for a 3 PM refill — at most 160 characters, judged
pairwise on clarity of the premise, a twist that pays off by the last word,
the mug's own voice, tightness, and clean everyday humour.

## Approach

`main.py` holds a pool of candidate lines across angles only this mug can
speak from: its physical fate if it stays empty (filled with pens, borrowed
for soup, demoted to a loose-change jar), the slogan printed on it turning
into a lie, secrets it witnessed from the desk, relationship drama with its
drinker, envy of desk objects that did get topped up today, and deadpan
ultimatums. An earlier angle — the tired drinker and a generic office
consequence — ranked far outside the paid places in round 2, so it was
abandoned rather than polished; strained coffee puns are excluded entirely,
since the judge brief says a note slipped across the desk beats wordplay.

Each candidate is scored against the five judge criteria in the brief's own
order, then a full pairwise round-robin picks the winner. The winning line
front-loads the premise (3pm, empty, refill me), then threatens the one
refill a mug actually fears — being filled with pens — with the payoff
landing on the last word: "organizing".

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
