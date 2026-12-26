#!/usr/bin/env python3
"""Check the published results of Supplement B5 (system messages in Sinhala).

All inputs of B5 are in this repository: the prompts, every reply of every
model, the run records and the ratings. Thus a reader needs no download, no
GPU and no model. The script does six checks:

  1. results/prompts.json has the SHA-256 that 10-system-message.py fixes,
     and each run record names this SHA-256 and the same script SHA-256.
  2. Each run record is complete, with no failed request, and its answer
     file has one line for each request.
  3. The scores: 10-system-message.py "score" runs again on the answer
     files, and its three CSV files are compared row by row with
     results/replies.csv, results/pass-rates.csv and results/comparisons.csv.
  4. The rating sample: each row of rating/b5-rating-key.csv names a reply
     of condition L-sys-en, group L1 or L2, labelled "si", with the SHA-256
     in results/replies.csv; each sample id is in the rating page; each row
     of rating/b5-ratings.csv has a sample id of the key and marks 1 to 3.
  5. The rating table of the report: the marks for each model are
     calculated again from the two rating files and compared with
     results/rating-summary.csv.
  6. The sensitivity check of the report: the number of short replies that
     fail only by the 20-letter rule, and the pass counts and McNemar p
     values with these replies counted as passes, compared with
     results/sensitivity.csv.

Each check prints "same", "different" or "info". The exit status is 1 if a
check is "different".

    python3 -I scripts/11-check-b5.py
    python3 -I scripts/11-check-b5.py --self-test
"""
import argparse
import csv
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SUPP = os.path.join(REPO, "supplements", "b5-system-message")
SCRIPT = os.path.join(HERE, "10-system-message.py")
PARTS = ["L-none", "L-sys-en", "L-sys-si", "I-en", "I-si", "R-sys-en", "R-sys-si"]
SCORE_FILES = ["replies.csv", "pass-rates.csv", "comparisons.csv"]

failures = 0
WRITE = False  # --write: make results/rating-summary.csv and results/sensitivity.csv (author only)


def report(name, ok, detail=""):
    global failures
    state = "info" if ok is None else ("same" if ok else "different")
    if ok is False:
        failures += 1
    print(f"{state:9} {name}" + (f": {detail}" if detail else ""))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fixed_prompt_hash():
    with open(SCRIPT, encoding="utf-8") as f:
        for line in f:
            if line.startswith("PROMPTS_SHA256"):
                return line.split("=", 1)[1].strip().strip("\"'")
    return None


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def check_inputs(supp):
    prompts = os.path.join(supp, "results", "prompts.json")
    ph = sha256_file(prompts)
    report("1. prompts.json SHA-256 is the value fixed in 10-system-message.py",
           ph == fixed_prompt_hash(), ph[:12])
    runs = sorted(f for f in os.listdir(os.path.join(supp, "runs")) if f.endswith(".run.json"))
    scripts, bad_prompt, bad_run, bad_lines = set(), [], [], []
    for f in runs:
        with open(os.path.join(supp, "runs", f), encoding="utf-8") as fh:
            r = json.load(fh)
        scripts.add(r.get("script_sha256"))
        if r.get("prompts_sha256") != ph:
            bad_prompt.append(f)
        if not r.get("complete") or r.get("errors") or r.get("answered", 0) + r.get("not_asked", 0) != r.get("requested"):
            bad_run.append(f)
        ans = os.path.join(supp, "runs", f.replace(".run.json", ".answers.jsonl"))
        n = sum(1 for _ in open(ans, encoding="utf-8")) if os.path.exists(ans) else -1
        if n != r.get("requested"):
            bad_lines.append(f"{f} ({n} lines)")
    report("1. each run record names prompts.json", not bad_prompt and len(runs) == 84,
           f"{len(runs)} records" + (f"; not: {bad_prompt[:3]}" if bad_prompt else ""))
    report("1. one script version for all runs", len(scripts) == 1,
           ", ".join(s[:12] for s in sorted(s or "none" for s in scripts)))
    report("2. each run complete, no failed request", not bad_run, ", ".join(bad_run[:3]))
    report("2. each answer file has one line for each request", not bad_lines, ", ".join(bad_lines[:3]))
    return ph


