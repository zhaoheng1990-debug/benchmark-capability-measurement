"""Recalculate manuscript contrasts from responses and check the supplied linkage."""
from pathlib import Path
import csv
import math
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256

root = Path(__file__).resolve().parent


def rows(name):
    with (root / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check(label, observed, expected):
    if observed != expected:
        raise ValueError(f"{label}: {observed} differs from {expected}")
    print(label, observed)


def choose(a, b):
    if a == b:
        raise ValueError("Unexpected tie in this decision")
    return 1 if a > b else 2


responses = defaultdict(dict)
outside = Counter()
for r in rows("input/lookup.csv"):
    key = r["group"], int(r["world"])
    item = int(r["seed"]), r["prompt"], int(r["position"])
    if item in responses[key]:
        raise ValueError("Duplicate response")
    responses[key][item] = r
    outside[item[1]] += int(r["outside"])
check("Outside flags P I C", [outside[a] for a in "PIC"], [760, 260, 290])
check("Pairs", len(responses), 512)


def vec(q, i, arm, field="first"):
    return tuple(int(responses[q][i, arm, j][field]) for j in range(4))


def score(q, i, arm):
    return sum(v == g for v, g in zip(vec(q, i, arm), vec(q, i, arm, "gold")))


seeds = (1, 2)
joint = {(q, i): int(score(q, i, "I") == score(q, i, "C") == 4)
         for q in responses for i in seeds}
perfect = {q for q in responses if all(score(q, i, "P") == 4 for i in seeds)}
check("Perfect pairs and worlds", (len(perfect), len({q[1] for q in perfect})), (112, 82))
base = Counter()
extensions = Counter()
margin = Counter()
for g in sorted({q[0] for q in responses}):
    panel = [(g, w) for w in range(128)]
    matched = [q for q in panel if vec(q, 1, "P") == vec(q, 2, "P")]
    splits = sum(joint[q, 1] != joint[q, 2] for q in matched)
    for n in (2, 4):
        extensions[n] += splits * Fraction(math.comb(len(matched)-1, n-1), math.comb(127, n-1))
    totals = [sum(joint[q, i] for q in panel) for i in seeds]
    for q in panel:
        old = choose(*(totals[i-1] - joint[q, i] for i in seeds))
        a, b = (score(q, i, "P") for i in seeds)
        new = old if a == b else choose(a, b)
        base["before"] += joint[q, old]
        base["after"] += joint[q, new]
        base[joint[q, new] - joint[q, old]] += 1
        base[g] += joint[q, new]
        if q in perfect:
            m = choose(*(min(float(responses[q][i, "P", j]["plain_margin"])
                              for j in range(4)) for i in seeds))
            for arm in "IC":
                margin[arm] += score(q, m, arm) == 4
check("Higher P with history fallback: before after gains losses 70M late",
      [base[k] for k in ["before", "after", 1, -1, "70M_t143000"]], [219, 234, 27, 12, 66])
check("Expected splits at 8 and 16 questions", [round(float(extensions[n]), 2) for n in (2, 4)], [19.34, 2.73])
check("Minimum P margin: inventory and choices", [margin[a] for a in "IC"], [82, 82])

directory = rows("directory.csv")
check("Forced wrong starts: full paths and trials",
      (sum(int(v["wrong_path"]) for v in directory), len(directory)), (309, 512))
links = rows("native_links.csv")
check("Link file digest", sha256((root / "native_links.csv").read_bytes()).hexdigest(), "804ca9459cc7bb6c8ddbd05aede94d201a4b2c67f0859f93c9fcf12c8eba5bd6")
check("Supplied self-start links", [(x["row"], x["version"]) for x in links],
      [("312", "original"), ("316", "swapped")])
check("Distinct supplied group IDs", len({x["link_group"] for x in links}), 1)
index = {x["row"]: x for x in directory}
check("Linked system, report, check and self correctness",
      {tuple(index[x["row"]][k] for k in ("system", "report", "check", "self_correct"))
       for x in links}, {("L", "0", "0", "0")})
print("PASS. Link membership and self-start grading are supplied annotations.")
