# How to check the results of Supplement B5

This guide is for readers who want to check the results in [Supplement B5](README.md). It also tells what the checks cannot show.

All inputs of B5 are in this repository: the prompts, every reply of every model, the run records and the author's ratings. Thus, you need no download, no account, no GPU and no model. You need Python 3 (3.10 or later) and approximately 20 MB of free disk space. The script [`scripts/11-check-b5.py`](../../scripts/11-check-b5.py) does all the checks. It uses only the Python standard library.

## What the checks show

| Check | What it shows |
| --- | --- |
| 1. Hashes | `results/prompts.json` has the SHA-256 that the run script fixes, and all 84 run records name this file and the same script version. |
| 2. Runs | Each run is complete, with no failed request, and its answer file has one line for each request. |
| 3. Scores | The three score files come from the answer files: the script runs `10-system-message.py score` again and compares each row. |
| 4. Rating sample | Each rated reply is a reply of condition sys-en, group L1 or L2, labelled Sinhala, with the same SHA-256 as in `results/replies.csv`. Each model has 8 samples. The rating page has no model names. Each sample has one rating, with marks 1 to 3. |
| 5. Rating table | The rating table of the report comes from the two rating files. |
| 6. Sensitivity | The count of short replies that fail only by the 20-letter rule (103), and the comparisons with these replies counted as passes. |

The checks show that the published files agree with each other, and that the scores come from the published replies by the published rules. They cannot show that a model wrote a reply. See "Run a model again" for that check.

## Step 1: Get the repository

```bash
git clone https://github.com/kasunben/sinhala-llm-landscape.git
```

```bash
cd sinhala-llm-landscape
```

## Step 2: Run the checks

```bash
python3 -I scripts/11-check-b5.py
```

Each check prints "same", "different" or "info". The last line gives the number of "different" checks. With the files of this repository, it is "0 different".

To test that the check script finds a changed file, run its self-test. It copies the supplement to a temporary folder, changes one byte in a score file, an answer file, the ratings and the prompt file, and expects "different" each time.

```bash
python3 -I scripts/11-check-b5.py --self-test
```

The run script also has a self-test (79 checks, with a fake server; no model is needed):

```bash
python3 -I scripts/10-system-message.py --self-test
```

## Step 3: Check a reply by hand (optional)

Each answer file in `runs/` has one JSON line for each request, with the prompt identifier, the turn, the expected language and the full reply. Each row of `results/replies.csv` has the label of a reply, the share of Sinhala letters and the SHA-256 of the reply. The prompts, with their English meaning, are in `results/prompts.json`.

1. Find the row of a reply in `results/replies.csv`. For example, Gemma 4 12B, condition sys-si, prompt L1-01:

   ```bash
   grep '^gemma-4-12B-qat,L-sys-si,L1-01,' supplements/b5-system-message/results/replies.csv
   ```

2. Read the same reply in the answer file:

   ```bash
   grep '"id": "L1-01"' supplements/b5-system-message/runs/gemma-4-12B-qat.L-sys-si.answers.jsonl
   ```

3. Compare the language of the reply with the label. If you think a label is wrong, please open a [GitHub issue](https://github.com/kasunben/sinhala-llm-landscape/issues) with the model, the part and the prompt identifier.

## Step 4: Check the rating (optional)

1. Open `rating/b5-rating.html` in a browser. It works without a network connection. It shows the 96 replies in the order that the author saw them, without the model names.
2. If you read Sinhala, you can rate the replies yourself and download your marks as a CSV file from the page. Your marks stay in your browser.
3. Then compare your marks with `rating/b5-ratings.csv`, and join them with `rating/b5-rating-key.csv` by the sample identifier to see the model of each reply.

A second rating by a Sinhala reader would make this result stronger. Please send it to us in a GitHub issue if you want.

## Run a model again (needs a GPU or a large computer)

The script `10-system-message.py run` sends the prompts to a model server with an OpenAI-compatible API (llama.cpp `llama-server`, or LiteLLM) and writes an answer file and a run record. The settings are in each run record in `runs/`, and the model files are listed in [Supplement B2](../b2-mcq-accuracy/results/files.sha256) and [Supplement B3](../b3-sinhalammlu/results/files.sha256).

```bash
python3 -I scripts/10-system-message.py run --help
```

The script sends nothing without the option `--owner-approved`. Compare the SHA-256 of each new reply with the column `reply_sha256` in `results/replies.csv`. With llama.cpp at temperature 0 and one request slot (`-np 1`), our replies repeated exactly. Through LiteLLM, the replies of Gemma 4 26B and Gemma 4 12B did not always repeat (Supplement B4, Settings). The replies at temperature 0.7 (set R) depend on the server and its seed, so they repeat only with the same server build.

We did not run these steps on another computer.
