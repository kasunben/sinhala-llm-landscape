# Changelog

## Version plan

From 22 December 2026, the working versions are 1.x. They are not tagged and not released. More measurements are added under 1.x. When they are complete, the paper text is updated fully, and version 2.0 is tagged and released at one time, with a new Zenodo DOI. Version 2.0 is that release.

## 2.0 (December 2026)

The first release after 0.1.3. It contains the working versions 1.0 to 1.3 and updates the paper text with the results of all five supplements.

- Paper: version 2.0. The results of B3, B4 and B5 added to the abstract, the introduction, Section 3.2, a new Section 3.3 ("Our measurements: knowledge, translation and system messages"), Section 4.2, the model table in Section 5.2 (SinLlama, `ihalage/llama3-sinhala` and the Gemma 4 E4B fine-tune), gaps 1 and 2, the discussion (a new paragraph), the limitations, the conclusion, the AI-assistance statement and the version paragraph. chrF++, COMET and quantized model files are explained where they are first used. Belebele in the abstract links to its paper.
- References: NLLB Team (2022), Popović (2017) and Rei et al. (2022) added to the paper and to `paper/references.bib` (now 26 entries), and Supplements B3 to B5 added to the list of supplements.
- Paper Markdown: exported from the paper's editor and tidied as before (the figure and its caption kept, split links joined, list markers made the same).
- `README.md` and `CITATION.cff`: version 2.0.

## 1.3 (working version, not released)

Adds the fifth supplement. The paper text is unchanged.

- `supplements/b5-system-message/`: measurement B5, system messages in Sinhala, 12 open models, measured on 2026-12-25 and 2026-12-26. Each model got 472 requests: 80 with no system message, 80 with a system message in English that sets Sinhala as the default, 80 with the same message in Sinhala, 20 instructions in a system message in English and 20 in Sinhala, and 192 repeats at temperature 0.7. A report (in ASD Simplified Technical English) with one figure, the results as CSV (language label and checks of each reply, pass rates with Wilson intervals, exact McNemar tests), all prompts and all 5,664 replies, the run records (84 runs), the blind rating page with its key and the author's ratings of 96 replies, and steps to check the results. The English system message increased the replies in the expected language for 8 of 12 models (p < 0.001); the Sinhala message was significantly worse than the English one for Llama 3 8B Instruct, Ministral 3 8B, Gemma 4 12B and gpt-oss-20b. The author rated 58 of 96 replies in Sinhala script as broken Sinhala.
- `scripts/10-system-message.py`: new. Runs a model on the B5 prompts, labels the language of each reply by script, checks 20 instruction types, calculates the scores and makes the blind rating page. Self-test: 79 checks.
- `scripts/11-check-b5.py` and `supplements/b5-system-message/CHECKING.md`: a script and a guide for readers, to check the results of B5 without a GPU. All checks: same, 0 different.
- `supplements/DECISIONS.md`: the B5 decisions.

## 1.2 (working version, not released)

Adds the fourth supplement. The paper text is unchanged.

- `supplements/b4-translation/`: measurement B4, Sinhala translation by 12 open models on the 1,012 FLORES+ devtest sentences, English to Sinhala and Sinhala to English, measured on 2026-12-23 and 2026-12-24. A report (in ASD Simplified Technical English) with one figure, the results as CSV (chrF++ with bootstrap intervals and paired differences, COMET, checks on each reply), one file for each run with the scores and chrF++ statistics of each sentence and the SHA-256 of each reply but no text, the run records (`runs/`, 24 runs), the SHA-256 of the input files, and steps to check the results. Gemma 4 26B is the best model from English to Sinhala (chrF++ 48.74, COMET 0.9096). From Sinhala to English, Muse Glimmer 1.5 30B (60.06) and Gemma 4 26B (59.85) are at the same level. Each general model is 10 to 27 chrF++ points lower into Sinhala than out of Sinhala.
- `scripts/08-translate.py`: new. Pairs the FLORES+ sentences, runs a model, and calculates chrF++ (sacrebleu 2.6.0) and COMET (`Unbabel/wmt22-comet-da`). The public CSV also has the chrF++ statistics of each sentence.
- `scripts/09-check-b4.py` and `supplements/b4-translation/CHECKING.md`: a script and a guide for readers, to check the results of B4 against the FLORES+ files, without a GPU. All checks: 9 same, 0 different.
- `supplements/DECISIONS.md`: the B4 decisions.

