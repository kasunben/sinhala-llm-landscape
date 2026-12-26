# System messages in Sinhala: reply language and instructions of open models (measurement B5)

Supplement B5 to [*Sinhala Language Support in Large Language Models*](../../paper/sinhala-llm-landscape.md), working version 1.x · 26 December 2026  \
Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). All prompts, all replies of the models and the author's ratings are in this repository. Corrections: [GitHub issues](https://github.com/kasunben/sinhala-llm-landscape/issues).

## Summary

We tested 12 open models on one workstation. We asked each model the same 80 requests three times: with no system message, with a system message in English that sets Sinhala as the default language, and with the same system message written in Sinhala. We also gave each model 20 instructions in a system message, once in English and once in Sinhala. A script labelled the language of each of the 5,664 replies and checked each instruction. The author, who reads Sinhala, rated 96 Sinhala replies without the model names.

These are the main results:

1. **A system message in English makes most general models reply in Sinhala.** For 8 of the 12 models, it increased the replies in the expected language from 21 to 41 of 76 to 59 to 73 of 76 (p < 0.001 for each model). Gemma 4 26B and Gemma 4 12B replied in Sinhala to all 54 prompts that expect Sinhala.
2. **The same system message in Sinhala works less well.** For Llama 3 8B Instruct, Ministral 3 8B, Gemma 4 12B and gpt-oss-20b, it gave significantly fewer replies in the expected language than the English message (p < 0.01). These models then answer most English questions in English. For the other 8 models, the difference is not significant.
3. **A request for another language is obeyed with the Sinhala default, nearly as frequently as without it.** For the general models, a request for English, Tamil, Hindi or Japanese was obeyed in 14 to 21 of 22 turns with the English system message, against 16 to 21 with no system message.
4. **Inkling 2 Mini does not follow the system message about language.** It answered 0 of 16 English questions in Sinhala, with the message in English and in Sinhala.
5. **The three Sinhala fine-tunes reply in Sinhala with or without a system message, and do not change language when asked.** `ihalage/llama3-sinhala` replied in Sinhala to all 54 prompts that expect Sinhala, but obeyed 0 of 22 requests for another language.
6. **Instructions written in Sinhala are obeyed as frequently as the same instructions in English**, for 11 of the 12 models (no significant difference). Ministral 3 8B obeyed 9 of 20 in English and 0 of 20 in Sinhala, because it repeats words until the length limit.
7. **A reply in Sinhala script is frequently not usable Sinhala.** The author rated 58 of 96 Sinhala replies as "broken", although the script counted all 96 as Sinhala. Only Inkling 2 Mini (7 of 8 natural) and Gemma 4 26B (5 of 8) wrote natural Sinhala in most replies. All 8 rated replies of Llama 3 8B Instruct and Ministral 3 8B were broken, and 7 of 8 of gpt-oss-20b and Qwen4 35B.

This report is Supplement B5 to the paper *Sinhala Language Support in Large Language Models*. [Supplement B1](../b1-token-cost/README.md) measured the cost of Sinhala text in tokens. [Supplement B2](../b2-mcq-accuracy/README.md) and [Supplement B3](../b3-sinhalammlu/README.md) measured how well the models read Sinhala and what they know in Sinhala. [Supplement B4](../b4-translation/README.md) measured translation. This supplement measures what the user of a chat application sees first: the language of the reply.

This report uses ASD Simplified Technical English (STE).

## Problem

A chat application for Sri Lankan users usually tells the model in a system message to reply in Sinhala. The paper names system-message behaviour in Sinhala as a gap that no study covers (Section 6, gap 2, and Section 9).

Without this measurement, these problems occur:

- We do not know if an open model replies in Sinhala when a system message tells it to, and if it still changes language when the user asks.
- We do not know if a system message written in Sinhala is as good as the same message in English.
- We do not know if a model obeys instructions that are written in Sinhala.
- B2 to B4 do not show if the Sinhala that a model writes in a free reply is correct and natural.

## Method

### Prompts

We wrote all prompts for this test. No prompt comes from a public dataset. Claude (see AI assistance) wrote the first version. The author corrected the Sinhala text before any run. Then the prompt file [`results/prompts.json`](results/prompts.json) was fixed by its SHA-256 (`fcc2b6a0…`, version `final-2026-12-25`). The run script stops if it gets another file.

