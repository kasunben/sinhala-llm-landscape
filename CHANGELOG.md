# Changelog

## 0.1.4 (not released)

Adds three small Sinhala models from the community to the two supplements. The paper text is unchanged.

- Supplement B1: two tokenizers added, now 17 (measured 2026-12-22). NanoLlama 250M (`rasikarsw/Sinhala-NanoLlama-250M-Instruct-GGUF`) needs 1.37 tokens for each Sinhala word on FLORES+, the lowest measured, and keeps each zero-width joiner; its tokens were decoded with the llama.cpp server. SinhalaLLM 1.7B (`namindu94/SinhalaLLM-1.7B`) needs 1.55. `Captainsl/SinhalaLLM` has the SinLlama tokenizer, so it is not a new tokenizer. New Finding 8; the two CSV files and `files.sha256` have the new rows.
- Supplement B2: the same three models on Belebele (measured 2026-12-22). All three are at the random level in Sinhala: NanoLlama 250M 28.7% and SinhalaLLM 1.7B 24.3% with letter probabilities; `Captainsl/SinhalaLLM` (100 questions) gives no answer letters. New Finding 12. Nine runs added to `runs/` (now 55), with the CSV rows and model hashes.
- Supplement B1, figure: SinhalaLLM 1.7B added to the ratio figure (1.16, the lowest); now 15 tokenizers in the figure.
- `supplements/DECISIONS.md`: new. A log of each model, tokenizer, test or figure item that was left out or tested in a different way, with the reason.
- `scripts/06-check-b2.py` and `CHECKING.md`: the new runs are checked; a third public tokenizer (`Captainsl/SinhalaLLM`) for check 4. All checks: 192 same, 0 different.

## Not released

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
