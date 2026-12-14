"""EV2 — second milestone (freeze). Refuses unless every readiness item is satisfied.

Readiness is read from ev2/docs/FREEZE_READINESS.json (items set to true only by a human
decision recorded in EV2_DEVIATIONS.md). On success writes ev2/FREEZE.sha256 (protocol,
configuration, source, tests, development selection) and ev2/FREEZE_MARK.json.
Usage: python -I ev2/src/freeze.py [--check]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan as PLAN  # noqa: E402

EV2 = PLAN.EV2
READY = EV2 / "docs" / "FREEZE_READINESS.json"
FREEZE = EV2 / "FREEZE.sha256"
MARK = EV2 / "FREEZE_MARK.json"


def frozen_files():
    fs = sorted((EV2 / "src").glob("*.py")) + sorted((EV2 / "tests").glob("*.py"))
    fs += [EV2 / "config" / "ev2_config.json", EV2 / "config" / "seed_registry.json",
           EV2 / "docs" / "EV2_PROTOCOL.md", EV2 / "docs" / "AOSC_SC1_SPEC.md",
           EV2 / "outputs" / "dev" / "selection.json"]
    return fs


def readiness():
    r = json.loads(READY.read_text(encoding="utf-8"))
    missing = [k for k, v in r["items"].items() if v is not True]
    return r, missing


def sha_lf(p):
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def verify():
    """True if a freeze exists and every frozen file still matches."""
    if not (FREEZE.exists() and MARK.exists()):
        return False, ["no freeze milestone"]
    bad = []
    for ln in FREEZE.read_text(encoding="utf-8").splitlines():
        h, rel = ln.split(None, 1)
        p = PLAN.ROOT / rel.strip()
        if not p.exists() or sha_lf(p) != h:
            bad.append(rel.strip())
    return not bad, bad


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--check", action="store_true"); a = ap.parse_args()
    r, missing = readiness()
    if missing:
        raise SystemExit("freeze refused; readiness items not satisfied: " + ", ".join(missing))
    if a.check:
        print("ready"); return
    fs = frozen_files()
    absent = [str(f) for f in fs if not f.exists()]
    if absent:
        raise SystemExit(f"freeze refused; missing files: {absent}")
    FREEZE.write_text("".join(f"{sha_lf(f)}  {f.relative_to(PLAN.ROOT)}\n" for f in fs), encoding="utf-8")
    MARK.write_text(json.dumps(dict(frozen_at=time.strftime("%Y-%m-%dT%H:%M:%S%z"), code_hash=PLAN.code_hash(),
                                    freeze_sha256=sha_lf(FREEZE)), indent=1), encoding="utf-8")
    print("frozen", FREEZE)


if __name__ == "__main__":
    main()
