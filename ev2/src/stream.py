"""EV2 — guarded access to SC1 streams.

The seed guard (seeds.check) runs BEFORE any cache lookup or generator call, so a reserved
seed is refused even when a cached file exists. Cached streams are keyed by seed AND by a
hash of the generator/contract source files, so a changed generator never reuses a stale
cache. The historical EV1 runner (ev1/src/families.py) is used unchanged; this module only
reproduces its `stream()` record layout under a separate cache directory.
"""
from __future__ import annotations

import hashlib
import pickle
import sys
from pathlib import Path
from types import SimpleNamespace

EV2 = Path(__file__).resolve().parents[1]
ROOT = EV2.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seeds as SEEDS  # noqa: E402

GENERATOR_FILES = ("sc1/sim/sc1.py", "artifact/experiments/e10_eaml/scenarios.py",
                   "artifact/pipeline_completo/synthetic_driver_risk_v7.py",
                   "artifact/sim/driver_personas.py")
CACHE = EV2 / "cache"


def generator_hash() -> str:
    h = hashlib.sha256()
    for rel in GENERATOR_FILES:
        h.update(rel.encode()); h.update((ROOT / rel).read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


def _sc1():
    sys.path[:0] = [str(ROOT / "sc1" / "sim"), str(ROOT / "artifact")]
    import sc1  # noqa: E402
    return sc1


def stream(seed: int, mode: str = "dev", token=None, use_cache: bool = True):
    """Same record layout as ev1/src/families.stream(); guarded and hash-keyed."""
    SEEDS.check(seed, mode, token)                          # BEFORE cache or generator
    gh = generator_hash()
    f = CACHE / f"sc1_{seed}_{gh[:16]}.pkl"
    if use_cache and f.exists():
        out = pickle.loads(f.read_bytes())
        if out.get("generator_hash") == gh:
            return out
    sc1 = _sc1()
    sd = sc1.generate_seed_sc1(seed, keep=True, allow_reserved=(mode == "reanalysis"))
    trips = []
    for persona, trip, eps in sd.trips():
        lst = []
        for e in eps:
            c = e.comm
            lst.append(SimpleNamespace(
                persona=e.persona, trip=e.trip, slot=e.slot, recipe=e.recipe,
                cat=e.sit.sc1_category, progressive=bool(e.progressive),
                requires=bool(c.requires_alert), onset=int(c.onset),
                match_start=int(c.match_start), match_end=int(c.match_end),
                p_obs=e.p_obs.copy(), dx=e.dx.copy(), response_draw=float(e.response_draw)))
        trips.append((persona, trip, lst))
    out = dict(seed=seed, n_trips=sd.n_trips, personas=list(sd.personas),
               exogenous_hash=sd.exogenous_hash, generator_hash=gh, mode=mode, trips=trips)
    if use_cache:
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(pickle.dumps(out, protocol=4))
    return out
