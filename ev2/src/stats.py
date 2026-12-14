"""EV2 — paired cluster bootstrap for ratio-of-sums statistics (EV2_PROTOCOL.md §6).

Each replicate draws clusters with replacement (same draw for both arms: pairing), sums the
counters of each arm over the drawn clusters and recomputes the statistic. A replicate whose
statistic is undefined (zero denominator) is counted and excluded; the share of undefined
replicates is reported, and a bound is NA when more than 1% of replicates are undefined.

Naming: `upper_one_sided(level=0.95)` is the one-sided 95% upper bound. The historical
field "U90" (mean + 1.645*SE) is also a one-sided 95% bound under a normal approximation;
1.282 would be the one-sided 90% factor. EV2 never uses the label U90.
"""
from __future__ import annotations

import numpy as np

from evmetrics import COUNTERS, RATIOS, STATS

MAX_UNDEFINED_SHARE = 0.01


def _matrix(clusters):
    return np.array([[c[k] for k in COUNTERS] for c in clusters], dtype=float)


def align(ca, cb):
    kb = {(c["persona"], c["seed"]): c for c in cb}
    keys = [(c["persona"], c["seed"]) for c in ca if (c["persona"], c["seed"]) in kb]
    ka = {(c["persona"], c["seed"]): c for c in ca}
    return [ka[k] for k in keys], [kb[k] for k in keys]


def weights(n, reps, rng):
    return rng.multinomial(n, np.full(n, 1.0 / n), size=reps).astype(float)


def _stat_rows(S, name):
    num, den = RATIOS[name]; i, j = COUNTERS.index(num), COUNTERS.index(den)
    with np.errstate(divide="ignore", invalid="ignore"):
        out = S[:, i] / S[:, j]
    out[S[:, j] == 0] = np.nan
    return out


def bootstrap(ca, cb=None, names=("sar12",), reps=20000, seed=20261214, kind="diff", w=None):
    """kind: 'level' (arm a), 'diff' (a - b) or 'ratio' (a / b). Returns per statistic:
    point, replicates summary and the undefined share. Pass `w` to reuse a weight matrix."""
    if cb is not None:
        ca, cb = align(ca, cb)
    n = len(ca)
    rng = np.random.default_rng(seed)
    W = weights(n, reps, rng) if w is None else w
    A = _matrix(ca); Sa = W @ A
    Sb = W @ _matrix(cb) if cb is not None else None
    res = {}
    for name in names:
        pa = STATS[name](dict(zip(COUNTERS, A.sum(0))))
        ra = _stat_rows(Sa, name)
        if kind == "level":
            p, r = pa, ra
        else:
            pb = STATS[name](dict(zip(COUNTERS, _matrix(cb).sum(0))))
            rb = _stat_rows(Sb, name)
            if kind == "diff":
                p = None if pa is None or pb is None else pa - pb; r = ra - rb
            else:
                p = None if pa is None or pb in (None, 0) else pa / pb
                with np.errstate(divide="ignore", invalid="ignore"):
                    r = ra / rb
                r[~np.isfinite(r)] = np.nan
        und = float(np.mean(np.isnan(r)))
        res[name] = dict(point=p, reps=r, undefined_share=und, n_clusters=n)
    return res


def lower_one_sided(r, level=0.95):
    if r["undefined_share"] > MAX_UNDEFINED_SHARE:
        return None
    return float(np.nanquantile(r["reps"], 1 - level))


def upper_one_sided(r, level=0.95):
    if r["undefined_share"] > MAX_UNDEFINED_SHARE:
        return None
    return float(np.nanquantile(r["reps"], level))


def ci_two_sided(r, level=0.95):
    if r["undefined_share"] > MAX_UNDEFINED_SHARE:
        return None
    a = (1 - level) / 2
    return [float(np.nanquantile(r["reps"], a)), float(np.nanquantile(r["reps"], 1 - a))]


def seed_weights(clusters, reps, rng):
    """Sensitivity: resample whole SEEDS (all personas of a seed together). Returns a weight
    matrix over clusters, so the same ratio-of-sums machinery applies."""
    seeds = sorted({c["seed"] for c in clusters})
    idx = {s: i for i, s in enumerate(seeds)}
    sw = rng.multinomial(len(seeds), np.full(len(seeds), 1.0 / len(seeds)), size=reps).astype(float)
    cols = np.array([idx[c["seed"]] for c in clusters])
    return sw[:, cols]


def bootstrap_by_seed(ca, cb=None, names=("sar12",), reps=20000, seed=20261214, kind="diff"):
    if cb is not None:
        ca, cb = align(ca, cb)
    W = seed_weights(ca, reps, np.random.default_rng(seed))
    return bootstrap(ca, cb, names, reps=reps, seed=seed, kind=kind, w=W)
