# Build log — Undervisited Radar (radar-entry)

Anchor: `makefun anchor 5dff078aec0ec0fb592fe6e6534d9b62cf9b42cd round 34538211`
(printed by `makefun init` as the first command in this repo.)

## Design

Single-file Python 3.13 stdlib program (`main.py`, ~5.5 KB). A logistic
regression over 30 features per eligible game, fitted on the 12 public
practice snapshots (p01–p12: 68 breakouts, ~2,300 eligible games). No
practice data ships in the repo — only the fitted weights as constants.

### What the data showed (exploratory fit)

- Raw recent level is a trap: the highest last-3-day games in every week
  are almost always one-day spikes that collapse (e.g. p01's top game at
  5,096/day finished the 30 days at 39,697 total). Top-by-level scores ~0.
- The strongest single signal is recent acceleration (last-3 vs last-7
  mean): games with ratio < 1 almost never break out (1 of ~300 with
  level > 200/day); ratio 1.3–2.0 is the sweet spot.
- The persistent false positives are **decaying spikes**: a huge day 4–5
  days ago, then a steady fall (late log-slope −0.33 to −0.42). Adding
  late-window slopes (last 5 / last 3 days) and last-day-vs-peak killed
  most of them.
- Favorites share (breakout median 0.069 vs 0.046) and session length
  (17.1 vs 12.9 min) both help, and separate look-alike new launches
  (e.g. p01 g91975 fav 0.090 broke out; g30555 fav 0.027 did not).
- Flat games that ignite only in the next 30 days (last-3 ≈ 65–130/day)
  are unpredictable by design — the rules say so. They cap recall,
  especially on quiet weeks (2–3 breakouts, ~1 invisible).
- Projection models (exponential extrapolation of the fitted slope)
  scored far worse than the discriminative logistic model (mean 0.10–0.19
  vs 0.30+), because extrapolated growth explodes on spike games.

### Model iterations (leave-one-week-out, top-8, old DCG without the 10-cap)

| model | LOWO mean | pass @0.4 |
|---|---|---|
| v1 logistic, basic features | 0.242 | 2/12 |
| v2 + spike/base features | 0.242 | 3/12 |
| v3 projection (slope extrapolation) | 0.101–0.192 | 0–1/12 |
| v4 + late slopes, last/peak, max-age | 0.304 | 5/12 |
| v5 + within-snapshot percentile ranks & median-centred slopes, lam=5 | 0.307 | 6/12 |

### Week-level rules (v5, corrected DCG with the 10-breakout cap, LOWO)

- Pick count by platform drift: 10 / 7 / 5 → mean 0.514, 8/12 @0.4.
- Empty-list rule (drift < 0.97, top prob < 0.34, ≤ 8 probs > 0.12):
  fires on 2/3 no-breakout weeks, 0/9 breakout weeks (LOWO).
- Bar breakdown on the 9 LOWO breakout weeks: ≥0.2 on 8/9, ≥0.4 on 6/9,
  ≥0.6 on 3/9.

### Revision

After v1 was validated, `main.py` was revised for robustness: defensive
`.get()` access for missing/empty fields (the brief's example has 7 daily
counts and no creator; hidden snapshots have 14 and all eight fields),
stable deterministic tie-break by game id. Scores unchanged after the
revision (re-run below).

## Validation (final code, official checker)

Run: each `.in` staged as `/input/<id>.in`, `python3 main.py`,
scored with `node examples/reference/checker/pack/main.ts`.
Docker is unavailable on this machine, so `grade-local --driver docker`
could not run; the manual simulation above plus the official checker is
the validation. Times are ~0.05 s per case (cap 2 s). Two runs of the same
case produce byte-identical output (checked on ex1, p01, p07, p12);
empty-games and all-ineligible synthetic snapshots both return `[]`.

| case | kind | breakouts | official score | bar 0.4 | picks |
|---|---|---|---|---|---|
| ex1 | example | 1 | 1.0000 | pass (bar 1) | 1 |
| p01 | quiet | 2 | 0.1063 | fail | 7 |
| p02 | quiet | 2 | 0.2895 | fail | 10 |
| p03 | quiet | 3 | 0.4483 | pass | 7 |
| p04 | normal | 5 | 0.4123 | pass | 7 |
| p05 | normal | 4 | 0.4441 | pass | 10 |
| p06 | normal | 7 | 0.3981 | fail (by 0.002) | 5 |
| p07 | viral | 15 | 0.6429 | pass | 10 |
| p08 | viral | 14 | 0.9364 | pass | 10 |
| p09 | viral | 16 | 0.8263 | pass | 10 |
| p10 | none | 0 | 1.0000 | pass | 0 |
| p11 | none | 0 | 1.0000 | pass | 0 |
| p12 | none | 0 | 0.0000 | fail | 5 |

In-sample dev pass count: **9/13** (ex1 + p03–p05 + p07–p09 + p10–p11).
Honest out-of-sample estimate is the LOWO figure above: 8/12 @0.4,
mean DCG 0.514. Known weaknesses: quiet weeks (p01 0.11, p02 0.29) —
few breakouts, ~1 per week invisible — and p12's no-breakout week, whose
top candidate (prob 0.49) looks like a genuine grower.

## Size

Repo files: `main.py` (~5.6 KB), `README.md`, `BUILD_LOG.md`,
`LICENSE` (MIT, from `makefun init`), `.makefun/owner.json`,
`.makefun/freshness.json` (from init). No data files, no dependencies.
Uncompressed total 15,070 bytes (6 files); `git archive HEAD | gzip -9`
is 6,980 bytes, so the compressed size is ~7 KB — small for tie-breaks.
`makefun check` on the submitted commit: 6 passed, 0 failed
(license_osi, entrypoint, repo_created_after_open, entry_source,
snapshot, competition_open; transcript checks run at submission).
