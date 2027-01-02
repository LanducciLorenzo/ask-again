"""Ask again: analysis plan in code (draft, written before any data).

  python analysis.py data/*.csv     analyse the files downloaded from the page
  python analysis.py --simulate     run the same analysis on invented data
  python analysis.py --sample-size  how many people are needed

Measure: how many times people choose to ask, from 0 to 18, with a short and with a long wait.
Main tests: people ask more when answers are unpredictable (H1, average of the two waits),
            and this difference is larger with the long wait (H2, long minus short).
            Welch's t-tests between the two groups, two-sided, Holm's correction.

Needs numpy, pandas, scipy and statsmodels.
Written by Lorenzo Landucci with the help of AI coding tools.
"""
import sys
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.power import TTestIndPower

PATTERNS = ["predictable", "unpredictable"]
CAP = 18                # most requests allowed in each of the two main parts


def one_row_per_person(trials):
    """The page repeats the totals on every row, so the first row of each person is enough."""
    p = trials.groupby("participant").first()
    p = p[["preview", "pattern", "long_first", "presses_short", "presses_long", "presses_last",
           "eager", "bored", "risk", "ai_use"]].copy()
    p["requests"] = (p["presses_short"] + p["presses_long"]) / 2
    p["long_minus_short"] = p["presses_long"] - p["presses_short"]
    return p


def exclude(p):
    """Exclusion: the version was chosen by hand, so it was not assigned at random."""
    keep = p["preview"] == 0
    print(f"People: {len(p)}, kept: {keep.sum()}, excluded (version chosen by hand): {(~keep).sum()}")
    return p[keep]


def compare(p, measure):
    """Unpredictable minus predictable. Welch's test does not assume that the groups vary equally."""
    x, y = (p.loc[p["pattern"] == g, measure] for g in reversed(PATTERNS))
    test = stats.ttest_ind(x, y, equal_var=False)
    low, high = test.confidence_interval(0.95)
    pooled = np.sqrt((x.var(ddof=1) + y.var(ddof=1)) / 2)
    return {"difference": x.mean() - y.mean(), "low": low, "high": high,
            "d": (x.mean() - y.mean()) / pooled, "p": test.pvalue}


def holm(ps):
    """Holm's correction for testing more than one main hypothesis."""
    order, out, worst = np.argsort(ps), np.empty(len(ps)), 0.0
    for rank, i in enumerate(order):
        worst = max(worst, min(1.0, ps[i] * (len(ps) - rank)))
        out[i] = worst
    return out


def line(name, r):
    return f"  {name:34s} {r['difference']:+6.2f}  95% CI [{r['low']:+.2f}, {r['high']:+.2f}]  d = {r['d']:+.2f}"


def report(trials):
    p = exclude(one_row_per_person(trials))
    if p["pattern"].value_counts().reindex(PATTERNS).fillna(0).min() < 2:
        sys.exit("Each version needs at least two people before anything can be compared.")
    print("\nAverages by version")
    print(p.groupby("pattern")[["presses_short", "presses_long", "presses_last", "eager", "bored"]]
          .mean().reindex(PATTERNS).round(2).to_string())
    capped = (p[["presses_short", "presses_long"]] == CAP).any(axis=1).groupby(p["pattern"]).mean()
    print("People who reached the limit of 18 at least once: "
          + ", ".join(f"{g} {capped[g]:.0%}" for g in PATTERNS))

    main = [("H1 more requests", "requests"), ("H2 more so with the long wait", "long_minus_short")]
    res = [compare(p, m) for _, m in main]
    print("\nMain tests: unpredictable minus predictable")
    for (name, _), r, adj in zip(main, res, holm([r["p"] for r in res])):
        r["p_holm"] = adj
        print(line(name, r) + f"  p = {r['p']:.4f}  Holm p = {adj:.4f}")

    print("\nSecondary, not corrected: unpredictable minus predictable")
    for name, m in [("requests when answers pay nothing", "presses_last"), ("eager while waiting", "eager"),
                    ("bored while waiting", "bored")]:
        print(line(name, compare(p, m)))
    d = p["long_minus_short"]
    low, high = stats.t.interval(0.95, len(d) - 1, d.mean(), stats.sem(d))
    print(f"  Everybody, long minus short wait: {d.mean():+.2f} requests, 95% CI [{low:+.2f}, {high:+.2f}]")
    return res


def simulate(n_per_group=213, more=1.5, more_if_long=1.5, seed=1):
    """Invented people. The sizes are guesses, used only to check that the code works."""
    rng = np.random.default_rng(seed)
    count = lambda mean, top: int(np.clip(round(rng.normal(mean, 3)), 0, top))
    out = []
    for g in PATTERNS:
        u = int(g == "unpredictable")
        for k in range(n_per_group):
            usual = rng.normal(8, 3)        # some people ask more than others
            out.append(dict(participant=f"{g}{k}", preview=0, pattern=g, long_first=int(rng.integers(0, 2)),
                            presses_short=count(usual + more * u, CAP),
                            presses_long=count(usual - 2 + (more + more_if_long) * u, CAP),
                            presses_last=count(usual / 2 + u, 12),
                            eager=int(rng.integers(1, 8)), bored=int(rng.integers(1, 8)),
                            risk=int(rng.integers(0, 11)), ai_use=int(rng.integers(0, 5))))
    return pd.DataFrame(out)


def sample_size(d=0.30, power=0.80):
    """Holm's strictest step tests one of the two hypotheses at 0.05 / 2."""
    n = int(np.ceil(TTestIndPower().solve_power(effect_size=d, alpha=0.05 / 2, power=power)))
    print(f"To find d = {d:.2f} with {power:.0%} power at alpha = 0.025: {n} people per version, {2 * n} in all")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--simulate"]:
        report(simulate())
    elif args == ["--sample-size"]:
        sample_size()
    elif args:
        report(pd.concat([pd.read_csv(f, dtype={"participant": str}) for f in args], ignore_index=True))
    else:
        print(__doc__)
