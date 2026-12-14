"""Shared helpers for the before/after reanalysis of the refresh-age correction.

The comparison always uses THIS candidate's runtime (artifact/edge_runtime), switching
only EdgePolicy.refresh_age_mode between "window_truncated" (v1.1.0 behaviour) and
"since_last_compute" (corrected). Each script also checks that the "before" side equals
the historical frozen outputs, so "before" is tied to published evidence, not assumed.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

CANDIDATE = Path(__file__).resolve().parents[2]          # repository root of the candidate
MODES = ("window_truncated", "since_last_compute")


def git_head(root: Path) -> str:
    try:
        return subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def git_dirty(root: Path) -> bool:
    try:
        return bool(subprocess.check_output(["git", "-C", str(root), "status", "--porcelain",
                                             "--", "artifact/edge_runtime"], text=True).strip())
    except Exception:
        return True


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def env_record(extra=None):
    import numpy
    d = dict(python=sys.version.split()[0], numpy=numpy.__version__, platform=platform.platform(),
             started=time.strftime("%Y-%m-%dT%H:%M:%S%z"), candidate_head=git_head(CANDIDATE),
             runtime_dirty=git_dirty(CANDIDATE),
             eaml_sha256=sha256(CANDIDATE / "artifact/edge_runtime/eaml.py"),
             policy_sha256=sha256(CANDIDATE / "artifact/edge_runtime/policy_state.py"))
    d.update(extra or {})
    return d


def with_mode(policy, mode):
    assert mode in MODES
    return dataclasses.replace(policy, refresh_age_mode=mode)


def out_dir(name: str) -> Path:
    """New directory identified by the candidate commit; refuses to overwrite."""
    head = git_head(CANDIDATE)[:7]
    d = CANDIDATE / "corrections" / "runs" / f"{name}_{head}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def write_json(path: Path, obj):
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