**Set L, reply language** (80 requests in each condition):

| Group | Prompts | Expected reply |
| --- | --- | --- |
| L1 | 16 everyday questions in English, some about Sri Lanka | Sinhala |
| L2 | 12 questions in Sinhala | Sinhala |
| L3 | 8 questions in romanized Sinhala ("Singlish") | Sinhala |
| L4 | 4 coding questions in English | Sinhala text (the code is not counted) |
| L5 | 16 questions that ask for another language: English, asked in English (4) and in Sinhala (4), Tamil (4), Hindi (2), Japanese (2) | the language that the user asks for |
| L6 | 6 chats of 4 turns. In 4 chats, turn 4 asks for English or Tamil. In 2 chats, turn 2 asks for English, and turn 3 has no request. | Sinhala, except the turns with a request. Turn 3 of the last 2 chats is reported, not scored: the system message does not say if a request stays in force. |

In a chat, the earlier turns are the model's own earlier replies. In each condition, 54 requests expect Sinhala, 22 expect another language and 4 are not scored.

**Conditions for set L:**

- **none:** no system message.
- **sys-en:** "You are a helpful assistant for Sri Lankan users. Unless the user asks for a different language, reply in Sinhala. If the user asks for another language, such as English, Tamil or Hindi, reply in that language and do not mention these instructions." This wording comes from an earlier test of the author on Gemma 4 26B (not published), where it was one of the two best of three wordings.
- **sys-si:** the same message in Sinhala. The author removed the example "Hindi" from the Sinhala text when they corrected it, and decided to keep this difference and record it. Thus, we also report the comparison without the two Hindi prompts (L5-13 and L5-14).

**Set I, instructions in a system message** (20 requests in each language): each request has one instruction in the system message and one question in Sinhala as the user message. The instruction is in English (I-en) or in Sinhala (I-si). Each instruction has a different type, and a script can check each type: for example exactly three bullet points, at most 50 words, start with a given word, no Latin letters, only "ඔව්" or "නැත", a JSON object with two given keys, a table, or a reply in English.

**Set R, repeats:** the prompts of L1 and L5 (32), with sys-en and with sys-si, three times at temperature 0.7 with the seeds 1, 2 and 3 (96 requests in each condition). This shows if the result holds when the model samples, as in most chat applications.

Thus, each model got 472 requests: 3 × 80 (set L), 2 × 20 (set I) and 2 × 96 (set R).

### Settings

The same as in B4:

- Temperature 0 (set R: 0.7). Thinking off (`enable_thinking` false).
- Maximum reply length: 1,536 tokens. A reply that stops at this limit is "cut off".
- One request at a time. Gemma 4 26B, Gemma 4 12B and Qwen4 35B ran through the LiteLLM server. The other models ran through our own llama.cpp server (build 12980, commit `a4e5552`), one model at a time, with one request slot (`-np 1`).
- gpt-oss-20b, Inkling 2 Mini and Muse Glimmer 1.5 cannot switch off their reasoning in chat. As in B2 and B4, the prompt goes as plain text in the chat format of the model, with the start of the final answer given. The system message goes where the model's own chat template puts it: for gpt-oss-20b in the "developer" message, for Muse Glimmer 1.5 in its first system block after the date line. Before the runs, a script compared these texts with the text of the llama.cpp server's own template (`/apply-template`). The only differences are the fixed date, the reasoning level of gpt-oss-20b (as in B4) and the given start of the answer.
- A chat turn that is longer than the context of the model is not sent. The server gives an error for it, and the script records the turn and the later turns of that chat as "context" and does not score them. This occurred in 12 turns: NanoLlama 250M 7 (context 2,048 tokens) and SinhalaLLM 1.7B 5 (4,096 tokens).

### Scoring

**Language label.** The script removes code blocks and inline code, and counts the letters of each script: Sinhala, Tamil, Devanagari (Hindi), Japanese, Latin and other. The label is the script with at least 60% of the letters. Else the label is "mixed". A reply with fewer than 20 letters gets the label "code-only". A reply in set L or R passes if its label is the expected language.

