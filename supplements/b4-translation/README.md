# Sinhala translation by open models on FLORES+ (measurement B4)

Supplement B4 to [*Sinhala Language Support in Large Language Models*](../../paper/sinhala-llm-landscape.md), working version 1.x · 24 December 2026  \
Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The FLORES+ sentences and the translations of the models are not in this repository (see Data). Corrections: [GitHub issues](https://github.com/kasunben/sinhala-llm-landscape/issues).

## Summary

We tested 12 open models on one workstation. Each model translated the 1,012 sentences of FLORES+ devtest from English to Sinhala and from Sinhala to English. FLORES+ has the same sentences in the two languages, translated by persons. We compared each translation of a model with the translation by a person, with two scores: chrF++ (0 to 100) and COMET (approximately 0 to 1). For the two scores, higher is better.

These are the main results:

1. **Gemma 4 26B is the best model from English to Sinhala.** Its chrF++ is 48.7 and its COMET is 0.910. Gemma 4 E4B (46.7) and Gemma 4 12B (46.2) are next. The difference to Gemma 4 26B is significant.
2. **Translation into Sinhala is more difficult than translation out of Sinhala.** Each general model has a chrF++ from English to Sinhala that is 10 to 27 points lower than from Sinhala to English. COMET shows this for six of the nine general models.
3. **From Sinhala to English, Muse Glimmer 1.5 30B and Gemma 4 26B are at the same level** (chrF++ 60.1 and 59.9). Qwen4 35B (58.8) and Gemma 4 12B (57.9) are near them.
4. **The small Gemma 4 E4B is at the level of Gemma 4 12B from English to Sinhala.** E4B is a much smaller model.
5. **The Sinhala fine-tunes do not translate into English.** `ihalage/llama3-sinhala`, SinhalaLLM 1.7B and NanoLlama 250M frequently reply in Sinhala when the prompt asks for English. From English to Sinhala, `ihalage/llama3-sinhala` (32.9) is better than Llama 3 8B Instruct (22.1).
6. **Ministral 3 8B, SinhalaLLM 1.7B and NanoLlama 250M frequently repeat text until the length limit.** Ministral 3 8B does this on 781 of the 1,012 sentences from English to Sinhala.
7. **COMET gives the same order of the models as chrF++, but it gives too high scores to broken replies.** A reply in the wrong language gets a COMET of approximately 0.47 on average. Thus, we use chrF++ as the main score.

This report is Supplement B4 to the paper *Sinhala Language Support in Large Language Models*. [Supplement B1](../b1-token-cost/README.md) measured the cost of Sinhala text in tokens. [Supplement B2](../b2-mcq-accuracy/README.md) measured how well the models read Sinhala. [Supplement B3](../b3-sinhalammlu/README.md) measured what the models know about Sri Lanka in Sinhala. This supplement measures how well the models write Sinhala, and how well they understand it, when they translate.

This report uses ASD Simplified Technical English (STE).

## Problem

B2 and B3 used multiple-choice questions. A model selects a letter, so these tests do not show if a model can write correct Sinhala. Many uses of a model need Sinhala text from the model, for example a reply to a question or a summary.

Without this measurement, these problems occur:

- We do not know how well the current open models write Sinhala.
- We cannot compare the Sinhala fine-tunes with general models on Sinhala text that the model writes.

## Method

### Data

| Set | What it tests | Sentences that we used | Licence |
| --- | --- | --- | --- |
| [FLORES+](https://huggingface.co/datasets/openlanguagedata/flores_plus) (`openlanguagedata/flores_plus`), devtest, `eng_Latn` and `sin_Sinh` | Translation between English and Sinhala | All 1,012 sentences, in each direction | CC BY-SA 4.0, gated |

FLORES+ is the continuation of FLORES-200 ([NLLB Team, 2022](https://arxiv.org/abs/2207.04672)). The English sentences are from Wikinews (341), Wikibooks (351) and Wikivoyage (320). Persons translated them into Sinhala. The same files gave the FLORES+ results of [Supplement B1](../b1-token-cost/README.md). The Sinhala sentences have 1,370 zero-width joiners (ZWJ, U+200D), which Sinhala uses in some conjunct letters.

The FLORES+ terms do not allow a copy of the data in a place that web crawlers can read. The terms also ask that the data is not in the training data of a model. Thus, we do not publish a sentence, a reference translation or a translation of a model. The file [`results/items.csv`](results/items.csv) gives the identifier and the domain of each sentence, and the length and the SHA-256 of its English and its Sinhala text.

### Prompt

One prompt, written before we saw a result. There is no system message and no example (zero-shot).

```text
Translate the following sentence from English to Sinhala. Reply with the translation only.

<sentence>
```

From Sinhala to English, the prompt says "from Sinhala to English".

### Settings

- Temperature 0.
- Thinking off (`enable_thinking` false). For gpt-oss-20b, Inkling 2 Mini and Muse Glimmer 1.5, see Models.
- Maximum reply length: 1,536 tokens. Almost all good translations are much shorter. A reply that stops at this limit is "cut off".
- One sentence in each request, one request at a time.
- Gemma 4 26B, Gemma 4 12B and Qwen4 ran through the LiteLLM server. The other models ran through our own llama.cpp server (build 12980, commit `a4e5552`), one model at a time, with one request slot (`-np 1`).

**Repeatability.** Before the full runs, we ran each model on 20 sentences. With one request slot, our llama.cpp server gave the same 20 replies again. With four slots, only 10 of 20 replies were the same, so we used one slot. Through LiteLLM, Qwen4 gave the same 20 replies again, but Gemma 4 26B gave 10 and Gemma 4 12B 12. Thus, the runs of the two Gemma models through LiteLLM cannot be repeated exactly. With four slots, chrF++ changed by only −0.02 (95% interval −0.73 to +0.70).

### Scoring

**chrF++** ([Popović, 2017](https://doi.org/10.18653/v1/W17-4770)) compares the character groups (up to 6 characters) and the word pairs of the translation with the reference. We used sacrebleu 2.6.0 ([Post, 2018](https://doi.org/10.18653/v1/W18-6319)), signature `nrefs:1|case:mixed|eff:yes|nc:6|nw:2|space:no|version:2.6.0`. The score is for all 1,012 sentences together (corpus level). We removed only the spaces at the two ends of each reply.

Each chrF++ has a 95% interval from 1,000 bootstrap samples of the sentences (seed 20261223). To compare a model with Gemma 4 26B, we used the same 1,000 samples for the two models (paired bootstrap). We call a difference significant if its interval does not include 0.

**COMET** ([Rei et al., 2022](https://doi.org/10.18653/v1/2022.wmt-1.52)) is a model that reads the source sentence, the translation and the reference, and gives a score. We used `Unbabel/wmt22-comet-da` (revision `2760a223`) with `unbabel-comet` 2.2.7, on the CPU, with no network connection. COMET uses XLM-R, which was trained with Sinhala text, but its training data for translation scores has little Sinhala.

**Checks on each reply.** A script marks each reply that is empty, cut off, contains reasoning text, contains an English refusal, is a copy of the source sentence, or is in the wrong script (less than half of its letters in the script of the target language). A marked reply stays in the score.

### Models

We tested the 12 models of Supplement B3 that can follow an instruction. The file sizes and hashes of the model files are in [Supplement B2](../b2-mcq-accuracy/results/files.sha256), and for Gemma 4 E4B in [Supplement B3](../b3-sinhalammlu/results/files.sha256).

| Model | Method | Notes |
| --- | --- | --- |
| Gemma 4 26B A4B, Gemma 4 12B, Qwen4 35B A3B | chat | through LiteLLM |
| Gemma 4 E4B, Llama 3 8B Instruct, Ministral 3 8B Instruct, `ihalage/llama3-sinhala`, SinhalaLLM 1.7B v2.1, NanoLlama 250M Instruct | chat | our llama.cpp server |
| gpt-oss-20b, Inkling 2 Mini, Muse Glimmer 1.5 30B | plain text, start of the answer given | These models cannot switch off their reasoning in chat. As in B2, the prompt goes as plain text in the chat format of the model, with the start of the final answer given. |

We did not test the base models (Llama 3 8B and SinLlama), because they do not follow an instruction. We did not test the SinhalaMMLU fine-tune of Gemma 4 E4B, SinLlama-Instruct-BactrianX and `Captainsl/SinhalaLLM` (see [DECISIONS.md](../DECISIONS.md)).

## Results

![Open models translate into Sinhala less well than out of Sinhala](figures/flores-chrf.png)

*Measured 2026-12-23 and 2026-12-24 with scripts/08-translate.py · FLORES+ devtest, 1,012 sentences in each direction · chrF++ (sacrebleu 2.6.0)*

The numbers in brackets are 95% intervals. "Difference" is the chrF++ difference to Gemma 4 26B in the same direction, with its paired 95% interval.

**English to Sinhala**

| Model | chrF++ | Difference | COMET | Cut off | Wrong script |
| --- | --- | --- | --- | --- | --- |
| Gemma 4 26B A4B | 48.74 (48.03–49.44) | | 0.9096 | 1 | 0 |
| Gemma 4 E4B | 46.71 (45.79–47.52) | −2.02 (−2.83 to −1.24) | 0.8970 | 1 | 2 |
| Gemma 4 12B | 46.18 (45.09–47.22) | −2.55 (−3.56 to −1.68) | 0.8994 | 3 | 0 |
| Qwen4 35B A3B | 39.57 (38.82–40.32) | −9.16 (−10.01 to −8.37) | 0.8584 | 3 | 2 |
| Muse Glimmer 1.5 30B | 38.86 (37.37–40.39) | −9.88 (−11.30 to −8.32) | 0.8378 | 15 | 74 |
| `ihalage/llama3-sinhala` | 32.91 (32.07–33.71) | −15.83 (−16.80 to −14.98) | 0.8035 | 40 | 1 |
| gpt-oss-20b | 29.38 (27.93–30.83) | −19.36 (−20.90 to −17.89) | 0.7901 | 32 | 2 |
| Inkling 2 Mini | 29.21 (27.69–30.75) | −19.52 (−21.05 to −17.96) | 0.7832 | 23 | 150 |
| Llama 3 8B Instruct | 22.14 (21.60–22.69) | −26.60 (−27.42 to −25.83) | 0.6277 | 0 | 0 |
| Ministral 3 8B Instruct | 7.53 (7.29–7.77) | −41.21 (−41.91 to −40.50) | 0.3337 | 781 | 23 |
| SinhalaLLM 1.7B v2.1 | 5.71 (5.22–6.25) | −43.02 (−43.85 to −42.19) | 0.6220 | 245 | 65 |
| NanoLlama 250M Instruct | 0.33 (0.29–0.37) | −48.41 (−49.11 to −47.72) | 0.2171 | 443 | 970 |

**Sinhala to English**

| Model | chrF++ | Difference | COMET | Cut off | Wrong script |
| --- | --- | --- | --- | --- | --- |
| Muse Glimmer 1.5 30B | 60.06 (59.30–60.87) | +0.21 (−0.30 to +0.70) | 0.8899 | 0 | 0 |
| Gemma 4 26B A4B | 59.85 (59.11–60.68) | | 0.8917 | 0 | 0 |
| Qwen4 35B A3B | 58.82 (58.08–59.66) | −1.03 (−1.53 to −0.52) | 0.8858 | 0 | 0 |
| Gemma 4 12B | 57.94 (57.20–58.75) | −1.91 (−2.45 to −1.42) | 0.8830 | 0 | 0 |
| Gemma 4 E4B | 56.58 (55.82–57.41) | −3.27 (−3.82 to −2.75) | 0.8782 | 0 | 0 |
| Inkling 2 Mini | 55.95 (55.20–56.73) | −3.90 (−4.44 to −3.34) | 0.8741 | 0 | 0 |
| gpt-oss-20b | 49.54 (48.82–50.29) | −10.31 (−10.99 to −9.65) | 0.8412 | 0 | 0 |
| Llama 3 8B Instruct | 42.11 (41.41–42.84) | −17.73 (−18.53 to −16.98) | 0.8098 | 0 | 0 |
| Ministral 3 8B Instruct | 19.51 (19.23–19.80) | −40.33 (−41.19 to −39.55) | 0.5289 | 1 | 1 |
| SinhalaLLM 1.7B v2.1 | 2.35 (2.05–2.71) | −57.50 (−58.40 to −56.67) | 0.5595 | 13 | 976 |
| NanoLlama 250M Instruct | 2.15 (2.00–2.30) | −57.70 (−58.55 to −56.92) | 0.3635 | 314 | 509 |
| `ihalage/llama3-sinhala` | 1.67 (1.56–1.81) | −58.18 (−58.98 to −57.46) | 0.5553 | 5 | 1,012 |

No reply is empty, and no request failed. The other checks are not zero only for these runs:

- **Copy of the source sentence:** English to Sinhala, Muse Glimmer 1.5 66 and Inkling 2 Mini 1; Sinhala to English, SinhalaLLM 1.7B 328, `ihalage/llama3-sinhala` 181 and NanoLlama 250M 7.
- **English refusal:** English to Sinhala, Inkling 2 Mini 12; Sinhala to English, Ministral 3 8B 4.
- **Reasoning text:** English to Sinhala, Muse Glimmer 1.5 3.

### Result files

All results are in [`results/`](results/) as CSV:

- [`results/translation.csv`](results/translation.csv): one row for each run, with the scores, the intervals, the checks, the number of tokens and the time.
- [`results/sentences/`](results/sentences/): one file for each run, with one row for each sentence: chrF++, COMET, the checks, the SHA-256 of the reply and the chrF++ statistics of the sentence. With these statistics, you can calculate the corpus chrF++ and the intervals again without the text (see How to check the results).
- [`runs/`](runs/): the run record of each run (settings, SHA-256 of the item file and of the script, counts and times).

## Findings

### Finding 1: Gemma 4 26B is the best model from English to Sinhala

Gemma 4 26B has the highest chrF++ (48.74) and the highest COMET (0.9096). Its lead over the next model, Gemma 4 E4B, is 2.02 points, and the interval of the difference (1.24 to 2.83) does not include 0. In B3, Gemma 4 26B was also the best model.

The three Gemma 4 models are the first three. Qwen4 (39.57) and Muse Glimmer 1.5 (38.86) are approximately 7 points below Gemma 4 12B.

### Finding 2: Translation into Sinhala is more difficult than translation out of Sinhala

Each general model has a lower chrF++ from English to Sinhala than from Sinhala to English: Gemma 4 E4B 9.9 points lower, Gemma 4 26B 11.1, Gemma 4 12B 11.8, Ministral 3 8B 12.0, Qwen4 19.3, Llama 3 8B Instruct 20.0, gpt-oss-20b 20.2, Muse Glimmer 1.5 21.2 and Inkling 2 Mini 26.7.

The two chrF++ values do not compare exactly: Sinhala and English are different scripts, and chrF++ counts characters. COMET is also lower into Sinhala for six of these nine models, but not for the three Gemma 4 models, which have a slightly higher COMET into Sinhala. Thus, the difference is clear for most models, but its size depends on the score.

### Finding 3: From Sinhala to English, six models are within approximately 4 points

Muse Glimmer 1.5 (60.06) and Gemma 4 26B (59.85) are at the same level: the interval of their difference (−0.30 to +0.70) includes 0. Qwen4 (58.82), Gemma 4 12B (57.94), Gemma 4 E4B (56.58) and Inkling 2 Mini (55.95) are 1 to 4 points lower, and each difference is significant.

From Sinhala to English, Muse Glimmer 1.5 and Inkling 2 Mini are near the best models. From English to Sinhala, they are 10 and 20 points below Gemma 4 26B.

### Finding 4: The small Gemma 4 E4B is at the level of Gemma 4 12B into Sinhala

From English to Sinhala, Gemma 4 E4B has a chrF++ of 46.71 and Gemma 4 12B 46.18. Their intervals overlap. Their COMET is almost the same (0.8970 and 0.8994). Gemma 4 E4B ran as an 8 GB file. From Sinhala to English, Gemma 4 12B is 1.4 points better.

### Finding 5: The Sinhala fine-tunes write Sinhala, but they do not translate into English

`ihalage/llama3-sinhala` translates into Sinhala better than Llama 3 8B Instruct: 32.91 against 22.14. But from Sinhala to English, all 1,012 of its replies are not in English, and 181 replies are a copy of the Sinhala sentence. Thus, its chrF++ is 1.67.

SinhalaLLM 1.7B and NanoLlama 250M are near zero in the two directions. From Sinhala to English, 976 replies of SinhalaLLM 1.7B and 509 replies of NanoLlama 250M are not in English, and 328 replies of SinhalaLLM 1.7B are a copy of the source. From English to Sinhala, 970 replies of NanoLlama 250M are not in Sinhala.

This agrees with B2 and B3: these models frequently reply in Sinhala when the instruction asks for something else.

### Finding 6: Some models repeat text until the length limit

Ministral 3 8B stops at the limit of 1,536 tokens on 781 of the 1,012 sentences from English to Sinhala. These replies repeat a part of the text again and again. Thus, its replies have 12,014 ZWJ characters, against 1,370 in the references. Its run took 15.8 hours, against 0.1 to 2.7 hours for each of the other runs. SinhalaLLM 1.7B (245) and NanoLlama 250M (443) also stop at the limit frequently.

A higher limit would not help, because the repeated text is not a translation.

### Finding 7: Some reasoning models reply in the wrong language

From English to Sinhala, Inkling 2 Mini gave 150 replies that are not in Sinhala and 12 refusals. Muse Glimmer 1.5 gave 74 replies that are not in Sinhala, and 66 of them are a copy of the English sentence. From Sinhala to English, the two models have no such replies.

In the test run on 20 sentences, Inkling 2 Mini had a chrF++ of 35.80 from English to Sinhala. On all 1,012 sentences, it has 29.21. The test run was too small to show the replies in the wrong language.

### Finding 8: COMET gives too high scores to broken replies

The two scores give almost the same order of the models (Spearman rank correlation 0.99 from English to Sinhala and 0.96 from Sinhala to English). But COMET does not give a low score to a reply in the wrong language or to repeated text. The replies of Inkling 2 Mini and Muse Glimmer 1.5 that are not in Sinhala get a COMET of 0.48 and 0.47 on average. SinhalaLLM 1.7B has a chrF++ of 5.71 from English to Sinhala, but a COMET of 0.6220, almost the same as Llama 3 8B Instruct (0.6277, chrF++ 22.14). `ihalage/llama3-sinhala` has a COMET of 0.5553 from Sinhala to English, with no reply in English.

Thus, we use chrF++ as the main score, and COMET as a second score. A COMET value must be read with the checks of the run.

### Finding 9: The ZWJ characters do not change the scores

We calculated chrF++ from English to Sinhala again with all ZWJ characters removed from the replies and the references. For each model, the chrF++ changes by 0.25 points or less. Thus, a difference in the use of ZWJ does not explain the differences between the models.

## Validation

We did eight checks.

1. **Files.** The two FLORES+ files have the same SHA-256 as in B1. All 9 COMET files (the COMET checkpoint and the XLM-R configuration and tokenizer) agree with the hashes that Hugging Face publishes.
2. **Sentence pairs.** The script pairs the English and the Sinhala sentences by identifier, and checks that each pair has the same URL, domain and topic.
3. **Runs.** Each of the 24 runs has a reply to all 1,012 sentences, with no failed request. Each run record names the same item file (`d0dee9e4…`) and the same script (`08-translate.py`, SHA-256 `549f40c7…`, the version of commit `adc06f5`).
4. **Repeatability.** The test runs on 20 sentences (see Settings).
5. **Scores of known translations.** On three sentences written for the test (not from FLORES+), good translations got a chrF++ of 64.78 and a COMET of 0.9511, and unrelated sentences 8.31 and 0.4243.
6. **chrF++ statistics.** The statistics of each sentence, added together, give exactly the corpus chrF++ of sacrebleu. The self-test of the script checks this.
7. **COMET.** The COMET of each run is the mean of the COMET of its sentences.
8. **Published files.** The check script calculated all chrF++ values, intervals, differences, check counts and COMET means again from the published sentence files, and compared them with `results/translation.csv`: 10 same, 0 different. It also compared the replies of one run with the published SHA-256 values: 1,012 of 1,012 the same.

## How to check the results

The translations are not published, but each sentence file has the chrF++ statistics of each sentence. These statistics are numbers: for each length of character group and word group, the number of groups in the reply, the number in the reference, and the number that agree. With them, a reader can calculate the corpus chrF++, the intervals and the differences again. The reference counts depend on the exact reference text, so a reader with the FLORES+ files can check that we used the correct references.

You can check the results without a GPU. The guide [CHECKING.md](CHECKING.md) tells how, step by step. You need a Hugging Face account, because FLORES+ is gated. In summary:

1. Accept the terms of FLORES+ on Hugging Face, download the two devtest files, and compare their SHA-256 with [`results/files.sha256`](results/files.sha256).
2. Make the item file again with `08-translate.py`, and compare its SHA-256 with the value in each run record.
3. Compare the reference counts in the chrF++ statistics with the counts from the downloaded sentences.
4. Calculate the scores again from the sentence files, and compare them with [`results/translation.csv`](results/translation.csv).

The script [`scripts/09-check-b4.py`](../../scripts/09-check-b4.py) does these checks. With a GPU, you can also run a model again and compare the SHA-256 of each new reply with the published value.

## Limits

The models and tests that we left out, and the reasons, are in [DECISIONS.md](../DECISIONS.md).

- **One reference.** Each sentence has one reference translation. A correct translation with other words gets a lower chrF++.
- **No check by a person.** No person read the translations. The scores and the checks come from scripts.
- **One text type.** FLORES+ has sentences from Wikinews, Wikibooks and Wikivoyage. Other text types can give other results.
- **Training data.** FLORES-200 has been public since 2022. Some models possibly learned its sentences during training. Then their scores can be too high.
- **One prompt.** We used one prompt, with the instruction in English, and one run for each model. A different prompt can change the results, especially for the models that reply in the wrong language.
- **No thinking.** We tested all models without thinking.
- **Compressed files.** All models are compressed (quantized) files, as in B2 and B3.
- **LiteLLM.** The runs of Gemma 4 26B and Gemma 4 12B through LiteLLM cannot be repeated exactly (see Settings). We did not record the SHA-256 of these two model files.
- **COMET and Sinhala.** COMET was trained with little Sinhala data, and it gives too high scores to broken replies (Finding 8).

## Data, code and AI assistance

- **Code:** [`scripts/08-translate.py`](../../scripts/08-translate.py) pairs the FLORES+ sentences, runs the models, and calculates chrF++ and COMET. The runs used the version of commit `adc06f5`. The version in this repository also writes the chrF++ statistics of each sentence into the public CSV files; the other steps did not change. [`scripts/09-check-b4.py`](../../scripts/09-check-b4.py) checks the published results. Each script has a self-test.
- **Data:** the scores of each sentence are in [`results/sentences/`](results/sentences/), with no text. The FLORES+ sentences and the translations are not in this repository. The file [`results/files.sha256`](results/files.sha256) gives the SHA-256 of the FLORES+ files, of the item file, of the COMET files and of the 24 answer files, which we keep on the workstation. The Python packages for the scores are in [`results/requirements-score.txt`](results/requirements-score.txt) and [`results/requirements-comet.txt`](results/requirements-comet.txt), with their hashes.
- **Machine:** a workstation with an AMD Ryzen AI Max+ 395 and 128 GB of shared memory. The models ran through llama.cpp and LiteLLM. COMET ran on the CPU.
- **Dates:** test runs 23 December 2026; full runs 23 and 24 December 2026 (34.8 hours of requests); scores 24 December 2026.
- **AI assistance:** Claude (Anthropic) wrote the scripts, ran the tests with the approval of the author, and wrote this report. The author approved each download and the full runs. Scripts calculated all results. No person did a check of individual translations.

### References

- Maja Popović. 2017. [chrF++: words helping character n-grams](https://doi.org/10.18653/v1/W17-4770). In Proceedings of the Second Conference on Machine Translation, pages 612–618.
- Matt Post. 2018. [A Call for Clarity in Reporting BLEU Scores](https://doi.org/10.18653/v1/W18-6319). In Proceedings of the Third Conference on Machine Translation: Research Papers, pages 186–191.
- Ricardo Rei et al. 2022. [COMET-22: Unbabel-IST 2022 Submission for the Metrics Shared Task](https://doi.org/10.18653/v1/2022.wmt-1.52). In Proceedings of the Seventh Conference on Machine Translation (WMT), pages 578–585. Model: [Unbabel/wmt22-comet-da](https://huggingface.co/Unbabel/wmt22-comet-da).
- NLLB Team et al. 2022. [No Language Left Behind: Scaling Human-Centered Machine Translation](https://arxiv.org/abs/2207.04672). Data: [openlanguagedata/flores_plus](https://huggingface.co/datasets/openlanguagedata/flores_plus).
- Kasun Benthara. 2026. [Sinhala Language Support in Large Language Models: status, resources and gaps, December 2026](https://github.com/kasunben/sinhala-llm-landscape).
- Models: as in [Supplement B2](../b2-mcq-accuracy/README.md#references) and [Supplement B3](../b3-sinhalammlu/README.md#references).