## 1.1 (working version, not released)

Adds the third supplement. The paper text is unchanged.

- `supplements/b3-sinhalammlu/`: measurement B3, Sinhala knowledge of 15 open models on the 1,734 public SinhalaMMLU questions (Easy), measured on 2026-12-22. A report (in ASD Simplified Technical English) with one figure, the results as CSV, the replies of each model with the run records (`runs/`, 22 runs; replies longer than 8 characters replaced by their letter and a SHA-256), the identifier, correct letter and SHA-256 of each question without its text, the SHA-256 of the input files, and steps to check the results. The best model is Gemma 4 26B (66.6%), then Muse Glimmer 1.5 30B (59.6%). Each model above the random level is 6 to 31 points lower than on Belebele in Sinhala. The SinhalaMMLU fine-tune of Gemma 4 E4B (53.5%) is not better than Gemma 4 E4B (53.3%) without thinking.
- `scripts/04-mcq-accuracy.py`: reads the SinhalaMMLU files (`prepare sinhala-mmlu`), adds the categories to the scores, and counts a probability reply without probabilities as invalid, not as an error. New self-tests.
- `scripts/07-check-b3.py` and `supplements/b3-sinhalammlu/CHECKING.md`: a script and a guide for readers, to check the results of B3 against the SinhalaMMLU files, without a GPU. All checks: 120 same, 0 different.
- `supplements/DECISIONS.md`: the B3 decisions. `register/`: `sinhala-mmlu/gemma-4-e4b-sinhala-mmlu` is now tested.

## 1.0 (working version, not released)

Adds Sinhala models from the community to the two supplements: eight tokenizers to B1 and four models to B2. Starts to add the results of B1 and B2 to the paper text.

- Paper: the results of B1 and B2 added to the abstract and to Sections 1, 4.1, 4.2, 5.2 (the model table), 6, 7, 8 and 9, and to the AI-assistance statement. The version line says 1.0 (working version, not released).
- Supplement B1: two tokenizers added, now 17 (measured 2026-12-22). NanoLlama 250M (`rasikarsw/Sinhala-NanoLlama-250M-Instruct-GGUF`) needs 1.37 tokens for each Sinhala word on FLORES+, the lowest measured, and keeps each zero-width joiner; its tokens were decoded with the llama.cpp server. SinhalaLLM 1.7B (`namindu94/SinhalaLLM-1.7B`) needs 1.55. `Captainsl/SinhalaLLM` has the SinLlama tokenizer, so it is not a new tokenizer. New Finding 8; the two CSV files and `files.sha256` have the new rows.
- Supplement B2: the same three models on Belebele (measured 2026-12-22). All three are at the random level in Sinhala: NanoLlama 250M 28.7% and SinhalaLLM 1.7B 24.3% with letter probabilities; `Captainsl/SinhalaLLM` (100 questions) gives no answer letters. New Finding 12. Nine runs added to `runs/` (now 55), with the CSV rows and model hashes.
- Supplement B1, figure: SinhalaLLM 1.7B added to the ratio figure (1.16, the lowest); now 15 tokenizers in the figure.
- Supplement B1: six more community tokenizers, now 23 (measured 2026-12-22): NanoGPT 98M (1.52 tokens for each Sinhala word, each joiner kept) and five older Sinhala GPT-2 and GPT-Neo tokenizers. Four of them need about 4.2 tokens for each word, because the GPT-2 pre-tokenizer splits the text before each vowel sign; `Suchinthana/sinhala-gpt-neo` has the English GPT-Neo tokenizer (16.57). New Finding 9; four of them added to the ratio figure, now 19 tokenizers in the figure (1.2 to 12.7 times).
- Supplement B2: `ihalage/llama3-sinhala` on Belebele (measured 2026-12-22): 49.2% in Sinhala and 81.2% in English in chat, below Llama 3 8B Instruct (55.7%, 86.4%); 55.1% in Sinhala with the prompt as plain text. Its Sinhala run with probabilities in chat is not complete (40 questions with no answer) and is not in the results. New Finding 13 and Summary item 9. Four runs added to `runs/` (now 59).
- `supplements/DECISIONS.md`: new. A log of each model, tokenizer, test or figure item that was left out or tested in a different way, with the reason.
- `scripts/06-check-b2.py` and `CHECKING.md`: the new runs are checked; a third public tokenizer (`Captainsl/SinhalaLLM`) for check 4. All checks: 204 same, 0 different (with the `ihalage/llama3-sinhala` rows).
- `register/`: a list of the 420 Hugging Face models that we considered for the supplements (read 2026-12-22), with the decision and the reason for each.

