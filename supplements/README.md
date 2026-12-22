# Supplements

Measurements made after the paper was written. Each supplement has its own folder with a report, its figures, its results as CSV and the SHA-256 of every input file, so that the numbers can be checked and the run repeated. The scripts are in [`scripts/`](../scripts/). Later versions of the paper will take their results into the main text.

| Supplement | Measured | What it answers |
|---|---|---|
| [B1: Sinhala token cost in 17 tokenizers](b1-token-cost/README.md) | 2026-12-19; SinhalaLM, NanoLlama 250M and SinhalaLLM 1.7B 2026-12-22 | How many tokens Sinhala needs compared with English, tokenizer by tokenizer, and whether each tokenizer gives Sinhala text back intact |
| [B2: Sinhala multiple-choice accuracy of open models](b2-mcq-accuracy/README.md) | 2026-12-19 to 2026-12-22 | How well eleven open models, and three small community Sinhala models, answer the same questions in Sinhala and in English: reading (Belebele) and, for one model, knowledge (Global-MMLU) |

[DECISIONS.md](DECISIONS.md) records each model, tokenizer or test that we left out or tested in a different way, with the reason.

The models we considered, tested or not, are listed with the reason in the [register](../register/README.md).

The texts of B1 are not included: their licences or access terms do not allow it, or were not read for that use. The questions of B2 are not included either, except one example; they are public on Hugging Face. The replies of the models to each question are included. The hashes identify the exact files.
