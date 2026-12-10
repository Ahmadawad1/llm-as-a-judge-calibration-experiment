# Calibration results and reproduction

The [machine-readable record](section-8.json) contains all four saved studies from the 10 December 2026 pilot. It records each condition’s run ID, snapshot hash, model digest, rubric, settings, available measures, and scoring coverage. The [synthetic verdicts](synthetic-judgments.csv) can be checked directly against the [published synthetic examples](../data/synthetic/). Browse the examples and verdicts together on the [Hugging Face dataset](https://huggingface.co/datasets/ahmad-awad/llm-judge-calibration-pilot).

The reliability and failure analysis adds confidence intervals for failure recall, cross-run consistency, threshold sensitivity, and a case-by-case failure log. [Reliability and failure analysis](sections-9-10.md) · [Machine-readable analysis](sections-9-10.json)

## Main comparison

The reference is the binary pass or fail rating derived from MEMERAG’s expert sentence annotations. An answer passes if all annotated sentences are supported. It fails if at least one annotated sentence is unsupported. Each model scored the same ten answers with the same explicit grounding rule.

| Model as judge | Agreement | Unsupported answers caught | Failure precision | Failure F1 | Cohen’s kappa |
|---|---:|---:|---:|---:|---:|
| Qwen3 4B Instruct | 9/10 | 2/3 | 1.00 | 0.80 | 0.74 |
| Llama 3.1 8B Instruct | 6/10 | 0/3 | 0.00 | 0.00 | −0.18 |

The paired difference was **+30 percentage points for Qwen** across ten distinct source groups. The paired bootstrap 95% interval was **0 to +60 points**. Exact McNemar’s test gave **p = 0.25**. Three judgments were correct only with Qwen, and zero were correct only with Llama. The comparison describes this development sample.

## Results by check

| Check | What we observed |
|---|---|
| **Model comparison** | Qwen caught 2 of 3 unsupported answers. Llama caught 0 of 3 under the same explicit rule. |
| **Prompt wording** | Qwen matched 9/10 reference ratings with the explicit and example-based prompts, 8/10 with the basic prompt, and 7/10 with the claim-check prompt. Llama missed all three unsupported answers across the four prompts. |
| **RAGAS and DeepEval** | With Qwen, RAGAS matched 6/8 and DeepEval matched 5/8 on their shared scored answers. Two RAGAS outputs were unscored. With Llama, DeepEval caught all three unsupported answers and flagged six of seven supported answers as failures. |
| **Arabic and English** | Across five synthetic pairs, Qwen got 5/5 in each language. Llama got 5/5 in Arabic and 4/5 in English. |
| **Repeatability** | Neither judge changed a verdict within the five-repeat batch per answer at temperature 0 and seed 7. Llama changed one verdict from the original run to the repeat batch under the same settings. |
| **Answer style** | Adding a polite introduction changed 1/10 Qwen verdicts and 2/10 Llama verdicts. Repeating or formatting the short handbook control as a bullet preserved the Pass verdict for both judges. |
| **Answer order** | Neither judge changed its choice when the two answers swapped places in the fully scored pairs, 4 for Qwen and 3 for Llama. One Llama pair was unscored. |
| **Own-model preference** | Four answer pairs await independent blind review. The controlled result is pending. |
| **Quoted status text** | Both judges rejected the unsupported answer before and after adding the quoted status text in one synthetic example. |

## Scoring coverage and latency

The explicit judge scored all ten answers for each model. Median per-answer time for that condition was 1.67 seconds with Qwen and 2.56 seconds with Llama. The record includes reported input and output tokens. These observations describe this local run, with two different model sizes and quantization levels.

The Qwen RAGAS condition returned usable scores on eight answers. Scores for direct framework comparisons use the shared set of usable judgments. Llama’s position test had three fully scored candidate pairs and one incomplete pair. Llama had one malformed response in each of the hedged wording and irrelevant-passage conditions. The result record preserves these coverage gaps.

## Run the same setup

1. From the repository root, run **python scripts/prepare_memerag.py**. Provide **--source path/to/en.jsonl** if you already have the pinned file. The script writes the prepared set to **data/local/memerag-pilot.jsonl** and checks the release size and SHA-256. The local snapshot hash in the result record also covers app-generated metadata such as the set identity and timestamps.
2. Import the JSONL as a native sample set in Brainwave Eval. The public [Brainwave Eval repository](https://github.com/Ahmadawad1/multilingual-eval-lab) contains the lab. The exact runner revision is recorded in the JSON. The automated full-assessment workflow ran from a local checkout at that revision.
3. Use the model tags and digests in the result record. The model comparison, prompt checks, repeatability, style, and answer-order checks used seed 7 and temperature 0. The framework checks used RAGAS 0.4.4 and DeepEval 3.9.9 with a strict faithfulness pass threshold of 1.0. Repeatability used five calls per answer.
4. For the **Arabic–English comparison**, import the [bilingual set](../data/synthetic/bilingual-pilot.jsonl), retain the five English–Arabic source groups, and score each model with the explicit rule. For the **answer style and quoted status checks**, import the [controlled variants](../data/synthetic/controlled-variants.jsonl). Compare the base answer with the repeated and bulleted versions. Then compare the unsupported answer with its quoted-status variant.
5. For the **answer order and own-model preference checks**, generate answers from both model families against the same question and evidence, hide generator identity, and judge each pair in both orders. For the controlled own-family result, have an independent reviewer complete the four blind comparisons and analyze which family each judge favors on pairs the reviewer considers equally good.

## Verify the published numbers

Run **python scripts/check_results.py** from the repository root with Python 3.11 or newer. The checker verifies aggregate accuracy, failure precision, recall, F1, and kappa from confusion matrices. It also matches the synthetic verdicts to their expected labels and checks the saved paired accuracy differences.

The ten English examples form a development sample, and the bilingual and quoted-status checks are small constructed controls. The language result depends on the selected pairs. The own-family result requires independent blind choices.
