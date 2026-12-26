# Supplements

Measurements made after the paper was written. Each supplement has its own folder with a report, its figures, its results as CSV and the SHA-256 of every input file, so that the numbers can be checked and the run repeated. The scripts are in [`scripts/`](../scripts/). Later versions of the paper will take their results into the main text.

| Supplement | Measured | What it answers |
|---|---|---|
| [B1: Sinhala token cost in 23 tokenizers](b1-token-cost/README.md) | 2026-12-19; SinhalaLM and seven community tokenizers 2026-12-22 | How many tokens Sinhala needs compared with English, tokenizer by tokenizer, and whether each tokenizer gives Sinhala text back intact |
| [B2: Sinhala multiple-choice accuracy of open models](b2-mcq-accuracy/README.md) | 2026-12-19 to 2026-12-22 | How well eleven open models, and four community Sinhala models, answer the same questions in Sinhala and in English: reading (Belebele) and, for one model, knowledge (Global-MMLU) |
| [B3: Sinhala knowledge of open models on SinhalaMMLU](b3-sinhalammlu/README.md) | 2026-12-22 | How well 15 open models answer the 1,734 public SinhalaMMLU questions, written in Sinhala for Sri Lankan school examinations, and whether a SinhalaMMLU fine-tune is better than its base model |
| [B4: Sinhala translation by open models on FLORES+](b4-translation/README.md) | 2026-12-23 to 2026-12-24 | How well 12 open models translate the 1,012 FLORES+ devtest sentences from English to Sinhala and from Sinhala to English, with chrF++ and COMET |
| [B5: System messages in Sinhala](b5-system-message/README.md) | 2026-12-25 to 2026-12-26 | Whether 12 open models reply in Sinhala when a system message tells them to, whether a system message written in Sinhala works as well as one in English, whether they obey instructions written in Sinhala, and how good their Sinhala is (a blind rating by the author) |

[DECISIONS.md](DECISIONS.md) records each model, tokenizer or test that we left out or tested in a different way, with the reason.

The models we considered, tested or not, are listed with the reason in the [register](../register/README.md).

The texts of B1 are not included: their licences or access terms do not allow it, or were not read for that use. The questions of B2 are not included either, except one example; they are public on Hugging Face. The questions of B3 are not included: SinhalaMMLU is gated and its licence does not allow changed copies. Only the identifiers, the correct letters and a SHA-256 of each question are published, and long replies of the models are replaced by their letter and a SHA-256. The replies of the models to each question are included. The sentences of B4 and the translations of the models are not included: the FLORES+ terms do not allow a copy that web crawlers can read. Only the identifiers, a SHA-256 of each sentence and of each reply, the scores and the chrF++ statistics of each sentence are published. The hashes identify the exact files. All prompts, replies and ratings of B5 are included: the prompts are our own, and no gated data is used.
