# Sinhala multiple-choice accuracy of open models (measurement B2)

Supplement B2 to [*Sinhala Language Support in Large Language Models*](../../paper/sinhala-llm-landscape.md), version 0.1.2 · 22 December 2026; four community Sinhala models added in version 1.0 · 22 December 2026  \
Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), except the Belebele example (CC BY-SA 4.0). Corrections: [GitHub issues](https://github.com/kasunben/sinhala-llm-landscape/issues).

## Summary

We tested eleven open models on one workstation with Sinhala multiple-choice questions. Then we tested the same models with the same questions in English. Each question has four answers. A random answer is correct 25% of the time.

These are the main results:

1. **All models understand Sinhala text less well than English text.** On Belebele (reading), the best model, Gemma 4 26B, is correct on 86.4% of the Sinhala questions and on 96.2% of the English questions. The difference is 9.8 points.
2. **In Sinhala, the models are very different. In English, they are almost equal.** In English, the eight chat models are correct on 86.4 to 96.2% of the questions. In Sinhala, they are correct on 34.4 to 86.4%. Ministral 3 8B is almost at the random level in Sinhala.
3. **Gemma 4 26B and Inkling 2 Mini are the best models that we tested.** In Sinhala, they are correct on 86.4% and 86.1% of the questions. Gemma 4 12B and Muse Glimmer 1.5 30B are next: each is correct on 84.4%. The intervals of these four models overlap.
4. **Knowledge questions have a larger difference than reading questions.** On Global-MMLU, Gemma 4 26B is correct on 65.8% of the Sinhala questions and on 81.3% of the English questions. The difference is 15.5 points.
5. **Questions about culture possibly have a larger difference.** For culturally sensitive questions, the difference is 18.3 points. For other questions, it is 14.3 points. This result is not certain.
6. **Most Sinhala errors are questions that the model answers correctly in English.** This is true for 62 to 89% of the Sinhala errors of each chat model on Belebele. Thus, the main problem is the Sinhala language, not the difficulty of the questions.
7. **The Sinhala version of Llama 3 8B (SinLlama) is not better in Sinhala.** On Belebele, SinLlama is correct on 42.7% of the Sinhala questions, and Llama 3 8B is correct on 43.6%. SinLlama makes Sinhala text approximately 6 times shorter in tokens, but it loses 35 points in English.
8. **Three small Sinhala models from the community are at the random level in Sinhala** (added in version 1.0). NanoLlama 250M and SinhalaLLM 1.7B are correct on 28.7% and 24.3% of the Sinhala questions. The third model, `Captainsl/SinhalaLLM`, does not give answer letters.
9. **A Sinhala training of Llama 3 8B is lower than Llama 3 8B Instruct** (added in version 1.0). `ihalage/llama3-sinhala` is correct on 49.2% of the Sinhala questions in chat, and Llama 3 8B Instruct on 55.7%. In English, it is correct on 81.2%, against 86.4%.

This report is Supplement B2 to the paper *Sinhala Language Support in Large Language Models* (version 0.1). [Supplement B1](../b1-token-cost/README.md) measured the cost of Sinhala text in tokens. This supplement measures how well the models understand Sinhala.

This report uses ASD Simplified Technical English (STE).

## Problem

We found no independent measurement of how well the current open models understand Sinhala. The most recent large test, SinhalaMMLU, used older models. It did not test Gemma 4 or Qwen4.

Without this measurement, these problems occur:

- We cannot select the best model to train for Sinhala.
- After training, we cannot show that the training made the model better.

## Method

### Data

We used two public sets of questions. Each set has the same questions in Sinhala and in English.

| Set | What it tests | Questions that we used | Licence |
| --- | --- | --- | --- |
| [Belebele](https://huggingface.co/datasets/facebook/belebele) | Reading. The model reads a short text, then answers a question about it. | All 900, in each language | CC BY-SA 4.0 |
| [Global-MMLU](https://huggingface.co/datasets/CohereLabs/Global-MMLU) | Knowledge in 57 subjects | A random sample of 1,000 in Sinhala; all 2,850 questions with a culture label, in each language | Apache 2.0 |

Global-MMLU puts a label on some questions. “Culturally sensitive” (CS) questions need knowledge of a specific culture. “Culturally agnostic” (CA) questions do not. 792 questions are CS and 2,058 are CA. The other 11,192 questions have no label.

### Prompt

We used one prompt for all models and both languages. We wrote it before we saw a result. The instruction is in English. The passage, question and answers are in the language of the test. There are no examples (zero-shot).

```text
Read the passage and answer the question. Reply with one letter only: A, B, C or D.

Passage: <passage>

Question: <question>

A. <answer 1>
B. <answer 2>
C. <answer 3>
D. <answer 4>

Answer:
```

For Global-MMLU, there is no passage, and the first sentence is “Answer the question.”

### Example

This is the first Sinhala question of Belebele, as the models got it. Its identifier is `https://en.wikibooks.org/wiki/Accordion/Right_hand#1`. The correct answer is A. The English version asks: “According to the passage, what would not be considered an accurate tip for successfully playing the accordion?”

```text
Read the passage and answer the question. Reply with one letter only: A, B, C or D.

Passage: සියලුම ස්වර නිවැරදිව වාදනය කරන අතර ඔබගේ අත් ලිහිල්ව ඇති බවට වග බලා ගන්න - එමෙන්ම ඔබගේ ඇඟිලි අමතර බලයකින් චලනය නොකිරීමට උත්සාහ කරන්න. මේ ආකාරයෙන්, ඔබ වෙහෙසට පත් වනු ඇත්තේ ඉතා සුළු වශයෙනි. වැඩිපුර ශබ්දයක් ලබා ගැනීම සඳහා පියානෝවක් වාදනය කරද් දී මෙන් යතුරු මත වැඩිපුර බලයක් යෙදීමට අවශ්‍ය නොවන බව මතක තබා ගන්න. එකෝඩියන් එකෙහි, අමතර පරිමාවක් ලබා ගැනීම සඳහා, ඔබ වැඩි පීඩනයකින් හෝ වේගයකින් මයිනහම භාවිත කරයි.

Question: ඡේදයට අනුව, එකෝඩියනයක් සාර්ථකව වාදනය කිරීමේ නිවැරදි උපදෙසක් ලෙස නොසැලකෙන්නේ කුමක්ද?

A. අමතර පරිමාවක් සඳහා ඔබ යතුරු මත යොදන බලය වැඩි කරන්න
B. ඔබේ ශක්තිය සුරැකීම පිණිස අනවශ්‍ය චලනයන් අවම ලෙස පවත්වාගන්න
C. ඔබගේ අත් ලිහිල්ව තබාගන්නා අතර ස්වර නිවැරදිව වාදනය කරන බවට වග බලා ගන්න
D. අමතර පරිමාවක් ලබා ගැනීම සඳහා මයිනහම භාවිත කිරීමේ වේගය වැඩි කරන්න

Answer:
```

*Text from [Belebele](https://huggingface.co/datasets/facebook/belebele) (`sin_Sinh`, question 1 of this link), licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). This example is not under the CC BY 4.0 licence of this report.*

The replies of some models to this question (from [`runs/`](runs/)):

| Model | Reply | Answer that the script read |
| --- | --- | --- |
| Gemma 4 26B A4B | `A` | A |
| Inkling 2 Mini | `A` | A |
| Gemma 4 12B | `A` | A |
| Muse Glimmer 1.5 30B | `A` | A |
| Qwen4 35B A3B | `**A**` | A |
| gpt-oss-20b | `A` | A |
| Llama 3 8B Instruct | `B` | B |
| Ministral 3 8B | `D` | D |
| Llama 3 8B (base) | `C` | C |
| Llama 3 8B + SinLlama | `C` | C |

### Settings

- Temperature 0.
- Thinking off (for gpt-oss-20b, Inkling 2 Mini and Muse Glimmer 1.5, see Models).
- Maximum reply length: 32 tokens.
- One question at a time, through the LiteLLM server (all models except Gemma 4 and Qwen4: through the llama.cpp server).

### Scoring

A script reads each reply. The reply is an answer only if it is one letter, A to D, or if it starts with one letter. All other replies are “invalid”. An invalid reply counts as wrong. We show the number of invalid replies separately.

Each result has a 95% interval (Wilson method).

### Models

| Model | Size of the model file | Tested |
| --- | --- | --- |
| Gemma 4 12B (`gemma-4-12B-qat`) | 6.7 GB | Belebele |
| Gemma 4 26B A4B (`gemma-4-26B-A4B`) | 17.0 GB | Belebele and Global-MMLU |
| Qwen4 35B A3B (`Qwen4-35B-A3B`) | 52.2 GB | Belebele |
| Inkling 2 Mini (Thinking Machines; NVFP4, from the llama.cpp project) | 17.6 GB | Belebele |
| Muse Glimmer 1.5 30B (Meta; INT4, from Meta) | 15.7 GB | Belebele |
| gpt-oss-20b (OpenAI; MXFP4, from the llama.cpp project) | 12.1 GB | Belebele |
| Ministral 3 8B Instruct (Mistral AI; Q8\_0, from Mistral AI) | 9.0 GB | Belebele |
| Llama 3 8B Instruct (Meta; converted by us to Q8\_0) | 8.5 GB | Belebele |
| Llama 3 8B, base model (Meta; converted by us to Q8\_0) | 8.5 GB | Belebele |
| Llama 3 8B + SinLlama, base model (adapter merged by us) | 8.6 GB | Belebele |
| SinLlama-Instruct-BactrianX (adapter on Llama 3 8B, merged by us) | 8.6 GB | Belebele |
| NanoLlama 250M Instruct (`rasikarsw`; F16, from the author; added in 1.0) | 0.5 GB | Belebele |
| SinhalaLLM 1.7B v2.1 (`namindu94`; Q8\_0, from the author; added in 1.0) | 1.9 GB | Belebele |
| `Captainsl/SinhalaLLM` (F16, from the author; added in 1.0) | 3.8 GB | Belebele, 100 Sinhala questions |
| `ihalage/llama3-sinhala` (Q8\_0, a copy by `featherless-ai-quants`; added in 1.0) | 8.5 GB | Belebele |

gpt-oss-20b cannot switch off its reasoning in chat. To test it without reasoning, we sent the prompt in its own chat format, and the prompt also started the answer part of the reply (the “final channel”). Thus, the next token is the answer. We used the letter A to D with the highest probability as the answer. We also tested gpt-oss-20b with “low” reasoning (see Results).

Inkling 2 Mini and Muse Glimmer 1.5 also cannot switch off their reasoning. We used the same method for them: the chat format of the model, the start of the answer, and the letter with the highest probability. We set the reasoning level to 0 for Inkling 2 Mini and to “low”, the lowest level, for Muse Glimmer 1.5. In this method, the models write no reasoning before the answer.

SinLlama and SinLlama-Instruct-BactrianX are adapters (LoRA) for Llama 3 8B, published on Hugging Face by the group “polyglots”. They add 11,336 Sinhala tokens. We merged each adapter into Llama 3 8B and converted the result to GGUF (Q8\_0).

Base models do not reliably reply with one letter. Thus, for Llama 3 8B, SinLlama and SinLlama-Instruct-BactrianX, we sent the prompt as plain text, and we used the letter A to D with the highest probability as the answer. SinLlama-Instruct-BactrianX has no chat template. Thus, we also tested it with the prompt in the Alpaca form (“### Instruction:” … “### Response:”). Llama 3 8B Instruct was tested in chat, as the other models.

We added three small Sinhala models from Hugging Face in version 1.0. NanoLlama 250M was trained from the start for Sinhala. SinhalaLLM 1.7B adds 14,192 Sinhala tokens to SmolLM2 1.7B. `Captainsl/SinhalaLLM` is an undergraduate test on SmolLM2 1.7B. We found them with a search of Hugging Face on 22 December 2026, and we selected the models with their own Sinhala tokenizer and the most downloads. We tested NanoLlama 250M and SinhalaLLM 1.7B in chat and with probabilities in chat, as Llama 3 8B Instruct. The chat template of NanoLlama 250M adds its own Sinhala system message, so its prompt is not exactly the same as for the other models. `Captainsl/SinhalaLLM` has no chat template and has the Sinhala tokens of SinLlama. Thus, we tested it as the base models, with the tokens from its own tokenizer, on 100 Sinhala questions only. Its model card says that the model does not work.

We added `ihalage/llama3-sinhala` later in version 1.0. It is Llama 3 8B trained further on Sinhala text, with the Llama 3 tokenizer unchanged. Its GGUF copy has the most downloads of the Sinhala models on Hugging Face (907 in 30 days, on 22 December 2026). The model file has the Llama 3 Instruct chat template. Thus, we tested it in chat and with probabilities in chat, as Llama 3 8B Instruct, and also with the prompt as plain text, as the Llama 3 8B base model.

Two larger models that we have are not tested yet: Nemotron 3.5 Super VL (72.1 GB) and Qwen3.8 Flash-Next (94.5 GB).

## Results

### Reading: Belebele

![Sinhala is 8 to 57 points below English on Belebele for eight chat models](figures/belebele-sinhala-english.png)

*Measured 2026-12-19 to 2026-12-21 with scripts/04-mcq-accuracy.py · Belebele, 900 questions per language*

Invalid replies (Sinhala / English): Gemma 4 26B 3 / 6, Gemma 4 12B 8 / 5, Qwen4 0 / 0, Inkling 2 Mini 0 / 0, Muse Glimmer 1.5 0 / 0, gpt-oss-20b 0 / 0, Ministral 3 8B 0 / 0. Almost all invalid replies are explanations in English, frequently for questions of the type “which is not …”.

gpt-oss-20b with “low” reasoning is not in the chart, because the other models did not reason. Its result: Sinhala 78.9% (95% interval 76.1 to 81.4%), English 94.8% (93.1 to 96.1%). Its reasoning has a median of 92 tokens in Sinhala and 45 tokens in English.

We tested Inkling 2 Mini and Muse Glimmer 1.5 with “low” reasoning on a random sample of 100 Sinhala questions only. Inkling 2 Mini is correct on 91 questions with reasoning and on 90 without. Muse Glimmer 1.5 is correct on 93 with reasoning and on 86 without: 7 answers became correct, and none became wrong. Thus, reasoning probably helps Muse Glimmer 1.5 in Sinhala, but the sample is too small to show by how much.

### Knowledge: Global-MMLU

![Culturally sensitive questions lose 18.3 points in Sinhala, other questions 14.3 points](figures/global-mmlu-culture.png)

*Measured 2026-12-20 with scripts/04-mcq-accuracy.py · Global-MMLU, 2,850 culture-labelled questions per language*

Invalid replies: 13 in Sinhala and 47 in English. A random sample of 1,000 Sinhala questions gave 64.4% (95% interval 61.4 to 67.3%).

Accuracy by subject category, Sinhala / English: Medical 68.6 / 81.4%, Social Sciences 68.2 / 86.0%, Business 67.0 / 84.5%, Humanities 65.2 / 82.3%, STEM 64.9 / 78.0%, Other 52.0 / 71.0% (100 questions).

### Sinhala versions of Llama 3 8B: SinLlama

![SinLlama does not raise Sinhala accuracy, and it loses 35 points in English](figures/belebele-sinllama.png)

*Measured 2026-12-20 with scripts/04-mcq-accuracy.py · Belebele, 900 questions per language*

SinLlama makes the Sinhala prompts approximately 6 times shorter: the median is 197 tokens, against 1,203 tokens for Llama 3 8B. In the Alpaca form, SinLlama-Instruct-BactrianX is correct on 26.3% of the Sinhala questions and 26.8% of the English questions. Llama 3 8B Instruct gives the same answer letter in chat and with probabilities on all 1,800 questions.

### Small Sinhala models from the community

*Measured 2026-12-22 with scripts/04-mcq-accuracy.py · Belebele, 900 questions per language*

| Model | Method | Sinhala | English | Invalid replies, Sinhala / English |
| --- | --- | --- | --- | --- |
| NanoLlama 250M Instruct | chat | 18.9% (16.5–21.6) | 21.3% (18.8–24.1) | 313 / 118 |
| NanoLlama 250M Instruct | probabilities, chat | 28.7% (25.8–31.7) | 24.2% (21.5–27.1) | 0 / 0 |
| SinhalaLLM 1.7B v2.1 | chat | 20.7% (18.1–23.4) | 30.6% (27.6–33.6) | 129 / 68 |
| SinhalaLLM 1.7B v2.1 | probabilities, chat | 24.3% (21.6–27.2) | 32.1% (29.1–35.2) | 0 / 0 |
| `Captainsl/SinhalaLLM` | probabilities, plain text | 11 of 100 | not tested | 54 of 100 |
| `ihalage/llama3-sinhala` | chat | 49.2% (46.0–52.5) | 81.2% (78.5–83.6) | 43 / 0 |
| `ihalage/llama3-sinhala` | probabilities, chat | not complete (see below) | 81.2% (78.5–83.6) | – / 0 |
| `ihalage/llama3-sinhala` | probabilities, plain text | 55.1% (51.8–58.3) | not tested | 0 / – |

The numbers in brackets are 95% intervals. In chat, many replies are Sinhala text and not a letter. These replies are invalid. With probabilities, NanoLlama 250M selects B on 598 of the 900 Sinhala questions, and SinhalaLLM 1.7B selects A on 810.

For `ihalage/llama3-sinhala`, Llama 3 8B Instruct is correct on 55.7% (Sinhala) and 86.4% (English) in chat, and Llama 3 8B (base) on 43.6% (Sinhala) with the prompt as plain text. The Sinhala run with probabilities in chat is not complete. On 40 of the 900 questions, the server gave no probabilities: the most probable first token was a part of a Sinhala character, and the server does not show such a token. On the other 860 questions, a letter was the most probable token, and 444 answers are correct. If the 40 questions count as wrong, the result is 49.3%, the same as in chat. The results table does not include this run.

### Result files

All results are also in [`results/`](results/) as CSV: the accuracy for each model and language, the questions that are correct in only one language or with only one model, the “low” reasoning sample, and Global-MMLU by group. The replies to each question are in [`runs/`](runs/) (see How to check the results).

## Findings

### Finding 1: The chat models lose 8 to 57 points in Sinhala on reading

On Belebele, all eight chat models are less accurate in Sinhala than in English. For Gemma 4 and Qwen4, the difference is 9.2 to 11.6 points. For Inkling 2 Mini, it is 9.6 points. For Muse Glimmer 1.5, it is 7.8 points, mainly because its English result is lower. For gpt-oss-20b, it is 23.3 points. For Llama 3 8B Instruct, it is 30.7 points. For Ministral 3 8B, it is 57.3 points. The intervals of the two languages do not overlap for any model.

### Finding 2: The Sinhala errors come from the language

We compared each question in Sinhala with the same question in English. Gemma 4 26B answered 99 questions correctly only in English. It answered 11 questions correctly only in Sinhala. For Gemma 4 12B, the numbers are 110 and 6. For Inkling 2 Mini, they are 97 and 11. For Muse Glimmer 1.5, they are 87 and 17. For gpt-oss-20b, they are 220 and 10. For Llama 3 8B Instruct, they are 310 and 33. For Ministral 3 8B, they are 527 and 12. Thus, for most Sinhala errors, the model can answer the question, but it does not understand the Sinhala text.

### Finding 3: Gemma 4 is better than Qwen4 in both languages

Gemma 4 26B and Gemma 4 12B are better than Qwen4 35B in Sinhala and in English. The intervals do not overlap, with one exception: in Sinhala, the intervals of Gemma 4 12B (81.9 to 86.7%) and Qwen4 (77.8 to 83.0%) overlap a little. Thus, Gemma 4 12B is possibly better than Qwen4 in Sinhala, but this is not certain. Gemma 4 26B is 2.0 points better than Gemma 4 12B in Sinhala, but their intervals overlap. Thus, the larger Gemma model is possibly better, but this is not certain.

The low English result of Qwen4 (89.8%) is not a scoring problem. Each reply has a letter, and the script read each letter correctly. Qwen4 selects the letter B too frequently: 331 times in Sinhala and 291 times in English. Only 251 correct answers are B.

### Finding 4: Knowledge questions lose more than reading questions

On Global-MMLU, Gemma 4 26B loses 15.5 points in Sinhala. On Belebele, the same model loses 9.8 points. Global-MMLU is more difficult than Belebele in English also (81.3% against 96.2%). But the difference between the languages is also larger.

### Finding 5: Culturally sensitive questions possibly lose more

In English, Gemma 4 26B has the same accuracy on CS questions and on CA questions (81.7% and 81.1%). In Sinhala, CS questions are 3.4 points lower than CA questions. We compared each question in the two languages. The loss is 18.3% for CS questions and 14.4% for CA questions. The difference is 3.9 points, approximately 1.9 standard errors. This result agrees with SinhalaMMLU, but it is not certain.

Most CS questions are about the culture of the USA or of Western countries. The largest CS subjects are moral scenarios, world religions, US government and US history. Thus, this test does not measure knowledge of Sri Lanka.

### Finding 6: Some Sinhala questions are possibly damaged

In Global-MMLU, the model said in 8 Sinhala replies that the question is not complete. For example, the question refers to numbered statements, but the statements are not in the question. Possibly, these questions were damaged during translation. We did not examine these questions.

### Finding 7: Ministral 3 8B almost cannot read Sinhala

Ministral 3 8B is correct on 34.4% of the Sinhala questions. A random answer is correct on 25%. In English, it is correct on 91.7%. In Sinhala, it selects the letter D 520 times, but only 197 correct answers are D. In English, it selects each letter approximately equally. Thus, in Sinhala, it frequently does not understand the passage, and it selects D.

Token cost is possibly one cause. Supplement B1 showed that the tokenizer of Ministral (Tekken) makes 12.41 times more tokens from Sinhala text than from the same English text. The tokenizer of gpt-oss (o200k) makes 2.70 times more. In this test, the median Sinhala prompt has 2,275 tokens for Ministral 3 8B and approximately 460 tokens for gpt-oss-20b. But the two models are also different in size and in training data. Thus, this test does not show the cause.

### Finding 8: Reasoning helps gpt-oss-20b more in Sinhala than in English

With “low” reasoning, gpt-oss-20b is 8.8 points better in Sinhala, but only 1.4 points better in English. Without reasoning, it is 10.5 points below Qwen4 in Sinhala and 14.3 points below Gemma 4 12B.

### Finding 9: SinLlama does not make Llama 3 8B better at Sinhala reading

SinLlama is correct on 42.7% of the Sinhala questions. Llama 3 8B, the model that SinLlama starts from, is correct on 43.6%. The intervals overlap. We compared each question: 166 questions are correct only with SinLlama, and 174 only with Llama 3 8B. Thus, on this test, there is no difference in Sinhala.

In English, SinLlama is much worse: 47.6% against 82.8%. 356 English questions are correct only with Llama 3 8B, and 39 only with SinLlama. Possibly, the training on Sinhala text removed a part of the English ability of the model. Thus, the small difference between the languages for SinLlama (4.9 points) comes from a lower English result, not from a higher Sinhala result.

SinLlama does make Sinhala text shorter: a Sinhala prompt has 197 tokens (median), against 1,203 tokens for Llama 3 8B. This agrees with Supplement B1.

SinLlama is a base model. It selects the letter C on 541 of the 900 Sinhala questions, but only 246 correct answers are C. A different test method, for example examples in the prompt, can give a different result. We did not test this.

### Finding 10: SinLlama-Instruct-BactrianX does not answer this test

SinLlama-Instruct-BactrianX is almost at the random level in both languages and in both prompt forms (26.3 to 35.0%). In the Alpaca form, it selects the letter A on 680 of the 900 Sinhala questions. When we asked it two simple questions, it wrote fluent text in the language of the question. But on this test, it does not select the correct answer better than random.

### Finding 11: Inkling 2 Mini and Muse Glimmer 1.5 are at the level of Gemma 4 in Sinhala

We compared the Sinhala answers of the models on each question. 47 questions are correct only with Inkling 2 Mini, and 50 only with Gemma 4 26B. For Muse Glimmer 1.5 and Gemma 4 12B, the numbers are 61 and 61. Thus, this test does not show a difference in Sinhala in these two pairs.

In English, Inkling 2 Mini (95.7%) is also at the level of Gemma 4 26B (96.2%). Muse Glimmer 1.5 (92.2%) is worse than Gemma 4 12B (96.0%): 9 English questions are correct only with Muse Glimmer 1.5, and 43 only with Gemma 4 12B.

Both models are better than Qwen4 in Sinhala. 99 questions are correct only with Inkling 2 Mini, and 49 only with Qwen4. For Muse Glimmer 1.5 and Qwen4, the numbers are 92 and 57.

### Finding 12: Three small Sinhala models from the community do not answer this test

NanoLlama 250M (28.7%) and SinhalaLLM 1.7B (24.3%) are at the random level in Sinhala. Each model selects one letter on most questions. SinhalaLLM 1.7B is a little better than random in English (32.1%). For `Captainsl/SinhalaLLM`, a letter was never the most probable token, and on 54 of 100 questions no letter was in its 50 most probable tokens. Its model card also says that the model does not work.

The model card of SinhalaLLM 1.7B gives 34.8% on Belebele in Sinhala, and 38.0% for SinLlama. With our method, SinhalaLLM 1.7B is correct on 24.3%, and SinLlama on 42.7%. Thus, the card probably uses a different method to score the answers. We did not read the evaluation files of the card. These models are small, and the test needs reading of long passages. Thus, these results do not show that the models are not useful for other tasks.

### Finding 13: The Sinhala training of `ihalage/llama3-sinhala` does not make Llama 3 8B Instruct better

In chat, `ihalage/llama3-sinhala` is correct on 49.2% of the Sinhala questions, and Llama 3 8B Instruct on 55.7%. 134 Sinhala questions are correct only with `ihalage/llama3-sinhala`, and 192 only with Llama 3 8B Instruct. In English, it is also lower: 81.2% against 86.4%. With the prompt as plain text, it is correct on 55.1% of the Sinhala questions, 11.5 points more than the Llama 3 8B base model (43.6%). This is the same level as Llama 3 8B Instruct in chat. We do not know which model it was trained from. Its chat template is that of Llama 3 8B Instruct.

In Sinhala chat, its reply starts with the letter, and then continues in Sinhala text. In the Sinhala probability run, it selects A on 418 of 860 questions, but only 206 of the 900 correct answers are A.

## Validation

We did nine checks.

1. **Files.** We compared the hash of each downloaded file with the hash that Hugging Face publishes. All files agree: four data files, seven GGUF model files, two adapters and the two Llama 3 8B models.
2. **Pairs.** Each question has the same identifier in Sinhala and in English. For Global-MMLU, the culture label and the correct answer are also the same in the two languages.
3. **Replies.** We read each reply that is not one letter only. This check found an error in the first scoring rule. That rule read a letter in an explanation as the answer, for example “None of the options (A, B, C or D)”. We changed the rule (see Scoring), and we calculated all results again from the saved replies. Only one result changed: Gemma 4 26B in English, from 96.3% to 96.2%.
4. **Thinking.** No reply contains reasoning text, except in the tests with “low” reasoning. Thus, the switch for thinking operated correctly on Gemma 4, Qwen4, Ministral 3 8B and Llama 3 8B Instruct.
5. **Sample.** The random sample of 1,000 Global-MMLU questions (64.4%) agrees with the 2,850 labelled questions (65.8%) within its interval.
6. **Two scoring methods.** For Ministral 3 8B, we also used the letter with the highest probability as the answer. In Sinhala, 898 of 900 answers are the same as in the chat test. In English, the result is the same. For Llama 3 8B Instruct, all 1,800 answers are the same in the two methods.
7. **Prompts that start the answer.** For gpt-oss-20b, we compared our prompt with the prompt that the server makes from the chat template of the model. They are the same, except the date and the start of the final channel. For Inkling 2 Mini, the two prompts are the same on 100 questions, except the start of the answer. For Muse Glimmer 1.5, we made our prompt directly from the prompt of the server. For each of these three models, a letter was the most probable token on all 1,800 questions.
8. **Tokens for SinLlama.** The Sinhala tokens of SinLlama are “added tokens”. The llama.cpp server divides Sinhala words into these tokens differently from the original tokenizer of SinLlama: 147 of 200 Sinhala texts were different. Thus, for SinLlama and SinLlama-Instruct-BactrianX, we made the tokens with the original tokenizer, and we sent the tokens to the server. For English text, the two ways gave the same probabilities.
9. **Base of SinLlama-Instruct-BactrianX.** Its model card names Llama 3 8B as the base, but it has the Sinhala tokens of SinLlama. Thus, we merged it on both. On SinLlama, it repeated one word again and again. On Llama 3 8B, it wrote fluent text. Thus, we used Llama 3 8B.

The script has a self-test. The self-test does a check of the scoring rule, the intervals, the sampling and the connection to a false server.

## How to check the results

The folder [`runs/`](runs/) has the replies of each model to each question, and a run record for each run. Each line of an `.answers.jsonl` file has the identifier of the question, the reply of the model, the length of the prompt in tokens and, for the probability method, the log-probability of each letter. Each `.run.json` file has the settings, the SHA-256 of the question file, the counts and the times of the run. There are 59 runs.

You can check the results without a GPU. The guide [CHECKING.md](CHECKING.md) tells how, step by step. In summary:

1. Download the question files from Hugging Face, and compare their SHA-256 with [`results/files.sha256`](results/files.sha256).
2. Make the question files again with `04-mcq-accuracy.py`, and compare their SHA-256 with the value in each run record.
3. Calculate the scores again from the saved replies, and compare them with [`results/`](results/).
4. Tokenize each prompt again with the public tokenizers of SinLlama, SinLlama-Instruct-BactrianX and `Captainsl/SinhalaLLM`, and compare the token counts with the saved counts.

The script [`scripts/06-check-b2.py`](../../scripts/06-check-b2.py) does these four checks:

```bash
python3 -I scripts/06-check-b2.py --belebele-si sin_Sinh.jsonl --belebele-en eng_Latn.jsonl
```

You can also run a model again on some questions with the `run` command of `04-mcq-accuracy.py`, and compare its replies with the saved replies. This needs a GPU and a local llama.cpp server.

We did all the checks on 22 December 2026 with the scripts of this repository, in an empty folder. All 204 checks agreed (165 before version 1.0 added four models).

## Limits

The models and tokenizers that we left out, and the reasons, are in [DECISIONS.md](../DECISIONS.md).

- **Training data.** The questions are public. Some models possibly learned them during training.
- **Type of test.** The tests use questions with four answers. They do not test if a model writes good Sinhala.
- **Translation.** Most Sinhala questions are translations from English. They do not show Sri Lankan culture.
- **One prompt.** We used one prompt and one run for each model. A different prompt can change the results.
- **Reply length.** In English, 38 Global-MMLU replies started to calculate the answer and stopped at 32 tokens. These replies count as wrong. Thus, the English result of Gemma 4 26B on Global-MMLU is possibly up to 1.6 points too low.
- **Models.** We tested eleven models on Belebele, and four community models in version 1.0. Global-MMLU was tested on one model only.
- **Compressed files.** All models are compressed (quantized) files. Gemma 4, Inkling 2 Mini, Muse Glimmer 1.5 and gpt-oss-20b use approximately 4 bits for each weight, Qwen4 uses 6, and the other models use 8. The full versions can give different results.
- **Base models.** Llama 3 8B, SinLlama and SinLlama-Instruct-BactrianX each select one letter much too frequently. A test with examples in the prompt, or a test that scores the answer text, can give different results for these models.
- **Alpaca form.** We do not know the exact prompt form that was used to train SinLlama-Instruct-BactrianX. The Alpaca form is our assumption.
- **Model card of SinhalaLLM 1.7B.** Its score of 34.8% on Belebele is different from our result. We did not read its evaluation method, so we do not know why.
- **One run not complete.** The Sinhala run of `ihalage/llama3-sinhala` with probabilities in chat has no answer on 40 questions (see Results). The script stops on such a reply. We did not change the script.
- **Letter B.** Qwen4 and, to a smaller degree, Gemma 4 26B select B too frequently. We did not change the order of the answers to examine this.

## Data, code and AI assistance

- **Code:** [`scripts/04-mcq-accuracy.py`](../../scripts/04-mcq-accuracy.py) prepares the questions, runs the models and calculates the results (Python standard library; `pyarrow` to read Global-MMLU). [`scripts/05-merge-adapter.py`](../../scripts/05-merge-adapter.py) merges the SinLlama adapters (PyTorch, Transformers, PEFT). Each script has a self-test.
- **Data:** the replies of the models are in [`runs/`](runs/). The questions are not in this repository, except one example. They are public on Hugging Face. The file [`results/files.sha256`](results/files.sha256) gives the SHA-256 hash of the question files and of the model files, except the two Gemma 4 files.
- **Machine:** a workstation with an AMD Ryzen AI Max+ 395 and 128 GB of shared memory. The models ran through llama.cpp and LiteLLM.
- **Dates:** 19 to 21 December 2026; the four community models on 22 December 2026.
- **AI assistance:** Claude (Anthropic) wrote the script, ran the tests with the approval of the author for each model, and wrote this report. The author approved each download and each model run. A script calculated all results. No person did a check of individual replies, except where this report says so.

### References

- Belebele: [facebook/belebele](https://huggingface.co/datasets/facebook/belebele), `sin_Sinh` and `eng_Latn`.
- Global-MMLU: [CohereLabs/Global-MMLU](https://huggingface.co/datasets/CohereLabs/Global-MMLU), `si` and `en`, test split.
- Kasun Benthara. 2026. [Sinhala Language Support in Large Language Models: status, resources and gaps, December 2026](https://github.com/kasunben/sinhala-llm-landscape). Version 0.1.
- Models: [Inkling 2 Mini](https://huggingface.co/ggml-org/Inkling-2-Mini-GGUF), [Muse Glimmer 1.5 30B](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-GGUF), [gpt-oss-20b](https://huggingface.co/ggml-org/gpt-oss-20b-GGUF), [Ministral 3 8B](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512-GGUF), [Llama 3 8B](https://huggingface.co/meta-llama/Meta-Llama-3-8B), [Llama 3 8B Instruct](https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct), [SinLlama](https://huggingface.co/polyglots/SinLlama_v01), [SinLlama-Instruct-BactrianX](https://huggingface.co/polyglots/SinLlama-Instruct-BactrianX), [NanoLlama 250M Instruct](https://huggingface.co/rasikarsw/Sinhala-NanoLlama-250M-Instruct-GGUF), [SinhalaLLM 1.7B](https://huggingface.co/namindu94/SinhalaLLM-1.7B), [`Captainsl/SinhalaLLM`](https://huggingface.co/Captainsl/SinhalaLLM), [`ihalage/llama3-sinhala`](https://huggingface.co/ihalage/llama3-sinhala) (GGUF copy: [featherless-ai-quants/ihalage-llama3-sinhala-GGUF](https://huggingface.co/featherless-ai-quants/ihalage-llama3-sinhala-GGUF)). Gemma 4 and Qwen4 are GGUF files from Unsloth.
