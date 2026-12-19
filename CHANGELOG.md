# Changelog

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
