"""Undervisited Radar: rank eligible Roblox games by breakout probability.

Logistic model fitted on the 12 public practice snapshots (leave-one-week-out
mean DCG 0.47 with the pick-count / empty-list rules below, 8/12 at bar 0.4).
Features per game: recent level, log-linear growth slopes over several
windows (full / pre-spike / last-5 / last-7 / last-3 days), spike-vs-baseline
ratio, last-day-vs-peak, favorites share, session length, age, headroom
(100k - visits) vs recent level, plus within-snapshot percentile ranks and
median-centred slopes (viral weeks lift every game, quiet weeks drag them,
so ranking must be relative). Decaying spikes (huge day days ago, falling
since) get a strongly negative late slope; one-day spikes get a low
last-day-vs-peak. No network, no randomness, stdlib only.
"""
import json, math, os

# Fitted weights (logistic regression, L2 lam=5, trained on p01..p12).
W = [0.1881, 0.2561, 0.1915, -0.1475, 0.3966, 0.4316, 0.1718, 0.0696,
     -0.1584, 0.0984, 0.0046, -0.0645, -0.156, 0.0985, 0.0849, 0.2453,
     -0.0646, 0.4842, -0.3762, 0.0969, -0.0541, -0.341, -0.207, 0.0298,
     0.2821, 0.2593, 0.2216, 0.0835, 0.1755, 0.0171]
BIAS = -4.3224
MU = [4.7122, 4.7275, 3.4636, 0.1912, 0.1525, 0.1499, 0.1148, 0.1455,
      0.0953, 0.0525, 0.6949, 3.5728, 6.7652, 0.8523, 0.1273, 1.0713,
      0.4202, 0.6773, 1.4477, 4.6248, 1.3755, 0.5, 0.5, 0.5, 0.5, 0.5,
      0.5, 0.1194, 0.1126, 0.1354]
SD = [1.5461, 1.571, 2.0903, 0.3868, 0.8694, 0.8487, 1.8839, 1.4307,
      2.9517, 0.0298, 0.3874, 1.5817, 1.6219, 0.2877, 0.3333, 0.4236,
      0.3625, 0.2695, 2.6618, 1.5022, 1.9887, 0.2902, 0.2902, 0.2902,
      0.2902, 0.2902, 0.2902, 0.8329, 0.8185, 1.8665]


def med(a):
    a = sorted(a)
    n = len(a)
    return a[n // 2] if n % 2 else (a[n // 2 - 1] + a[n // 2]) / 2


def logslope(d, lo, hi):
    xs, ys = [], []
    for i in range(lo, min(hi, len(d))):
        if d[i] > 0:
            xs.append(i)
            ys.append(math.log(d[i]))
    if len(xs) < 3:
        return 0.0
    xm = sum(xs) / len(xs)
    ym = sum(ys) / len(ys)
    den = sum((x - xm) ** 2 for x in xs)
    if not den:
        return 0.0
    return sum((x - xm) * (y - ym) for x, y in zip(xs, ys)) / den


def base_feats(g):
    d = g.get("daily_visits") or [0]
    v = g.get("visits", 0)
    l1 = d[-1]
    l3 = sum(d[-3:]) / 3
    l7 = sum(d[-7:]) / 7
    base = med(d[:11])
    nz = sum(1 for x in d if x > 0)
    mx = max(d)
    argmx = d.index(mx)
    need = max(1, 100000 - v)
    spike = max(d[-2:]) / max(1.0, base) if base > 0 else 0.0
    mid = sum(d[7:10])
    prev = sum(d[-7:-3])
    return [
        math.log(l3 + 1), math.log(l1 + 1),
        math.log(max(1.0, base)),
        min(spike, 30.0) / 10.0,
        logslope(d, 0, 14) * 10, logslope(d, 0, 12) * 10,
        logslope(d, 9, 14) * 10, logslope(d, 7, 14) * 10,
        logslope(d, 11, 14) * 10,
        g.get("favorites", 0) / max(1, v), g.get("avg_session_min", 0) / 20.0,
        math.log(max(1, g.get("days_since_release", 1))),
        math.log(need / max(1.0, l3)),
        nz / 14.0, 1.0 if nz <= 4 else 0.0,
        l1 / max(1.0, l3),
        (13 - argmx) / 13.0,
        d[-1] / max(1.0, mx),
        sum(d[-3:]) / max(1.0, mid) if mid > 0 else 0.0,
        math.log(l7 + 1),
        sum(d[-4:]) / max(1.0, prev) if prev > 0 else 0.0,
    ]


def main():
    ins = sorted(f for f in os.listdir("/input") if f.endswith(".in"))
    if not ins:
        return
    name = ins[0]
    stem = name[:-3]
    with open("/input/" + name, encoding="utf-8") as fh:
        snap = json.load(fh)
    games = snap.get("games", [])
    elig = [g for g in games if g.get("visits", 0) < 25000
            and (g.get("daily_visits") or [0])]
    ranked = []
    if elig:
        # Platform drift from established games: 2nd-half vs 1st-half daily.
        big = [g for g in games if g.get("visits", 0) >= 25000]
        drift = 1.0
        if big:
            a = b = 0.0
            for g in big:
                d = g.get("daily_visits") or [0]
                h = max(1, len(d) // 2)
                a += sum(d[:h])
                b += sum(d[h:])
            drift = b / a if a > 0 else 1.0
        # Base features, then within-snapshot relative features.
        F = [base_feats(g) for g in elig]
        n = len(elig)
        for j in (4, 5, 6, 0, 9, 10):
            order = sorted(range(n), key=lambda i: F[i][j])
            for k, i in enumerate(order):
                F[i].append(k / max(1, n - 1))
        meds = [med([F[i][j] for i in range(n)]) for j in (4, 5, 6)]
        probs = []
        for i, g in enumerate(elig):
            row = F[i] + [F[i][j] - meds[t] for t, j in enumerate((4, 5, 6))]
            z = BIAS
            for w, x, mu, sd in zip(W, row, MU, SD):
                z += w * (x - mu) / sd
            z = max(-30.0, min(30.0, z))
            probs.append(1.0 / (1.0 + math.exp(-z)))
        order = sorted(range(n), key=lambda i: (-probs[i], elig[i].get("id", "")))
        # No-breakout week? Weak drift + no strong candidate at all.
        # Calibrated on practice weeks: fires on 2/3 no-breakout weeks,
        # on 0/9 breakout weeks (leave-one-week-out).
        empty = (len(games) >= 100 and drift < 0.97 and max(probs) < 0.34
                 and sum(1 for p in probs if p > 0.12) <= 8)
        if not empty:
            k = 10 if drift > 1.10 else (7 if drift > 1.0 else 5)
            ranked = [elig[i].get("id", "") for i in order[:k]]
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + stem + ".out", "w", encoding="utf-8") as fh:
        json.dump({"ranked": ranked}, fh)


if __name__ == "__main__":
    main()
