# How to check the results of Supplement B4

This guide is for readers who want to check that the results in [Supplement B4](README.md) come from the FLORES+ sentences. It also tells what the checks cannot show.

You do not need a GPU or a model. You need Python 3, `curl`, a Hugging Face account, and approximately 50 MB of free disk space. The script [`scripts/09-check-b4.py`](../../scripts/09-check-b4.py) does all the checks.

## What the checks show

| Check | What it shows | What you need |
| --- | --- | --- |
| 1. File hashes | Your downloaded FLORES+ files are the files that we used. | The two FLORES+ files |
| 2. Item file | The script made the sentence pairs for each run from these files. Each run record names the SHA-256 of the item file. Each row of `results/items.csv` has the SHA-256 of its English and its Sinhala sentence. | The two FLORES+ files |
| 3. Runs | Each run has a reply to all 1,012 sentences, and each sentence file has the sentences in the same order. | Only this repository |
| 4. Reference counts | The chrF++ of each sentence was calculated against the correct reference: the counts of character groups and word groups in each reference agree with the downloaded sentence. | The FLORES+ files and sacrebleu 2.6.0 |
| 5. Scores | The scores in `results/translation.csv` come from the sentence files: chrF++, its interval, the difference to Gemma 4 26B, the check counts and the COMET mean. | sacrebleu 2.6.0 for chrF++; only this repository for the rest |

Checks 1 to 3 and 5 show that the files agree with each other. Check 4 is stronger: the reference counts depend on the exact reference text. Without the FLORES+ text, a person cannot know these numbers.

The translations of the models are not published (FLORES+ terms). Thus, no check without a GPU can show that a model wrote a reply. See "Check a model run again" for the check with a GPU.

## Step 1: Get the repository and the FLORES+ files

Do these steps on your computer, in a new, empty folder. Do not put the downloaded files in the repository folder, and do not publish them: the FLORES+ terms do not allow a copy in a place that web crawlers can read.

```bash
git clone https://github.com/kasunben/sinhala-llm-landscape.git
```

FLORES+ is gated. Do these steps before the download:

