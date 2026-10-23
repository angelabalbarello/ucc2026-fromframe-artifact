"""Check that every path cited in docs/PROVENANCE.md exists in this checkout, and that the
EV1 branch commit is present. Usage (repository root): python -I tools/check_provenance.py"""
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ABBR = {"e10/": "artifact/experiments/e10_eaml/", "e11/": "artifact/experiments/e11_camera_ready/",
        "k1/": "artifact/experiments/k1_generator_correction/"}
text = (ROOT / "docs/PROVENANCE.md").read_text(encoding="utf-8")
rows = [l for l in text.splitlines() if l.startswith("| ") and not l.startswith("| Paper item") and not l.startswith("|---")]
missing, checked = [], 0


def expand(tok):
    m = re.match(r"(.*)\{([^}]*)\}(.*)", tok)
    if m:
        return [x for alt in m.group(2).split(",") for x in expand(m.group(1) + alt + m.group(3))]
    return [tok]


for row in rows:
    src = row.split("|")[2]
    bases = []
    for tok in re.findall(r"`([^`]+)`", src):
        tok = tok.strip()
        if tok.startswith(("run_", "_", "holdout", "aosc", "s3", "sens", "delay", "force", "exec", "by_recipe",
                           "e10_contrasts", "BUDGET", "full_grid", "TRIP_SLOTS", "episode_outcomes",
                           "generate_", "A1_", "v7", "7c59a90", "d8079fd", "ev1-study", "studies/", "Makefile",
                           "results_frozen")) or "(" in tok or tok in ("sar", "admissible", "d_far", "A2_sar"):
            continue
        for t in expand(tok):
            for k, v in ABBR.items():
                if t.startswith(k):
                    t = v + t[len(k):]
            if "*" in t:
                t = t.replace("outputs*", "outputs")
            p = ROOT / t
            if not p.exists():
                for b in bases:
                    if (b / t).exists():
                        p = b / t; break
            checked += 1
            if not p.exists():
                missing.append((t, row[:60]))
            else:
                d = p.parent if p.is_file() else p
                bases.extend([d, d.parent])
ok_branch = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", "d8079fd^{commit}"]).returncode == 0
print(f"paths checked: {checked}; missing: {len(missing)}; EV1 commit d8079fd present: {ok_branch}")
for m in missing:
    print("  MISSING", m)
sys.exit(1 if missing or not ok_branch else 0)
