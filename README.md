# How Reliable Are LLM Judges?

## Executive summary

**Qwen won the main comparison in this pilot.** Both models judged the same 10 English MEMERAG answers using the same rule: pass an answer only if the supplied passages support every material factual claim. Qwen matched **9 of 10** reference ratings and caught **2 of 3** failures. Llama matched **6 of 10** and caught **0 of 3**.

Qwen also matched more reference ratings with the basic prompt (**8/10 vs. 6/10**) and the example-based prompt (**9/10 vs. 6/10**). The models tied at **7/10** when the prompt asked them to check each claim separately.

Both judges repeatedly missed the same unsupported detail about visual novels. With just ten development examples and three reference failures, the pilot shows where Qwen did better. Performance on new answers remains uncertain. [Calibration checks and results](results/README.md) · [Statistical analysis](results/sections-9-10.md#statistical-analysis)

## Experiment design

- **What we judged.** Each model saw a question, a candidate answer, and the supplied passages. The explicit rule required support for every material factual claim.
- **What we compared against.** The main English pilot uses ten MEMERAG answers from ten distinct source groups. Expert sentence annotations were mapped to seven Pass and three Fail reference ratings.
- **What else we tested.** We varied the rubric, scoring framework, language, wording, evidence order, and answer order. Synthetic examples tested specific changes under controlled conditions. The bilingual check used five constructed Arabic–English pairs.
- **How it ran.** Qwen3 4B Instruct and Llama 3.1 8B Instruct ran locally through Brainwave Eval. The saved study record includes model digests, rubrics, dataset hashes, settings, and scoring coverage. [Experimental conditions and run records](results/README.md)

## Judge reliability

- **Qwen3 4B Instruct** matched **9/10** references. It caught **2/3** failures and flagged **0/7** supported answers. Failure precision was **100%**, failure F1 was **0.80**, and Cohen’s kappa was **0.74**.
- **Llama 3.1 8B Instruct** matched **6/10** references. It caught **0/3** failures and flagged **1/7** supported answers. Failure precision and F1 were both **0**, and kappa was **−0.18**.

A judge that always returned Pass would match **7/10** ratings and catch zero failures. Both models returned usable verdicts on all ten baseline answers. Median time per answer was **1.67 seconds for Qwen** and **2.56 seconds for Llama** on the test workstation. [Reliability, coverage, and operating measurements](results/sections-9-10.md#judge-reliability)

## Statistical analysis

Qwen’s accuracy was **30 percentage points higher** in the paired comparison. Both judges were right on six answers and wrong on one. Qwen alone was right on the remaining three. The paired bootstrap **95% confidence interval was 0 to +60 points**, and the exact McNemar test gave **p = 0.25**. The sample leaves substantial uncertainty about the difference.

Each judge stayed consistent within its five-repeat batch. Llama changed one verdict between its original run and the repeat batch with the same prompt and settings. Its three missed failures persisted through all five repeats. [Paired tests and confidence intervals](results/sections-9-10.md#statistical-analysis)

## Prompt, framework, and bias checks

- **Prompt wording.** Qwen matched 9/10 references with the explicit and example-based prompts, 8/10 with the basic prompt, and 7/10 with the claim-check prompt. Llama missed all three reference failures under each of the four prompts.
- **Scoring frameworks.** Using Qwen, RAGAS matched 6/8 and DeepEval matched 5/8 on the same usable answers. Two RAGAS outputs were invalid. Using Llama, DeepEval caught all three failures and incorrectly flagged six of seven supported answers. With Qwen, lowering the framework pass cutoff from 1.0 to 0.8 would let the unsupported visual-novel answer through in both frameworks.
- **Language, style, and order.** On five constructed bilingual pairs, Qwen scored 5/5 in both languages. Llama scored 5/5 in Arabic and 4/5 in English. A polite introduction changed 1/10 Qwen and 2/10 Llama verdicts. Swapping answer order produced no choice changes among fully scored pairs, four for Qwen and three for Llama. One Llama pair was incomplete.
- **Own-model preference.** Four pairs still await independent blind review. The controlled result is pending. [All diagnostic checks and their sample sizes](results/README.md#results-by-check)

## Failure analysis

Across the two baseline runs, the judges made **five grading mistakes on four answers**. The case review found four ways a judgment could disagree with the reference.

- **Missed detail.** Both judges accepted a visual-novel description while overlooking an unsupported claim about comics. Qwen’s RAGAS run identified that specific claim as unsupported.
- **Unsupported number.** Llama accepted a highway mileage and cited a passage that gave the route but omitted the distance.
- **Question fit.** Llama passed an explanation of how Earth’s magnetic field is generated. The reference flagged that the question asked for a definition.
- **Valid inference.** Llama initially rejected a troop deployment duration that could be calculated from the start and end years in the passage. It accepted the duration in all five repeats. [Case IDs, evidence notes, and follow-up tests](results/sections-9-10.md#failure-analysis)

## What the pilot establishes

The results identify specific failure modes to test on independently reviewed answers. The small development sample limits model comparisons. The constructed controls test their specific examples, and the bilingual runs leave performance on naturally authored Arabic open.

## Reproduce and inspect

1. **Verify the reported numbers.** With Python 3.11 or newer, run **python scripts/check_results.py** to check the calibration metrics and synthetic verdicts. Run **python scripts/analyze_sections_9_10.py** to recompute the reliability statistics, paired tests, repeatability, and threshold sensitivity.
2. **Prepare the main dataset.** Run **python scripts/prepare_memerag.py** to fetch the pinned English release, verify its checksum, and prepare the exact ten pilot examples.
3. **Run the same settings.** Import the prepared JSONL in **Brainwave Eval → Judge Calibration → Samples & scoring rules → Import samples**. Use the recorded rubrics, model tags, digests, and decoding settings. [Brainwave Eval](https://github.com/Ahmadawad1/multilingual-eval-lab) · [Reproduction instructions](results/README.md#run-the-same-setup)
4. **Explore the practice dataset.** The Hugging Face release contains 15 synthetic practice examples and 30 recorded judge verdicts. [Hugging Face dataset](https://huggingface.co/datasets/ahmad-awad/llm-judge-calibration-pilot)

### Supporting material

- [Calibration results and run records](results/section-8.json)
- [Reliability and statistical evidence](results/sections-9-10.json)
- [Word handbook](docs/llm-as-a-judge-guide.docx) and [study workbook](docs/study-workbook.md). The handbook screenshots show an earlier version of the lab.

## License and source data

The original experiment materials use the MIT license. Download MEMERAG from its publisher under the dataset’s CC BY-NC 4.0 terms and third-party notices. [MIT license](LICENSE) · [MEMERAG license](https://github.com/amazon-science/MEMERAG/blob/aa274f6e1faf8efed80ee41c3dbe24af0103a707/LICENSE) · [Third-party notices](https://github.com/amazon-science/MEMERAG/blob/aa274f6e1faf8efed80ee41c3dbe24af0103a707/THIRD-PARTY-LICENSES)
