"""Recompute reported binary metrics and check the synthetic results against the fixtures."""

import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def ratio(a, b):
    return a / b if b else None


def verify_metric(actual, expected):
    if expected is None:
        assert actual is None, actual
    else:
        assert actual is not None and math.isclose(actual, expected), (actual, expected)


def outcomes(expected, observed):
    return [[sum((a, b) == (left, right) for a, b in zip(expected, observed, strict=True))
             for right in ("pass", "fail")] for left in ("pass", "fail")]


def check_binary(metrics):
    ((true_pass, false_fail), (false_pass, true_fail)) = metrics["confusion"]["matrix"]
    total = true_pass + false_fail + false_pass + true_fail
    assert total == metrics["n"]
    accuracy = (true_pass + true_fail) / total
    chance = ((true_pass + false_fail) * (true_pass + false_pass) +
              (true_fail + false_pass) * (true_fail + false_fail)) / total**2
    for key, expected in (
        ("accuracy", accuracy),
        ("fail_recall", ratio(true_fail, true_fail + false_pass)),
        ("fail_precision", ratio(true_fail, true_fail + false_fail)),
        ("fail_f1", ratio(2 * true_fail, 2 * true_fail + false_fail + false_pass)),
        ("kappa", ratio(accuracy - chance, 1 - chance)),
    ):
        verify_metric(metrics[key], expected)


def main():
    report = json.loads((ROOT / "results/section-8.json").read_text(encoding="utf-8"))
    with (ROOT / "results/synthetic-judgments.csv").open(encoding="utf-8", newline="") as file:
        verdicts = list(csv.DictReader(file))
    checked = 0
    for study in report["studies"]:
        synthetic_file = {
            "D_qwen": "bilingual-pilot.jsonl",
            "D_llama": "bilingual-pilot.jsonl",
            "F_I": "controlled-variants.jsonl",
        }.get(study["section"])
        samples = {}
        if synthetic_file:
            samples = {s["id"]: s for s in map(json.loads,
                (ROOT / "data/synthetic" / synthetic_file).read_text(encoding="utf-8").splitlines())}
        for condition in study["conditions"]:
            metrics = condition["metrics"]
            if not metrics["confusion"]:
                continue
            check_binary(metrics)
            if samples:
                rows = [r for r in verdicts if r["run_id"] == condition["run_id"]]
                assert len(rows) == len(samples)
                assert outcomes(
                    [samples[r["sample_id"]]["labels"]["synthetic-expected"]["verdict"] for r in rows],
                    [r["verdict"] for r in rows],
                ) == metrics["confusion"]["matrix"]
            checked += 1
    assert checked > 0
    for comparison in report["paired_comparisons"].values():
        paired = comparison["paired_accuracy_b_minus_a"]
        verify_metric(paired["delta"], (comparison["b"]["correct"] - comparison["a"]["correct"]) / paired["n"])
    print(f"Verified {checked} binary metric records and {len(verdicts)} synthetic verdicts.")


if __name__ == "__main__":
    main()
