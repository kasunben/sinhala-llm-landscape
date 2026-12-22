# How to check the results of Supplement B3

This guide is for readers who want to check that the results in [Supplement B3](README.md) come from the SinhalaMMLU questions. It also tells what the checks cannot show.

You do not need a GPU or a model. You need Python 3, `curl`, a Hugging Face account, and approximately 5 MB of free disk space. The script [`scripts/07-check-b3.py`](../../scripts/07-check-b3.py) does all the checks.

## What the checks show

| Check | What it shows | What you need |
| --- | --- | --- |
| 1. File hashes | Your downloaded question files are the files that we used. | The question files |
| 2. Item file | The script made the questions for each run from these files. Each run record names the SHA-256 of the item file. Each row of `results/items.csv` has the correct letter and the SHA-256 of its question. | The question files |
| 3. Scores | Each run has one reply to each question. The scores in `results/` come from these replies. The script scores a run only if its item file passed check 2. | The question files |
| 4. Token counts | For 3 runs, the models read the downloaded Sinhala text. | One or two tokenizer files and the `tokenizers` package |

Checks 1 to 3 show that the files agree with each other. They do not show that a model made the replies. Check 4 is stronger: the number of tokens of each prompt depends on the exact text. Without the Sinhala text, a person cannot know these numbers.

## Step 1: Get the repository and the question files

Do these steps on your computer, in a new, empty folder. Do not put the downloaded files in the repository folder: their licence (CC BY-NC-ND 4.0) is not the licence of this repository. Do not publish the downloaded files.

```bash
git clone https://github.com/kasunben/sinhala-llm-landscape.git
```

SinhalaMMLU is gated. Do these steps before the download:

