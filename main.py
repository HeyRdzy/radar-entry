# Undervisited Radar v6: logistic ranker, IRLS fit lam=20 on the 12 practice
# snapshots (30 features: 21 base + 6 in-week ranks + 3 centred slopes).
# k = round(sum probs) clamped 2..10; [] when drift<0.97, topp<0.34,
# <=8 probs>0.12 and sum<1.6. LOWO 11/12 @0.4, mean DCG 0.706. See BUILD_LOG.md.
import json, math, os
W = [5.5776, 2.1582, 0.3253, -0.6616, 4.1062, -0.6537, 0.7733, -1.1649,
     -0.2922, -11.5067, -0.7364, -0.1423, -2.1929, 2.025, -5.3723, 0.5423,
     0.0646, 2.2286, -0.9495, -9.2732, 0.6494, -0.5603, -3.3749, -0.948,
     2.9507, 3.4717, 2.6116, -2.6934, 2.259, -0.8414]
B = 9.3722


def md(a):
    a = sorted(a)
    n = len(a)
    return a[n // 2] if n % 2 else (a[n // 2 - 1] + a[n // 2]) / 2


def sl(d, lo, hi):
    xs, ys = [], []
    for i in range(lo, min(hi, len(d))):
        if d[i] > 0:
            xs.append(i)
            ys.append(math.log(d[i]))
    if len(xs) < 3:
        return 0.0
    xm = sum(xs) / len(xs)
    ym = sum(ys) / len(ys)
    dn = sum((x - xm) ** 2 for x in xs)
    return sum((x - xm) * (y - ym) for x, y in zip(xs, ys)) / dn if dn else 0.0


def bf(g):
    d = g.get("daily_visits") or [0]
    v = g.get("visits", 0)
    l1 = d[-1]
    l3 = sum(d[-3:]) / 3
    l7 = sum(d[-7:]) / 7
    bs = md(d[:11])
    nz = sum(1 for x in d if x > 0)
    mx = max(d)
    am = d.index(mx)
    nd = max(1, 100000 - v)
    sp = max(d[-2:]) / max(1.0, bs) if bs > 0 else 0.0
    mid = sum(d[7:10])
    pv = sum(d[-7:-3])
    return [
        math.log(l3 + 1), math.log(l1 + 1), math.log(max(1.0, bs)),
        min(sp, 30.0) / 10.0,
        sl(d, 0, 14) * 10, sl(d, 0, 12) * 10,
        sl(d, 9, 14) * 10, sl(d, 7, 14) * 10, sl(d, 11, 14) * 10,
        g.get("favorites", 0) / max(1, v), g.get("avg_session_min", 0) / 20.0,
        math.log(max(1, g.get("days_since_release", 1))),
        math.log(nd / max(1.0, l3)),
        nz / 14.0, 1.0 if nz <= 4 else 0.0,
        l1 / max(1.0, l3), (13 - am) / 13.0, d[-1] / max(1.0, mx),
        sum(d[-3:]) / max(1.0, mid) if mid > 0 else 0.0,
        math.log(l7 + 1),
        sum(d[-4:]) / max(1.0, pv) if pv > 0 else 0.0,
    ]


def main():
    ins = sorted(f for f in os.listdir("/input") if f.endswith(".in"))
    if not ins:
        return
    stem = ins[0][:-3]
    with open("/input/" + ins[0], encoding="utf-8") as fh:
        snap = json.load(fh)
    games = snap.get("games", [])
    elig = [g for g in games if g.get("visits", 0) < 25000
            and (g.get("daily_visits") or [0])]
    ranked = []
    if elig:
        big = [g for g in games if g.get("visits", 0) >= 25000]
        a = b = 0.0
        for g in big:
            d = g.get("daily_visits") or [0]
            h = max(1, len(d) // 2)
            a += sum(d[:h])
            b += sum(d[h:])
        dr = b / a if a > 0 else 1.0
        F = [bf(g) for g in elig]
        n = len(elig)
        for j in (4, 5, 6, 0, 9, 10):
            o = sorted(range(n), key=lambda i: F[i][j])
            for k, i in enumerate(o):
                F[i].append(k / max(1, n - 1))
        ms = [md([F[i][j] for i in range(n)]) for j in (4, 5, 6)]
        pr = []
        for i in range(n):
            r = F[i] + [F[i][j] - ms[t] for t, j in enumerate((4, 5, 6))]
            z = max(-30.0, min(30.0, B + sum(w * x for w, x in zip(W, r))))
            pr.append(1.0 / (1.0 + math.exp(-z)))
        o = sorted(range(n), key=lambda i: (-pr[i], elig[i].get("id", "")))
        s = sum(pr)
        empty = (len(games) >= 100 and dr < 0.97 and max(pr) < 0.34
                 and sum(1 for p in pr if p > 0.12) <= 8 and s < 1.6)
        if not empty:
            k = max(2, min(10, round(s)))
            ranked = [elig[i].get("id", "") for i in o[:k]]
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + stem + ".out", "w", encoding="utf-8") as fh:
        json.dump({"ranked": ranked}, fh)


if __name__ == "__main__":
    main()
