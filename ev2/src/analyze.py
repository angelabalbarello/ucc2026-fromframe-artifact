"""EV2 — confirmatory analysis of the final nominal campaign (H1-H5, Bonferroni) and the
secondary contrasts (C vs B0 and vs best single; I4 - C_age). Refuses without FINAL_DONE.
Usage: python -I ev2/src/analyze.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gates as GT  # noqa: E402
import plan as PLAN  # noqa: E402
import run_final as RF  # noqa: E402


def main():
    if not (RF.OUT / "FINAL_DONE_nominal").exists():
        raise SystemExit("analysis refused: final nominal campaign not completed")
    sel = json.loads((PLAN.EV2 / "outputs/dev/selection.json").read_text(encoding="utf-8"))
    by = {}
    for f in sorted(RF.OUT.glob("nominal_*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        for aid, cl in d["clusters"].items():
            by.setdefault(aid, []).extend(cl)
    prim = PLAN.CFG["primary_outcome"]; out = {"confirmatory": {}, "secondary": {}}
    for h, cid in sel["selected"].items():
        out["confirmatory"][h] = "no candidate" if not cid else GT.confirmatory(by[cid], by["B0"], prim[h])
    if sel["selected"].get("I4"):
        out["secondary"]["I4_minus_C_age"] = GT.evaluate(by[sel["selected"]["I4"]], by["C_age"], prim["I4"])
    if "C" in by:
        out["secondary"]["C_minus_B0"] = {h: GT.evaluate(by["C"], by["B0"], prim[h]) for h, c in sel["selected"].items() if c}
    (RF.OUT / "analysis.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    print(json.dumps({h: (v if isinstance(v, str) else v["success"]) for h, v in out["confirmatory"].items()}))


if __name__ == "__main__":
    main()