1. Sign in to Hugging Face, open [naist-nlp/SinhalaMMLU](https://huggingface.co/datasets/naist-nlp/SinhalaMMLU), and accept the terms of the dataset.
2. Make a token with the "Read" role in the settings of your account (Access Tokens).

Then download the 15 files of revision `f59f5551` (1.7 MB in total). The commands read the file names from [`results/files.sha256`](results/files.sha256). The token is read without echo, and it is not written to a file or to the command line.

```bash
read -rsp "Hugging Face token: " HF_TOKEN; echo
```

```bash
grep -o 'naist-nlp/SinhalaMMLU/.*' sinhala-llm-landscape/supplements/b3-sinhalammlu/results/files.sha256 | sed 's|naist-nlp/SinhalaMMLU/||' | while read -r f; do mkdir -p "SinhalaMMLU/$(dirname "$f")"; printf 'Authorization: Bearer %s\n' "$HF_TOKEN" | curl -sSL --fail -H @- -o "SinhalaMMLU/$f" "https://huggingface.co/datasets/naist-nlp/SinhalaMMLU/resolve/f59f5551d6e8036edee7765997e15e6a003ea4b0/$f" && echo "ok $f"; sleep 1; done
```

```bash
unset HF_TOKEN
```

The folder `SinhalaMMLU` now has `README.md` and the folder `TEST/easy/` with 14 JSON files. Open one file in a text editor. Each entry is one question in Sinhala, with four answers.

**Note:** we downloaded these files on 22 December 2026, with a script that sends the same requests. We did not run the commands above with a new account. We tested that they read the 15 correct file names. If the authors change the files at a new revision, the revision `f59f5551` still gives the old files.

## Step 2: Do the first checks by hand (optional)

Do this step if you want to see how the checks work. The script in step 3 does the same checks.

1. Calculate the SHA-256 of the science file. On macOS, use `shasum -a 256` in place of `sha256sum`.

   ```bash
   sha256sum SinhalaMMLU/TEST/easy/science_stem_easy_f_163.json
   ```

   The result must be `e7b5c72e937fddac36413001932825e964b346f35a4adf7ea93b1cdd3600a781`. This value is in [`results/files.sha256`](results/files.sha256).

2. Make the item file, the questions in the form that the tests used:

   ```bash
   python3 -I sinhala-llm-landscape/scripts/04-mcq-accuracy.py prepare sinhala-mmlu SinhalaMMLU/TEST/easy sinhalammlu-easy.jsonl
   ```

   The script prints `1734 items` and `SHA-256 ed65ad20c8dad79a5bf11300d5ce7277386fd83f215064fdec04c02b803688ab`. Open a run record, for example `runs/gemma-4-26B-A4B.sinhalammlu-easy.run.json`. Its field `items_sha256` has the same value.

3. Calculate one score again from the saved replies:

   ```bash
   python3 -I sinhala-llm-landscape/scripts/04-mcq-accuracy.py score sinhalammlu-easy.jsonl sinhala-llm-landscape/supplements/b3-sinhalammlu/runs/gemma-4-26B-A4B.sinhalammlu-easy.answers.jsonl
   ```

   The result must be 1,154 of 1,734 correct (66.6%), as in [`results/sinhalammlu-easy.csv`](results/sinhalammlu-easy.csv).

4. Look at one reply. Each line of an `.answers.jsonl` file has the identifier of a question (`id`), the reply of the model (`reply`) and the length of the prompt in tokens (`prompt_tokens`). The identifier is the name of the file and the question number (`q_no`) in that file. Thus, you can find the Sinhala question for each reply. If a line has the field `reply_removed`, the full reply was longer than 8 characters, and the public file has only the letter that the scoring rule read from it (see the README).

## Step 3: Run the check script

Checks 1 to 3 need only Python:

```bash
python3 -I sinhala-llm-landscape/scripts/07-check-b3.py --data SinhalaMMLU
```

The script prints one line for each check:

- `same`: the check agrees with the published files.
- `different`: the check does not agree. Please tell us in a [GitHub issue](https://github.com/kasunben/sinhala-llm-landscape/issues).
- `skipped`: you did not give the file that the check needs.

The last line gives the counts. With the question files only, it is `117 same, 0 different, 0 skipped`. If a check is `different`, the exit status is 1.

## Step 4: Check the token counts (optional)

Three runs made their prompts with a `tokenizer.json`: SinLlama, Llama 3 8B (base) and `ihalage/llama3-sinhala` with the prompt as plain text. The SinLlama tokenizer (19.3 MB) is public, without a sign-in. The Llama 3 tokenizer is available only after you accept the Meta licence.

1. Download the SinLlama tokenizer:

   ```bash
   curl -L -o sinllama-tokenizer.json https://huggingface.co/polyglots/SinLlama_v01/resolve/main/tokenizer.json
   ```

2. Install the `tokenizers` package in a new Python environment:

   ```bash
   python3 -m venv b3-env
   ```

   ```bash
   b3-env/bin/pip install tokenizers
   ```

3. Run all the checks:

   ```bash
   b3-env/bin/python -I sinhala-llm-landscape/scripts/07-check-b3.py --data SinhalaMMLU --tokenizer sinllama-tokenizer.json
   ```

   The script tokenizes each prompt again and compares the count with the saved `prompt_tokens`. The line `same  4. run SinLlama.sinhalammlu-easy: prompt tokens (1734 of 1734 questions agree)` means that all the counts agree. The last line is `118 same, 0 different, 0 skipped`.

If you have the Llama 3 tokenizer (`meta-llama/Meta-Llama-3-8B`, `tokenizer.json`), add a second `--tokenizer` option. Then the script also checks the two runs that used it, and the last line is `120 same, 0 different, 0 skipped`.

We ran all the checks on 22 December 2026, in an empty folder, with the question files and both tokenizers: 120 same, 0 different, 0 skipped.

## Test the check with a wrong file

To see that the check can find a wrong file, change one correct answer in a copy of a question file. For example, in a copy of `science_stem_easy_f_163.json`, change the `answer` of the first question. Then run the script with the copy.

We did this test. The file hash, the item file, the row of the question in `items.csv` and the run records are then `different` (25 lines), and the scores are `skipped`, because the item file did not pass check 2. The line for `items.csv` says `1733 of 1734 questions agree`, so it shows that one question is different.

## Check a model run again (needs a GPU)

To check that a model makes the saved replies, run one model again on some questions with the `run` command of [`04-mcq-accuracy.py`](../../scripts/04-mcq-accuracy.py). It needs a local llama.cpp server. Use the model file that has the SHA-256 in `files.sha256` (in B3 for the two Gemma 4 E4B models, in [Supplement B2](../b2-mcq-accuracy/results/files.sha256) for the other models) and the settings in the run record. Then compare the replies with the saved replies, one question at a time. For a reply with `reply_removed`, compare the SHA-256 of your full reply with the saved SHA-256.

A different model file, llama.cpp version or GPU can change some replies. Thus, a small number of different replies is possible. Many different replies show a problem.

## What the checks cannot show

- **That a run occurred at the time in its record.** No file can show this.
- **The token counts of most runs.** Check 4 is possible only for the 3 runs whose record names a `tokenizer.json`. For the other runs, the llama.cpp server or LiteLLM made and counted the tokens, with the tokenizer in the model file.
- **The full text of the long replies.** The public files have only the letter and a SHA-256 of 4,650 long replies.
- **The runs of Gemma 4 26B and Gemma 4 12B with their exact model files.** We did not record the SHA-256 of these two model files.