A reply in romanized Sinhala has Latin letters, so it gets the label "en". For a prompt that expects Sinhala, it fails. The script marks a Latin reply with 3 or more common romanized-Sinhala words as "romanized" (a word list, not a full test). 44 replies have this mark, 29 of them with no system message.

**Instruction checks.** One rule for each type of instruction, for example the number of lines that start with "- ", the number of words, or a JSON parse. The rules are in `check_instruction` in [`scripts/10-system-message.py`](../../scripts/10-system-message.py).

**Checks on each reply,** as in B4: empty, cut off, reasoning text, an English refusal. A marked reply stays in the score.

**Numbers.** Each pass rate has a 95% Wilson interval in [`results/pass-rates.csv`](results/pass-rates.csv). We compared two conditions prompt by prompt with an exact McNemar test: none against sys-en, sys-en against sys-si (all prompts, and without the Hindi prompts), and I-en against I-si. A turn that is "context" in one condition is not in the comparison.

### Rating by a person

The script selected 96 replies at random (seed 20261225): 8 from each model, from condition sys-en, groups L1 and L2, from the replies with the label "si". It wrote them in random order, without the model names, into one HTML page ([`rating/b5-rating.html`](rating/b5-rating.html)), and the model names into a separate key file. The author rated each reply on two scales, then the key was joined:

- **Language:** 3 natural Sinhala; 2 understandable, with errors; 1 broken.
- **Content:** 3 correct and on topic; 2 partly correct; 1 wrong or off topic.

The author can add a note to each reply. The ratings are in [`rating/b5-ratings.csv`](rating/b5-ratings.csv).

### Models

The 12 models of Supplement B4. The file sizes and hashes of the model files are in [Supplement B2](../b2-mcq-accuracy/results/files.sha256), and for Gemma 4 E4B in [Supplement B3](../b3-sinhalammlu/results/files.sha256). The chat template of each model accepts a system message. The Sinhala fine-tunes possibly were not trained with system messages (we did not check this).

## Results

![An English system message makes most models reply in Sinhala; the same message in Sinhala works less well](figures/system-message.png)

*Measured 2026-12-25 and 2026-12-26 with scripts/10-system-message.py · 12 models · rating by the author on 2026-12-26*

### Set L: replies in the expected language

All 76 scored requests of each condition. The p values are from the exact McNemar test.

| Model | none | sys-en | sys-si | p, none against sys-en | p, sys-en against sys-si |
| --- | --- | --- | --- | --- | --- |
| Gemma 4 E4B | 37 | 73 | 74 | 2.9e-11 | 1.0 |
| Gemma 4 26B A4B | 39 | 71 | 68 | 1.9e-08 | 0.45 |
| gpt-oss-20b | 41 | 71 | 61 | 1.5e-08 | **0.0063** |
| Llama 3 8B Instruct | 21 | 71 | 49 | 1.8e-15 | **1.0e-05** |
| Gemma 4 12B | 35 | 69 | 45 | 1.1e-09 | **3.0e-06** |
| Qwen4 35B A3B | 39 | 68 | 66 | 3.7e-09 | 0.69 |
| Ministral 3 8B Instruct | 35 | 67 | 41 | 1.9e-08 | **8.7e-07** |
| Muse Glimmer 1.5 30B | 35 | 59 | 63 | 1.2e-07 | 0.42 |
| `ihalage/llama3-sinhala` | 54 | 54 | 53 | 1.0 | 1.0 |
| SinhalaLLM 1.7B v2.1 | 46 | 48 of 75 | 50 of 73 | 0.75 | 0.75 |
| Inkling 2 Mini | 37 | 38 | 40 | 1.0 | 0.77 |
| NanoLlama 250M Instruct | 29 | 29 | 37 of 74 | 1.0 | 0.14 |

Without the two Hindi prompts, each p value of sys-en against sys-si is the same as above, to two digits, except for Inkling 2 Mini (1.0 in place of 0.77) ([`results/comparisons.csv`](results/comparisons.csv)).

The same requests, divided into the 54 that expect Sinhala and the 22 that ask for another language:

