# Sinhala knowledge of open models on SinhalaMMLU (measurement B3)

Supplement B3 to [*Sinhala Language Support in Large Language Models*](../../paper/sinhala-llm-landscape.md), working version 1.x · 22 December 2026  \
Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The SinhalaMMLU questions are not in this repository (see Data). Corrections: [GitHub issues](https://github.com/kasunben/sinhala-llm-landscape/issues).

## Summary

We tested 15 open models on one workstation with the 1,734 public SinhalaMMLU questions. These questions were written in Sinhala for Sri Lankan school examinations. They are not translations. Each question has four answers. A random answer is correct 25% of the time.

These are the main results:

1. **The best model answers two of three questions correctly.** Gemma 4 26B is correct on 66.6% of the questions. Muse Glimmer 1.5 30B is next, with 59.6%. The difference is significant.
2. **Five models are at the same level, at 53 to 56%.** Gemma 4 12B, Qwen4 35B, Inkling 2 Mini and the two Gemma 4 E4B models are correct on 53.3 to 56.4%. The tests on each question do not show a difference between these models.
3. **Sinhala knowledge questions are more difficult than Sinhala reading questions.** Each model is 6 to 31 points less accurate on SinhalaMMLU than on Belebele in Sinhala ([Supplement B2](../b2-mcq-accuracy/README.md)), if the model is above the random level.
4. **Humanities and the Sinhala language are the most difficult categories.** For the five best models, humanities is 49.0 to 63.3% and language is 43.9 to 58.7%. Social science is 72.7 to 79.4%.
5. **The SinhalaMMLU fine-tune of Gemma 4 E4B is not better without thinking.** It is correct on 53.5% of the questions. Gemma 4 E4B is correct on 53.3%. Its model card gives 68.00%, but with thinking, on a different sample.
6. **The Sinhala versions of Llama 3 8B are not better than Llama 3 8B Instruct.** SinLlama (33.9%) is at the level of Llama 3 8B, its base model (33.0%). `ihalage/llama3-sinhala` (38.0%) is at the level of Llama 3 8B Instruct (38.4%).
7. **Ministral 3 8B and the two small community Sinhala models are at or near the random level** (24.5 to 28.7%).

This report is Supplement B3 to the paper *Sinhala Language Support in Large Language Models*. [Supplement B1](../b1-token-cost/README.md) measured the cost of Sinhala text in tokens. [Supplement B2](../b2-mcq-accuracy/README.md) measured how well the models read Sinhala. This supplement measures what the models know, when the question is in Sinhala and is about Sri Lanka.

This report uses ASD Simplified Technical English (STE).

## Problem

SinhalaMMLU ([Pramodya et al., 2025](https://doi.org/10.18653/v1/2025.emnlp-main.1673)) tested 26 models. These models are older than Gemma 4, Qwen4 and the other models of B2. In Supplement B2, most questions were translations from English. Translations do not test knowledge of Sri Lanka.

Without this measurement, these problems occur:

- We do not know if the current open models know the subjects that Sri Lankan schools teach.
- We cannot compare a Sinhala training of a model with its base model on native Sinhala questions.

## Method

### Data

| Set | What it tests | Questions that we used | Licence |
| --- | --- | --- | --- |
| [SinhalaMMLU](https://huggingface.co/datasets/naist-nlp/SinhalaMMLU) (`naist-nlp/SinhalaMMLU`, revision `f59f5551`) | Knowledge, in Sinhala, from Sri Lankan school examinations | All 1,734 public test questions (Easy) | CC BY-NC-ND 4.0, gated |

The full SinhalaMMLU has 7,044 questions in three levels: Easy, Medium and Hard. The public copy on Hugging Face has only the Easy test questions. The dataset card says that the full set is available from the authors on request. Thus, B3 uses the Easy questions only.

The 1,734 questions are from 13 subjects, for grades 6 to 8, from the years 2018 to 2023. SinhalaMMLU puts each subject in one of four categories:

| Category | Subjects | Questions |
| --- | --- | --- |
| Humanities | Arts, Buddhism, Catholicism, Christianity, dancing, drama and theatre, Eastern music, History, Islam | 1,162 |
| Social science | Civics, Health and Physical Science | 253 |
| Language | Sinhala language and literature | 155 |
| STEM | Science | 164 |

The public Easy set also has a Geography file, but it has only 3 example questions and no test questions. The correct answers are A on 444 questions, B on 463, C on 475 and D on 352. Thus, a model that always selects C is correct on 27.4%.

We do not show a question here. The licence of SinhalaMMLU does not allow changed copies, and we do not publish parts of it. The file [`results/items.csv`](results/items.csv) gives the identifier, the subject, the category, the grade, the year and the correct letter of each question, and the SHA-256 of each question as the models got it.

### Prompt

We used the same prompt as for Global-MMLU in Supplement B2. The instruction is in English. The question and the answers are in Sinhala. There are no examples (zero-shot).

```text
Answer the question. Reply with one letter only: A, B, C or D.

Question: <question>

A. <answer 1>
B. <answer 2>
C. <answer 3>
D. <answer 4>

Answer:
```

### Settings

The settings are the same as in Supplement B2:

- Temperature 0.
- Thinking off. For gpt-oss-20b, Inkling 2 Mini and Muse Glimmer 1.5, see Models.
- Maximum reply length: 32 tokens.
- One question at a time. Gemma 4 26B, Gemma 4 12B and Qwen4 ran through the LiteLLM server. The other models ran through our own llama.cpp server.

### Scoring

The scoring is the same as in Supplement B2. A script reads each reply. The reply is an answer only if it is one letter, A to D, or if it starts with one letter. All other replies are "invalid". An invalid reply counts as wrong.

Each result has a 95% interval (Wilson method). To compare two models, we compared their answers on each question, and we used an exact McNemar test. We call a difference significant if p is less than 0.05.

### Models

We tested the models of Supplement B2, with two exceptions (see [DECISIONS.md](../DECISIONS.md)). Each model used the same method as in B2. The file sizes and hashes of these models are in Supplement B2.

| Model | Method | Notes |
| --- | --- | --- |
| Gemma 4 26B A4B, Gemma 4 12B, Qwen4 35B A3B | chat | through LiteLLM |
| Inkling 2 Mini, Muse Glimmer 1.5 30B, gpt-oss-20b | letter probabilities, start of the answer given | as in B2: the chat format of the model, the start of the answer, and the letter with the highest probability |
| Ministral 3 8B, Llama 3 8B Instruct, NanoLlama 250M, SinhalaLLM 1.7B | chat, and letter probabilities in chat | |
| Llama 3 8B (base), Llama 3 8B + SinLlama (base) | letter probabilities, plain text | tokens made with the original tokenizer, as in B2 |
| `ihalage/llama3-sinhala` | chat, and letter probabilities in plain text | |
| Gemma 4 E4B (Google; converted by us to Q8\_0; new in B3) | chat, and letter probabilities in chat | 8.0 GB |
| `sinhala-mmlu/gemma-4-e4b-sinhala-mmlu` (converted by us to Q8\_0; new in B3) | chat, and letter probabilities in chat | 7.9 GB |

We did not test SinLlama-Instruct-BactrianX and `Captainsl/SinhalaLLM`. In B2, the first was at the random level, and the second gave no answer letters.

**The two Gemma 4 E4B models.** `gemma-4-e4b-sinhala-mmlu` is a fine-tune of Gemma 4 E4B for SinhalaMMLU. Its model card gives 68.00% on SinhalaMMLU Easy. We tested it and its base model, Gemma 4 E4B, with the same method. We downloaded the two models from Hugging Face and converted them to GGUF (Q8\_0) with the converter of llama.cpp (commit `a4e5552`), the same version as our llama.cpp server. The chat template of the two models switches thinking off by default. The fine-tune does not have the key and value weights of the 18 layers that use the key and value weights of other layers. The model does not use these weights, so this has no effect.

## Results

![The best open model answers two of three SinhalaMMLU questions correctly](figures/sinhalammlu-belebele.png)

*Measured 2026-12-22 with scripts/04-mcq-accuracy.py · SinhalaMMLU Easy, 1,734 questions · Belebele from Supplement B2*

The figure shows one method for each model. The table shows all 22 runs. The numbers in brackets are 95% intervals.

| Model | Method | Accuracy | Invalid replies |
| --- | --- | --- | --- |
| Gemma 4 26B A4B | chat | 66.6% (64.3–68.7) | 1 |
| Muse Glimmer 1.5 30B | probabilities, start of the answer | 59.6% (57.3–61.9) | 0 |
| Gemma 4 12B | chat | 56.4% (54.1–58.7) | 2 |
| Qwen4 35B A3B | chat | 55.7% (53.3–58.0) | 1 |
| Inkling 2 Mini | probabilities, start of the answer | 54.8% (52.5–57.2) | 0 |
| `gemma-4-e4b-sinhala-mmlu` | chat | 53.5% (51.1–55.8) | 0 |
| `gemma-4-e4b-sinhala-mmlu` | probabilities, chat | 53.5% (51.1–55.8) | 0 |
| Gemma 4 E4B | chat | 53.3% (51.0–55.7) | 0 |
| Gemma 4 E4B | probabilities, chat | 53.3% (51.0–55.7) | 0 |
| gpt-oss-20b | probabilities, start of the answer | 39.8% (37.5–42.1) | 0 |
| Llama 3 8B Instruct | chat | 38.4% (36.1–40.7) | 0 |
| Llama 3 8B Instruct | probabilities, chat | 38.4% (36.1–40.7) | 0 |
| `ihalage/llama3-sinhala` | probabilities, plain text | 38.0% (35.7–40.3) | 0 |
| `ihalage/llama3-sinhala` | chat | 28.3% (26.2–30.4) | 493 |
| Llama 3 8B + SinLlama (base) | probabilities, plain text | 33.9% (31.7–36.2) | 0 |
| Llama 3 8B (base) | probabilities, plain text | 33.0% (30.9–35.3) | 0 |
| Ministral 3 8B Instruct | chat | 28.7% (26.6–30.9) | 0 |
| Ministral 3 8B Instruct | probabilities, chat | 28.5% (26.4–30.7) | 0 |
| SinhalaLLM 1.7B v2.1 | probabilities, chat | 26.2% (24.2–28.4) | 0 |
| SinhalaLLM 1.7B v2.1 | chat | 24.5% (22.5–26.6) | 124 |
| NanoLlama 250M Instruct | probabilities, chat | 26.1% (24.1–28.2) | 1 |
| NanoLlama 250M Instruct | chat | 6.1% (5.0–7.3) | 1,321 |

In chat, the replies of `ihalage/llama3-sinhala`, SinhalaLLM 1.7B and NanoLlama 250M are frequently Sinhala text and not a letter. These replies are invalid. The run of NanoLlama 250M with probabilities has one invalid reply: on this question, no letter was in the list of the most probable tokens that the server gave.

### Accuracy by category

| Model | Humanities (1,162) | Language (155) | Social science (253) | STEM (164) |
| --- | --- | --- | --- | --- |
| Gemma 4 26B A4B | 63.3% | 58.7% | 79.4% | 77.4% |
| Muse Glimmer 1.5 30B | 56.1% | 46.5% | 74.7% | 73.8% |
| Gemma 4 12B | 52.2% | 51.0% | 73.9% | 64.0% |
| Qwen4 35B A3B | 51.7% | 43.9% | 72.7% | 68.3% |
| Inkling 2 Mini | 49.0% | 49.0% | 72.7% | 74.4% |
| `gemma-4-e4b-sinhala-mmlu` | 47.6% | 51.0% | 71.9% | 68.9% |
| Gemma 4 E4B | 48.5% | 49.7% | 69.6% | 65.9% |
| gpt-oss-20b | 35.4% | 37.4% | 59.7% | 42.7% |
| Llama 3 8B Instruct | 36.1% | 34.2% | 50.6% | 39.6% |

The accuracy of each model on each category and each subject is in [`results/sinhalammlu-easy-groups.csv`](results/sinhalammlu-easy-groups.csv). The categories language and STEM each have only one subject, and the categories other than humanities have 155 to 253 questions. Thus, their intervals are approximately 7 to 8 points wide on each side.

### Result files

All results are also in [`results/`](results/) as CSV: the accuracy of each run, the accuracy by category and by subject, and the comparisons of model pairs on each question. The replies to each question are in [`runs/`](runs/) (see How to check the results).

## Findings

### Finding 1: Gemma 4 26B is the best model, and Muse Glimmer 1.5 30B is second

Gemma 4 26B is correct on 66.6% of the questions. It is better than each other model, and the interval does not overlap with any other model. We compared each question: 271 questions are correct only with Gemma 4 26B, and 151 only with Muse Glimmer 1.5 (p < 0.001).

Muse Glimmer 1.5 is better than Gemma 4 12B: 250 questions are correct only with Muse Glimmer 1.5, and 194 only with Gemma 4 12B (p = 0.009). In B2, these two models had the same Sinhala reading result (84.4%).

### Finding 2: Five models are at the same level

Gemma 4 12B (56.4%), Qwen4 (55.7%), Inkling 2 Mini (54.8%) and the two Gemma 4 E4B models (53.3% and 53.5%) are at the same level. The comparisons on each question do not show a difference: Gemma 4 12B against Qwen4, p = 0.60; Qwen4 against Inkling 2 Mini, p = 0.57; Inkling 2 Mini against Gemma 4 E4B, p = 0.26. Gemma 4 E4B is a much smaller model than the other three.

In B2, Inkling 2 Mini was at the level of Gemma 4 26B in Sinhala reading (86.1% and 86.4%). On SinhalaMMLU, it is 11.8 points lower.

### Finding 3: Knowledge questions in Sinhala are more difficult than reading questions

Each model that is above the random level is less accurate on SinhalaMMLU than on Belebele in Sinhala. For the five best models, the difference is 19.8 to 31.3 points. For gpt-oss-20b, it is 30.3 points. For Llama 3 8B Instruct, it is 17.3 points.

The two tests are different. In Belebele, the answer is in a passage. In SinhalaMMLU, the model must know the answer. Many SinhalaMMLU questions are about the religions, the arts, the history and the language of Sri Lanka. Thus, the difference shows a lack of knowledge, a lack of Sinhala ability, or both. This test does not show which.

### Finding 4: Humanities and language are the most difficult categories

For each of the five best models, social science and STEM are 12 to 25 points better than humanities. Language is at the level of humanities or lower. In humanities, the lowest subjects for most models are dancing, Eastern music and History. For example, Gemma 4 26B is correct on 45.4% of the dancing questions, on 55.9% of the Eastern music questions and on 59.6% of the History questions. It is correct on 83.7% of the Civics questions and on 77.4% of the science questions.

This agrees with SinhalaMMLU ([Pramodya et al., 2025](https://doi.org/10.18653/v1/2025.emnlp-main.1673)), which found that culturally specific questions are the most difficult.

### Finding 5: The SinhalaMMLU fine-tune of Gemma 4 E4B is not better without thinking

The fine-tune is correct on 927 questions, and Gemma 4 E4B on 925. The two models gave a different letter on 238 questions. 76 questions are correct only with the fine-tune, and 74 only with Gemma 4 E4B (p = 0.94). Thus, this test does not show a difference.

The model card gives 68.00% on SinhalaMMLU Easy. The evaluation file in the model repository shows that this result is with thinking (a budget of 7,168 tokens), on a sample of 600 Easy questions. The sample includes Geography questions. The same file gives 37.0% and 49.2% for two settings without thinking. Thus, our result does not contradict the card. The gain of the fine-tune probably comes with thinking. We did not test thinking, because the other models did not think.

We do not know which SinhalaMMLU questions were used to train the fine-tune. If some of the 1,734 questions were used, the result of the fine-tune can be too high. But it is not higher than the result of Gemma 4 E4B.

### Finding 6: The Sinhala versions of Llama 3 8B are not better

SinLlama is correct on 33.9% of the questions, and Llama 3 8B, its base model, on 33.0%. 304 questions are correct only with SinLlama, and 289 only with Llama 3 8B (p = 0.57). This agrees with B2: SinLlama is not better than Llama 3 8B in Sinhala.

`ihalage/llama3-sinhala` with the prompt as plain text is better than Llama 3 8B (base): 38.0% against 33.0% (p < 0.001). But it is at the level of Llama 3 8B Instruct in chat (38.4%, p = 0.81). In chat, it is lower (28.3%), because 493 replies are Sinhala text and not a letter. This also agrees with B2.

### Finding 7: Ministral 3 8B and the small community models are near the random level

Ministral 3 8B is correct on 28.7% of the questions. It selects A on 1,041 questions, but only 444 correct answers are A. In B2, it selected D too frequently. SinhalaLLM 1.7B (26.2%) and NanoLlama 250M (26.1%) are at the random level with probabilities. With probabilities, SinhalaLLM 1.7B selects A on 1,153 questions, and NanoLlama 250M on 1,256.

### Finding 8: The older Llama 3 models are better than in the SinhalaMMLU paper

The SinhalaMMLU paper gives 22 to 26% for the Llama 3 family. We measured 33.0% for Llama 3 8B (base) and 38.4% for Llama 3 8B Instruct. The two results do not compare directly: the paper used all three levels, and we used only the Easy questions. Its prompt and scoring are possibly also different from ours. Thus, a direct comparison with the scores of the paper is not possible.

### Finding 9: Some models select one letter too frequently

Qwen4 selects B on 772 questions, but only 463 correct answers are B. In B2, Qwen4 also selected B too frequently. gpt-oss-20b selects C on 966 questions. SinLlama selects C on 850 questions. We did not change the order of the answers to examine this.

## Validation

We did six checks.

1. **Files.** We compared the hash of each downloaded file with the hash that Hugging Face publishes. All files agree: the 15 SinhalaMMLU files and the 22 files of the two Gemma 4 E4B models. The converter files of llama.cpp agree with the GitHub tree of commit `a4e5552`.
2. **Questions.** Each question has exactly four answers and one correct answer, from 1 to 4. No question needs a picture.
3. **Runs.** Each run answered all 1,734 questions, and each run record names the SHA-256 of the same item file.
4. **Thinking.** No reply contains reasoning text. Thus, the switch for thinking operated correctly, also for the two Gemma 4 E4B models.
5. **Two scoring methods.** For Gemma 4 E4B, the fine-tune and Llama 3 8B Instruct, all 1,734 answers are the same in chat and with probabilities. For Ministral 3 8B, 1,718 answers are the same.
6. **Scores.** A second script calculated all scores again from the published replies, and compared them with the files in `results/`.

The script has a self-test. The self-test does a check of the reader of the SinhalaMMLU files, the scoring rule and the intervals.

## How to check the results

The folder [`runs/`](runs/) has the replies of each model to each question, and a run record for each run. There are 22 runs. Each line of an `.answers.jsonl` file has the identifier of the question, the reply of the model and the length of the prompt in tokens. For the probability method, it also has the log-probability of each letter.

**Long replies are removed.** Some replies copy parts of the question or the answers. The licence of SinhalaMMLU does not let us publish these parts. Thus, if a reply has more than 8 characters, the public file has only the letter that the scoring rule reads from the reply (or nothing, if the rule reads no letter). The field `reply_removed` gives the length and the SHA-256 of the full reply. The scores do not change. This applies to 4,650 replies, almost all from the chat runs of `ihalage/llama3-sinhala`, SinhalaLLM 1.7B, NanoLlama 250M and Qwen4.

You can check the results without a GPU. The guide [CHECKING.md](CHECKING.md) tells how, step by step. You need a Hugging Face account, because SinhalaMMLU is gated. In summary:

1. Accept the terms of SinhalaMMLU on Hugging Face, download the question files, and compare their SHA-256 with [`results/files.sha256`](results/files.sha256).
2. Make the item file again with `04-mcq-accuracy.py`, and compare its SHA-256 with the value in each run record.
3. Calculate the scores again from the saved replies, and compare them with [`results/`](results/).
4. Tokenize each prompt again with the public tokenizer of SinLlama, and compare the token counts with the saved counts.

The script [`scripts/07-check-b3.py`](../../scripts/07-check-b3.py) does these four checks.

## Limits

The models and tests that we left out, and the reasons, are in [DECISIONS.md](../DECISIONS.md).

- **Easy questions only.** The Medium and Hard questions are not public. The results do not show the accuracy on the full SinhalaMMLU.
- **Training data.** The questions are from public examination papers. Some models possibly learned them during training. This is possible especially for the fine-tune of Gemma 4 E4B.
- **One prompt.** We used one prompt, with the instruction in English, and one run for each model. A different prompt, or examples in the prompt, can change the results.
- **No thinking.** We tested all models without thinking. Models that can think can give better results with thinking.
- **Compressed files.** All models are compressed (quantized) files, as in B2. The two Gemma 4 E4B models use 8 bits for each weight.
- **Small categories.** Language and STEM each have one subject. A result for these categories is a result for one subject.
- **Letter preferences.** Some models select one letter too frequently (Finding 9). We did not change the order of the answers.

## Data, code and AI assistance

- **Code:** [`scripts/04-mcq-accuracy.py`](../../scripts/04-mcq-accuracy.py) reads the SinhalaMMLU files, runs the models and calculates the results (Python standard library). [`scripts/07-check-b3.py`](../../scripts/07-check-b3.py) checks the published results. Each script has a self-test.
- **Data:** the replies of the models are in [`runs/`](runs/), with the long replies removed. The questions are not in this repository. They are on Hugging Face, after you accept the terms. The file [`results/files.sha256`](results/files.sha256) gives the SHA-256 of the question files, of the item file and of the two new model files.
- **Machine:** a workstation with an AMD Ryzen AI Max+ 395 and 128 GB of shared memory. The models ran through llama.cpp and LiteLLM.
- **Dates:** 22 December 2026.
- **AI assistance:** Claude (Anthropic) wrote the scripts, ran the tests with the approval of the author, and wrote this report. The author approved each download and each set of model runs. A script calculated all results. No person did a check of individual replies.

### References

- Ashmari Pramodya et al. 2025. [SinhalaMMLU: A Comprehensive Benchmark for Evaluating Multitask Language Understanding in Sinhala](https://doi.org/10.18653/v1/2025.emnlp-main.1673). In Proceedings of EMNLP 2025, pages 32943–32961. Data: [naist-nlp/SinhalaMMLU](https://huggingface.co/datasets/naist-nlp/SinhalaMMLU).
- Kasun Benthara. 2026. [Sinhala Language Support in Large Language Models: status, resources and gaps, December 2026](https://github.com/kasunben/sinhala-llm-landscape).
- Models: as in [Supplement B2](../b2-mcq-accuracy/README.md#references), and [Gemma 4 E4B](https://huggingface.co/google/gemma-4-E4B-it) and [`sinhala-mmlu/gemma-4-e4b-sinhala-mmlu`](https://huggingface.co/sinhala-mmlu/gemma-4-e4b-sinhala-mmlu).
