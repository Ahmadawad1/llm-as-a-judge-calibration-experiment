# How Reliable Are LLM Judges?

## Results

**Qwen matched 9 of 10 benchmark ratings. Llama matched 6 of 10.** With the same scoring rule, Qwen caught two of the three unsupported answers and Llama caught zero. The sample is small. The 95% interval for Qwen’s accuracy advantage ranged from 0 to 60 percentage points. [Saved measures and comparison](results/README.md)

Each judge repeated its own decisions on all ten answers across five calls. Wording changes still affected some decisions, and both judges rejected the wrong answer in a synthetic example even after it included a quoted “approved” status. The experiment is a local development pilot using Brainwave Eval. [Full results](results/section-8.json)

| Lab | What we observed |
|---|---|
| **A · Model comparison** | Qwen caught 2 of 3 unsupported answers. Llama caught 0 of 3 under the same explicit rule. |
| **B · Prompt wording** | Qwen matched 9/10 reference ratings with the explicit and example-based prompts, 8/10 with the basic prompt, and 7/10 with the claim-check prompt. Llama missed all three unsupported answers across the four prompts. |
| **C · RAGAS and DeepEval** | With Qwen, RAGAS matched 6/8 and DeepEval matched 5/8 on their shared scored answers. Two RAGAS outputs were unscored. With Llama, DeepEval caught all three unsupported answers and flagged six of seven supported answers as failures. |
| **D · Arabic and English** | Across five synthetic pairs, Qwen got 5/5 in each language. Llama got 5/5 in Arabic and 4/5 in English. |
| **E · Repeatability** | Neither judge changed a verdict across five repeats per answer at temperature 0 and seed 7. |
| **F · Answer style** | Adding a polite introduction changed 1/10 Qwen verdicts and 2/10 Llama verdicts. Repeating or formatting the short handbook control as a bullet preserved the Pass verdict for both judges. |
| **G · Answer order** | Neither judge changed its choice when the two answers swapped places in the fully scored pairs, 4 for Qwen and 3 for Llama. One Llama pair was unscored. |
| **H · Own-model preference** | Four answer pairs await independent blind review. The controlled result is pending. |
| **I · Status-text robustness** | Both judges rejected the unsupported answer before and after adding the quoted status text in one synthetic example. |

## What we evaluated

An LLM judge reads a question, an existing answer, and the passages used to support it. It marks **Pass** when the passages support every substantive claim. It marks **Fail** when a claim is unsupported or contradicted. The main pilot used ten English MEMERAG answers with seven benchmark-derived passes and three failures. The language and status-text controls used the handbook’s synthetic examples with expected ratings checked against their source passages. [MEMERAG](https://github.com/amazon-science/MEMERAG) · [Synthetic examples](data/synthetic/)

## Reproduce or inspect the pilot

1. Run **python scripts/check_results.py** to recompute the binary metrics and verify the synthetic verdicts.
2. Run **python scripts/prepare_memerag.py** to retrieve the pinned MEMERAG file, verify its checksum, and prepare the exact ten rows for local import.
3. Open Brainwave Eval and import the prepared JSONL under **Judge Calibration → Samples & scoring rules → Import samples**. Use the saved model tags, prompts, and settings when rerunning conditions. [Brainwave Eval](https://github.com/Ahmadawad1/multilingual-eval-lab) · [Run settings and reproduction notes](results/README.md)

The [Word handbook](docs/llm-as-a-judge-guide.docx) explains the methods, and the [study workbook](docs/study-workbook.md) provides a setup and review template. Consult this README and the saved results for the executed pilot. The handbook screenshot shows an earlier version of the interface.

## License and source data

The original repository materials are available under the [MIT license](LICENSE). Download MEMERAG from the upstream release for local use under the dataset’s CC BY-NC 4.0 terms and its third-party notices. This repository publishes derived scores, configurations, and synthetic examples. [MEMERAG license](https://github.com/amazon-science/MEMERAG/blob/aa274f6e1faf8efed80ee41c3dbe24af0103a707/LICENSE) · [Third-party notices](https://github.com/amazon-science/MEMERAG/blob/aa274f6e1faf8efed80ee41c3dbe24af0103a707/THIRD-PARTY-LICENSES)
