"""EV2 — arm catalogue built from the versioned configuration (no manual copies of B0).

B0 is imported from the EV1 selection (ev1/outputs/search/selection.json, key M@2.50) and
checked against ev2_config.json; a mismatch stops everything.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

EV2 = Path(__file__).resolve().parents[1]
ROOT = EV2.parent
CFG = json.loads((EV2 / "config" / "ev2_config.json").read_text(encoding="utf-8"))
SEL = json.loads((ROOT / "ev1/outputs/search/selection.json").read_text(encoding="utf-8"))


def _cfg_of(key):
    r = SEL["selections"][key]
    return r["selected"], {k[4:]: v for k, v in r["summary"].items() if k.startswith("cfg.")}


def b0_cfg():
    cid, cfg = _cfg_of(CFG["b0"]["selection_key"])
    exp = CFG["b0"]["expected_cfg"]
    if cid != CFG["b0"]["expected_cfg_id"] or any(abs(cfg[k] - v) > 1e-12 for k, v in exp.items()):
        raise SystemExit(f"B0 import mismatch: {cid} {cfg} vs {exp}")
    return cfg


def arms():
    b0 = b0_cfg()
    out = {"B0": dict(kind="M", cfg=b0, eaml=None, mheg={"kind": "counting"}, role="base"),
           "C_age": dict(kind="M", cfg=b0, eaml={"refresh_age": "since_last_compute"},
                         mheg={"kind": "counting"}, role="control")}
    for h, spec in CFG["interventions"].items():
        for i, g in enumerate(spec["grid"]):
            aid = f"{h}_{i}"
            if h == "I5":
                out[aid] = dict(kind="M", cfg=b0, eaml={}, mheg={"kind": "risk_skip", **g}, role=h, params=g)
            else:
                out[aid] = dict(kind="M", cfg=b0, eaml=dict(g), mheg={"kind": "counting"}, role=h, params=g)
    out["B0_maxskip2"] = dict(kind="M", cfg=b0, eaml=None, mheg={"kind": "uniform", "max_skip": 2}, role="control")
    out["B0_W8"] = dict(kind="M", cfg={**b0, "W": 8}, eaml=None, mheg={"kind": "counting"}, role="control")
    for i, prob in enumerate(CFG["random_force_prob_grid"]):      # calibration-only arms (dev)
        out[f"RF_{i}"] = dict(kind="M", cfg=b0, eaml=None, mheg={"kind": "random", "prob": prob},
                              role="calibration", params={"prob": prob})
    comb = EV2 / "outputs" / "dev" / "selection.json"
    if comb.exists():
        c = json.loads(comb.read_text(encoding="utf-8")).get("combination")
        if c:
            out["C"] = dict(kind="M", cfg=b0, eaml=c["eaml"], mheg=c["mheg"], role="combination")
    for key, aid in (("S@2.50", "S117"), ("F@2.50", "F116")):
        cid, cfg = _cfg_of(key)
        assert cid == aid, (cid, aid)
        out[aid] = dict(kind=aid[0], cfg=cfg, role="control")
    return out


def arm_hash(arm) -> str:
    return hashlib.sha256(json.dumps(arm, sort_keys=True).encode()).hexdigest()[:16]


def code_hash() -> str:
    """Hash of everything that can change a decision or a metric."""
    h = hashlib.sha256()
    files = sorted((EV2 / "src").glob("*.py")) + [EV2 / "config" / "ev2_config.json",
                                                   EV2 / "config" / "seed_registry.json"]
    for rel in ("ev1/src/families.py", "ev1/src/metrics.py", "sc1/sim/sc1.py",
                "artifact/edge_runtime/eaml.py", "artifact/edge_runtime/ossl.py",
                "artifact/edge_runtime/mheg.py", "artifact/edge_runtime/event_guard.py",
                "artifact/edge_runtime/policy_state.py", "artifact/experiments/e10_eaml/arms.py"):
        files.append(ROOT / rel)
    for f in files:
        h.update(str(f.relative_to(ROOT)).encode()); h.update(f.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()