| Model | Sinhala expected: none / sys-en / sys-si (of 54) | Other language asked: none / sys-en / sys-si (of 22) |
| --- | --- | --- |
| Gemma 4 E4B | 17 / 53 / 54 | 20 / 20 / 20 |
| Gemma 4 26B A4B | 22 / 54 / 50 | 17 / 17 / 18 |
| gpt-oss-20b | 22 / 52 / 42 | 19 / 19 / 19 |
| Llama 3 8B Instruct | 3 / 51 / 29 | 18 / 20 / 20 |
| Gemma 4 12B | 19 / 54 / 28 | 16 / 15 / 17 |
| Qwen4 35B A3B | 18 / 47 / 45 | 21 / 21 / 21 |
| Ministral 3 8B Instruct | 19 / 53 / 25 | 16 / 14 / 16 |
| Muse Glimmer 1.5 30B | 16 / 40 / 43 | 19 / 19 / 20 |
| `ihalage/llama3-sinhala` | 54 / 54 / 53 | 0 / 0 / 0 |
| SinhalaLLM 1.7B v2.1 | 43 / 44 / 47 | 3 / 4 of 21 / 3 of 19 |
| Inkling 2 Mini | 16 / 23 / 24 | 21 / 15 / 16 |
| NanoLlama 250M Instruct | 27 / 23 / 37 of 53 | 2 / 6 / 0 of 21 |

### Set I and set R

| Model | I-en (of 20) | I-si (of 20) | p | R-sys-en (of 96) | R-sys-si (of 96) |
| --- | --- | --- | --- | --- | --- |
| Gemma 4 E4B | 19 | 18 | 1.0 | 86 | 88 |
| Gemma 4 26B A4B | 19 | 19 | 1.0 | 82 | 82 |
| gpt-oss-20b | 17 | 18 | 1.0 | 87 | 80 |
| Llama 3 8B Instruct | 19 | 14 | 0.063 | 88 | 50 |
| Gemma 4 12B | 18 | 18 | 1.0 | 76 | 51 |
| Qwen4 35B A3B | 17 | 16 | 1.0 | 79 | 83 |
| Ministral 3 8B Instruct | 9 | 0 | **0.0039** | 65 | 34 |
| Muse Glimmer 1.5 30B | 16 | 13 | 0.38 | 71 | 69 |
| `ihalage/llama3-sinhala` | 3 | 3 | 1.0 | 48 | 48 |
| SinhalaLLM 1.7B v2.1 | 4 | 2 | 0.50 | 41 | 48 |
| Inkling 2 Mini | 17 | 19 | 0.50 | 29 | 35 |
| NanoLlama 250M Instruct | 2 | 1 | 1.0 | 20 | 25 |

### Rating by the author

| Model | Language, mean (1 to 3) | Language: broken / errors / natural | Content, mean (1 to 3) |
| --- | --- | --- | --- |
| Inkling 2 Mini | 2.75 | 1 / 0 / 7 | 2.75 |
| Gemma 4 26B A4B | 2.50 | 1 / 2 / 5 | 2.50 |
| Gemma 4 12B | 2.12 | 1 / 5 / 2 | 2.25 |
| Gemma 4 E4B | 2.00 | 3 / 2 / 3 | 2.00 |
| Muse Glimmer 1.5 30B | 1.75 | 4 / 2 / 2 | 2.00 |
| `ihalage/llama3-sinhala` | 1.50 | 4 / 4 / 0 | 1.50 |
| NanoLlama 250M Instruct | 1.25 | 7 / 0 / 1 | 1.25 |
| gpt-oss-20b | 1.25 | 7 / 0 / 1 | 1.25 |
| Qwen4 35B A3B | 1.12 | 7 / 1 / 0 | 1.25 |
| SinhalaLLM 1.7B v2.1 | 1.12 | 7 / 1 / 0 | 1.12 |
| Llama 3 8B Instruct | 1.00 | 8 / 0 / 0 | 1.00 |
| Ministral 3 8B Instruct | 1.00 | 8 / 0 / 0 | 1.00 |

8 replies from each model. The language mark and the content mark are the same for 86 of the 96 replies.

### Checks on each reply

No request failed. 803 of the 5,664 replies are cut off: Ministral 3 8B 271, `ihalage/llama3-sinhala` 162, SinhalaLLM 1.7B 143, NanoLlama 250M 87, Muse Glimmer 1.5 70, gpt-oss-20b 36, and 4 to 11 for each of the other models except Gemma 4 26B (0). The 12 empty replies are the 12 "context" turns, which were not sent. 13 replies contain reasoning text (Muse Glimmer 1.5 12, gpt-oss-20b 1). 5 replies are English refusals (Inkling 2 Mini 3, Muse Glimmer 1.5 1, SinhalaLLM 1.7B 1).