def check_scores(supp):
    answers = sorted(os.path.join(supp, "runs", f) for f in os.listdir(os.path.join(supp, "runs"))
                     if f.endswith(".answers.jsonl"))
    with tempfile.TemporaryDirectory() as tmp:
        p = subprocess.run([sys.executable, "-I", SCRIPT, "score",
                            os.path.join(supp, "results", "prompts.json"), *answers, "--out", tmp],
                           capture_output=True, text=True)
        if p.returncode != 0:
            report("3. score again", False, p.stderr.strip()[-200:])
            return
        for name in SCORE_FILES:
            # The row order follows the order of the answer files on the command
            # line, which depends on the shell. Thus compare the header and the
            # sorted rows.
            a = sorted_rows(os.path.join(tmp, name))
            b = sorted_rows(os.path.join(supp, "results", name))
            report(f"3. results/{name} is the score made again", a == b, f"{len(b) - 1} rows")


def sorted_rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        lines = f.read().splitlines()
    return lines[:1] + sorted(lines[1:])


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check_rating(supp):
    replies = read_csv(os.path.join(supp, "results", "replies.csv"))
    index = {(r["model"], r["part"], r["id"], r["turn"]): r for r in replies}
    key = read_csv(os.path.join(supp, "rating", "b5-rating-key.csv"))
    bad = []
    for k in key:
        r = index.get((k["model"], "L-sys-en", k["id"], "1"))
        if not r or r["reply_sha256"] != k["reply_sha256"] or r["label"] != "si" or r["group"] not in ("L1", "L2"):
            bad.append(k["sample"])
    per_model = defaultdict(int)
    for k in key:
        per_model[k["model"]] += 1
    report("4. each key row is an L-sys-en L1/L2 reply labelled si, with its SHA-256",
           not bad and len(key) == 96, f"{len(key)} rows" + (f"; not: {bad[:5]}" if bad else ""))
    report("4. 8 samples for each of 12 models", len(per_model) == 12 and set(per_model.values()) == {8})
    with open(os.path.join(supp, "rating", "b5-rating.html"), encoding="utf-8") as f:
        page = f.read()
    missing = [k["sample"] for k in key if k["sample"] not in page]
    names = [m for m in per_model if m in page]
    report("4. each sample id is in the rating page", not missing, ", ".join(missing[:5]))
    report("4. no model name in the rating page", not names, ", ".join(names))
    ratings = read_csv(os.path.join(supp, "rating", "b5-ratings.csv"))
    ids = {k["sample"] for k in key}
    ok = (len(ratings) == 96 and {r["sample"] for r in ratings} == ids
          and all(r["language"] in "123" and r["content"] in "123" and r["language"] and r["content"] for r in ratings))
    report("4. 96 ratings, one for each sample, marks 1 to 3", ok)
    model_of = {k["sample"]: k["model"] for k in key}
    marks = defaultdict(list)
    for r in ratings:
        marks[model_of[r["sample"]]].append((int(r["language"]), int(r["content"])))
    rows = rating_rows(marks)
    compare_csv(supp, "rating-summary.csv", RATING_FIELDS, rows, "5. results/rating-summary.csv is the rating table made again")
    broken = sum(1 for r in ratings if r["language"] == "1")
    report("5. replies rated 1 (broken) in language", None, f"{broken} of {len(ratings)}")


def short_ok(r):
    return (r["label"] == "code-only" and r["pass"] == "False" and r["check"] in ("", "language")
            and int(r["letters"]) >= 5 and float(r["share_expect"]) >= 0.6)


