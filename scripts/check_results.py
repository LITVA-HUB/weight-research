"""Recheck published arithmetic. Does not replicate model training."""
import csv
from pathlib import Path
from statistics import mean

root = Path(__file__).resolve().parents[1]
def rows(name):
    with (root / "data" / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

m = rows("weight_metrics.csv")
n = rows("nano_registry.csv")
assert len(n) == len({row["version"] for row in n}) == 103
assert sum(int(row["file_present"]) for row in n) == 44

def pick(exp, arm, metric, cohort=None):
    v = [float(r["value"]) for r in m if r["experiment"] == exp and
         r["arm"] == arm and r["metric"] == metric and
         (cohort is None or r["cohort"] == cohort)]
    assert len(v) == 1, (exp, arm, metric, cohort, len(v))
    return v[0]

a = pick("WarmStart", "weight", "median_steps", "threshold 1.35")
b = pick("WarmStart", "mean", "median_steps", "threshold 1.35")
assert (a, b) == (80, 150)
warm_loss = [r for r in m if r["experiment"] == "WarmStart" and r["metric"] in {"median_test_at_crossing", "mean_test_start", "mean_test_final"}]
assert warm_loss and {r["unit"] for r in warm_loss} == {"nat/byte"}
assert {r["unit"] for r in m if r["experiment"] == "TextBrief final Wiki"} == {"BPB"}
print(f"WarmStart: {b/a:.3f}x as many steps for mean weights to 1.35 nats/byte; lifetime compute excluded")

g = pick("TextBrief final Wiki", "v102", "test_bpb")
w = pick("TextBrief final Wiki", "1200-step warm", "test_bpb")
assert (g, w) == (2.4891, 2.56)
print(f"v102 minus warm control: {g-w:+.4f} BPB on the selected Wiki layout")

g = pick("200k search", "v26 patch", "gate_candidate")
w = pick("200k search", "v26 patch", "gate_base")
assert round(g-w, 4) == -1.4941
print(f"URAN finalist minus frozen v26: {g-w:+.4f} AP points on dev")

print(f"Rows: {len(m)}; registry: {len(n)} Nano, 44 files available at audit")

