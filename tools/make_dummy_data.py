#!/usr/bin/env python3
"""Generate the synthetic datasets in data/.

Everything here is made up with a fixed seed. The datasets exist to show the
*shape* each kind of figure expects (see data/README.md); the numbers mean
nothing. Re-running the script reproduces the same files.

    python tools/make_dummy_data.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEED = 20261218


def pid(i: int) -> str:
    return f"P{i:02d}"


def within_subject(rng, n=20):
    """One continuous measure, every participant in every condition (long format)."""
    conds = ["A", "B", "C", "D"]
    effect = {"A": 0.0, "B": 0.6, "C": 1.1, "D": 0.4}
    rows = []
    for i in range(1, n + 1):
        base = rng.normal(5.0, 1.0)              # participants differ a lot ...
        for c in conds:                          # ... conditions differ a little
            rows.append((pid(i), c, round(base + effect[c] + rng.normal(0, 0.45), 2)))
    return pd.DataFrame(rows, columns=["participant", "condition", "score"])


def between_groups(rng):
    """Skewed positive values (e.g. a duration) in independent groups of unequal size."""
    rows = []
    k = 1
    for g, n, mu in [("G1", 24, 6.2), ("G2", 18, 6.45), ("G3", 21, 6.35)]:
        for _ in range(n):
            rows.append((pid(k), g, round(float(np.exp(rng.normal(mu, 0.35))), 1)))
            k += 1
    return pd.DataFrame(rows, columns=["participant", "group", "time_ms"])


def two_factor_within(rng, n=18):
    """Two within-participant factors (3 x 2), one continuous value per cell."""
    rows = []
    for i in range(1, n + 1):
        base = rng.normal(50, 8)
        for a, ea in zip(["low", "mid", "high"], [0, 6, 14]):
            for b, eb in zip(["X", "Y"], [0, 4]):
                inter = 5 if (a == "high" and b == "Y") else 0
                rows.append((pid(i), a, b, round(base + ea + eb + inter + rng.normal(0, 4), 1)))
    return pd.DataFrame(rows, columns=["participant", "factor_a", "factor_b", "value"])


def likert(rng, n=24):
    """7-point items answered once per condition. 1 = disagree ... 7 = agree."""
    items = ["Q1", "Q2", "Q3", "Q4", "Q5"]
    shift = {"A": -0.8, "B": 0.0, "C": 0.9}
    rows = []
    for i in range(1, n + 1):
        lean = rng.normal(0, 0.7)
        for c in ["A", "B", "C"]:
            for q_i, q in enumerate(items):
                latent = 4 + shift[c] + lean + 0.3 * (q_i - 2) + rng.normal(0, 1.1)
                rows.append((pid(i), c, q, int(np.clip(np.rint(latent), 1, 7))))
    return pd.DataFrame(rows, columns=["participant", "condition", "item", "response"])


def binary_trials(rng, n=16, trials=20):
    """Correct / incorrect per trial; near the ceiling on purpose."""
    p = {"A": 0.95, "B": 0.90, "C": 0.82}
    rows = []
    for i in range(1, n + 1):
        skill = rng.normal(0, 0.03)
        for c in p:
            for t in range(1, trials + 1):
                rows.append((pid(i), c, t, int(rng.random() < min(0.995, p[c] + skill))))
    return pd.DataFrame(rows, columns=["participant", "condition", "trial", "correct"])


def pre_post(rng, n=14):
    """Two measurements per participant: before and after."""
    rows = []
    for i in range(1, n + 1):
        pre = rng.normal(60, 10)
        post = pre + rng.normal(6, 6)
        rows += [(pid(i), "pre", round(pre, 1)), (pid(i), "post", round(post, 1))]
    return pd.DataFrame(rows, columns=["participant", "time", "value"])


def timeseries(rng, n=12):
    """A signal sampled over time, several participants per condition, irregular sampling."""
    rows = []
    for c, amp in [("A", 1.0), ("B", 1.6)]:
        for i in range(1, n + 1):
            t = np.sort(rng.uniform(0, 10, 60))
            phase = rng.normal(0, 0.3)
            y = 10 + amp * np.sin(t / 1.6 + phase) + 0.25 * t + rng.normal(0, 0.35, t.size)
            rows += [(pid(i), c, round(tt, 3), round(yy, 3)) for tt, yy in zip(t, y)]
    return pd.DataFrame(rows, columns=["participant", "condition", "time_s", "value"])


def scatter(rng, n=60):
    """Two continuous measures per participant, two groups."""
    rows = []
    for i in range(1, n + 1):
        g = "G1" if i <= n // 2 else "G2"
        x = rng.normal(30, 7)
        y = (0.6 if g == "G1" else 0.25) * x + rng.normal(0, 3.5) + (0 if g == "G1" else 8)
        rows.append((pid(i), g, round(x, 2), round(y, 2)))
    return pd.DataFrame(rows, columns=["participant", "group", "x", "y"])


def ranking(rng, n=20):
    """Each participant ranks four options (1 = best). Every row set is a permutation."""
    opts = ["A", "B", "C", "D"]
    pref = np.array([0.2, 1.0, 0.6, -0.3])
    rows = []
    for i in range(1, n + 1):
        u = pref + rng.gumbel(0, 0.9, 4)
        order = np.argsort(-u)
        for rank, k in enumerate(order, start=1):
            rows.append((pid(i), opts[k], rank))
    return pd.DataFrame(rows, columns=["participant", "option", "rank"])


def events(rng, n=4, length=30.0):
    """Intervals on a time line: who was in which state from when to when."""
    states = ["state1", "state2", "state3"]
    rows = []
    for i in range(1, n + 1):
        t = 0.0
        s = 0
        while t < length:
            d = float(rng.gamma(2.0, [1.6, 0.6, 0.9][s]))
            rows.append((pid(i), states[s], round(t, 2), round(min(length, t + d), 2)))
            t += d
            s = int(rng.choice([k for k in range(3) if k != s], p=[0.7, 0.3] if s == 0 else [0.8, 0.2]))
    return pd.DataFrame(rows, columns=["participant", "state", "start_s", "end_s"])


def signed_change(rng, n=18):
    """A difference from a reference (0 = no change), which can be negative."""
    rows = []
    for i in range(1, n + 1):
        for c, mu in [("B", 0.8), ("C", -0.4), ("D", 0.1)]:
            rows.append((pid(i), c, round(rng.normal(mu, 1.2), 2)))
    return pd.DataFrame(rows, columns=["participant", "condition", "delta"])


def multi_measure(rng, n=40):
    """Six measures per participant with some correlation (wide format)."""
    cov = np.array([
        [1.0, 0.6, 0.4, 0.1, -0.2, 0.0],
        [0.6, 1.0, 0.5, 0.0, -0.1, 0.1],
        [0.4, 0.5, 1.0, 0.2, 0.0, 0.0],
        [0.1, 0.0, 0.2, 1.0, 0.5, -0.3],
        [-0.2, -0.1, 0.0, 0.5, 1.0, -0.4],
        [0.0, 0.1, 0.0, -0.3, -0.4, 1.0],
    ])
    x = rng.multivariate_normal(np.zeros(6), cov, n)
    df = pd.DataFrame(np.round(x * 10 + 50, 1), columns=[f"m{k}" for k in range(1, 7)])
    df.insert(0, "participant", [pid(i) for i in range(1, n + 1)])
    return df


def counts(rng, n=20):
    """A count per participant and condition (e.g. occurrences in a session)."""
    rows = []
    for i in range(1, n + 1):
        rate = rng.gamma(4, 1.5)
        for c, m in [("A", 1.0), ("B", 0.7), ("C", 0.5)]:
            rows.append((pid(i), c, int(rng.poisson(rate * m))))
    return pd.DataFrame(rows, columns=["participant", "condition", "count"])


def choices(rng, n=30):
    """One categorical answer per participant per condition (composition)."""
    cats = ["cat1", "cat2", "cat3", "other"]
    p = {"A": [0.5, 0.25, 0.15, 0.1], "B": [0.3, 0.35, 0.25, 0.1], "C": [0.15, 0.3, 0.45, 0.1]}
    rows = [(pid(i), c, rng.choice(cats, p=p[c])) for c in p for i in range(1, n + 1)]
    return pd.DataFrame(rows, columns=["participant", "condition", "choice"])


GENERATORS = {
    "within_subject": within_subject,
    "between_groups": between_groups,
    "two_factor_within": two_factor_within,
    "likert": likert,
    "binary_trials": binary_trials,
    "pre_post": pre_post,
    "timeseries": timeseries,
    "scatter": scatter,
    "ranking": ranking,
    "events": events,
    "signed_change": signed_change,
    "multi_measure": multi_measure,
    "counts": counts,
    "choices": choices,
}


def main() -> None:
    DATA.mkdir(exist_ok=True)
    for k, (name, gen) in enumerate(GENERATORS.items()):
        rng = np.random.default_rng(SEED + k)   # one stream per file: adding a file changes no other
        df = gen(rng)
        df.to_csv(DATA / f"{name}.csv", index=False)
        print(f"data/{name}.csv  {len(df)} rows  {list(df.columns)}")


if __name__ == "__main__":
    main()
