"""Replay Sections 9 and 10 metrics from public verdicts or extract from the frozen local study."""

import argparse
import json
import math
import random
import statistics
from pathlib import Path

from check_results import outcomes, ratio

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "results" / "sections-9-10.json"
STUDY = "js-605d7aa03677"
MODELS = {"qwen": "qwen3:4b-instruct", "llama": "llama3.1:8b-instruct-q4_K_M"}
CONDITIONS = ("baseline", "repeat", "ragas", "deepeval")
RESAMPLES = 5000
SEED = 20260829


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def extract(store):
    study = read_json(store / "judge_studies" / f"{STUDY}.json")
    rater = study["rater"]
    samples = study["dataset_snapshot"]["samples"]
    cases = {
        s["id"]: {
            "source_group": s["metadata"]["source_group"],
            "reference": s["labels"][rater]["verdict"],
        }
        for s in samples
    }
    if any(s["metadata"]["study_partition"] != "dev" for s in samples):
        raise ValueError("Expected a development-only snapshot.")

    runs = {}
    for model, tag in MODELS.items():
        runs[model] = {}
        for name in CONDITIONS:
            (condition,) = (
                c
                for c in study["conditions"]
                if c["dimension"] == name and c["spec"]["model"] == tag
            )
            run_id = condition["run_id"]
            run = read_json(store / "judge_runs" / f"{run_id}.json")
            if (
                run["dataset_snapshot"]["samples"] != samples
                or run["spec"]["model"] != tag
            ):
                raise ValueError(f"Run {run_id} does not match the frozen study.")
            rows = {
                r["sample_id"]: {
                    "verdict": r["verdict"],
                    **(
                        {"repeats": [a.get("verdict") for a in r["attempts"]]}
                        if name == "repeat"
                        else {}
                    ),
                    **(
                        {"faithfulness": r["faithfulness"]["score"]}
                        if name in ("ragas", "deepeval")
                        else {}
                    ),
                }
                for r in run["results"]
            }
            if rows.keys() != cases.keys() or len(rows) != len(run["results"]):
                raise ValueError(f"Run {run_id} has unexpected sample IDs.")
            runs[model][name] = {
                "run_id": run_id,
                "operations": {
                    key: condition["operations"][key]
                    for key in (
                        "attempted",
                        "scored",
                        "median_seconds",
                        "input_tokens",
                        "output_tokens",
                    )
                },
                "rows": rows,
            }
    return {
        "study": STUDY,
        "dataset_sha256": study["dataset_sha256"],
        "rater": rater,
        "partition": "dev",
        "models": MODELS,
        "cases": cases,
        "runs": runs,
    }


def exact_binomial_95(successes, total):
    """Invert the binomial tail for a two-sided Clopper–Pearson interval."""

    def invert(count, target):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            p = (lo + hi) / 2
            tail = sum(
                math.comb(total, i) * p**i * (1 - p) ** (total - i)
                for i in range(count, total + 1)
            )
            if tail < target:
                lo = p
            else:
                hi = p
        return (lo + hi) / 2

    return [
        invert(successes, 0.025) if successes else 0.0,
        invert(successes + 1, 0.975) if successes < total else 1.0,
    ]


def binary(reference, verdicts):
    scored = sorted(i for i in reference if verdicts[i] in ("pass", "fail"))
    matrix = outcomes([reference[i] for i in scored], [verdicts[i] for i in scored])
    (correct_pass, false_alarm), (miss, correct_fail) = matrix
    n = len(scored)
    accuracy = (correct_pass + correct_fail) / n
    chance = (
        (correct_pass + false_alarm) * (correct_pass + miss)
        + (miss + correct_fail) * (false_alarm + correct_fail)
    ) / n**2
    fail_total = correct_fail + miss
    return {
        "scored": n,
        "eligible": len(reference),
        "confusion_pass_fail": matrix,
        "accuracy": accuracy,
        "fail_precision": ratio(correct_fail, correct_fail + false_alarm),
        "fail_recall": ratio(correct_fail, fail_total),
        "fail_recall_exact_95": exact_binomial_95(correct_fail, fail_total)
        if fail_total
        else None,
        "fail_f1": ratio(2 * correct_fail, 2 * correct_fail + false_alarm + miss),
        "kappa": ratio(accuracy - chance, 1 - chance),
        "miss_rate": ratio(miss, fail_total),
        "false_alarm_rate": ratio(false_alarm, correct_pass + false_alarm),
        "unscored_ids": sorted(set(reference) - set(scored)),
    }


