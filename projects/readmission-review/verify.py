"""Check identities, the browser payload and reference results without row-level data."""
import csv
import json
from math import isclose
from pathlib import Path

base = Path(__file__).resolve().parent
results = json.loads((base / "results/results.json").read_text())
q, c = results["queue"], results["cohort"]
assert c["train"] + c["test"] == c["unique_people"] == 54932
assert c["test"] == q["n"] == 13733 and q["positives"] == c["test_events"] == 1053
html = (base / "index.html").read_text(encoding="utf-8")
payload = json.loads(html.split("const data = ", 1)[1].split(";", 1)[0])
assert payload == q
with (base / "results/queues.csv").open() as f:
    assert q["rows"] == [{k: int(v) for k, v in row.items()} for row in csv.DictReader(f)]
for row, expected in zip(q["rows"], [(118,129,133), (212,219,226), (337,349,360), (423,443,469)], strict=True):
    assert row["k"] == q["n"] * row["percent"] // 100
    assert (row["prior"], row["util"], row["model"]) == expected
main = q["rows"][1]
overlap = results["overlap"]
assert main["model"] - main["prior"] == overlap["model_only_positives"] - overlap["prior_only_positives"] == 14
assert main["k"] - overlap["shared"] == 437 and q["positives"] - main["model"] == 827
t = results["ties"]
assert isclose(t["expected_events"], 104+785*190/1412)
groups = results["calibration"]
assert sum(g["n"] for g in groups) == q["n"]
assert isclose(sum(g["n"] * g["observed"] for g in groups), q["positives"])
assert round(results["metrics"]["model"]["auc"], 3) == 0.610
assert round(results["metrics"]["model"]["brier"], 5) == 0.06958
assert [round(x,2) for x in results["precision_difference_95"]["model_minus_prior_pp"]] == [-0.44,2.40]
print("Verified the aggregate tables, reference metrics, review-list identities and interactive payload.")
