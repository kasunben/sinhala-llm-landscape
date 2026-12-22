# Decisions: what the supplements include and leave out

This file records each decision to leave out a model, a tokenizer, a test or a figure item, or to test it in a different way. Each entry gives the reason. Thus, a reader can see why a model is not in a result, and can ask us to test it.

The newest entries are at the top.

If you think that a decision is wrong, or that we did not consider a model, please open a [GitHub issue](https://github.com/kasunben/sinhala-llm-landscape/issues).

| Date | Supplement | Item | Decision | Reason |
| --- | --- | --- | --- | --- |
| 2026-12-22 | B1 | SinhalaLLM 1.7B in the ratio figure | Included | Its ratio (1.16) compares correctly with the other tokenizers. The first version of 0.1.4 left it out only because the figure already existed. |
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
