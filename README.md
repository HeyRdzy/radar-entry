[![Undervisited Radar: Rank the Next Roblox Breakout — make.fun bounty](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Undervisited Radar rank on make.fun](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/HeyRdzy/radar-entry/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard)
[![Undervisited Radar reward on make.fun](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/HeyRdzy/radar-entry/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar: Rank the Next Roblox Breakout

Reads one snapshot from `/input/<id>.in`, writes `{"ranked": [...]}` — at
most 10 eligible games (under 25,000 visits) most likely to pass 100,000
visits within 30 days, likeliest first — to `/output/<id>.out`.

Run: `python3 main.py` (Python 3.13, stdlib only, no network,
deterministic, ~0.06 s per snapshot). `main.py` is the packed entrypoint
(`makefun compress` of the readable source; see BUILD_LOG.md).

## How it works

A logistic-regression ranker fitted on the 12 public practice snapshots
(68 breakouts, ~2,300 eligible games): 30 features per game — recent
level, log-growth slopes over five windows, spike ratios, favorites share,
session length, age, headroom, plus within-week percentile ranks and
median-centred slopes (viral weeks lift every game, quiet weeks drag
them, so ranking is relative). Pick count adapts to the week: k is the
rounded sum of the game's breakout probabilities (the expected breakout
count), clamped to 2–10, so quiet weeks get 2–3 picks and viral weeks get
10. A no-breakout week is answered with `[]` when drift < 0.97, best
prob < 0.34, at most 8 probs above 0.12 and the prob sum below 1.6.

Validation (official checker): dev 11/13; leave-one-week-out 11/12 at bar
0.4 — quiet 2/3, normal 3/3, viral 3/3, no-breakout 3/3, mean DCG 0.706.

## License

SPDX-License-Identifier: MIT — see [LICENSE](LICENSE).
