# Sinhala language support in large language models

A report on how well current large language models handle Sinhala, what open resources exist (papers, benchmarks, datasets, models, speech data and tools), and which gaps remain. Status as of December 2026.

**Read it:** [PDF](paper/sinhala-llm-landscape.pdf) · [Markdown](paper/sinhala-llm-landscape.md) · DOI: [10.5281/zenodo.25425553](https://doi.org/10.5281/zenodo.25425553)

**Version 0.1.3** (December 2026). This is a living report: later versions add new measurements, as supplements. Version 0.1.1 added [B1, Sinhala token cost in 14 tokenizers](supplements/b1-token-cost/README.md). Version 0.1.2 added [B2, Sinhala multiple-choice accuracy of eleven open models](supplements/b2-mcq-accuracy/README.md). Version 0.1.3 adds SinhalaLM to B1 as the 15th tokenizer. The working version, 1.0 (not released), adds Sinhala models from the community to B1 (eight tokenizers) and B2 (four models), and starts to add the B1 and B2 results to the paper text. The working version 1.1 adds [B3, Sinhala knowledge of open models on SinhalaMMLU](supplements/b3-sinhalammlu/README.md). The working version 1.2 adds [B4, Sinhala translation by open models on FLORES+](supplements/b4-translation/README.md). The working version 1.3 adds [B5, system messages in Sinhala](supplements/b5-system-message/README.md). Versions 1.x are working versions in this repository: they are not tagged and not released. When the planned measurements are complete, the paper is updated fully and version 2.0 is released, with a new DOI. See the [changelog](CHANGELOG.md).

## Main findings

- Closed frontier models and the largest open-weight models answer Sinhala questions well. In a December 2026 benchmark with native-speaker annotation, question-answering accuracy is 97.0% for Claude-Opus-4.6 and 93.0% for DeepSeek-V4-Pro, against 38.7% for Llama-3.1-8B.
- Few vendor pages name Sinhala. Among the pages read, only Qwen3 and Aya 101 list it.
- Sinhala costs 3.3 to 5.6 tokens per word in three widely used tokenizers.
- **Supplement B1:** for the same text, Sinhala needs 1.2 to 12.4 times the English tokens, depending on the tokenizer (14 tokenizers measured on FLORES+). Gemma 3 and 4 are the cheapest general models at 2.3 times; Mistral's tokenizer has no Sinhala tokens and needs 12.4 times. SinhalaLM, a small model trained only for Sinhala, has a cheap tokenizer that removes each zero-width joiner, so words such as ශ්‍රී are damaged. NanoLlama 250M, also trained only for Sinhala, has the lowest Sinhala cost measured (1.37 tokens per word) and keeps each joiner. Older Sinhala GPT-2 tokenizers need about 4.2 tokens per word, because the GPT-2 pre-tokenizer splits the text before each Sinhala vowel sign.
- **New in Supplement B2:** on the same 900 reading questions (Belebele), eight open chat models are correct on 34.4 to 86.4% in Sinhala and on 86.4 to 96.2% in English, without reasoning. Gemma 4 26B (86.4%) and Inkling 2 Mini (86.1%) are the best in Sinhala. SinLlama, a Llama 3 8B extended for Sinhala, is not better than Llama 3 8B in Sinhala on this test. Three small Sinhala models from the community are at the random level in Sinhala, and `ihalage/llama3-sinhala`, a Sinhala training of Llama 3 8B, is lower than Llama 3 8B Instruct in both languages.
- Open Sinhala work is small, and most instruction data is machine-translated from English.
- **New in Supplement B3:** on the 1,734 public SinhalaMMLU questions, written in Sinhala for Sri Lankan school examinations, the best open model, Gemma 4 26B, is correct on 66.6%. Each model above the random level is 6 to 31 points lower than on Sinhala reading (Belebele). A SinhalaMMLU fine-tune of Gemma 4 E4B is not better than Gemma 4 E4B without thinking.
- **New in Supplement B4:** on the 1,012 FLORES+ devtest sentences, Gemma 4 26B translates best from English to Sinhala (chrF++ 48.7). Each general model is 10 to 27 chrF++ points lower into Sinhala than out of Sinhala. The Sinhala fine-tunes write Sinhala, but they reply in Sinhala when asked for English.
- **New in Supplement B5:** a system message in English makes 8 of 12 open models reply in Sinhala to English questions; the same message written in Sinhala works significantly less well for four of them. A blind rating by the author found 58 of 96 replies in Sinhala script to be broken Sinhala; only Inkling 2 Mini and Gemma 4 26B wrote natural Sinhala in most rated replies.
- The report names six gaps. The first is the lack of a current, independent Sinhala baseline for open models such as Gemma 3 and 4. Supplement B2 is a first step to fill it.

## Contents

| Path | What it is |
|---|---|
| `paper/` | The report as PDF and Markdown, and its figure |
| `paper/references.bib` | BibTeX for the 23 papers the report cites, with metadata from the arXiv API, the ACL Anthology and Crossref |
| `claims/landscape-claims.csv` | One row per checkable claim (a sentence or table row with a figure, a quote or a link) and the result of the page check |
| `scripts/01-extract-claims.py` | Lists the checkable claims of a report and the pages they cite |
| `scripts/02-check-pages.py` | Fetches each cited page once and tests whether each figure or quote appears on it |
| `scripts/03-token-cost.py` | Measures Sinhala token cost for any tokenizer (Supplement B1) |
| `scripts/04-mcq-accuracy.py` | Measures the accuracy of a local model on Belebele and Global-MMLU (Supplement B2) and SinhalaMMLU (Supplement B3) |
| `scripts/05-merge-adapter.py` | Merges a SinLlama adapter into Llama 3 8B (Supplement B2) |
| `scripts/06-check-b2.py` | Checks the results of Supplement B2 against the public question files ([guide](supplements/b2-mcq-accuracy/CHECKING.md)) |
| `scripts/07-check-b3.py` | Checks the results of Supplement B3 against the SinhalaMMLU files ([guide](supplements/b3-sinhalammlu/CHECKING.md)) |
| `scripts/08-translate.py` | Runs a local model on FLORES+ translation and calculates chrF++ and COMET (Supplement B4) |
| `scripts/09-check-b4.py` | Checks the results of Supplement B4 against the FLORES+ files ([guide](supplements/b4-translation/CHECKING.md)) |
| `scripts/10-system-message.py` | Runs a local model with and without a system message, labels the reply language, checks instructions and makes the blind rating page (Supplement B5) |
| `scripts/11-check-b5.py` | Checks the published results of Supplement B5 ([guide](supplements/b5-system-message/CHECKING.md)) |
| `supplements/` | Measurements made after the paper, each with its report, results and file hashes ([index](supplements/README.md)) |
| `register/` | Every Hugging Face model that we considered for the supplements, with the decision and the reason ([list](register/README.md)) |

## How it was made

The evidence was gathered in December 2026 from public web pages by AI research agents (Claude, by Anthropic), under the author's direction. A further agent wrote a longer report from their notes, and this paper condenses it. The paper's Section 2 and its AI-assistance statement give the details.

The figures were checked in two ways:

1. **By script.** The scripts in `scripts/` fetched each cited page once (138 of 146 pages were readable) and tested whether each figure or quote appears on it. Of 84 claim rows with a figure or quote, 64 matched, 17 did not fully match and 3 cite no page. A match shows only that a number is on the page, not that the text reads it correctly.
2. **By the author.** The author checked every link and search by hand, including the figures of the 17 rows the script could not match.

The claims file was made from the longer underlying report, so some rows cover text that this paper does not include. Its `person_status` and `person_note` columns are empty: the author's hand check was not recorded row by row.

Scripts 01 and 02 read only public pages, one request per page, at least 3 seconds apart per host, and they obey `robots.txt`. Run the self-tests with:

```bash
python3 -I scripts/01-extract-claims.py --selftest
```

```bash
python3 -I scripts/02-check-pages.py --selftest
```

```bash
python3 -I scripts/03-token-cost.py --self-test
```

```bash
python3 -I scripts/04-mcq-accuracy.py --self-test
```

This one needs PyTorch, Transformers, PEFT and safetensors:

```bash
python3 -I scripts/05-merge-adapter.py --self-test
```

```bash
python3 -I scripts/06-check-b2.py --self-test
```

## Corrections

Facts about Sinhala support change quickly. If a figure is wrong or out of date, please open an issue with the source.

## How to cite

Use the "Cite this repository" button on GitHub, or the entry in [`CITATION.cff`](CITATION.cff). Each release is archived on Zenodo with its own DOI:

- All versions (always the latest): [10.5281/zenodo.25425553](https://doi.org/10.5281/zenodo.25425553)
- Version 0.1.2: [10.5281/zenodo.25522133](https://doi.org/10.5281/zenodo.25522133)

Cite the DOI of all versions, or the DOI of the version that you used if a later version changes a result.

## Licence

- The report text and figure, and the supplements (text, figures and result tables): [CC BY 4.0](LICENSE-text)
- The scripts: [MIT](LICENSE)
- The claims file quotes and links third-party pages. Those pages keep their own licences.
