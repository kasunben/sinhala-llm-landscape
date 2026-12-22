# Register of the models we considered

One row for each Hugging Face model that we found when we chose the models for the supplements, with the decision and the reason. The register shows which models we tested, which we did not test, and why. A model that is not tested here is not judged as bad: the reason says only why it is not in a measurement now.

The register was made on 22 December 2026. Each row says when its data was read.

## How the list was made

On 22 December 2026 we read the Hugging Face model API with five searches:

| Search | API query |
|---|---|
| Sinhala-named text models | `search=sinhala`, `pipeline_tag=text-generation`, by downloads, first 100 |
| Text models tagged Sinhala | `language=si`, `pipeline_tag=text-generation`, by downloads, first 200 |
| Newest Sinhala-named models | `search=sinhala`, by creation date, newest 100 |
| SinLlama derivatives | `search=sinllama`, first 50 |
| Sinhala text-to-text models | `search=sinhala`, `pipeline_tag=text2text-generation`, first 50 |

The searches found 419 different models. The owner named one more, a speech model. For each of the 420 models we then read the API entry (`/api/models/<id>`): revision, downloads, licence, task, base model, creation date, access and the file list. No model files were downloaded for this register.

The searches miss models that do not have "sinhala" or "sinllama" in the name and do not have the `si` tag. If you know a model that is not here, please open an issue.

## Columns of `models.csv`

| Column | Content |
|---|---|
| `model`, `url` | The Hugging Face id and its page |
| `revision` | The commit that was read |
| `read_on` | The date the API entry was read |
| `downloads` | The download count on that date (Hugging Face counts the last 30 days) |
| `licence` | From the model card; "none stated" when the card has none |
| `task`, `base_model`, `created`, `gated` | From the API entry |
| `tokenizer` | Own, extended or the same as the base model, and how we know |
| `found_by` | The search that found the model, or "named by the owner" |
| `decision` | See below |
| `reason` | Why, in one sentence |
| `evidence` | "card and files read" (a person read the model card and the files), or "API metadata and file list only" |

## Decisions

| Decision | Models | Rule |
|---|---|---|
| tested | 15 | In B1, B2, B3 or more than one. The reason gives the date and what was measured. |
| candidate (B1) | 0 | Older Sinhala GPT-2 and GPT-Neo models with their own Sinhala tokenizer files. Too small and not instruction-tuned for B2; their tokenizers can go into B1. All were measured or found identical on 22 December 2026. |
| later (B3) | 40 | Trained for SinhalaMMLU (mostly the teams of the SinhalaMMLU shared task). They belong with measurement B3. B3 tested one of them (`sinhala-mmlu/gemma-4-e4b-sinhala-mmlu`); the others are not tested yet (see [DECISIONS.md](../supplements/DECISIONS.md)). |
| not tested | 319 | General multilingual models with the `si` tag (not Sinhala models; general models are chosen by family, from the served models and the main providers), copies or quantizations of a tested model, and fine-tunes or adapters with few downloads and the base model's tokenizer. |
| out of scope | 46 | Speech, OCR, language-identification and classifier models. B1 and B2 measure text models. |

Most decisions rest only on the API entry: the name, the task tag, the file list and the download count. The `evidence` column says so for each row. Rows with "card and files read" were checked by a person.

## Changes

- 2026-12-22: first version, 420 models.
- 2026-12-22: `sinhala-mmlu/gemma-4-e4b-sinhala-mmlu` changed from "later (B3)" to "tested" (measurement B3).
