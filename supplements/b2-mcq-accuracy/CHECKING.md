# How to check the results of Supplement B2

This guide is for readers who want to check that the results in [Supplement B2](README.md) come from the public Sinhala questions. It also tells what the checks cannot show.

You do not need a GPU or a model. You need Python 3, `curl`, and approximately 50 MB of free disk space. The script [`scripts/06-check-b2.py`](../../scripts/06-check-b2.py) does all the checks. This guide also tells how to do the first checks by hand.

## What the checks show

| Check | What it shows | What you need |
| --- | --- | --- |
| 1. File hashes | Your downloaded question files are the files that we used. | The question files |
| 2. Item files | The script made the questions for each run from these files. Each run record names the SHA-256 of its question file. | The question files |
| 3. Scores | Each run has one reply to each question. The scores in `results/` come from these replies. The script scores a run only if its question file passed check 2. | The question files |
| 4. Token counts | For 12 runs, the models read the downloaded text, in the correct language. | One to three tokenizer files and the `tokenizers` package |

Checks 1 to 3 show that the files agree with each other. They do not show that a model made the replies. Check 3 alone also does not show the language: Belebele has the same correct answers in Sinhala and in English, so the replies give the same score with the two files. Checks 1 and 2 show the language. Check 4 is stronger: the number of tokens of each prompt depends on the exact text. Without the Sinhala text, a person cannot know these numbers.

## Step 1: Get the repository and the question files

Do these steps on your computer, in a new, empty folder. Do not put the downloaded files in the repository folder: their licences are not the licence of this repository.

```bash
git clone https://github.com/kasunben/sinhala-llm-landscape.git
```

```bash
mkdir b2-files
```

Download the two Belebele files (3.3 MB and 0.8 MB). They are public. You do not need a Hugging Face account.

```bash
curl -L -o b2-files/sin_Sinh.jsonl https://huggingface.co/datasets/facebook/belebele/resolve/main/data/sin_Sinh.jsonl
```

```bash
curl -L -o b2-files/eng_Latn.jsonl https://huggingface.co/datasets/facebook/belebele/resolve/main/data/eng_Latn.jsonl
```

If you want to check Global-MMLU too, download its two test files (6.3 MB and 3.9 MB):

```bash
curl -L -o b2-files/gmmlu-si.parquet https://huggingface.co/datasets/CohereLabs/Global-MMLU/resolve/main/si/test-00000-of-00001.parquet
```

```bash
curl -L -o b2-files/gmmlu-en.parquet https://huggingface.co/datasets/CohereLabs/Global-MMLU/resolve/main/en/test-00000-of-00001.parquet
```

Open `b2-files/sin_Sinh.jsonl` in a text editor. Each line is one question in Sinhala, with a passage, the question and four answers.

**Note:** we downloaded these files on 19 December 2026. If Meta or Cohere change them on Hugging Face, the new files have a different SHA-256.

## Step 2: Do the first checks by hand (optional)

Do this step if you want to see how the checks work. The script in step 3 does the same checks.

1. Calculate the SHA-256 of the Sinhala file. On macOS, use `shasum -a 256` in place of `sha256sum`.

   ```bash
   sha256sum b2-files/sin_Sinh.jsonl
   ```

   The result must be `ddad04b2b86750fcffece6041b2cd107e9d1ff22f482e5cb80bf80543a15ebcb`. This value is in [`results/files.sha256`](results/files.sha256).

2. Make the item file, the questions in the form that the tests used:

   ```bash
   python3 -I sinhala-llm-landscape/scripts/04-mcq-accuracy.py prepare belebele b2-files/sin_Sinh.jsonl b2-files/belebele-si.jsonl
   ```

   The script prints `SHA-256 b1098d8f663208ed0148fce7e6e8ff945b5e4f1a80b58f63040793064beb7df3`. Open a Sinhala run record, for example `runs/gemma-4-26B-A4B.belebele-si.run.json`. Its field `items_sha256` has the same value.

3. Calculate one score again from the saved replies:

   ```bash
   python3 -I sinhala-llm-landscape/scripts/04-mcq-accuracy.py score b2-files/belebele-si.jsonl sinhala-llm-landscape/supplements/b2-mcq-accuracy/runs/gemma-4-26B-A4B.belebele-si.answers.jsonl
   ```

   The result must be 778 of 900 correct (86.4%), as in [`results/belebele.csv`](results/belebele.csv).

4. Look at one reply. Each line of an `.answers.jsonl` file has the identifier of a question (`id`), the reply of the model (`reply`) and the length of the prompt in tokens (`prompt_tokens`). The identifier is the link and the question number in the Belebele file. Thus, you can find the Sinhala question for each reply.

## Step 3: Run the check script