def compare(cases, a, b):
    """Accuracy difference A minus B on common scored IDs."""
    paired = [
        (i, a[i] == row["reference"], b[i] == row["reference"])
        for i, row in sorted(cases.items())
        if a[i] in ("pass", "fail") and b[i] in ("pass", "fail")
    ]
    a_only = sum(x and not y for _, x, y in paired)
    b_only = sum(y and not x for _, x, y in paired)
    discordant = a_only + b_only
    exact_p = min(
        1.0,
        2
        * sum(math.comb(discordant, i) for i in range(min(a_only, b_only) + 1))
        / 2**discordant,
    )
    groups = {}
    for i, x, y in paired:
        groups.setdefault(cases[i]["source_group"], []).append(int(x) - int(y))
    if len(groups) != len(paired):
        raise ValueError(
            "This exact McNemar replay requires one paired answer per source group."
        )
    cluster_deltas = [groups[group][0] for group in sorted(groups)]
    rng = random.Random(SEED)
    bootstrap = [
        statistics.mean(rng.choices(cluster_deltas, k=len(groups)))
        for _ in range(RESAMPLES)
    ]
    percentiles = statistics.quantiles(bootstrap, n=40, method="inclusive")
    return {
        "scored_pairs": len(paired),
        "source_groups": len(groups),
        "both_correct": sum(x and y for _, x, y in paired),
        "both_wrong": sum(not x and not y for _, x, y in paired),
        "a_only_correct": a_only,
        "b_only_correct": b_only,
        "accuracy_a_minus_b": (a_only - b_only) / len(paired),
        "paired_cluster_bootstrap_95": [percentiles[0], percentiles[-1]],
        "mcnemar_exact_two_sided_p": exact_p,
    }


def analyze(evidence):
    cases = evidence["cases"]
    reference = {i: row["reference"] for i, row in cases.items()}
    verdicts = {
        model: {
            name: {i: row["verdict"] for i, row in run["rows"].items()}
            for name, run in runs.items()
        }
        for model, runs in evidence["runs"].items()
    }
    metrics = {}
    repeatability = {}
    thresholds = {}
    comparisons = {
        "qwen_baseline_minus_llama_baseline": compare(
            cases, verdicts["qwen"]["baseline"], verdicts["llama"]["baseline"]
        )
    }
    for model, runs in evidence["runs"].items():
        metrics[model] = {}
        thresholds[model] = {}
        for name in ("baseline", "ragas", "deepeval"):
            metrics[model][name] = binary(reference, verdicts[model][name])
            if name == "baseline":
                continue
            rows = runs[name]["rows"]
            thresholds[model][name] = {}
            for threshold in (1.0, 0.8):
                adjusted = {
                    i: (
                        None
                        if row["faithfulness"] is None
                        else "pass"
                        if row["faithfulness"] >= threshold
                        else "fail"
                    )
                    for i, row in rows.items()
                }
                if threshold == 1.0 and adjusted != verdicts[model][name]:
                    raise ValueError(
                        f"Strict threshold does not reproduce {model} {name} verdicts."
                    )
                result = binary(reference, adjusted)
                thresholds[model][name][str(threshold)] = result["confusion_pass_fail"]
        comparisons[f"{model}_ragas_minus_deepeval"] = compare(
            cases, verdicts[model]["ragas"], verdicts[model]["deepeval"]
        )
        repeat_rows = [row["repeats"] for row in runs["repeat"]["rows"].values()]
        fully_scored = [
            row
            for row in repeat_rows
            if len(row) == 5 and all(v in ("pass", "fail") for v in row)
        ]
        repeatability[model] = {
            "eligible_answers": len(repeat_rows),
            "fully_scored_answers": len(fully_scored),
            "scored_attempts": sum(
                v in ("pass", "fail") for row in repeat_rows for v in row
            ),
            "verdicts_changed": sum(len(set(row)) > 1 for row in fully_scored),
            "baseline_to_repeat_changed_ids": sorted(
                i
                for i in cases
                if verdicts[model]["baseline"][i] != verdicts[model]["repeat"][i]
            ),
        }
    return {
        "method": {
            "resamples": RESAMPLES,
            "seed": SEED,
            "confidence": 0.95,
            "positive_class": "fail",
            "comparison_direction": "A minus B",
        },
        "always_pass_accuracy": sum(v == "pass" for v in reference.values())
        / len(reference),
        "metrics": metrics,
        "paired_comparisons": comparisons,
        "repeatability": repeatability,
        "framework_threshold_confusions": thresholds,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--store", type=Path, help="Brainwave Eval data/evaluation folder"
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=REPORT,
        help="Sanitized report to write or verify",
    )
    args = parser.parse_args()
    if args.store:
        evidence = extract(args.store)
        report = {"evidence": evidence, "analysis": analyze(evidence)}
        args.report.write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        print(f"Wrote sanitized analysis for {len(evidence['cases'])} answers.")
    else:
        report = read_json(args.report)
        if analyze(report["evidence"]) != report["analysis"]:
            raise ValueError("Recorded metrics differ from the recomputed metrics.")
        print(
            "Verified binary metrics, paired statistics, repeatability and threshold sensitivity."
        )


if __name__ == "__main__":
    main()
