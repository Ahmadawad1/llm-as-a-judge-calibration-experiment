# How Reliable Are LLM Judges?

## Executive summary

We tested whether two local AI judges could spot chatbot answers that went beyond their source passages. **A judge can give a steady answer and still make the same mistake every time.** Both judges repeated some wrong decisions in all five repeats. Llama also changed one verdict between the original run and its repeat batch.

Qwen caught **two of the three unsupported answers** in the pilot. Llama missed all three with the same instructions. Changing the wording or the scoring method also changed some decisions. The comparison used ten MEMERAG examples, so it shows where the judges struggled in this run. The own-model preference check is awaiting blind review. [Results by lab and scoring details](results/README.md)

## Explore the experiment

- **Try the examples.** Browse the 15 Arabic and English practice examples and the 30 recorded judge verdicts. [Hugging Face dataset](https://huggingface.co/datasets/ahmad-awad/llm-judge-calibration-pilot)
- **Check the results.** Inspect the scores, sample sizes, settings, and scoring gaps for Labs A–I. [Detailed results](results/README.md) · [Machine-readable results](results/section-8.json)
- **See where the judges failed.** Sections 9 and 10 measure reliability, quantify uncertainty, and explain the four cases behind the baseline mistakes. [Reliability and failure analysis](results/sections-9-10.md)
- **Learn the method.** Use the handbook and workbook to set up a calibration study. The handbook screenshot shows an earlier version of the lab. [Word handbook](docs/llm-as-a-judge-guide.docx) · [Study workbook](docs/study-workbook.md)

## Reproduce the pilot

1. Run **python scripts/check_results.py** to recompute the published metrics and verify the synthetic verdicts.
2. Run **python scripts/prepare_memerag.py** to fetch the pinned English release, verify its checksum, and prepare the exact ten examples.
3. Import the prepared JSONL in Brainwave Eval under **Judge Calibration → Samples & scoring rules → Import samples**. Use the recorded model tags, prompts, and settings when rerunning the checks. [Brainwave Eval](https://github.com/Ahmadawad1/multilingual-eval-lab) · [Reproduction instructions](results/README.md#run-the-same-setup)

## License and source data

The original experiment materials use the MIT license. Download MEMERAG from its publisher under the dataset’s CC BY-NC 4.0 terms and third-party notices. [MIT license](LICENSE) · [MEMERAG license](https://github.com/amazon-science/MEMERAG/blob/aa274f6e1faf8efed80ee41c3dbe24af0103a707/LICENSE) · [Third-party notices](https://github.com/amazon-science/MEMERAG/blob/aa274f6e1faf8efed80ee41c3dbe24af0103a707/THIRD-PARTY-LICENSES)
