# Sinhala Language Support in Large Language Models: status, resources and gaps, December 2026

Dec 19, 2026 · Kasun Benthara \
Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Version 1.0 (working version, not released). Corrections and contact: [GitHub issues](https://github.com/kasunben/sinhala-llm-landscape/issues).

## Abstract

Closed frontier models answer Sinhala questions well, yet most vendor model pages do not document Sinhala support, and most open-weight models lag far behind. In [a December 2026 benchmark with native-speaker annotation](https://arxiv.org/html/2612.09668), question-answering accuracy is 97.0% for Claude-Opus-4.6, 96.4% for Gemini-3.1-Pro and 92.7% for GPT-5.5, and 93.0% for the open-weight DeepSeek-V4-Pro, against 67.2% for Qwen3.5-4B and 38.7% for Llama-3.1-8B. Among the vendor language pages we could read (Section 3.1), only Qwen3 and Aya 101 name Sinhala. Azure and Google Cloud speech services also list it (Section 5.4). Sinhala costs 3.3 to 5.6 tokens per word in three widely used tokenizers. Our own measurements put it at 2.3 to 12.4 times the English tokens in the tokenizers of current general models, and find that eight open chat models answer 34.4 to 86.4% of Belebele reading questions in Sinhala, against 86.4 to 96.2% in English; SinLlama and four community Sinhala models do not improve on general models. Open Sinhala work is small: two peer-reviewed Llama-based adaptations, mostly machine-translated instruction data, and no Sinhala-named model in wide use. We name six gaps, led by the lack of a current, independent Sinhala baseline for open models such as Gemma 3 and 4. The evidence was gathered in December 2026 by AI agents reading public pages, under the author’s direction. A script matched most figures to their cited pages; the author then checked every link and search by hand and confirmed the claims as far as possible.

## 1 Introduction

Sinhala is a low-resource language for AI, and its support in current language models is poorly documented. It has its own script and many of its letter clusters (conjuncts) need an invisible joiner character, which some systems drop (Section 4.2). Most vendors neither list Sinhala nor report results for it. A researcher or engineer who wants to train or adapt a model for Sinhala cannot tell from vendor pages what already works.

This paper asks two questions. How well do frontier and major open-weight models handle Sinhala as of December 2026? And which papers, benchmarks, datasets, models, tools and organisations already exist? It compares what vendors say with what independent tests measure, inventories the open resources, and names the gaps that remain.

This paper reports no training. It adds two measurements of its own, made on one workstation and published as supplements: token cost in 23 tokenizers ([Supplement B1](https://github.com/kasunben/sinhala-llm-landscape/blob/main/supplements/b1-token-cost/README.md)) and multiple-choice reading accuracy of 15 open models in Sinhala and English ([Supplement B2](https://github.com/kasunben/sinhala-llm-landscape/blob/main/supplements/b2-mcq-accuracy/README.md)). Every other figure comes from a cited public source.

## 2 Method and evidence limits

The evidence was gathered in December 2026 from public web pages. Five AI research agents each took one area (model support, evaluations and papers, datasets and open models, tools and community, publishing routes), searched the web and read the pages. A sixth agent wrote a report from their notes, and this paper condenses that report. The author has reviewed every fact and figure multiple times.

Three limits shape every claim. The agents read many pages through a fetch tool that summarises them, so exact wording and table numbers may differ from the live page. Some facts come only from search-result summaries, and the text marks them. A vendor page that does not name Sinhala shows only that the page is silent, not that the model cannot write Sinhala.

A second pass checked the figures. A script fetched each cited page once (138 of 146 requested pages were readable) and tested whether each figure or quote appears on it. Of 84 claim rows that carry a figure or quote, 64 matched, 17 did not fully match and 3 cite no page. A match shows that a number is on the page, not that the text reads it correctly, and short numbers can match by chance. The author then checked the figures of those 17 rows by hand.

## 3 What vendors say and what independent tests show

### 3.1 Vendors rarely name Sinhala

Of the vendor pages we could read, only Qwen3 and Cohere’s Aya 101 name Sinhala in a language list. The table gives what each page lists. “Not named” describes the page read, not the model’s ability.

| Vendor and model | What the page lists | Sinhala named |
| --- | --- | --- |
| [Alibaba Qwen3](https://qwenlm.github.io/blog/qwen3/) (2025) | 119 languages and dialects, Sinhala in the Indo-European row; Belebele run on 80 languages including *sin\_Sinh* ([Yang et al., 2025](https://arxiv.org/abs/2505.09388)) | Yes |
| [Alibaba Qwen3.5](https://www.alibabacloud.com/blog/qwen-3-5-towards-native-multimodal-agents_602894) (Feb 2026) | 201 languages; no list found | Not on the page read |
| [Cohere Aya 101](https://huggingface.co/CohereLabs/aya-101) (2024) | 101 languages, Sinhala marked “Low” resource | Yes |
| [Cohere Aya Expanse](https://huggingface.co/CohereLabs/aya-expanse-32b) and [Tiny Aya](https://docs.cohere.com/docs/tiny-aya) (2026) | 23 languages; Tiny Aya states 70, with nine South Asian languages | No |
| [Anthropic Claude](https://platform.claude.com/docs/en/build-with-claude/multilingual-support) | Global-MMLU scores for 14 non-English languages, including Hindi and Bengali | No |
| [Google Gemini web app](https://support.google.com/gemini/answer/13575153?hl=en) | 70+ languages including Bengali, Tamil, Telugu, Nepali; Sinhala appears once in the Workspace list, for [Meet speech translation](https://support.google.com/docs/answer/14925782?hl=en) | Only in Meet |
| [Google Gemma 4](https://huggingface.co/google/gemma-4-26B-A4B-it) and Gemma 3 | “140+ languages”, no list; the multilingual row is MMMLU, which excludes Sinhala | No |
| Meta Llama [3.1](https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/MODEL_CARD.md) and [4](https://github.com/meta-llama/llama-models/blob/main/models/llama4/MODEL_CARD.md) | 8 and 12 supported languages | No |
| [Mistral](https://docs.mistral.ai/resources/languages) | 43 languages with strong expected performance | No |
| [Microsoft Phi-4-mini](https://huggingface.co/microsoft/Phi-4-mini-instruct) | 23 languages | No |
| [OpenAI](https://huggingface.co/datasets/openai/MMMLU) | MMMLU covers 14 languages; no language page was retrieved | No |
| DeepSeek, Moonshot Kimi | No vendor language statement found | n/a |

Where a vendor lists South Asian languages, Hindi, Bengali, Tamil, Urdu and Nepali usually appear and Sinhala is left out, although Global-MMLU ([Singh et al., 2024](https://arxiv.org/abs/2412.03304)) has a Sinhala split. Headline counts such as Gemma 4’s “140+” and Qwen3.5’s “201” cannot be read as Sinhala support, because neither page names the language. Being named is no guarantee: on the LKValues value-alignment test ([Muthugala et al., 2026](https://aclanthology.org/2026.aacl-long.118/)), Qwen3-8B scores 0.884 in English but 0.607 in Sinhala.

Google’s picture is the most mixed. A 2024 study found that no Gemini variant could generate Sinhala ([Jayakody and Dias, 2024](https://arxiv.org/abs/2407.21330)). A forum user reported in August 2025 that Sinhala worked in AI Studio live streaming and NotebookLM but not in the Gemini mobile app. This is user-reported and not confirmed by Google ([thread](https://discuss.ai.google.dev/t/why-is-sinhala-language-support-delayed-gemini/97029)).

### 3.2 Independent tests show strong frontier models with gaps in culture and translation

The results span three eras and four benchmarks, so they do not form one series.

- **2024:** a six-person panel rated Claude 3 Sonnet and GPT-4o good at summarisation (about 4 out of 5) but too weak for production translation, and rated Llama 3 and Mistral weak overall, though Llama beat both in English-to-Sinhala translation. Gemini produced no Sinhala output in preliminary tests. Google scored best in translation, at 3.6 and 3.7 out of 5 ([Jayakody and Dias, 2024](https://arxiv.org/abs/2407.21330)).
- **September 2025:** SinhalaMMLU has 7,044 native-written questions from Sri Lankan exam papers. Claude-3.5-Sonnet scored 67.65%, GPT-4o 62.95%, the best open model (Qwen2.5-72B-chat) 41.18%, and the Llama 3 family 22 to 26%, near chance. On culturally specific questions Claude-3.5-Sonnet fell to 39.43% and GPT-4o to 39.12% ([Pramodya et al., 2025](https://aclanthology.org/2025.emnlp-main.1673)).
- **October 2025:** on Global PIQA ([Chang et al., 2025](https://arxiv.org/html/2510.24081v1)), the best Sinhala score is 90.0% (Gemini 2.5 Pro). That is level with Tamil and 6 to 8 points under the best scores for Hindi, Bengali, Urdu and English.
- **December 2026:** HalluSination ([de Silva et al., 2026](https://arxiv.org/html/2612.09668); ALTA 2026) uses about 600 source-grounded items and native-speaker annotation of over 9,000 outputs from 14 models.

![Six of 14 models answer Sinhala questions at 92% or higher; three score below 60%](figures/sinhala-qa-by-model.png)

*HalluSination (arXiv 2612.09668): QA accuracy by model, read from the paper by an agent and matched to the cited page by script, 2026-12-19*

Support depends on the task. Gemini-3.1-Pro leads translation faithfulness (92.48%, no hallucinated outputs), but Claude-Sonnet-4.6 (56.21%) falls below Google Translate (73.20%). Llama-4-Maverick answers questions at 90.1% yet translates faithfully 45.75% of the time. The weak points of frontier models are culture-specific knowledge and partial hallucination, not basic fluency, in line with the SinhalaMMLU drop.

Evidence for the open models most relevant to a release is narrow. On LKValues ([Muthugala et al., 2026](https://aclanthology.org/2026.aacl-long.118/)), Gemma-4-31B-IT scores 0.955 in Sinhala, above its English 0.951; Gemma-3-27B-IT scores 0.847 overall and Llama-3.1-8B-Instruct 0.345. The sources read contain no broad Sinhala evaluation of Gemma 3 or Gemma 4.

## 4 Token cost and failure modes

### 4.1 Sinhala costs 2.3 to 12.4 times the English tokens

A March 2026 preprint measured tokens per Sinhala word on a 30-million-sentence corpus: 3.324 for OpenAI’s o200k, 3.476 for Llama 4 Scout and 5.581 for DeepSeek V3, against 1.274 for the author’s own grapheme-aware tokenizer ([Darshana, 2026](https://arxiv.org/html/2603.25309v1)). Typical English is near 1.3 tokens per word *(from a search summary of the paper)*, so Sinhala costs about 2.6 to 4.3 times as many tokens (our arithmetic). The baselines are the usable part: the paper is a single-author preprint with no downstream model results.

| Tokenizer or test | Sinhala cost | Source |
| --- | --- | --- |
| OpenAI o200k | 3.324 tokens per word | [Darshana (2026)](https://arxiv.org/html/2603.25309v1) |
| Llama 4 Scout | 3.476 tokens per word | [Darshana (2026)](https://arxiv.org/html/2603.25309v1) |
| DeepSeek V3 | 5.581 tokens per word | [Darshana (2026)](https://arxiv.org/html/2603.25309v1) |
| GPT-4 cl100k, 2023 community test, no named corpus | about 9.8 tokens per word | [model card](https://huggingface.co/RavinduPabasara/sinhala-bpe-32k) |
| GPT-4 on the Universal Declaration of Human Rights | 20,071 tokens, against 1,983 for English | [Kargaran et al. (2023)](https://arxiv.org/html/2309.13320) |

Extension helps. Adding about 35,707 Sinhala tokens to Llama 3.1 cut tokens per sentence from 91.4 to 23.4 ([Sandaruwan et al., 2026](https://elib.dlr.de/224501/3/End-to-End_Adaptation_of_LLMs_for_Low-Resource_Languages.pdf)). No published Sinhala figure was found for the Gemma, Qwen, Mistral, Kimi, Claude or Gemini tokenizers. The Gemma 3 report ([Gemma Team, 2025](https://arxiv.org/html/2503.19786)) calls its 262k vocabulary balanced for non-English languages, and the [Qwen3.5 blog](https://www.alibabacloud.com/blog/qwen-3-5-towards-native-multimodal-agents_602894) claims 10 to 60% better encoding efficiency across most languages. Neither gives Sinhala numbers.

Our own measurement ([Supplement B1](https://github.com/kasunben/sinhala-llm-landscape/blob/main/supplements/b1-token-cost/README.md)) counted tokens in 23 tokenizers on a Wikipedia sample and on the 1,012 FLORES+ devtest sentences. On FLORES+, Sinhala needs 2.98 tokens per word in Gemma 3 and 4, 3.49 in o200k, 3.52 in Llama 4 Scout, 4.93 in Qwen4, 5.98 in DeepSeek V3, 9.26 in Qwen3 and 16.60 in Mistral’s Tekken, which has no Sinhala tokens: 2.3 to 12.4 times the tokens of the same English text. On our Wikipedia sample, our values for o200k, Llama 4 Scout and DeepSeek V3 are 7 to 10% above Darshana’s, in the same order. Tokenizers built or extended for Sinhala cost far less: 1.37 tokens per word for NanoLlama 250M, 1.54 for SinLlama and 1.55 for SinhalaLLM 1.7B. Four older Sinhala GPT-2 tokenizers still need about 4.1, because the GPT-2 pre-tokenizer splits each word before every vowel sign. Kimi, Claude and Gemini remain unmeasured.

### 4.2 Reported failures are script-level, cultural and hallucination-related

Six groups of failure are reported.

1. **Script errors.** Bing and Claude 3 Sonnet dropped the zero-width joiner (ZWJ) that Sinhala conjuncts need ([Jayakody and Dias, 2024](https://arxiv.org/abs/2407.21330)). The NLLB translation model’s normaliser also strips the ZWJ, so machine-translated Sinhala datasets need a repair step ([UltraChat-Sinhala card](https://huggingface.co/datasets/ThisenEkanayake/UltraChat-Sinhala)). In our token-cost measurement, every general-model tokenizer that we tested for it kept the ZWJ; the one that removed it belongs to SinhalaLM, a small model trained only for Sinhala ([Supplement B1](https://github.com/kasunben/sinhala-llm-landscape/blob/main/supplements/b1-token-cost/README.md)).
2. **Romanized input.** Median perplexity across 24 open models is 312 times worse for Romanized Sinhala than for Unicode Sinhala ([Rajapakse and Weerasinghe, 2026](https://arxiv.org/html/2601.14958v3)). Encoder accuracy on the Romanized variant of Belebele is 24.9 to 41.7%, against 62.7 to 70.2% in Sinhala script ([Bandarkar et al., 2024](https://doi.org/10.18653/v1/2024.acl-long.44)). Perplexity is not comparable across tokenizers, and v1 and v3 of the first paper differ, so v3 is the one to cite.
3. **Grammar and culture.** Subject-verb agreement errors appeared in a 200-sentence, single-rater test ([Rajapakse and Weerasinghe, 2026](https://arxiv.org/html/2601.14958v1), v1). Claude-3.5-Sonnet and GPT-4o score 28.2 and 23.8 percentage points lower on the 1,608 culturally specific questions (22% of the test) than overall ([Pramodya et al., 2025](https://aclanthology.org/2025.emnlp-main.1673)).
4. **English pivot.** GPT-5 mini rendered a colloquial term for a thin polythene rice wrapper (*bath kolaya*) as “banana leaf” and answered wrongly, in a single run of the free app ([de Silva and Ranathunga, 2026](https://arxiv.org/abs/2602.02207)).
5. **Hallucination and degeneration.** Across all systems, 32.9% of English-to-Sinhala translations were mistranslations and 11.1% hallucinations, and 6.7% showed degenerate repetition. Llama-3.1-8B degenerated in 56.86% of its translations ([de Silva et al., 2026](https://arxiv.org/html/2612.09668)).
6. **Refusal.** Correct refusal of unanswerable questions ranges from 100.0% (Gemini-3.6-Flash, Qwen3.5-27B) to 21.1% (Mistral-Large 2512) and 2.6% (Llama-3.1-8B) ([de Silva et al., 2026](https://arxiv.org/html/2612.09668)).

No source documents wrong-script output, Tamil or Hindi contamination, or instruction following (for example, answering in Sinhala when asked in English). The absence of a report is not evidence that it does not happen.

## 5 Open data, models, speech and tools

Open Sinhala resources are broad on paper and thin in practice.

### 5.1 Text, parallel and instruction data

Sinhala web text looks abundant until the overlap is counted. Most of these corpora were built from Common Crawl (HPLT mostly from the Internet Archive), so the same pages probably appear in several of them and their sizes cannot be added. The overlap has not been published.

| Corpus | Sinhala size as published | Licence |
| --- | --- | --- |
| [FineWeb-2](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2) (sin\_Sinh) | 512.5 million words, 1.19 million documents | ODC-By 1.0 |
| [HPLT 2.0 cleaned](https://huggingface.co/datasets/HPLT/HPLT2.0_cleaned) | 796 million words | CC0 for the packaging |
| [CulturaX](https://huggingface.co/datasets/uonlp/CulturaX) | 880 million tokens | follows mC4 and OSCAR; gated |
| MADLAD-400 ([Kudugunta et al., 2023](https://arxiv.org/abs/2309.04662)) | 349.2 thousand clean documents | ODC-By |
| [Sinhala Wikipedia](https://huggingface.co/datasets/wikimedia/wikipedia) | 23,065 articles in the 2023 snapshot; 26,110 live on 2026-12-19 | CC BY-SA 3.0 and GFDL |
| [Sinhala-1.5B corpus](https://huggingface.co/datasets/sinhala-nlp/sinhala-1.5B-corpus) | over 1.5 billion tokens, 3.5 million documents | per-source licences |

Quality is uneven. The FineWeb-2 card warns of language-identification errors, and the SinLlama authors ([Aravinda et al., 2025](https://arxiv.org/html/2508.09115v3)) still found non-Sinhala words after cleaning. Licences also conflict: NSINA, the largest news corpus (over 500,000 articles), is tagged cc-by-sa-4.0 on the Hub, called CC BY-NC-SA 4.0 by the Sinhala-1.5B card and read as CC BY 4.0 from its paper ([Hettiarachchi et al., 2024](https://arxiv.org/abs/2403.16571)).

The author’s own reading of Wikipedia data and FineWeb-2 found many errors: broken words from wrong or missing joiners, misspellings, wrong spacing, letter swaps such as ණ and න or ළ and ල, and foreign names written by sound with many wrong spellings. This is an informal observation, not a measured error rate.

Parallel data is plentiful but noisy. [OPUS](https://opus.nlpl.eu/opusapi?source=en&target=si&preprocessing=moses&version=latest) lists 24.3 million English-Sinhala pairs from NLLB, 6.3 million from CCMatrix and 3.2 million from OpenSubtitles. [Ranathunga et al. (2024)](https://aclanthology.org/2024.eacl-long.52/) found large quality differences inside web-mined data and released a cleaned 25,000-pair subset.

Almost every large instruction set is machine-translated English: [UltraChat-Sinhala](https://huggingface.co/datasets/ThisenEkanayake/UltraChat-Sinhala) (515,211 dialogues, NLLB-200-3.3B, MIT), [ihalage](https://huggingface.co/datasets/ihalage/sinhala-instruction-finetune-large) (214,485 pairs, Google Translate) and [Bactrian-X](https://huggingface.co/datasets/MBZUAI/Bactrian-X) (67,017 pairs, CC BY-NC 4.0). The one sizeable human-written slice is 14,524 Sinhala rows in the [Aya Dataset](https://huggingface.co/datasets/CohereLabs/aya_dataset) (Apache 2.0).

Evaluation sets are small and mostly multiple choice: SinhalaMMLU (7,044 questions, gated), [Global-MMLU](https://huggingface.co/datasets/CohereLabs/Global-MMLU) Sinhala (14,042 test rows, community-translated), Belebele (900), Global PIQA (100 native examples, with a clause barring training on them), [SIB-200](https://huggingface.co/datasets/Davlan/sib200) (1,004), [XL-Sum](https://github.com/csebuetnlp/xl-sum) (4,249), the six-task Sinhala-GLUE ([Ranasinghe et al., 2025](https://aclanthology.org/2025.acl-long.422)) for encoders, SinFoS (2,344; [Sofalas et al., 2026](https://arxiv.org/abs/2602.09866)), LKValues (1,000) and the new [SiMTEB](https://huggingface.co/datasets/sinhala-nlp/SiMTEB-NSina-Retrieval) embedding suite.

### 5.2 Models

The open model field is small, and none of the Sinhala-named models is widely used. The most-downloaded one is an ASR checkpoint with 20,970 downloads ([model listing](https://huggingface.co/api/models?search=sinhala&sort=downloads&direction=-1&limit=100)).

| Model | What it is | Reported result |
| --- | --- | --- |
| SinLlama ([Aravinda et al., 2025](https://arxiv.org/html/2508.09115v3)) | Llama-3-8B adapter, extended tokenizer, 303,958,959 tokens of continued pretraining; [not instruction-tuned](https://huggingface.co/polyglots/SinLlama_v01), 269 downloads | Fine-tuned F1 of 58.89, 86.40 and 72.47 on three classification tasks, against 49.45, 61.14 and 59.35 for the fine-tuned base; below the base without task fine-tuning. Our Belebele test ([Supplement B2](https://github.com/kasunben/sinhala-llm-landscape/blob/main/supplements/b2-mcq-accuracy/README.md)): 42.7% in Sinhala, against 43.6% for Llama 3 8B; 47.6% in English, against 82.8% |
| Llama 3.1 8B adaptation ([Sandaruwan et al., 2026](https://elib.dlr.de/224501/3/End-to-End_Adaptation_of_LLMs_for_Low-Resource_Languages.pdf)) | Embedding and output layers only (770M of 8.03B parameters, as reported), about 30.7 million tokens, then 3.63 million instruction pairs | ROUGE and BLEU fell; headline evidence is a DeepSeek-V3 judge on 20 prompts; no weights link found |
| [SinhalaLLM-1.7B](https://huggingface.co/namindu94/SinhalaLLM-1.7B) (community) | 1.7B model | Own scoreboard: 34.8% on Belebele, against 38.0% for SinLlama (random is 25%); our Belebele test: 24.3%, near random ([Supplement B2](https://github.com/kasunben/sinhala-llm-landscape/blob/main/supplements/b2-mcq-accuracy/README.md)) |
| [Sinhala-NanoLlama-250M](https://huggingface.co/rasikarsw/Sinhala-NanoLlama-250M-Instruct-GGUF) (community) | trained from scratch | none reported; our Belebele test: 28.7%, near random, with the cheapest Sinhala tokenizer we measured, 1.37 tokens per word (Supplements B1 and B2) |
| [ihalage/llama3-sinhala](https://huggingface.co/ihalage/llama3-sinhala) (community) | Llama 3 8B trained further on Sinhala; its GGUF copy has the most downloads of the Sinhala text models (907 in 30 days) | none reported; our Belebele test: 49.2% in Sinhala chat, against 55.7% for Llama 3 8B Instruct ([Supplement B2](https://github.com/kasunben/sinhala-llm-landscape/blob/main/supplements/b2-mcq-accuracy/README.md)) |
| [Gemma 4 E4B fine-tune](https://huggingface.co/sinhala-mmlu/gemma-4-e4b-sinhala-mmlu) (community) | fine-tune for SinhalaMMLU | Self-reported 68.00% on SinhalaMMLU Easy and 76.80% on Global-MMLU Sinhala |

No peer-reviewed Sinhala adaptation of Gemma, Qwen or Mistral turned up, which is an inference from absent search hits. The strongest Sinhala encoders come from Sinhala-GLUE ([Ranasinghe et al., 2025](https://aclanthology.org/2025.acl-long.422); best average 82.24 as reported in [Table 5](https://aclanthology.org/2025.acl-long.422.pdf)), but we could not find the weights: the paper points to [a GitHub repository](https://github.com/Sinhala-NLP/Sinhala-GLUE), and the [sinhala-nlp](https://huggingface.co/sinhala-nlp) Hugging Face organisation does not list them. For translation, [NLLB-200](https://huggingface.co/facebook/nllb-200-distilled-600M) is research-only (CC-BY-NC-4.0) and [MADLAD-400-3B](https://huggingface.co/google/madlad400-3b-mt) is Apache-2.0.

### 5.3 Speech and tools

Speech data rests on two Google-collected OpenSLR sets under CC BY-SA 4.0 ([SLR52](https://www.openslr.org/52/), about 185,000 read utterances, and [SLR30](https://www.openslr.org/30/), for TTS) and 154.0 hours of Sri Lankan parliament speech under a non-commercial licence ([WorldSpeech](https://huggingface.co/datasets/disco-eth/WorldSpeech)). The [FLEURS](https://huggingface.co/datasets/google/fleurs) card has no Sinhala entry, and the Common Voice 28.0 metadata has no Sinhala key. Whisper-small and large-v3-turbo score a zero-shot word error rate of about 443% on OpenSLR-52 per [one card](https://huggingface.co/heymeowcat/whisper-small-sinhala). Small fine-tunes reach 15.52% and 17.03% on read speech (self-reported), and one fine-tune’s character error rate triples, from 6.86% on read speech to 20.46% on conversation ([Nerdstorm](https://huggingface.co/Nerdstorm/Qwen3-ASR-0.6B-Sinhala-8bit)). Tesseract’s Sinhala model dates from one 2017 commit, and a 2025 comparison ([Jayatilleke and de Silva, 2025](https://arxiv.org/abs/2507.18264)) found Surya best at 2.61% WER.

Tools are single-maintainer and fragile. [sinling](https://pypi.org/pypi/sinling/json) went from release 0.3.6 in November 2020 to 0.3.7 and a non-compatible 0.4.0a1 in October 2026. [sinlib](https://pypi.org/pypi/sinlib/json) has 36 releases but a disabled romanizer. [spaCy](https://api.github.com/repos/explosion/spaCy/contents/spacy/lang/si) has a tokenizer and stop-word stub, [Stanza](https://raw.githubusercontent.com/stanfordnlp/stanza-resources/main/resources_1.10.0.json) only character language models, and Universal Dependencies two small treebanks. The most complete catalogue is a living survey by [de Silva (2019)](https://arxiv.org/abs/1906.02358), with 27 arXiv versions between 2019-06-05 and 2026-09-06.

### 5.4 Products, organisations and funding

Consumer use runs through global platforms. [Azure](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support) offers Sinhala speech-to-text and two neural voices; [Google Cloud](https://docs.cloud.google.com/speech-to-text/docs/speech-to-text-supported-languages) has Sinhala speech-to-text through Chirp but lists no Sinhala voice. Local products are mostly announcements: [Dialog AI](https://dialog.lk/news/dialog-launches-sri-lankas-first-trilingual-ai-portal) (July 2025, underlying model undisclosed), [Arcana TTS](https://dialog.lk/news/dialog-and-rime-labs-launch-arcana) (May 2026, company claims only), [SinhalaVITS](https://huggingface.co/dialoglk/SinhalaVITS-TTS-M2) (MPL-2.0, about two hours of one male voice) and Sigiri.Ai’s [announcement](https://www.ft.lk/it-telecom-tech/Sigiri-Ai-launches-first-ever-Sinhala-and-Tamil-Large-Language-Models/50-769456) of Sinhala and Tamil models with no access details.

Activity concentrates at the University of Moratuwa and in the [sinhala-nlp](https://huggingface.co/sinhala-nlp) Hugging Face organisation (106 models, 36 datasets), with NAIST behind SinhalaMMLU. Documented funding is small: one Moratuwa group lists [$35,000 from Google](https://nisansads.staff.uom.lk/Group/grants.php) (2022 to 2025) and Rs 4,500,000 for 2026 to 2029. Adoption data say little about Sinhala: a 2,948-respondent [survey](https://www.dailymirror.lk/news-features/More-Sri-Lankans-Are-Turning-to-AI-for-Answers-But-Can-Every-Answer-Be-Trusted/131-347522) found 81% of internet users built AI into search, but it reports nothing on language.

## 6 Six gaps an open Sinhala effort could fill

The first gap is the most urgent, because every later claim that training helped needs it.

1. **A current, independent baseline for open models.** The 26 models of SinhalaMMLU predate Gemma 3 and 4, Qwen3 and Qwen3.5, Llama 4 and GPT-5-class models. No paper read reports Sinhala accuracy for them on SinhalaMMLU, Belebele or Global-MMLU. HalluSination covers Qwen3.5 and Llama 4, but only for question answering over a given passage and for translation. Re-running those benchmarks, a FLORES+ translation comparison with chrF++ and COMET, and Sinhala tokens per word for the Gemma, Qwen and Mistral tokenizers is cheap and publishable. Supplements B1 and B2 of this paper begin it, with token cost for 23 tokenizers and Belebele accuracy in Sinhala and English for 15 open models, among them Gemma 4, Qwen4 and Llama 3. The baseline to beat is high: Gemma-4-31B-IT already scores 0.955 on Sinhala LKValues ([Muthugala et al., 2026](https://aclanthology.org/2026.aacl-long.118/)), and Gemma 4 Sinhala fine-tunes have appeared on Hugging Face since April 2026 ([model search](https://huggingface.co/api/models?search=gemma+sinhala&sort=downloads&direction=-1&limit=15)).
2. **Evaluation of generation, instruction following and safety.** The benchmarks are mostly multiple choice, so they do not test whether a model writes good Sinhala. [Ranasinghe et al. (2025)](https://aclanthology.org/2025.acl-long.422) name a generation benchmark as future work. No study covers following a system prompt, or answering in Sinhala when asked in English. A Cardiff and Colombo safety paper with a culturally aware Sinhala dataset could not be opened (HTTP 403) and is known only from search snippets.
3. **Native-written instruction, chat and preference data with a clear licence.** Today’s large sets are translations that carry ZWJ damage and translationese, and no Sinhala preference-tuning paper was found. The two instruction-tuned models examined have unverified or conflicting licence information, or no weights link.
4. **A deduplicated, ZWJ-aware, single-licence corpus.** It would combine the Common Crawl derivatives, carry a language-identification score per document, and handle legacy-font text, whose only converters are stale or single-font ([Open-SL converter](https://github.com/Open-SL/sinhala-unicode-converter)).
5. **Romanized and code-mixed coverage.** Romanized Sinhala is about 300 times worse in perplexity, Dialog markets Singlish and Tanglish input, and press coverage says Sinhala font use in messaging is limited ([The Morning](https://www.themorning.lk/articles/olN9BzWpCKMuXt1eTCHz)). A benchmark and training mix for it would address a real usage pattern, though that pattern is inferred from statements and not measured.
6. **Conversational, code-switched speech with open licences.** Every strong error rate above is on read speech, and the one conversational figure is three times worse ([Nerdstorm](https://huggingface.co/Nerdstorm/Qwen3-ASR-0.6B-Sinhala-8bit)).

One method gap cuts across all six: catastrophic forgetting. [Sandaruwan et al. (2026)](https://elib.dlr.de/224501/3/End-to-End_Adaptation_of_LLMs_for_Low-Resource_Languages.pdf) saw it when training on Sinhala only and fixed it by mixing in English. [One Sinhala speech fine-tune](https://huggingface.co/Nerdstorm/Qwen3-ASR-0.6B-Sinhala-8bit) raised Spanish, French and German error by 26 to 35%, according to its own model card. No paper read reports a standard forgetting check.

## 7 Discussion

“Sinhala is unsupported” is no longer the accurate claim. The five closed models tested in a December 2026 benchmark ([de Silva et al., 2026](https://arxiv.org/html/2612.09668)) score 92.7% to 97.0% on Sinhala question answering over a given passage. What they lack is open weights, documented training data, licence clarity, and the cultural and generation quality that the benchmarks expose.

Support is task-specific. A model can lead on question answering and still fall below a dedicated translation system on faithfulness, as Claude-Sonnet-4.6 does against Google Translate. A vendor language list therefore says little, and an evaluation needs several tasks.

The open side is where the work is. The largest open-weight models are not weak: DeepSeek-V4-Pro answers 93.0% of HalluSination questions correctly, and Gemma-4-31B-IT already scores 0.955 on LKValues ([Muthugala et al., 2026](https://aclanthology.org/2026.aacl-long.118/)), so a Sinhala-trained model has to beat a strong baseline and not a weak one. One untested idea follows from the English-pivot errors: direct Sinhala reasoning data could reduce them. No cited paper tests it.

Our own Belebele test ([Supplement B2](https://github.com/kasunben/sinhala-llm-landscape/blob/main/supplements/b2-mcq-accuracy/README.md)) shows where the loss is. Gemma 4 26B answers 86.4% of the Sinhala reading questions and 96.2% of the English ones. Across eight open chat models, Sinhala ranges from 34.4 to 86.4% while English stays at 86.4 to 96.2%, and 62 to 89% of each model’s Sinhala errors are questions that it answers correctly in English. The Sinhala-specific models that we tested do not close the gap: SinLlama scores as its base model does in Sinhala and loses 35 points in English, a Sinhala training of Llama 3 8B scores below Llama 3 8B Instruct, two small community models are near random, and a third gives no answer letters. A cheap Sinhala tokenizer does not make a good Sinhala model.

## 8 Limitations

The main limit is that the figures were checked by hand only as far as possible.

- **Reading method.** AI agents read the sources, many through a fetch tool that summarises pages, so wording and numbers may differ from the live pages.
- **Script check.** A script found 64 of 84 claim rows of the underlying report on their cited pages. It marked 17 as not fully matched and 3 as citing no page. The author then checked the figures of the 17 by hand, but did not record that check figure by figure. A match shows only that a number is on the page, and short numbers can match by chance. The claim file and the scripts are in the paper’s repository, [github.com/kasunben/sinhala-llm-landscape](https://github.com/kasunben/sinhala-llm-landscape).
- **Search summaries and conflicts.** Some facts rest on search-result summaries and are marked. Sources conflict on the [Google Cloud Translation language list](https://docs.cloud.google.com/translate/docs/languages) (a search summary against the page itself), the [zero-shot Whisper error rate](https://huggingface.co/heymeowcat/whisper-small-sinhala) (one card against a 2026 review by [Dinuwan et al.](https://arxiv.org/abs/2610.05681)), whether [Common Voice](https://raw.githubusercontent.com/common-voice/cv-dataset/main/datasets/scripted-speech/cv-corpus-28.0-2026-12-04.json) has Sinhala (its metadata against [one model card](https://huggingface.co/Lingalingeswaran/whisper-small-sinhala)), the NSINA licence (the Hub tag, the [Sinhala-1.5B card](https://huggingface.co/datasets/sinhala-nlp/sinhala-1.5B-corpus) and the paper by [Hettiarachchi et al. (2024)](https://arxiv.org/abs/2403.16571) differ) and the [Gemma 4 release date](https://huggingface.co/google/gemma-4-26B-A4B-it) (no date on the card, but [fine-tunes](https://huggingface.co/api/models?search=gemma+sinhala&sort=downloads&direction=-1&limit=15) exist from April 2026).
- **Comparability.** The benchmarks differ in task, era and scale: a 2024 study ([Jayakody and Dias, 2024](https://arxiv.org/abs/2407.21330)) rated three short texts per test, SinhalaMMLU ([Pramodya et al., 2025](https://aclanthology.org/2025.emnlp-main.1673)) tests 26 models on over 7,000 questions, and HalluSination ([de Silva et al., 2026](https://arxiv.org/html/2612.09668)) tests 14 models on about 600 examples. We found no series from 2023 to 2026. Some evaluations are small: the IEEE Access paper ([Sandaruwan et al., 2026](https://elib.dlr.de/224501/3/End-to-End_Adaptation_of_LLMs_for_Low-Resource_Languages.pdf)) used 50 samples and no significance test.
- **Closed models.** The closed models cannot be run on our own machine, and we ran none through a paid API. Their results are only as good as the papers that report them. A vendor page that is silent about Sinhala is not evidence that the model cannot use it.
- **No new judgement.** This paper adds no human rating of Sinhala output. Dates and policies are as read on 2026-12-19 and change.
- **Own measurements.** The supplements ran on one workstation, with quantized model files, one prompt and one run per model, and multiple-choice reading questions only. Each supplement lists its own limits.

## 9 Conclusion

Sinhala capability is undocumented, barely measured in the open models most likely to be adapted, costly in tokens, and weakest on culture, script variants and conversational speech. Closed frontier models and the largest open-weight models already answer questions well. An open, evaluated release with a clear licence is what does not yet exist.

The most useful next step is measurement: a current, independent baseline of the open models on SinhalaMMLU, Belebele, translation and token cost, and a test of default-language and system-message behaviour, which no study covers. Supplements B1 and B2 now cover token cost and Belebele; SinhalaMMLU, translation and system-message behaviour remain. The same baselines are the evidence any later release needs. A report that carries them offers more than a list of sources.

## AI-assistance statement and status of this version

The author has checked every link and search by hand and confirmed the claims as far as possible.

The paper was produced with Claude (Anthropic). Five Claude research agents gathered the evidence, a sixth wrote the underlying report, and Claude condensed it into this paper and drew the chart. The author directed the work. For the supplements, Claude also wrote the measurement scripts, ran the measurements and wrote the reports; the author approved each download and each model run.

Version 1.0, December 2026. Versions 1.x are working versions and are not released; the next release is 2.0. The text is licensed under CC BY 4.0. Repository, with the claim file and checking scripts: [github.com/kasunben/sinhala-llm-landscape](https://github.com/kasunben/sinhala-llm-landscape).

## References

**Papers and benchmarks**

- H.W.K. Aravinda, Rashad Sirajudeen, Samith Karunathilake, Nisansa de Silva, Rishemjit Kaur, and Surangika Ranathunga. 2025. [SinLlama - A Large Language Model for Sinhala](https://doi.org/10.1109/mercon67903.2025.11217094). In 2025 Moratuwa Engineering Research Conference (MERCon), pages 617–622.
- Lucas Bandarkar et al. 2024. [The Belebele Benchmark: a Parallel Reading Comprehension Dataset in 122 Language Variants](https://doi.org/10.18653/v1/2024.acl-long.44). In Proceedings of ACL 2024, pages 749–775.
- Tyler A. Chang et al. 2025. [Global PIQA: Evaluating Commonsense Reasoning Across 100+ Languages and Cultures](https://arxiv.org/abs/2510.24081). arXiv:2510.24081.
- Kusal Darshana. 2026. [Separate Before You Compress: The WWHO Tokenization Architecture](https://arxiv.org/abs/2603.25309). arXiv:2603.25309.
- Nisansa de Silva. 2019. [Survey on Publicly Available Sinhala Natural Language Processing Tools and Research](https://arxiv.org/abs/1906.02358). arXiv:1906.02358. Living survey, version 27 of 6 September 2026.
- Madhushankha de Silva et al. 2026. [HalluSination: A Multi-Task, Multi-Domain Sinhala Hallucination Benchmark](https://arxiv.org/abs/2612.09668). arXiv:2612.09668. Accepted at ALTA 2026, per the arXiv record.
- Nisansa de Silva and Surangika Ranathunga. 2026. [Sinhala Physical Common Sense Reasoning Dataset for Global PIQA](https://arxiv.org/abs/2602.02207). arXiv:2602.02207.
- Chanuka Dinuwan, Sanath Jayasena, and Buddhika Karunarathne. 2026. [Automatic Speech Recognition for Low-Resource Sinhala: A Critical Review of Methods, Challenges, and Future Directions](https://arxiv.org/abs/2610.05681). arXiv:2610.05681. Submitted to Computer Speech & Language, per the arXiv record.
- Gemma Team et al. 2025. [Gemma 3 Technical Report](https://arxiv.org/abs/2503.19786). arXiv:2503.19786.
- Hansi Hettiarachchi, Damith Premasiri, Lasitha Uyangodage, and Tharindu Ranasinghe. 2024. [NSINA: A News Corpus for Sinhala](https://arxiv.org/abs/2403.16571). arXiv:2403.16571. Accepted to LREC-COLING 2024, per the arXiv record.
- Ravindu Jayakody and Gihan Dias. 2024. [Performance of Recent Large Language Models for a Low-Resourced Language](https://arxiv.org/abs/2407.21330). arXiv:2407.21330.
- Nevidu Jayatilleke and Nisansa de Silva. 2025. [Zero-shot OCR Accuracy of Low-Resourced Languages: A Comparative Analysis on Sinhala and Tamil](https://arxiv.org/abs/2507.18264). arXiv:2507.18264. Accepted at RANLP 2025, per the arXiv record.
- Amir Hossein Kargaran, François Yvon, and Hinrich Schütze. 2023. [GlotScript: A Resource and Tool for Low Resource Writing System Identification](https://arxiv.org/abs/2309.13320). arXiv:2309.13320. LREC-COLING 2024, per the arXiv record.
- Sneha Kudugunta et al. 2023. [MADLAD-400: A Multilingual And Document-Level Large Audited Dataset](https://arxiv.org/abs/2309.04662). arXiv:2309.04662.
- Nethmi Muthugala et al. 2026. [LKValues: Aligning Large Language Models with Sri Lankan Societal Values](https://aclanthology.org/2026.aacl-long.118/). In Proceedings of IJCNLP-AACL 2026 (Volume 1: Long Papers), pages 2559–2597.
- Ashmari Pramodya et al. 2025. [SinhalaMMLU: A Comprehensive Benchmark for Evaluating Multitask Language Understanding in Sinhala](https://doi.org/10.18653/v1/2025.emnlp-main.1673). In Proceedings of EMNLP 2025, pages 32943–32961.
- Minuri Rajapakse and Ruvan Weerasinghe. 2026. [Script Sensitivity: Benchmarking Language Models on Unicode, Romanized and Mixed-Script Sinhala](https://doi.org/10.1109/SCSE70081.2026.11499772). In 2026 9th IEEE International Research Conference on Smart Computing and Systems Engineering (SCSE), pages 1–6.
- Tharindu Ranasinghe et al. 2025. [Sinhala Encoder-only Language Models and Evaluation](https://doi.org/10.18653/v1/2025.acl-long.422). In Proceedings of ACL 2025 (Volume 1: Long Papers), pages 8623–8636.
- Surangika Ranathunga, Nisansa de Silva, Menan Velayuthan, Aloka Fernando, and Charitha Rathnayake. 2024. [Quality Does Matter: A Detailed Look at the Quality and Utility of Web-Mined Parallel Corpora](https://doi.org/10.18653/v1/2024.eacl-long.52). In Proceedings of EACL 2024 (Volume 1: Long Papers), pages 860–880.
- P. K. Udith I. Sandaruwan, Nimesh M. A. Fonseka, Pamith C. Salwathura, Don Sanjeewa Alwis, Chathura Wanigasekara, and Logeeshan Velmanickam. 2026. [End-to-End Adaptation of LLMs for Low-Resource Languages](https://doi.org/10.1109/access.2026.3693119). IEEE Access, 14:74553–74565.
- Shivalika Singh et al. 2024. [Global MMLU: Understanding and Addressing Cultural and Linguistic Biases in Multilingual Evaluation](https://arxiv.org/abs/2412.03304). arXiv:2412.03304.
- Johan Sofalas, Dilushri Pavithra, Nevidu Jayatilleke, and Ruvan Weerasinghe. 2026. [SinFoS: A Parallel Dataset for Translating Sinhala Figures of Speech](https://arxiv.org/abs/2602.09866). arXiv:2602.09866. Accepted at the 22nd Workshop on Multiword Expressions (MWE 2026) at EACL 2026, per the arXiv record.
- An Yang et al. 2025. [Qwen3 Technical Report](https://arxiv.org/abs/2505.09388). arXiv:2505.09388.

**Vendor pages**

- [Qwen3 blog](https://qwenlm.github.io/blog/qwen3/) and [Qwen3.5 blog](https://www.alibabacloud.com/blog/qwen-3-5-towards-native-multimodal-agents_602894)
- [Aya 101](https://huggingface.co/CohereLabs/aya-101), [Aya Expanse](https://huggingface.co/CohereLabs/aya-expanse-32b) and [Tiny Aya](https://docs.cohere.com/docs/tiny-aya)
- [Claude multilingual support](https://platform.claude.com/docs/en/build-with-claude/multilingual-support)
- [Gemini web app languages](https://support.google.com/gemini/answer/13575153?hl=en), [Workspace languages](https://support.google.com/docs/answer/14925782?hl=en) and a [forum thread](https://discuss.ai.google.dev/t/why-is-sinhala-language-support-delayed-gemini/97029)
- [Gemma 4 model card](https://huggingface.co/google/gemma-4-26B-A4B-it)
- Llama [3.1](https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/MODEL_CARD.md) and [4](https://github.com/meta-llama/llama-models/blob/main/models/llama4/MODEL_CARD.md) model cards
- [Mistral languages](https://docs.mistral.ai/resources/languages), [Phi-4-mini](https://huggingface.co/microsoft/Phi-4-mini-instruct) and [MMMLU](https://huggingface.co/datasets/openai/MMMLU)

**Datasets and models**

- Text: [FineWeb-2](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2), [HPLT 2.0](https://huggingface.co/datasets/HPLT/HPLT2.0_cleaned), [CulturaX](https://huggingface.co/datasets/uonlp/CulturaX), [Wikipedia](https://huggingface.co/datasets/wikimedia/wikipedia), [Sinhala-1.5B](https://huggingface.co/datasets/sinhala-nlp/sinhala-1.5B-corpus), [OPUS English-Sinhala](https://opus.nlpl.eu/opusapi?source=en&target=si&preprocessing=moses&version=latest)
- Instruction and evaluation: [UltraChat-Sinhala](https://huggingface.co/datasets/ThisenEkanayake/UltraChat-Sinhala), [ihalage](https://huggingface.co/datasets/ihalage/sinhala-instruction-finetune-large), [Bactrian-X](https://huggingface.co/datasets/MBZUAI/Bactrian-X), [Aya Dataset](https://huggingface.co/datasets/CohereLabs/aya_dataset), [Global-MMLU data](https://huggingface.co/datasets/CohereLabs/Global-MMLU), [SIB-200](https://huggingface.co/datasets/Davlan/sib200), [XL-Sum](https://github.com/csebuetnlp/xl-sum), [SinFoS (arXiv 2602.09866)](https://arxiv.org/abs/2602.09866), [SiMTEB](https://huggingface.co/datasets/sinhala-nlp/SiMTEB-NSina-Retrieval)
- Models: [SinLlama](https://huggingface.co/polyglots/SinLlama_v01), [SinhalaLLM-1.7B](https://huggingface.co/namindu94/SinhalaLLM-1.7B), [Sinhala-NanoLlama-250M](https://huggingface.co/rasikarsw/Sinhala-NanoLlama-250M-Instruct-GGUF), [Gemma 4 E4B fine-tune](https://huggingface.co/sinhala-mmlu/gemma-4-e4b-sinhala-mmlu), [NLLB-200](https://huggingface.co/facebook/nllb-200-distilled-600M), [MADLAD-400-3B](https://huggingface.co/google/madlad400-3b-mt), [model listing](https://huggingface.co/api/models?search=sinhala&sort=downloads&direction=-1&limit=100), [tokenizer card](https://huggingface.co/RavinduPabasara/sinhala-bpe-32k)
- Speech: [OpenSLR 52](https://www.openslr.org/52/), [OpenSLR 30](https://www.openslr.org/30/), [WorldSpeech](https://huggingface.co/datasets/disco-eth/WorldSpeech), [FLEURS](https://huggingface.co/datasets/google/fleurs), [Whisper fine-tune card](https://huggingface.co/heymeowcat/whisper-small-sinhala), [Qwen3-ASR fine-tune](https://huggingface.co/Nerdstorm/Qwen3-ASR-0.6B-Sinhala-8bit)

**Tools, products and organisations**

- [sinling](https://pypi.org/pypi/sinling/json), [sinlib](https://pypi.org/pypi/sinlib/json), [spaCy Sinhala](https://api.github.com/repos/explosion/spaCy/contents/spacy/lang/si), [Stanza resources](https://raw.githubusercontent.com/stanfordnlp/stanza-resources/main/resources_1.10.0.json), [Open-SL converter](https://github.com/Open-SL/sinhala-unicode-converter)
- [Azure speech languages](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support), [Google Cloud speech-to-text](https://docs.cloud.google.com/speech-to-text/docs/speech-to-text-supported-languages), [Dialog AI](https://dialog.lk/news/dialog-launches-sri-lankas-first-trilingual-ai-portal), [Arcana](https://dialog.lk/news/dialog-and-rime-labs-launch-arcana), [SinhalaVITS](https://huggingface.co/dialoglk/SinhalaVITS-TTS-M2), [Sigiri.Ai](https://www.ft.lk/it-telecom-tech/Sigiri-Ai-launches-first-ever-Sinhala-and-Tamil-Large-Language-Models/50-769456)
- [sinhala-nlp organisation](https://huggingface.co/sinhala-nlp), [grants page](https://nisansads.staff.uom.lk/Group/grants.php), [adoption survey](https://www.dailymirror.lk/news-features/More-Sri-Lankans-Are-Turning-to-AI-for-Answers-But-Can-Every-Answer-Be-Trusted/131-347522), [The Morning](https://www.themorning.lk/articles/olN9BzWpCKMuXt1eTCHz), [Gemma model search](https://huggingface.co/api/models?search=gemma+sinhala&sort=downloads&direction=-1&limit=15)

**Supplements of this paper**

- Kasun Benthara. 2026. [Supplement B1: Sinhala token cost in 23 tokenizers](https://github.com/kasunben/sinhala-llm-landscape/blob/main/supplements/b1-token-cost/README.md). In the repository of this paper.
- Kasun Benthara. 2026. [Supplement B2: Sinhala multiple-choice accuracy of open models](https://github.com/kasunben/sinhala-llm-landscape/blob/main/supplements/b2-mcq-accuracy/README.md). In the repository of this paper.
