[![Undervisited Radar: Rank the Next Roblox Breakout — make.fun bounty](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Undervisited Radar rank on make.fun](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/HeyRdzy/radar-entry/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard)
[![Undervisited Radar reward on make.fun](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/HeyRdzy/radar-entry/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar: Rank the Next Roblox Breakout

A forecaster that reads one snapshot of Roblox game records from
`/input/<id>.in` and writes `{"ranked": [...]}` — at most 10 eligible games
(under 25,000 visits) most likely to pass 100,000 visits within the next
30 days, likeliest first — to `/output/<id>.out`.

Run: `python3 main.py` (Python 3.13, stdlib only, no network, deterministic,
~0.05 s per snapshot).

## How the forecaster works

A logistic-regression model fitted on the 12 public practice snapshots
(68 breakouts among ~2,300 eligible games). For each eligible game it
computes, from the 14 daily visit counts:

- **Level**: recent daily level (`log` of the last-3-day mean, last day,
  and the median baseline of the first 11 days).
- **Growth shape**: log-linear slopes over five windows — full 14 days,
  first 12 days (pre-spike), last 5, last 7, last 3 days. Steady growers
  have a positive slope in *every* window; decaying spikes (one huge day
  days ago, falling since) have a positive full slope but a strongly
  negative late slope, and one-day spikes have a low last-day-vs-peak.
- **Staying power**: favorites/visits share and average session length —
  the noisy signal that growth persists instead of fading.
- **Headroom**: `log((100,000 − visits) / recent daily level)` — how many
  days of flat running it would take to reach the breakout line.
- **Relative ranking**: within-snapshot percentile ranks of slope, level,
  favorites and session, plus slopes centred on the snapshot median.
  Viral weeks lift every game and quiet weeks drag them down, so absolute
  thresholds alone mislead; the model ranks games against their own week.

Week-level rules, calibrated on the practice weeks:

- **Pick count by platform drift** (established games' 2nd-half vs 1st-half
  daily visits): drift > 1.10 (viral) → 10 picks, > 1.00 → 7, else 5.
  Extra weak picks cost DCG points on quiet weeks; on viral weeks the
  denominator is already capped at 10, so 10 picks are free.
- **Empty list for no-breakout weeks**: when drift < 0.97 *and* the best
  candidate scores < 0.34 *and* at most 8 candidates score > 0.12, output
  `[]`. On the practice weeks this fires on 2 of 3 no-breakout weeks and
  on 0 of 9 breakout weeks (leave-one-week-out).

Fitted weights live as constants at the top of `main.py`; there is no data
file and nothing to train at run time.

## License

SPDX-License-Identifier: MIT — see [LICENSE](LICENSE).