## 0.1.3 (December 2026)

Adds one tokenizer to the first supplement and changes one sentence of the second. The paper text is unchanged.

- Supplement B1: SinhalaLM added, the 15th tokenizer (measured 2026-12-22). Its `tokenizer.json` does not load, so `scripts/03-token-cost.py` has a new option, `--word-bpe`, with our own copy of its procedure (with a self-test). It needs 2.64 tokens for each Sinhala word on FLORES+, second after SinLlama, but its vocabulary has no zero-width joiner: it removes each one. Finding 6 is now limited to the tokenizers of general models, and Finding 7 is new. The two CSV files and `files.sha256` have the new rows.
- Supplement B2, Problem: the first sentence is less absolute. It now says that we found no independent measurement, not that none exists.

## 0.1.2 (December 2026)

Adds the second supplement. The paper text is unchanged.

- `supplements/b2-mcq-accuracy/`: measurement B2, Sinhala multiple-choice accuracy of eleven open models, measured on 2026-12-19 to 2026-12-21. A report (in ASD Simplified Technical English) with three figures, one Belebele question as an example, the results as CSV, the replies of each model to each question with the run records (`runs/`, 46 runs), the SHA-256 of the input files, and steps to check the results. On Belebele, eight chat models are 7.8 to 57.3 points less accurate in Sinhala than in English. The best in Sinhala are Gemma 4 26B (86.4%) and Inkling 2 Mini (86.1%).
- `scripts/04-mcq-accuracy.py` and `scripts/05-merge-adapter.py`: the scripts of B2, each with a self-test.
- `scripts/06-check-b2.py` and `supplements/b2-mcq-accuracy/CHECKING.md`: a script and a guide for readers, to check the results of B2 against the public question files, without a GPU.

## 0.1.1 (December 2026)

Adds the first supplement. The paper text is unchanged.

- `supplements/b1-token-cost/`: measurement B1, Sinhala token cost in 14 tokenizers, measured on 2026-12-19. A report (in ASD Simplified Technical English) with one figure, the results as CSV, and the SHA-256 of every input file. For the same FLORES+ text, Sinhala needs 1.18 to 12.41 times the English tokens; Gemma 3 and 4 need 2.28 times. Every tokenizer that can decode gave the text back exactly, with every zero-width joiner.
- `scripts/03-token-cost.py`: the script of B1, with a self-test.
- `supplements/README.md`: index of supplements.

## 0.1.0 (December 2026)

First public version.

- The report as PDF and Markdown, with one figure (Sinhala question-answering accuracy for 14 models, from HalluSination).
- The claims file and the two scripts of the page check: 64 of 84 claim rows with a figure or quote matched their cited pages by script; the author checked the rest by hand.
- `paper/references.bib`: BibTeX for the 23 papers cited, from the arXiv API, the ACL Anthology and Crossref (fetched 2026-12-19).