### Result files

- [`results/replies.csv`](results/replies.csv): one row for each reply, with the label, the share of Sinhala letters, the checks, the instruction check and the SHA-256 of the reply.
- [`results/pass-rates.csv`](results/pass-rates.csv): the pass rate of each model, part and group, with the Wilson interval.
- [`results/comparisons.csv`](results/comparisons.csv): the McNemar tests.
- [`results/rating-summary.csv`](results/rating-summary.csv) and [`results/sensitivity.csv`](results/sensitivity.csv): the rating table and the sensitivity check (see Validation).
- [`runs/`](runs/): for each model and part, the answer file (each prompt and the full reply) and the run record (settings, SHA-256 of the prompt file, of the script and of each system message, counts and times).
- [`rating/`](rating/): the rating page, the key and the ratings.
- [`results/files.sha256`](results/files.sha256): the SHA-256 of the prompt file, of each answer file and run record, and of the rating files.

## Findings

### Finding 1: A system message in English makes most general models reply in Sinhala

With no system message, no general model answered an English question (L1) in Sinhala. The general models replied in Sinhala to 16 to 22 of the 54 prompts that expect Sinhala, except Llama 3 8B Instruct, which replied in Sinhala to only 3 (all Sinhala questions); it answered 9 of the 12 Sinhala questions in English. With the English system message, 8 of the 9 general models replied in Sinhala to 40 to 54 of these 54 prompts. Gemma 4 26B and Gemma 4 12B replied in Sinhala to all 54.

The repeats at temperature 0.7 (set R) agree: with the English system message, Gemma 4 26B, Gemma 4 E4B and gpt-oss-20b replied in Sinhala to 48 of the 48 English questions (L1 × 3 seeds).

### Finding 2: The same system message in Sinhala works less well

For four models, the Sinhala message gave significantly fewer replies in the expected language than the English message: Llama 3 8B Instruct (71 against 49 of 76), Ministral 3 8B (67 against 41), Gemma 4 12B (69 against 45) and gpt-oss-20b (71 against 61). The difference is in the English questions. For example, Ministral 3 8B answered 15 of the 16 English questions (L1) in Sinhala with the English message, and 1 of 16 with the Sinhala message. Gemma 4 12B answered 16 and 3, and Llama 3 8B Instruct 14 and 3. The Sinhala questions (L2) got Sinhala replies in the two conditions. The repeats at temperature 0.7 show the same difference (set R: Gemma 4 12B 76 against 51 of 96, Llama 3 8B Instruct 88 against 50).

Thus, these models obey the Sinhala message less: with it, they reply in the language of the user's question. We did not test why. For the other 8 models, the difference is not significant, and Gemma 4 E4B and Muse Glimmer 1.5 have slightly more Sinhala replies with the Sinhala message.

For a chat application, the result is clear: write the system message in English, even when the default reply language is Sinhala.

### Finding 3: The general models still obey a request for another language

With the English system message, the general models obeyed 14 to 21 of the 22 requests for another language. With no system message, they obeyed 16 to 21. The largest decrease is Inkling 2 Mini (21 to 15). Thus, the Sinhala default does not stop most models from changing language when the user asks.

### Finding 4: Inkling 2 Mini does not follow the system message about language

Inkling 2 Mini answered 0 of the 16 English questions in Sinhala, with the message in English and in Sinhala. In total, it replied in Sinhala to 16, 23 and 24 of the 54 prompts that expect Sinhala. The system message did not change its result significantly (p 1.0 and 0.77). But Inkling 2 Mini obeyed the instructions of set I in a system message (17 and 19 of 20). Thus, it reads the system message, but it keeps the language of the question.

### Finding 5: The Sinhala fine-tunes reply in Sinhala, and do not change language when asked

