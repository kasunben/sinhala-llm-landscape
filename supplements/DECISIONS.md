# Decisions: what the supplements include and leave out

This file records each decision to leave out a model, a tokenizer, a test or a figure item, or to test it in a different way. Each entry gives the reason. Thus, a reader can see why a model is not in a result, and can ask us to test it.

The newest entries are at the top.

If you think that a decision is wrong, or that we did not consider a model, please open a [GitHub issue](https://github.com/kasunben/sinhala-llm-landscape/issues).

| Date | Supplement | Item | Decision | Reason |
| --- | --- | --- | --- | --- |
| 2026-12-26 | B5 | Short correct replies that fail by the 20-letter rule (103, most in Japanese) | Main scores with the rule as fixed before the runs; a sensitivity check with these replies as passes | The rule was fixed before the runs. With these replies as passes, each comparison has the same result (`results/sensitivity.csv`). |
| 2026-12-26 | B5 | Rating of replies from other conditions and groups | Not done; 96 replies from sys-en, L1 and L2 only | The plan fixed this sample before the runs. One rater, about 1.5 to 2 hours. |
| 2026-12-25 | B5 | "Hindi" as an example language in the Sinhala system message | Removed in the Sinhala message, kept in the English message | The author removed it when correcting the Sinhala and decided to keep and record the difference. The comparison is also reported without the two Hindi prompts. |
| 2026-12-25 | B5 | Google Translate and commercial models | Not tested | Google Translate has no system message, and it needs a paid API key or the web page. B5 tests open models that run on the workstation. |
| 2026-12-25 | B5 | Other wordings of the system message | Not tested; one wording, in English and in Sinhala | The English wording was one of the two best of three wordings in an earlier test on Gemma 4 26B. More wordings would multiply the run time (27.7 hours for one wording). |
| 2026-12-25 | B5 | The base models and the models left out of B4 | Not tested; the 12 models of B4 | As in B4: base models do not follow an instruction, and the others gave no usable answers in B2 or B3. |
| 2026-12-24 | B4 | COMET as the main score | chrF++ is the main score; COMET is the second score | COMET gives too high scores to replies in the wrong language and to repeated text (for example 0.6220 for SinhalaLLM 1.7B, with chrF++ 5.71). |
| 2026-12-24 | B4 | The translations of the models in `results/` | Not published; SHA-256 and chrF++ statistics of each reply published | The FLORES+ terms do not allow a copy that web crawlers can read, and the translations contain much of the FLORES+ text. The scores can be calculated again from the statistics. |
| 2026-12-23 | B4 | A person check of a sample of translations | Not done yet | It was optional in the plan, and it was not done before this version. The scores come from scripts only. A blind sample read by a Sinhala reader can be added later. |
| 2026-12-23 | B4 | Four request slots (`-np 4`) to make the runs faster | Not used; one slot (`-np 1`) | With four slots, only 10 of 20 replies were the same in two runs. With one slot, all 20 were the same. |
| 2026-12-23 | B4 | A shorter length limit for Ministral 3 8B | Not used; the same limit (1,536 tokens) as the other models | The same settings for all models. Its run took 15.8 hours, because 781 replies repeat text to the limit. |
| 2026-12-23 | B4 | Gemma 4 26B and Gemma 4 12B on our own llama.cpp server | Not done; run through LiteLLM, as in B3 | The same way as in B2 and B3. Their replies through LiteLLM cannot be repeated exactly (10 and 12 of 20 the same). |
| 2026-12-22 | B4 | Llama 3 8B (base) and Llama 3 8B + SinLlama (base) | Not tested | Base models do not follow an instruction, and B4 asks for a translation with an instruction. |
| 2026-12-22 | B4 | The SinhalaMMLU fine-tune of Gemma 4 E4B, SinLlama-Instruct-BactrianX and `Captainsl/SinhalaLLM` | Not tested | The fine-tune is made for multiple-choice questions, and in B3 it was at the level of Gemma 4 E4B. The other two gave no usable answers in B2. |
| 2026-12-22 | B4 | Nemotron 3.5 Super VL and Qwen3.8 Flash-Next | Not tested | As in B2: possibly too large to run beside the other services on the workstation. |
| 2026-12-22 | B3 | The other 40 models trained for SinhalaMMLU in the [register](../register/README.md) (36 from the SinhalaMMLU shared task) | Not tested yet | Most are not ready to run: 21 have no tokenizer files, 14 are adapters (LoRA) that need a merge, and the most downloaded has 20 downloads. B3 tested the most downloaded model trained for SinhalaMMLU, `sinhala-mmlu/gemma-4-e4b-sinhala-mmlu` (71 downloads). |
| 2026-12-22 | B3 | Thinking for the Gemma 4 E4B fine-tune | Not tested | The other models were tested without thinking, so B3 tests the fine-tune in the same way. Its card gives 68.00% with thinking. |
| 2026-12-22 | B3 | Replies longer than 8 characters in the public `runs/` | Removed; letter, length and SHA-256 kept | Some replies copy parts of the questions, and the SinhalaMMLU licence (CC BY-NC-ND 4.0) does not let us publish them. The scores do not change. |
| 2026-12-22 | B3 | SinLlama-Instruct-BactrianX | Not tested | In B2 it was at the random level in Sinhala and in English (26.3% to 35.0%), in both prompt forms. |
| 2026-12-22 | B3 | `Captainsl/SinhalaLLM` | Not tested | In B2 it gave no answer letters (100 Sinhala questions). |
| 2026-12-22 | B3 | SinhalaMMLU Medium and Hard questions | Not tested yet | The public copy (`naist-nlp/SinhalaMMLU`, revision `f59f5551`) has only the Easy test questions. The dataset card says that the full set is available from the authors on request. B3 uses the 1,734 Easy questions. |
| 2026-12-22 | B3 | SinhalaMMLU Easy, Geography | Not tested | The public file for Geography has only 3 example questions (`_fewshot.json`) and no test questions. |
| 2026-12-22 | B2 | `iCIIT/SinhaLM-Sinhala-Gemma-3-4b-it-FT` | Not tested yet | It is an adapter (LoRA) with 18 downloads. To test it, we must also download the Gemma 3 4B model and merge the adapter. |
| 2026-12-22 | B2 | Sinhala run of `ihalage/llama3-sinhala` with probabilities in chat | Not in the results table; described in the text | On 40 questions, the server gave no probabilities, because the most probable first token was a part of a Sinhala character. The script stops on such a reply, and we did not change the script. |
| 2026-12-22 | B2 | The older Sinhala GPT-2 and GPT-Neo models | Not tested in B2 | They are small base models without instruction training. Only their tokenizers are in B1. |
| 2026-12-22 | B1 | Four Sinhala GPT-2 and GPT-Neo tokenizers in the ratio figure | Included | Their English costs are normal (1.2 to 1.9 tokens for each word), so their ratios compare correctly. |
| 2026-12-22 | B1 | NanoGPT 98M and `flax-community/Sinhala-gpt2` in the ratio figure | Left out of the figure; shown in the table | Their ratios (0.55 and 0.65) are low because English is expensive in their vocabularies (approximately 2.6 and 6.0 tokens for each word). |
| 2026-12-22 | B1 | `keshan/sinhala-gpt2-newswire`, `Ransaka/sinhala-gpt-lyrics`, `Suchinthana/sinhala-gpt-neo-cc100` and `-siwiki` | Not measured | Their `tokenizer.json` is the same file as that of a measured model (the same Hugging Face file id). |
| 2026-12-22 | B1 | `enzer1992/gpt-sinhala` | Not measured | It has no `tokenizer.json`. |
| 2026-12-22 | B1 | `si_tokenizer.py` of `keshan/sinhala-gpt2` | Not run; only `tokenizer.json` used | We do not run code from model repositories. |
| 2026-12-22 | B1 | SinhalaLLM 1.7B in the ratio figure | Included | Its ratio (1.16) compares correctly with the other tokenizers. The first version of 1.0 left it out only because the figure already existed. |
| 2026-12-22 | B2 | The three community models in the Belebele figure | Left out of the figure; shown in a table | They are at the random level. Bars near 25% beside models at 84 to 96% add no information. |
| 2026-12-22 | B1 | NanoLlama 250M in the ratio figure | Left out of the figure; shown in the table | Its ratio (0.45) is low because English is expensive in its vocabulary (2.86 tokens for each word), not because Sinhala is cheap. The ratio does not compare it correctly with the other tokenizers. |
| 2026-12-22 | B1 | `Captainsl/SinhalaLLM` as a tokenizer | Not counted as a new tokenizer | Its vocabulary is the same as the SinLlama vocabulary, entry by entry. |
| 2026-12-22 | B2 | `Captainsl/SinhalaLLM` | 100 Sinhala questions only | Its model card says that the model does not work (perplexity 218,443). The 100 questions agreed: a letter was never its most probable token. |
| 2026-12-22 | B2 | SinhalaLLM 1.7B, its own evaluation files (`eval/`) | Not downloaded or read | They are not necessary for our method. Thus, we do not know why its card gives 34.8% and we measured 24.3%. |
| 2026-12-22 | B1, B2 | `ihalage/llama3-sinhala` | Not tested | It uses the Llama 3 tokenizer, so it adds nothing to B1. Its weights are 16 GB. A possible later B2 test. |
| 2026-12-22 | B1, B2 | Other Sinhala models on Hugging Face (search of approximately 300 entries) | Not tested | LoRA adapters and fine-tunes that keep the tokenizer of their base model, most with fewer than 20 downloads; speech models; models for the SinhalaMMLU shared task (for a later SinhalaMMLU test). |
| 2026-12-22 | B1 | SinhalaLM `tokenizer.json` | Not used; our own copy of its procedure used | The file does not load: 6,462 of its merge rules make tokens that are not in its vocabulary. We did not run the code of the model. |
| 2026-12-22 | B1 | SinhalaLM in the ratio figure | Left out of the figure; shown in the table | Its ratio (0.72) is low because English is expensive in its vocabulary. |
| 2026-12-21 | B2 | Full runs with "low" reasoning for Inkling 2 Mini and Muse Glimmer 1.5 | Not done; 100-question sample only | Each run takes approximately 3 to 4 hours for Sinhala. |
| 2026-12-20 | B2 | Nemotron 3.5 Super VL (72.1 GB) and Qwen3.8 Flash-Next (94.5 GB) | Not tested | Possibly too large to run beside the other services on the workstation. |
| 2026-12-20 | B2 | DeepSeek and API models | Not tested | DeepSeek has no small model of its own, and its large models do not fit in 128 GB at usable quality. API tests send the questions to an outside service. |
| 2026-12-20 | B2 | Models for the SinLlama study | Only Llama 3 8B, Llama 3 8B + SinLlama, Llama 3 8B Instruct and SinLlama-Instruct-BactrianX | A direct comparison of SinLlama with its base model. |
| 2026-12-20 | B2 | SinLlama-Instruct-BactrianX merged on SinLlama | Not used for the main result; both results recorded | On SinLlama, it repeated one word again and again. On Llama 3 8B, it wrote fluent text, as its model card says. |
| 2026-12-20 | B2 | Global-MMLU on the other models | Only Gemma 4 26B tested | Belebele is the main test. Global-MMLU was a first check of knowledge questions on one model. |
| 2026-12-20 | B2 | gpt-oss-20b, Inkling 2 Mini and Muse Glimmer 1.5 in chat without reasoning | Tested with letter probabilities, with the start of the answer given | These models cannot switch off their reasoning in chat. |
| 2026-12-19 | B1 | Claude and Gemini tokenizers | Not measured | Their token counts are available only through paid services with keys. |
| 2026-12-19 | B1 | Kimi tokenizer | Not measured | Its tokenizer needs code from its repository, and we do not run such code. |
| 2026-12-19 | B1 | Mistral tokenizers | Only Ministral 3 8B (Tekken) | One current Mistral model, without a gate. Other Mistral models can use different tokenizers. |
| 2026-12-19 | B1 | Decoding of the GGUF vocabularies (Gemma 4, Inkling 2 Mini, Qwen4, Nemotron) | Not examined | `llama-tokenize` counts tokens only. It cannot decode them. |