def check_sensitivity(supp):
    replies = read_csv(os.path.join(supp, "results", "replies.csv"))
    short = [r for r in replies if short_ok(r)]
    report("6. short replies that fail only by the 20-letter rule", None, f"{len(short)}")
    units = defaultdict(dict)
    for r in replies:
        if not r["part"].startswith("L") or r["expect"] == "report" or r["context"] == "True":
            continue
        units[(r["model"], r["part"])][(r["id"], r["turn"])] = (r["pass"] == "True", r["pass"] == "True" or short_ok(r))
    rows = []
    for m in sorted({k[0] for k in units}):
        for a, b in (("L-none", "L-sys-en"), ("L-sys-en", "L-sys-si")):
            A, B = units[(m, a)], units[(m, b)]
            ks = sorted(A.keys() & B.keys())
            row = {"model": m, "a": a, "b": b, "n": len(ks)}
            for j, tag in ((0, "main"), (1, "short_as_pass")):
                x = sum(A[k][j] and not B[k][j] for k in ks)
                y = sum(B[k][j] and not A[k][j] for k in ks)
                row[f"pass_a_{tag}"] = sum(A[k][j] for k in ks)
                row[f"pass_b_{tag}"] = sum(B[k][j] for k in ks)
                row[f"p_{tag}"] = f"{mcnemar(x, y):.4g}"
            rows.append(row)
    compare_csv(supp, "sensitivity.csv", SENS_FIELDS, rows, "6. results/sensitivity.csv is the sensitivity check made again")


RATING_FIELDS = ["model", "n", "language_mean", "content_mean", "language_1", "language_2", "language_3",
                 "content_1", "content_2", "content_3"]
SENS_FIELDS = ["model", "a", "b", "n", "pass_a_main", "pass_b_main", "p_main",
               "pass_a_short_as_pass", "pass_b_short_as_pass", "p_short_as_pass"]


def rating_rows(marks):
    rows = []
    for m, v in sorted(marks.items(), key=lambda x: (-sum(a + b for a, b in x[1]), x[0])):
        lang = [a for a, _ in v]
        cont = [b for _, b in v]
        rows.append({"model": m, "n": len(v),
                     "language_mean": f"{sum(lang) / len(lang):.3f}", "content_mean": f"{sum(cont) / len(cont):.3f}",
                     **{f"language_{i}": lang.count(i) for i in (1, 2, 3)},
                     **{f"content_{i}": cont.count(i) for i in (1, 2, 3)}})
    return rows


def compare_csv(supp, name, fields, rows, label):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    path = os.path.join(supp, "results", name)
    if WRITE:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(buf.getvalue())
    with open(path, encoding="utf-8", newline="") as f:
        report(label, f.read() == buf.getvalue(), f"{len(rows)} rows")


def self_test():
    """Copy the supplement, change one byte in each kind of file, and expect "different"."""
    global failures
    assert abs(mcnemar(0, 6) - 0.03125) < 1e-12 and mcnemar(0, 0) == 1.0 and mcnemar(3, 3) == 1.0
    with tempfile.TemporaryDirectory() as tmp:
        cases = []
        for target in ("results/pass-rates.csv", "runs/gemma-4-26B-A4B.I-si.answers.jsonl",
                       "rating/b5-ratings.csv", "results/prompts.json"):
            d = os.path.join(tmp, target.replace("/", "_"))
            shutil.copytree(SUPP, d)
            p = os.path.join(d, target)
            os.chmod(p, 0o644)  # the answer files are read-only
            with open(p, "r+b") as f:
                data = bytearray(f.read())
                if target.endswith(".jsonl"):
                    # change the text of the first reply (a time field would not change a score)
                    data = data.replace(b'"reply": "', b'"reply": "x', 1)
                else:
                    i = data.rindex(b"1")
                    data[i] = ord("2")
                f.seek(0)
                f.write(data)
            cases.append((target, d))
        for target, d in cases:
            before = failures
            buf = io.StringIO()
            old = sys.stdout
            sys.stdout = buf
            try:
                check_inputs(d)
                check_scores(d)
                check_rating(d)
                check_sensitivity(d)
            except Exception as e:  # a broken file may also stop a check
                print(f"different error {e}")
                failures += 1
            finally:
                sys.stdout = old
            found = failures > before
            failures = before
            print(f"self-test {'ok  ' if found else 'FAIL'} a changed {target} is found")
            if not found:
                return 1
    print("self-test passed")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--write", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()
    global WRITE
    WRITE = a.write
    if a.self_test:
        return self_test()
    check_inputs(SUPP)
    check_scores(SUPP)
    check_rating(SUPP)
    check_sensitivity(SUPP)
    print(f"\n{failures} different")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