For Belebele, checks 1 to 3 need only Python:

```bash
python3 -I sinhala-llm-landscape/scripts/06-check-b2.py --belebele-si b2-files/sin_Sinh.jsonl --belebele-en b2-files/eng_Latn.jsonl
```

Global-MMLU needs the `pyarrow` package. Step 4 tells how to install it.

The script prints one line for each check:

- `same`: the check agrees with the published files.
- `different`: the check does not agree. Please tell us in a [GitHub issue](https://github.com/kasunben/sinhala-llm-landscape/issues).
- `skipped`: you did not give the file that the check needs.

The last line gives the counts. With the two Belebele files, it is `162 same, 0 different, 27 skipped`. If a check is `different`, the exit status is 1.

## Step 4: Check Global-MMLU and the token counts (optional)

Three tokenizers are public, without a sign-in: SinLlama (19.3 MB), SinLlama-Instruct-BactrianX (11.2 MB) and `Captainsl/SinhalaLLM` (19.3 MB). 12 runs used them to make the prompts: SinLlama, SinLlama-Instruct-BactrianX on Llama 3 8B and on SinLlama, and the 100-question run of `Captainsl/SinhalaLLM`.

1. Download the tokenizers:

   ```bash
   curl -L -o b2-files/sinllama-tokenizer.json https://huggingface.co/polyglots/SinLlama_v01/resolve/main/tokenizer.json
   ```

   ```bash
   curl -L -o b2-files/bactrianx-tokenizer.json https://huggingface.co/polyglots/SinLlama-Instruct-BactrianX/resolve/main/tokenizer.json
   ```

   ```bash
   curl -L -o b2-files/captainsl-tokenizer.json https://huggingface.co/Captainsl/SinhalaLLM/resolve/main/tokenizer.json
   ```

2. Install the `tokenizers` and `pyarrow` packages in a new Python environment:

   ```bash
   python3 -m venv b2-env
   ```

   ```bash
   b2-env/bin/pip install tokenizers pyarrow
   ```

3. Run all the checks:

   ```bash
   b2-env/bin/python -I sinhala-llm-landscape/scripts/06-check-b2.py --belebele-si b2-files/sin_Sinh.jsonl --belebele-en b2-files/eng_Latn.jsonl --gmmlu-si b2-files/gmmlu-si.parquet --gmmlu-en b2-files/gmmlu-en.parquet --tokenizer b2-files/sinllama-tokenizer.json --tokenizer b2-files/bactrianx-tokenizer.json --tokenizer b2-files/captainsl-tokenizer.json
   ```

   For each of the 12 runs, the script tokenizes each prompt again and compares the count with the saved `prompt_tokens`. A line such as `same  4. run SinLlama.belebele-si: prompt tokens (900 of 900 questions agree)` means that all the counts agree.

We ran all the checks on 22 December 2026, in an empty folder, with these files: 204 same, 0 different, 0 skipped. (Before version 1.0 added four models, the count was 165.)

## Test the check with a wrong file

To see that the check can find a wrong file, give the English file in place of the Sinhala file:

```bash
python3 -I sinhala-llm-landscape/scripts/06-check-b2.py --belebele-si b2-files/eng_Latn.jsonl
```

The file hash, the item files, the run records and the Sinhala scores are then `different`. Only the lines "one reply to each of the 900 questions" stay `same`, because the questions have the same identifiers in the two languages.

**Note:** if you score the Sinhala replies with the English item file by hand, with the `score` command, you get the same scores. The correct answers are the same in the two languages. For this reason, the script scores a run only if its question file passed check 2.

## Check a model run again (needs a GPU)

To check that a model makes the saved replies, run one model again on some questions with the `run` command of [`04-mcq-accuracy.py`](../../scripts/04-mcq-accuracy.py). It needs a local llama.cpp server. Use the model file that has the SHA-256 in `files.sha256` and the settings in the run record. Then compare the replies with the saved replies, one question at a time.

A different model file, llama.cpp version or GPU can change some replies. Thus, a small number of different replies is possible. Many different replies show a problem.

## What the checks cannot show

- **That a run occurred at the time in its record.** No file can show this.
- **The token counts of most runs.** Check 4 is possible only for the 15 runs whose record names a `tokenizer.json`. The 12 runs in step 4 use public tokenizers. The 2 runs of Llama 3 8B (base) and the Sinhala plain-text run of `ihalage/llama3-sinhala` use the Llama 3 tokenizer, which you can download only after you accept the Meta licence. Give it with `--tokenizer` to check these 3 runs too. For the other runs, the llama.cpp server made and counted the tokens, with the tokenizer in the model file.
- **The runs of Gemma 4 26B and Gemma 4 12B with their exact model files.** We did not record the SHA-256 of these two model files.