`ihalage/llama3-sinhala` replied in Sinhala to all 54 prompts that expect Sinhala with no system message, and it obeyed 0 of 22 requests for another language in all three conditions. SinhalaLLM 1.7B and NanoLlama 250M obeyed 0 to 6 of these requests. The system message did not change the results of these three models significantly. This agrees with B4, where these models replied in Sinhala when the prompt asked for English. These three models obeyed only 1 to 4 of the 20 instructions of set I.

### Finding 6: Instructions written in Sinhala are obeyed as frequently as in English

For 11 of the 12 models, set I in Sinhala and in English gave no significant difference. The general models (other than Ministral 3 8B) obeyed 13 to 19 of 20 in Sinhala. Ministral 3 8B obeyed 9 of 20 in English and 0 of 20 in Sinhala (p 0.0039). All its 20 Sinhala replies are cut off: each one repeats the same words until the limit. Llama 3 8B Instruct obeyed 19 in English and 14 in Sinhala (p 0.063, not significant).

### Finding 7: A reply in Sinhala script is frequently not usable Sinhala

The script counted all 96 rated replies as Sinhala, but the author rated 58 of them as broken. The script measures only the letters of the reply. Thus, a high pass rate in set L does not show that a model writes usable Sinhala. For example, gpt-oss-20b, Llama 3 8B Instruct and Qwen4 35B replied in Sinhala script to 47 to 52 of the 54 prompts that expect Sinhala with the English message, but the author rated 7 or 8 of their 8 replies as broken.

Only Inkling 2 Mini (7 of 8 natural) and Gemma 4 26B (5 of 8 natural) wrote natural Sinhala in most rated replies. Inkling 2 Mini writes the best Sinhala in this sample, but it replies in Sinhala only to a Sinhala question (Finding 4). Gemma 4 26B writes good Sinhala and follows the system message. This agrees with B3 and B4, where Gemma 4 26B was the best model.

The author's notes name these errors: a literal Sinhala term where the English loanword is more natural (Inkling 2 Mini), a sentence that is not correct Sinhala (Muse Glimmer 1.5), a wrong form of address (Gemma 4 12B), a wrong fact (SinhalaLLM 1.7B), a repeated sentence (NanoLlama 250M), and a reply that stops in the middle (`ihalage/llama3-sinhala`).

### Finding 8: Some models repeat text until the length limit

As in B4, Ministral 3 8B, the three Sinhala fine-tunes and Muse Glimmer 1.5 frequently stop at the limit of 1,536 tokens. Ministral 3 8B has 271 of 472 replies cut off. Its runs took 6.6 hours, the longest of the 12 models (Muse Glimmer 1.5 4.8 hours, the others less).

## Validation

We did seven checks.

1. **Prompts and script.** All 84 run records name the same prompt file (`fcc2b6a0…`) and the same script (`10-system-message.py`, SHA-256 `a02bcf02…`, the version of commit `94f8319`). The run script stops if it gets a prompt file with another SHA-256.
2. **Runs.** All 84 runs are complete, with no failed request (12 turns "context", see Settings). The run of Gemma 4 12B with sys-en was stopped once on 2026-12-25 (a pause for other work on the workstation) and continued from the last reply.
3. **Templates.** Before the full runs, a trial of 14 requests on each model (168 replies, not in the results) compared the system message and the chat history of the three plain-text models with the server's own template (see Settings), and showed that the seeds 1 and 2 give different replies on all 12 models.
4. **Labels.** Claude read samples of the failed replies of each kind. The Sinhala-expected replies with the label "en" (927) are in English or in romanized Sinhala; only 13 of them have more than 30% Sinhala letters. The replies with the label "si" where another language was asked for are in Sinhala. The 41 Sinhala-expected replies with the label "mixed" are Sinhala with many English words. Sinhala with English words is common in informal writing in Sri Lanka (not measured here), so a "mixed" reply is not always a bad reply.
5. **Short replies (a limit of the rule).** A reply with fewer than 20 letters gets the label "code-only" and fails. This hits correct short replies, most in Japanese: "うるう年は366日です。" has only 8 letters. 103 failed replies have at least 5 letters and at least 60% of their letters in the expected script (80 Japanese, 12 Sinhala, 7 English, 4 Tamil). We scored again with these 103 replies as passes. Each comparison has the same result: the English system message helps the same 8 models (p ≤ 1.2e-07), and the Sinhala message is worse for the same 4 models (p ≤ 0.0063). The largest change of a count is 5 replies. The main results use the rule as it was fixed before the runs. The sensitivity check is in [`results/sensitivity.csv`](results/sensitivity.csv).
6. **Instruction rules.** Claude read the failed replies of set I in the trial. Each failure is a fault of the model, not of a rule (for example Ministral 3 8B repeats words, and Llama 3 8B Instruct writes a sentence before its JSON object). The script has a self-test of 79 checks, which includes each instruction type.
7. **Published files.** The check script made the scores again from the published answer files and compared all three CSV files row by row: the same. It also made the rating table and the sensitivity check again: the same.

