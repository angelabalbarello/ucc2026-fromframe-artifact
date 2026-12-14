"""EV2 seed registry and guard. Every stream request passes through `check()` BEFORE any
cache lookup or generator call (EV2_PROTOCOL.md §4).

Modes
  "dev"      : only EV2 development seeds (14002-14011; 14001 retired, decision P6)
  "integration": only the retired seed 14001 (unit tests, generator checks); never used
               for selection or analysis
  "reanalysis": historical public seeds explicitly listed in historical_uses (labelled)
  "final"    : final nominal/stress seeds; allowed only when freeze requirements hold and
               the caller is the protected final runner (run_final.py passes a token)
Excluded seeds (13101-13110) are refused in every mode. Final seeds are bound to their
scenario: 15001-15020 only "nominal", 16001-16010 only "aosc_sc1".
"""
from __future__ import annotations

import json
from pathlib import Path

EV2 = Path(__file__).resolve().parents[1]
REG = json.loads((EV2 / "config" / "seed_registry.json").read_text(encoding="utf-8"))


def _rng(pair):
    a, b = pair
    return set(range(a, b + 1))


DEV = _rng(REG["ev2"]["dev"])
RETIRED = set(REG["ev2"].get("retired_dev", []))
FINAL_NOMINAL = _rng(REG["ev2"]["final_nominal"])
FINAL_STRESS = _rng(REG["ev2"]["final_stress"])
FINAL = FINAL_NOMINAL | FINAL_STRESS
EXCLUDED = set().union(*(_rng(p) for p in REG["ev2"]["excluded"]))
SCENARIOS = ("nominal", "aosc_sc1")
HISTORICAL = set().union(*(_rng(u["seeds"]) for u in REG["historical_uses"])) - EXCLUDED
_FINAL_TOKEN = object()          # only run_final.py obtains it, after freeze verification


class SeedAccessError(PermissionError):
    pass


def check(seed: int, mode: str, token=None, scenario: str = "nominal") -> None:
    seed = int(seed)
    if seed in EXCLUDED:
        raise SeedAccessError(f"seed {seed} is excluded from EV2 (reserved robustness set)")
    if scenario not in SCENARIOS:
        raise SeedAccessError(f"unknown scenario {scenario!r}")
    if mode == "integration":
        if seed not in RETIRED:
            raise SeedAccessError(f"seed {seed} is not the retired integration seed")
    elif mode == "dev":
        if seed not in DEV:
            raise SeedAccessError(f"seed {seed} is not an EV2 development seed")
    elif mode == "reanalysis":
        if seed not in HISTORICAL:
            raise SeedAccessError(f"seed {seed} is not a registered historical seed")
    elif mode == "final":
        if seed not in FINAL:
            raise SeedAccessError(f"seed {seed} is not an EV2 final seed")
        if token is not _FINAL_TOKEN:
            raise SeedAccessError("final seeds require the protected final runner after freeze")
    else:
        raise SeedAccessError(f"unknown mode {mode!r}")
    if mode != "final" and seed in FINAL:
        raise SeedAccessError(f"seed {seed} is reserved for the EV2 final campaign")
    if mode == "final":
        want = "nominal" if seed in FINAL_NOMINAL else "aosc_sc1"
        if scenario != want:
            raise SeedAccessError(f"final seed {seed} is bound to scenario {want!r}, not {scenario!r}")


def overlaps():
    """Sanity: EV2 sets are disjoint from each other and from history."""
    return dict(dev_final=DEV & FINAL, dev_hist=DEV & HISTORICAL, final_hist=FINAL & HISTORICAL,
                any_excluded=(DEV | FINAL | RETIRED) & EXCLUDED, retired_dev=RETIRED & DEV,
                retired_final=RETIRED & FINAL)
