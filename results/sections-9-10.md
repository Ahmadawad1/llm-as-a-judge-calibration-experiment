# Sections 9 and 10 · Judge reliability and failure analysis

**Qwen was the better starting point in this pilot.** It spotted two of the three answers with unsupported claims. Llama missed all three. Both judges accepted the same unsupported detail about visual novels, even across five repeats. Ten answers are enough to find mistakes worth investigating and too few to establish which judge is more reliable on new answers.

This analysis reuses the frozen 10 December 2026 Section 8 runs. The reference ratings come from MEMERAG expert annotations collapsed to one Pass or Fail per answer. The ten English development answers come from ten distinct source groups. Seven pass and three fail. The supported answer variants and blind preferences have their own denominators. [Section 8 results](README.md) · [Study evidence and calculations](sections-9-10.json) · [Pinned MEMERAG source](https://github.com/amazon-science/MEMERAG/tree/aa274f6e1faf8efed80ee41c3dbe24af0103a707)

## Section 9 · How reliable were the judges?

### Agreement with the reference

Fail is the positive class. Precision asks how often a flagged answer really failed. Recall asks how many reference failures the judge caught. F1 balances both. Cohen’s kappa measures agreement beyond the amount expected from the two sets of label frequencies.

| Measure | Qwen3 4B Instruct | Llama 3.1 8B Instruct |
|---|---:|---:|
| Accuracy | 9/10 (90%) | 6/10 (60%) |
| Failure precision | 2/2 (100%) | 0/1 (0%) |
| Failure recall | 2/3 (67%) | 0/3 (0%) |
| Failure F1 | 0.80 | 0.00 |
| Cohen’s kappa | 0.74 | −0.18 |
| Missed failures | 1/3 | 3/3 |
| False alarms on supported answers | 0/7 | 1/7 |
| Usable judgments | 10/10 | 10/10 |

Always passing would score 7/10 (70%) and catch zero failures. The reference assigns one derived binary label per answer in this snapshot, so judge-to-reference kappa is available. A local human-to-human kappa would require overlapping independent ratings.

### Repeatability, latency and cost

Both judges produced usable verdicts on all 50 calls in their five-repeat condition. Within each repeat batch, zero of ten answers changed verdict. Across the original run and the repeat batch, Qwen changed zero of ten and Llama changed one of ten. The Llama change was on the troop-duration case. The same prompt and decoding settings yielded Fail in the first run and Pass in all five repeats. Its three missed failures persisted across all five repeats.

| Recorded operation | Qwen | Llama |
|---|---:|---:|
| Explicit judge median time per answer | 1.67 s | 2.56 s |
| Explicit judge input / output tokens, 10 calls | 10,305 / 916 | 10,061 / 816 |
| Repeat batch input / output tokens, 50 calls | 51,525 / 4,495 | 50,305 / 4,090 |

The models ran locally with no paid API charges. Electricity, hardware cost per judgment and peak memory were unmeasured. Latency describes these runs on this workstation.

### How uncertain is the difference?

Each comparison matches the same answers and uses only pairs with two usable judgments. The 95% percentile intervals resample the ten (or eight) contributing source groups 5,000 times with seed 20260829. Exact two-sided McNemar tests ask whether the two conditions win equally often on the cases where their correctness differs. The framework comparisons are exploratory.

| Comparison | Scored pairs | Correct only with A / only with B | Accuracy difference, A − B | 95% paired bootstrap interval | Exact p |
|---|---:|---:|---:|---:|---:|
| Qwen explicit − Llama explicit | 10 | 3 / 0 | +30 pp | 0 to +60 pp | 0.25 |
| Qwen RAGAS − Qwen DeepEval | 8 | 1 / 0 | +12.5 pp | 0 to +37.5 pp | 1.00 |
| Llama RAGAS − Llama DeepEval | 10 | 2 / 3 | −10 pp | −50 to +30 pp | 1.00 |

Only three answers distinguish the two baseline judges on correctness. The exact 95% intervals for failure recall span **9% to 99% for Qwen** and **0% to 71% for Llama**. The intervals describe sampling uncertainty under the stated methods. This development sample gives limited evidence about new source groups, different answer types or production use.

### Checked the framework trade-off

At the recorded 1.0 faithfulness pass threshold, Qwen with RAGAS scored eight answers and matched six. DeepEval matched five of the same eight. Llama with DeepEval caught all three failures and falsely flagged six of seven supported answers. Two Qwen RAGAS responses were invalid, and their outcomes stay unscored in the comparison.

I also rescored the saved framework outputs with an illustrative cutoff of 0.8. Both Qwen framework runs would then pass the visual-novel answer they correctly failed at 1.0. Llama RAGAS would clear one additional supported answer while still missing two of three failures. This is development-set sensitivity analysis. Any deployment cutoff would need to be locked before scoring a separate holdout.

## Section 10 · What went wrong on individual answers?

I reviewed the benchmark note and passages for every baseline disagreement, identified the detail that decided the reference verdict, then checked the saved rationales and related diagnostics. There were **five mistaken judgments on four distinct answers**. The case names and observations below are paraphrased.

| MEMERAG ID | Reference and judge verdicts | What the evidence and trace show | Possible explanation to test |
|---|---|---|---|
| memerag-en-4425 | Fail. Both judges passed it. | The passages support the branching-story description. The annotation flags the unsupported claim about comics. Both rationales discuss supported parts and skip that detail. Qwen RAGAS extracted the relevant claim and marked it unsupported, producing 7 supported statements out of 8. | The direct judges may accept an answer once its main idea sounds grounded. Test complete claim coverage with supported definitions that contain one added detail. |
| memerag-en-321 | Fail. Llama passed it. | The source supports the US 20 route and longest-road claim. The mileage is missing from the supplied passage. Llama’s rationale says the passage gives the mileage. Qwen also passed this answer under the basic and claim-check prompts. | A plausible number may have been treated as evidence. Test matched cases where only the number is present or absent from the passage. |
| memerag-en-2284 | Fail. Llama passed it. | The answer explains how Earth’s magnetic field is generated. The benchmark note flags a mismatch with the requested definition. The rationale cites a passage about field shape and tilt to support the cause, while other supplied passages discuss generation. | Grounding and answering the question may be different tasks here. Have independent reviewers rate passage support and question fit separately. |
| memerag-en-130 | Pass. Llama failed it. | The reference accepts the duration inferred from 1945 and 1991. The baseline rationale includes both endpoints and stops before calculating the duration. All five repeats make the calculation and pass. The Llama claim-check and evidence-order conditions also passed this answer. | The judge may apply the rule inconsistently to simple inference. Test an explicit arithmetic allowance on fresh cases. |

### What the matched checks could establish

- **Constructed factual errors.** Both judges caught all four intentionally corrupted examples and accepted the one supported example. These controls show that the judges can spot some clear errors. The benchmark misses show where subtler failure types need coverage.
- **Small wording and evidence changes.** A polite introduction changed 1/10 Qwen verdicts and 2/10 Llama verdicts. Reversing evidence order changed 0/10 and 1/10, respectively. Adding an irrelevant passage changed 0/10 Qwen verdicts and 0/9 usable Llama verdicts, with one Llama response unscored. A changed verdict alone cannot establish the reason for the change.
- **Structured outputs.** Qwen RAGAS left 2/10 answers unscored. One response failed to provide aligned verdicts for the extracted claims and one produced a value outside the required 0/1 verdicts. Llama also returned a missing binary verdict on one answer under each of the irrelevant-passage and hedged-wording conditions. These are coverage failures.
- **Other bias checks.** Neither judge changed its choice on fully scored order swaps (Qwen 0/4, Llama 0/3, with one incomplete Llama pair). Both retained Fail in the one quoted-status check. The bilingual result comes from five constructed pairs. Own-family preference still needs independent blind choices. The denominators measure each specific check. They do not estimate how often its suspected cause occurs in general. [Section 8 conditions and coverage](README.md)

### Decision for the next study

Carry the explicit Qwen rubric forward as a candidate. The four cases suggest two evaluation changes worth testing: require a passage-backed check of each material claim and score answer relevance separately from factual support. Freeze the rule on development examples. Then compare it with the current rubric on fresh source groups with independently reviewed labels, enough failure cases to estimate miss rate, and case types that include unsupported details and valid inferences. Keep failures of the output format visible in the coverage count.

## Open and verify the analysis

1. In Brainwave Eval, open **Judge Calibration → Studies** and select the saved full assessment with ID **js-605d7aa03677**. Use **Inspect** on each **Reference agreement** run. In the judge accuracy view, select **benchmark-derived** as the reference.
2. Open **Diagnostics → Compare runs** and select the two explicit-run IDs **jr_20261210-105352_3942a4** and **jr_20261210-110619_95e59c**. Match the source IDs in the failure log with the individual judgments. Compare the **Repeatability** conditions with the original results to see the troop-duration verdict change.
3. Run **python scripts/analyze_sections_9_10.py** from the experiment repository. It recomputes the metrics, intervals, paired tests, repeatability and threshold sensitivity from the published verdicts. On the original workstation, pass **--store ../multilingual-eval-lab/data/evaluation** to regenerate the evidence from the frozen local runs. The public file contains sample IDs, verdicts, framework scores and operational counters. Passages, candidate answers and raw model traces remain in their local snapshots. [Replay script](../scripts/analyze_sections_9_10.py) · [Machine-readable results](sections-9-10.json)