1. Sign in to Hugging Face, open [openlanguagedata/flores_plus](https://huggingface.co/datasets/openlanguagedata/flores_plus), and accept the terms of the dataset.
2. Make a token with the "Read" role in the settings of your account (Access Tokens).

Then download the two devtest files (1.1 MB in total). The commands read the file names from [`results/files.sha256`](results/files.sha256). The token is read without echo, and it is not written to a file or to the command line.

```bash
read -rsp "Hugging Face token: " HF_TOKEN; echo
```

```bash
mkdir -p flores_plus && grep -o 'openlanguagedata/flores_plus/devtest/.*' sinhala-llm-landscape/supplements/b4-translation/results/files.sha256 | sed 's|openlanguagedata/flores_plus/||' | while read -r f; do printf 'Authorization: Bearer %s\n' "$HF_TOKEN" | curl -sSL --fail -H @- -o "flores_plus/$(basename "$f")" "https://huggingface.co/datasets/openlanguagedata/flores_plus/resolve/main/$f" && echo "ok $f"; sleep 1; done
```

```bash
unset HF_TOKEN
```

The folder `flores_plus` now has `eng_Latn.jsonl` and `sin_Sinh.jsonl`. Each line is one sentence.

**Note:** we downloaded these files on 19 December 2026 from the `main` revision, with a script that sends the same requests. We did not record the revision. If the maintainers change the files, the `main` revision gives other files, and check 1 shows it. We did not run the commands above with a new account. We tested that they read the 2 correct file names.

## Step 2: Do the first checks by hand (optional)

Do this step if you want to see how the checks work. The script in step 3 does the same checks.

1. Calculate the SHA-256 of the Sinhala file. On macOS, use `shasum -a 256` in place of `sha256sum`.

   ```bash
   sha256sum flores_plus/sin_Sinh.jsonl
   ```

   The result must be `111d661ffe8bb7f3ee3f6a4d8d644a8f28856b476df4ef74890f7bc97b1ab890`. This value is in [`results/files.sha256`](results/files.sha256).

2. Make the item file, the sentence pairs in the form that the runs used:

   ```bash
   python3 -I sinhala-llm-landscape/scripts/08-translate.py prepare flores_plus flores-devtest.jsonl
   ```

   The script prints `1012 items` and `sha256 d0dee9e43c8f4303329b7c48da9b7028cdb989303d6e0f9e93e686365dad35f4`. Open a run record, for example `runs/gemma-4-26B-A4B.flores-en-si.run.json`. Its field `items_sha256` has the same value.

3. Look at one sentence file, for example `results/sentences/gemma-4-26B-A4B.flores-en-si.csv`. Each row has the identifier of a sentence (`id`), the chrF++ and the COMET of the reply, the number of characters and the SHA-256 of the reply, the checks, and `chrf_stats`. `chrf_stats` has 24 numbers: for each of the 8 group lengths (character groups of 1 to 6 characters, then word groups of 1 and 2 words), the number of groups in the reply, the number in the reference, and the number that agree.

## Step 3: Run the check script

Install sacrebleu 2.6.0 in a new Python environment:

```bash
python3 -m venv b4-env
```

```bash
b4-env/bin/pip install sacrebleu==2.6.0
```

Then run all the checks:

```bash
b4-env/bin/python -I sinhala-llm-landscape/scripts/09-check-b4.py --data flores_plus
```

The script prints one line for each check:

- `same`: the check agrees with the published files.
- `different`: the check does not agree. Please tell us in a [GitHub issue](https://github.com/kasunben/sinhala-llm-landscape/issues).
- `skipped`: you did not give the file or the package that the check needs.

The last line gives the counts. With the FLORES+ files and sacrebleu 2.6.0, it is `9 same, 0 different, 0 skipped`. Without sacrebleu (with `python3` in place of `b4-env/bin/python`), checks 4 and the chrF++ part of check 5 are skipped: `7 same, 0 different, 2 skipped`. If a check is `different`, the exit status is 1.

We ran all the checks on 24 December 2026 on the workstation, with the downloaded files: 9 same, 0 different, 0 skipped. We did not run them on a second computer.

## Test the check with a wrong file

To see that the check can find a wrong reference, change one Sinhala sentence in a copy of `sin_Sinh.jsonl`. For example, remove the last two characters of the first sentence. Then run the script with the copy.

We did this test. The file hash, the item file, the run records, one row of `items.csv` and the reference counts of the 12 runs from English to Sinhala are then `different`: `4 same, 5 different, 0 skipped`.

## Check a model run again (needs a GPU)

To check that a model makes the saved replies, run one model again with the `run` command of [`08-translate.py`](../../scripts/08-translate.py). It needs a local llama.cpp server with one request slot (`-np 1`). Use the model file that has the SHA-256 in [Supplement B2](../b2-mcq-accuracy/results/files.sha256) (for Gemma 4 E4B, in [Supplement B3](../b3-sinhalammlu/results/files.sha256)), and the settings in the run record. Use the same run name (model and tag) as the published run, then give the new answer file to the check script:

```bash
b4-env/bin/python -I sinhala-llm-landscape/scripts/09-check-b4.py --data flores_plus --answers runs/gemma-4-E4B-it-Q8_0.flores-si-en.answers.jsonl
```

The script compares the SHA-256 of each new reply with the published value. We did this comparison with our own answer file of Gemma 4 E4B: 1,012 of 1,012 the same.

A different model file, llama.cpp version or GPU can change some replies. Thus, a small number of different replies is possible. Many different replies show a problem. The runs of Gemma 4 26B and Gemma 4 12B through LiteLLM did not give the same replies again even on our machine (see Settings in the README).

## What the checks cannot show

- **That a model wrote the replies.** Without the published replies, only a new run (with a GPU) can show this.
- **That a run occurred at the time in its record.** No file can show this.
- **The text of the replies.** We keep the 24 answer files on the workstation. Their SHA-256 values are in `files.sha256`.
- **The COMET of each sentence.** To calculate COMET again, you need the replies. The check script checks only that the COMET of each run is the mean of its sentences.
- **The runs of Gemma 4 26B and Gemma 4 12B with their exact model files.** We did not record the SHA-256 of these two model files.