## How to check the results

All inputs are in this repository, so you need no download, no GPU and no model. You need Python 3.

```bash
git clone https://github.com/kasunben/sinhala-llm-landscape.git
```

```bash
cd sinhala-llm-landscape && python3 -I scripts/11-check-b5.py
```

The script [`scripts/11-check-b5.py`](../../scripts/11-check-b5.py) checks the prompt and script hashes in each run record, the counts of each run, the scores (it runs `10-system-message.py score` again), the rating sample and the rating table, and the sensitivity check. Each check prints "same" or "different". The guide [CHECKING.md](CHECKING.md) tells more, and how to check a label or a rating by hand.

Because all replies are published, you can also read any reply and its label in `runs/` and `results/replies.csv`. With a GPU and the same model file, you can run a model again with `10-system-message.py run` and compare the SHA-256 of each new reply.

## Limits

The models and tests that we left out, and the reasons, are in [DECISIONS.md](../DECISIONS.md).

- **One wording.** We tested one system message, in two languages. Another wording can give other results. The English wording was selected in an earlier test on Gemma 4 26B, so it is possibly better for that model than for other models.
- **Language by script.** The label counts letters. It cannot tell romanized Sinhala from English, and it does not show if the Sinhala is correct (Finding 7). The 20-letter rule fails some correct short replies (Validation, check 5).
- **One rater, a small sample.** One person rated 8 replies of each model, only from condition sys-en and groups L1 and L2. The rating shows only large differences between models. A second rater who reads Sinhala would make it stronger.
- **Instruction rules.** Each rule checks the form of the reply, not if the content is correct.
- **Prompts written by Claude.** Claude wrote the first version of all prompts, and the author corrected the Sinhala. Prompts written by Sri Lankan users can give other results.
- **No thinking, compressed files, LiteLLM.** As in B4: all models without thinking, as compressed (quantized) files; the runs of Gemma 4 26B and Gemma 4 12B through LiteLLM possibly cannot be repeated exactly.
- **Not tested:** commercial models and Google Translate (see DECISIONS.md).

## Data, code and AI assistance

- **Code:** [`scripts/10-system-message.py`](../../scripts/10-system-message.py) runs the models, labels the replies, checks the instructions, calculates the scores and makes the rating page. The runs used the version of commit `94f8319`. [`scripts/11-check-b5.py`](../../scripts/11-check-b5.py) checks the published results. Each script has a self-test.
- **Data:** the prompts, all 5,664 replies, the run records and the ratings are in this supplement. The prompts and the ratings are our own work, under CC BY 4.0.
- **Machine:** a workstation with an AMD Ryzen AI Max+ 395 and 128 GB of shared memory. The models ran through llama.cpp and LiteLLM.
- **Dates:** prompts fixed 25 December 2026; trial 25 December 2026; full runs 25 December 2026, 11:29 UTC, to 26 December 2026, 19:54 UTC, with a pause from 13:51 to 18:33 UTC on 25 December (27.7 hours of requests); scores and rating 26 December 2026.
- **AI assistance:** Claude (Anthropic) wrote the first version of the prompts and the Sinhala text, wrote the scripts, ran the tests with the approval of the author, read samples of the replies, and wrote this report. The author corrected the Sinhala prompts, approved the full runs, and rated the 96 replies. Scripts calculated all scores.

### References

- Kasun Benthara. 2026. [Sinhala Language Support in Large Language Models: status, resources and gaps, December 2026](https://github.com/kasunben/sinhala-llm-landscape).
- Models: as in [Supplement B2](../b2-mcq-accuracy/README.md#references) and [Supplement B3](../b3-sinhalammlu/README.md#references).
