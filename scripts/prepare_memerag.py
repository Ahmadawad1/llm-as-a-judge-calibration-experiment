"""Prepare the exact MEMERAG rows used in this pilot for a local native JSONL import."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Use an existing copy of the pinned en.jsonl.")
    parser.add_argument("--output", type=Path, default=ROOT / "data/local/memerag-pilot.jsonl")
    args = parser.parse_args()
    benchmark = json.loads((ROOT / "results/section-8.json").read_text(encoding="utf-8"))["benchmark"]
    asset = benchmark["files"][0]
    if args.source:
        raw = args.source.read_bytes()
    else:
        with urlopen(asset["url"], timeout=45) as response:
            raw = response.read(asset["size"] + 1)
    if len(raw) != asset["size"] or hashlib.sha256(raw).hexdigest() != asset["sha256"]:
        raise SystemExit("The file does not match the pinned MEMERAG English release.")
    rows = {str(row["query_id"]): row for row in map(json.loads, raw.splitlines())}
    samples = []
    for query_id in benchmark["source_query_ids"]:
        row = rows[query_id]
        sentences = row["answer"]
        tags = {sentence["factuality"] for sentence in sentences}
        verdict = "fail" if "Not Supported" in tags else "pass" if tags == {"Supported"} else None
        labels = {}
        if verdict:
            labels["benchmark-derived"] = {
                "verdict": verdict,
                "note": "Derived from original expert sentence labels.",
            }
        samples.append({
            "id": "memerag-en-" + query_id,
            "question": row["query"],
            "answer": " ".join(sentence["sentence"] for sentence in sentences),
            "contexts": [passage["text"] for passage in row["context"]],
            "source": benchmark["source"],
            "kind": "native-response",
            "labels": labels,
            "metadata": {
                "source_id": query_id,
                "source_group": query_id,
                "language": "en",
                "study_partition": "dev",
                "sampling_seed": benchmark["seed"],
                "revision": benchmark["revision"],
                "source_sha256": asset["sha256"],
                "annotations": sentences,
                "license": benchmark["license"],
            },
        })
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as output:
        for sample in samples:
            output.write(json.dumps(sample, ensure_ascii=False) + "\n")
    print(f"Prepared {len(samples)} local samples in {args.output}")


if __name__ == "__main__":
    main()
