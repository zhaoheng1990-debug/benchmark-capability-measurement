"""Compute S1, S2, S3 and S8 from responses, then compare to printed cells."""
import csv
import json
from itertools import combinations
from pathlib import Path

root = Path(__file__).resolve().parent
answers, correct = {}, {}
with (root / "input/lookup.csv").open(encoding="utf-8-sig", newline="") as stream:
    for row in csv.DictReader(stream):
        key = (row["group"], int(row["world"]), int(row["seed"]), row["prompt"], int(row["position"]))
        if key in answers:
            raise ValueError(f"Duplicate: {key}")
        answers[key] = int(row["first"])
        correct[key] = int(row["gold"]) == answers[key]

groups = ["410M_t143000", "410M_t16000", "70M_t143000", "70M_t16000"]
if len(answers) != 12288:
    raise ValueError("Unexpected panel size")
pairs = [(g, w) for g in groups for w in range(128)]
seeds = (1, 2)


def vector(q, i, p, data=correct):
    return [data[*q, i, p, j] for j in range(4)]


def score(q, i, p):
    return sum(vector(q, i, p))


def passed(q, i, p):
    return int(score(q, i, p) == 4)


def joint(q, i):
    return passed(q, i, "I") * passed(q, i, "C")


def reversal(q, metric):
    return ((metric(q, 1, "I") - metric(q, 2, "I")) *
            (metric(q, 1, "C") - metric(q, 2, "C"))) < 0


def menu(q, i):
    return vector(q, i, "I") + vector(q, i, "C")


matched = {q for q in pairs if vector(q, 1, "P", answers) == vector(q, 2, "P", answers)}
tables = {name: [] for name in ("S1", "S2", "S3", "S8")}
for q in pairs:
    if q in matched and not passed(q, 1, "P") and joint(q, 1) != joint(q, 2):
        marks = "".join(str(int(v)) for v in vector(q, 1, "P"))
        tables["S1"].append([*q, marks, vector(q, 1, "P", answers),
                             *[[score(q, i, p) for p in "IC"] for i in seeds]])
for group in ["All", *groups]:
    subset = [q for q in matched if group == "All" or group == q[0]]
    tables["S2"].append([group, len(subset), len({q[1] for q in subset}),
                         sum(joint(q, 1) != joint(q, 2) for q in subset),
                         sum(sum(menu(q, 1)) != sum(menu(q, 2)) for q in subset),
                         sum(menu(q, 1) != menu(q, 2) for q in subset),
                         *(sum(reversal(q, f) for q in subset) for f in (score, passed))])
for group in groups:
    panel = [q for q in pairs if q[0] == group]
    for i in seeds:
        tables["S3"].append([group, i, *(sum(f(q, i, p) for q in panel)
                                         for f in (score, passed) for p in "PIC"),
                             sum(joint(q, i) for q in panel)])
    for match in (True, False):
        eligible = [q for q in panel if (q in matched) == match]
        counts = [sum((joint(q, 1), joint(q, 2)) == outcome for q in eligible)
                  for outcome in [(1, 0), (0, 1), (1, 1), (0, 0)]]
        tables["S8"].append([group, "Match" if match else "Differ", len(eligible),
                             *(sum(score(q, i, "P") for q in eligible) for i in seeds),
                             *counts, counts[0] - counts[1]])
orders = list(combinations(tables["S3"], 2))
flips = sum((a[2] - b[2]) * (a[-1] - b[-1]) < 0 for a, b in orders)
print(f"Reversed orders: {flips}/{len(orders)}")
print(json.dumps(tables, indent=2))
expected = json.loads((root / "reported.json").read_text(encoding="utf-8"))
if tables != expected or (flips, len(orders)) != (6, 28):
    raise ValueError("Mismatch with manuscript")
print("PASS S1 S2 S3 S8 and rank reversals")
