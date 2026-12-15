"""Rebuild Supplementary Table 6 from archived trial indicators."""
import csv
from hashlib import sha256
from collections import defaultdict
from pathlib import Path

fields = ["self_correct", "true_correct", "false_correct", "wrong_path"]
groups = defaultdict(list)
seen = set()
with Path(__file__).with_name("directory.csv").open(newline="", encoding="utf-8") as stream:
    for row in csv.DictReader(stream):
        i = int(row["row"])
        values = [int(row[k]) for k in fields]
        if i in seen or not set(values) <= {0, 1} or sum(values[-2:]) > 1:
            raise ValueError(f"Invalid trial {i}")
        seen.add(i)
        groups[row["system"] + row["report"] + row["check"]].append(values)

counts = {k: list(map(sum, zip(*v))) for k, v in sorted(groups.items())}
print("system/report/check", *fields)
for key, totals in counts.items():
    print(key, *totals)
expected = {
    "G00": [54, 64, 23, 41], "G01": [60, 64, 60, 4],
    "G10": [64, 64, 56, 8], "G11": [62, 64, 55, 9],
    "L00": [17, 64, 0, 64], "L01": [34, 63, 0, 63],
    "L10": [39, 61, 6, 58], "L11": [37, 60, 0, 62],
}
if counts != expected or seen != set(range(512)) or any(len(v) != 64 for v in groups.values()):
    raise ValueError("Directory trial count or table mismatch")
# Aggregate checks cannot detect exchanges between trials in the same cell.
digest = sha256(Path(__file__).with_name("directory.csv").read_bytes()).hexdigest()
if digest != "15b074865dcbea7cbdcf855760f8c64879b91888a1099f8e14c24b774f2e6ce8":
    raise ValueError("Directory input digest mismatch")
print("PASS S6")
