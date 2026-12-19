# Sinhala language support in large language models

A report on how well current large language models handle Sinhala, what open resources exist (papers, benchmarks, datasets, models, speech data and tools), and which gaps remain. Status as of December 2026.

**Read it:** [PDF](paper/sinhala-llm-landscape.pdf) · [Markdown](paper/sinhala-llm-landscape.md)

**Version 0.1.1** (December 2026). This is a living report: later versions add new measurements. Version 0.1.1 adds the first, as a supplement: [B1, Sinhala token cost in 14 tokenizers](supplements/b1-token-cost/README.md). The paper text is unchanged from 0.1. See the [changelog](CHANGELOG.md).

## Main findings

- Closed frontier models and the largest open-weight models answer Sinhala questions well. In a December 2026 benchmark with native-speaker annotation, question-answering accuracy is 97.0% for Claude-Opus-4.6 and 93.0% for DeepSeek-V4-Pro, against 38.7% for Llama-3.1-8B.
- Few vendor pages name Sinhala. Among the pages read, only Qwen3 and Aya 101 list it.
- Sinhala costs 3.3 to 5.6 tokens per word in three widely used tokenizers.
- **New in Supplement B1:** for the same text, Sinhala needs 1.2 to 12.4 times the English tokens, depending on the tokenizer (14 tokenizers measured on FLORES+). Gemma 3 and 4 are the cheapest general models at 2.3 times; Mistral's tokenizer has no Sinhala tokens and needs 12.4 times.
- Open Sinhala work is small, and most instruction data is machine-translated from English.
- The report names six gaps. The first is the lack of a current, independent Sinhala baseline for open models such as Gemma 3 and 4.

## Contents

| Path | What it is |
|---|---|
| `paper/` | The report as PDF and Markdown, and its figure |
| `paper/references.bib` | BibTeX for the 23 papers the report cites, with metadata from the arXiv API, the ACL Anthology and Crossref |
| `claims/landscape-claims.csv` | One row per checkable claim (a sentence or table row with a figure, a quote or a link) and the result of the page check |
| `scripts/01-extract-claims.py` | Lists the checkable claims of a report and the pages they cite |
| `scripts/02-check-pages.py` | Fetches each cited page once and tests whether each figure or quote appears on it |
| `scripts/03-token-cost.py` | Measures Sinhala token cost for any tokenizer (Supplement B1) |
| `supplements/` | Measurements made after the paper, each with its report, results and file hashes ([index](supplements/README.md)) |

## How it was made

The evidence was gathered in December 2026 from public web pages by AI research agents (Claude, by Anthropic), under the author's direction. A further agent wrote a longer report from their notes, and this paper condenses it. The paper's Section 2 and its AI-assistance statement give the details.

The figures were checked in two ways:

1. **By script.** The scripts in `scripts/` fetched each cited page once (138 of 146 pages were readable) and tested whether each figure or quote appears on it. Of 84 claim rows with a figure or quote, 64 matched, 17 did not fully match and 3 cite no page. A match shows only that a number is on the page, not that the text reads it correctly.
2. **By the author.** The author checked every link and search by hand, including the figures of the 17 rows the script could not match.

The claims file was made from the longer underlying report, so some rows cover text that this paper does not include. Its `person_status` and `person_note` columns are empty: the author's hand check was not recorded row by row.

The scripts read only public pages, one request per page, at least 3 seconds apart per host, and they obey `robots.txt`. Run their self-tests with:

```bash
python3 -I scripts/01-extract-claims.py --selftest
```

```bash
python3 -I scripts/02-check-pages.py --selftest
```

```bash
python3 -I scripts/03-token-cost.py --self-test
```

## Corrections

Facts about Sinhala support change quickly. If a figure is wrong or out of date, please open an issue with the source.

## How to cite

Use the "Cite this repository" button on GitHub, or the entry in [`CITATION.cff`](CITATION.cff). Releases are to be archived on Zenodo, each with its own DOI; the DOI will be added here once the first one exists.

## Licence

- The report text and figure, and the supplements (text, figures and result tables): [CC BY 4.0](LICENSE-text)
- The scripts: [MIT](LICENSE)
- The claims file quotes and links third-party pages. Those pages keep their own licences.
