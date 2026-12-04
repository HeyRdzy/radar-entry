# Build log — Undervisited Radar v6 (radar-entry)

Anchor: `makefun anchor 5dff078aec0ec0fb592fe6e6534d9b62cf9b42cd round 34538211`

## v6 design (what changed vs v5)

- **Converged fit.** v5's weights came from an under-converged gradient
  descent; v6 fits the same 30 features with IRLS (Newton) logistic
  regression, L2 lam=20 (stronger than v5's lam=5), on all 12 practice
  weeks. A pure-Python IRLS implementation reproduces the NumPy fit to
  3e-13. Standardisation is folded into the weights, so the entry scores
  with a plain dot product (this also drops the MU/SD tables, ~500 B).
- **Adaptive pick count.** v5 picked 10/7/5 by platform drift, but drift
  does not separate week kinds (quiet p02 drifts 1.127, normal p06
  0.923). v6 sets k = round(sum of probs) — the expected breakout count
  — clamped to 2..10. Practice sums: quiet 1.7–2.5, normal 2.7–6.2,
  viral 12–26 (capped at 10), none 0.7–1.4.
- **Sharper empty rule.** v5's rule plus a prob-sum condition: empty iff
  drift < 0.97 and best prob < 0.34 and at most 8 probs > 0.12 and
  prob sum < 1.6. Fires on 3/3 no-breakout weeks, 0/9 breakout weeks
  (leave-one-week-out).
- **Lean features tested and rejected.** A ~10-feature model (recent
  acceleration, late slopes, favorites, session, headroom, level) with
  stronger L2 was tried with the same IRLS fit and adaptive k: 9/12
  LOWO, quiet 1/3, and it loses p12 (empty rule fails). The 30-feature
  model with rank/centred features is materially better, so v6 keeps it.

## Validation

Leave-one-week-out (honest estimate; official DCG, bar 0.4):
**11/12, quiet 2/3, normal 3/3, viral 3/3, no-breakout 3/3, mean DCG 0.706.**

| case | kind | score | picks | | case | kind | score | picks |
|---|---|---|---|---|---|---|---|---|
| p01 | quiet | 0.39 | 2 | | p07 | viral | 0.56 | 10 |
| p02 | quiet | 0.47 | 3 | | p08 | viral | 0.79 | 10 |
| p03 | quiet | 0.77 | 2 | | p09 | viral | 0.83 | 10 |
| p04 | normal | 0.42 | 6 | | p10 | none | 1.00 | 0 |
| p05 | normal | 0.83 | 4 | | p11 | none | 1.00 | 0 |
| p06 | normal | 0.41 | 3 | | p12 | none | 1.00 | 0 |

Dev (final model, official checker, 13 cases): **11/13** — ex1 1.0;
p02 0.6131, p03 0.7654, p04 0.5087, p05 0.8319, p07 0.7878, p08 0.9306,
p09 0.8669, p10–p12 1.0; fails p01 0.3869 and p06 0.3933, both by <0.014.
p01's second breakout is a 3-day-old game with falling last-3 days,
ranked 32nd — not recoverable without hurting the rest. Runtime
~0.05–0.08 s/case (cap 2 s); repeat runs byte-identical (checked p01,
p07, p12).

## Size

`main.py` is the readable source (3,890 B). Packing was tried and
REJECTED: `makefun compress` packed it to 1,786 B and the packed file
ran identically (same 11/13 dev scores, same output hashes), but
`makefun check` then FAILS `entry_source` — the packed stub is not valid
UTF-8 / holds NUL bytes, and this bounty runs the entry as the source
text in its repository. So v6 ships the readable source; the check gate
(0 failed) outranks the size target. Repo files: `main.py`, `README.md`,
`BUILD_LOG.md`, `LICENSE` (MIT), `.makefun/owner.json`,
`.makefun/freshness.json`. Compressed size (`git archive HEAD | gzip -9`):
≈5.5 KB (was 7,118 B in v5). Under this counting the floor is ~2,900 B
with no docs at all (readable source ~1,900 B gzipped + MIT LICENSE
~700 B + .makefun ~320 B), so the ~2.5 KB target is unreachable for
this entry with an MIT LICENSE; the lean model that would shrink the
entry further fails the flip condition (9/12 LOWO), so score was kept
over size.

## Checks

`makefun check`: 6 passed, 0 failed (license_osi, entrypoint,
repo_created_after_open, entry_source, snapshot, competition_open;
transcript checks run at submission).
