#!/usr/bin/env python3
"""Check the published results of Supplement B3 against the SinhalaMMLU question files.

A reader accepts the terms of naist-nlp/SinhalaMMLU on Hugging Face, downloads the
files, then runs this script. It needs no GPU and no model. It does four checks:

  1. The downloaded files have the SHA-256 in results/files.sha256.
  2. The item file that 04-mcq-accuracy.py makes from them has the SHA-256 in
     files.sha256, each run record in runs/ names that SHA-256, and each row of
     results/items.csv has the SHA-256 and the answer of its question.
  3. Each run in runs/ answers each question once, and the scores calculated
     again from the published replies are the scores in results/*.csv.
  4. Optional, with --tokenizer: for each run whose prompt was made with that
     tokenizer, the token count of each prompt, made again from the downloaded
     text, is the prompt_tokens saved for the question. A wrong text gives other counts.

Each check prints "same", "different" or "skipped". The exit status is 1 if a
check is "different".

    python3 -I scripts/07-check-b3.py --data SinhalaMMLU

--data is the folder of the download: it has README.md and TEST/easy/.
Check 4 (needs the tokenizers package): add --tokenizer tokenizer.json (more
than one is allowed). Self-test: python3 -I scripts/07-check-b3.py --self-test
"""

import argparse
import collections
import csv
import hashlib
import importlib.util
import json
import math
import os
import statistics
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SUPPLEMENT = os.path.join(HERE, "..", "supplements", "b3-sinhalammlu")
PREFIX = "naist-nlp/SinhalaMMLU/"
ITEM_FILE = "sinhalammlu-easy.jsonl"


def load_mcq():
    spec = importlib.util.spec_from_file_location("mcq", os.path.join(HERE, "04-mcq-accuracy.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MCQ = load_mcq()


class Report:
    def __init__(self, out=print):
        self.out = out
        self.counts = collections.Counter()

    def __call__(self, verdict, what, detail=""):
        self.counts[verdict] += 1
        self.out(f"{verdict:9}  {what}" + (f"  ({detail})" if detail else ""))


def line(it):
    return json.dumps(it, ensure_ascii=False) + "\n"


def digest(items):
    return hashlib.sha256("".join(line(it) for it in items).encode("utf-8")).hexdigest()


def read_hashes(path):
    out = {}
    for row in open(path, encoding="utf-8"):
        if row.strip() and not row.startswith("#"):
            h, name = row.split(None, 1)
            out.setdefault(name.strip(), h)
    return out


def read_csv(path):
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def read_runs(runs_dir):
    runs = {}
    for name in sorted(os.listdir(runs_dir)):
        if name.endswith(".run.json"):
            stem = name[:-len(".run.json")]
            with open(os.path.join(runs_dir, name), encoding="utf-8") as fh:
                record = json.load(fh)
            with open(os.path.join(runs_dir, stem + ".answers.jsonl"), encoding="utf-8") as fh:
                answers = [json.loads(row) for row in fh if row.strip()]
            runs[stem] = (record, answers)
    return runs


def mcnemar(x, y):
    n, k = x + y, min(x, y)
    return 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, j) for j in range(k + 1)) / 2 ** n)


def check(a, results_dir, runs_dir, report):
    hashes = read_hashes(os.path.join(results_dir, "files.sha256"))

    # 1. The downloaded files.
    sources = sorted(n for n in hashes if n.startswith(PREFIX))
    for name in sources:
        path = os.path.join(a.data, name[len(PREFIX):]) if a.data else None
        if not path:
            report("skipped", f"1. {name}: --data not given")
        elif not os.path.isfile(path):
            report("different", f"1. {name}: not found in {a.data}")
        else:
            got = MCQ.sha256_file(path)
            report("same" if got == hashes[name] else "different", f"1. {name}", f"SHA-256 {got[:12]}…")

    # 2. The item file, the item file named by each run, and results/items.csv.
    items = None
    folder = os.path.join(a.data, "TEST", "easy") if a.data else None
    if folder and os.path.isdir(folder):
        items = MCQ.sinhala_mmlu_items(folder)
        made = digest(items)
        report("same" if made == hashes.get(ITEM_FILE) else "different", f"2. item file {ITEM_FILE}",
               f"{len(items):,} questions, SHA-256 {made[:12]}…")
        by_id = {it["id"]: it for it in items}
        rows = read_csv(os.path.join(results_dir, "items.csv"))
        agree = sum(1 for r in rows if r["id"] in by_id and r["answer"] == by_id[r["id"]]["answer"]
                    and r["item_sha256"] == hashlib.sha256(line(by_id[r["id"]]).encode("utf-8")).hexdigest())
        ok = agree == len(rows) == len(items)
        report("same" if ok else "different", "2. results/items.csv: answer and SHA-256 of each question",
               f"{agree} of {len(items)} questions agree")
        if not ok:
            items = None if made != hashes.get(ITEM_FILE) else items
    else:
        report("skipped", f"2. item file {ITEM_FILE}: --data not given or no TEST/easy folder")
        made = None
    runs = read_runs(runs_dir)
    for stem, (record, _) in runs.items():
        if made is None:
            report("skipped", f"2. run {stem}: no item file")
        else:
            report("same" if record["items_sha256"] == made and record["items"] == ITEM_FILE else "different",
                   f"2. run {stem}: names {record['items']}")

    # 3. The replies and the scores. Only a run that passed check 2 and has one reply to each question is scored.
    complete = set()
    for stem, (record, answers) in runs.items():
        if items is None:
            report("skipped", f"3. run {stem}: no item file")
            continue
        got = [e["id"] for e in answers]
        ok = sorted(got) == sorted(it["id"] for it in items) and len(set(got)) == len(got)
        if ok and record["items_sha256"] == made:
            complete.add(stem)
        report("same" if ok else "different", f"3. run {stem}: one reply to each of the {len(items):,} questions")

    letters = {stem: {e["id"]: MCQ.parse_letter(e["reply"]) for e in runs[stem][1]} for stem in complete}

    def skip_or_diff(stem, what):
        report("skipped" if items is None else "different", what)

    for r in read_csv(os.path.join(results_dir, "sinhalammlu-easy.csv")):
        stem, what = r["run"], f"3. sinhalammlu-easy.csv {r['model']} / {r['scoring']}"
        if stem not in complete:
            skip_or_diff(stem, what)
            continue
        answers = runs[stem][1]
        s = MCQ.score(items, {e["id"]: e["reply"] for e in answers})["all"]
        ok = (int(r["items"]), int(r["right"]), int(r["invalid_replies"])) == (s["n"], s["right"], s["invalid"]) \
            and float(r["accuracy_percent"]) == round(100 * s["accuracy"], 1) \
            and float(r["median_prompt_tokens"]) == statistics.median(e["prompt_tokens"] for e in answers)
        report("same" if ok else "different", what, f"{s['right']} of {s['n']} right")

    groups = collections.defaultdict(list)
    for r in read_csv(os.path.join(results_dir, "sinhalammlu-easy-groups.csv")):
        groups[r["run"]].append(r)
    for stem, rows in groups.items():
        what = f"3. sinhalammlu-easy-groups.csv {stem}: {len(rows)} categories and subjects"
        if stem not in complete:
            skip_or_diff(stem, what)
            continue
        bad = 0
        for r in rows:
            group = [it for it in items if it[r["group"]] == r["value"]]
            right = sum(1 for it in group if letters[stem][it["id"]] == it["answer"])
            invalid = sum(1 for it in group if letters[stem][it["id"]] is None)
            bad += (int(r["items"]), int(r["right"]), int(r["invalid_replies"])) != (len(group), right, invalid)
        report("same" if bad == 0 else "different", what, f"{len(rows) - bad} of {len(rows)} rows agree")

    for r in read_csv(os.path.join(results_dir, "model-pairs.csv")):
        a_, b_ = r["run_a"], r["run_b"]
        what = f"3. model-pairs.csv {a_} / {b_}"
        if not (a_ in complete and b_ in complete):
            skip_or_diff(a_, what)
            continue
        ra = {it["id"] for it in items if letters[a_][it["id"]] == it["answer"]}
        rb = {it["id"] for it in items if letters[b_][it["id"]] == it["answer"]}
        same = sum(1 for it in items if letters[a_][it["id"]] == letters[b_][it["id"]])
        got = (len(ra), len(rb), len(ra - rb), len(rb - ra), same)
        want = tuple(int(r[k]) for k in ("right_a", "right_b", "right_only_a", "right_only_b", "same_letter"))
        ok = got == want and r["mcnemar_exact_p"] == f"{mcnemar(got[2], got[3]):.3g}"
        report("same" if ok else "different", what, f"{got[2]} and {got[3]} right only with one model")

    # 4. Token counts.
    for path in a.tokenizer or []:
        try:
            from tokenizers import Tokenizer  # optional dependency
        except ImportError:
            report("skipped", "4. token counts: the tokenizers package is not installed")
            break
        tok_hash = MCQ.sha256_file(path)
        tok = Tokenizer.from_file(path)
        used = False
        for stem, (record, answers) in runs.items():
            if (record.get("hf_tokenizer") or {}).get("tokenizer_json_sha256") != tok_hash:
                continue
            used = True
            if items is None:
                report("skipped", f"4. run {stem}: no item file")
                continue
            by_id = {it["id"]: it for it in items}
            wrap = MCQ.WRAPS[record.get("wrap", "none")]
            agree = sum(1 for e in answers
                        if len(tok.encode(wrap.replace("{p}", MCQ.prompt(by_id[e["id"]]))).ids) == e["prompt_tokens"])
            report("same" if agree == len(answers) else "different", f"4. run {stem}: prompt tokens",
                   f"{agree} of {len(answers)} questions agree")
        if not used:
            report("skipped", f"4. {os.path.basename(path)}: no run used this tokenizer (SHA-256 {tok_hash[:12]}…)")

    c = report.counts
    report.out(f"\n{c['same']} same, {c['different']} different, {c['skipped']} skipped")
    return c["different"] == 0


# --------------------------------------------------------------------------------------------- self-test

def self_test():
    with tempfile.TemporaryDirectory() as d:
        data, res, runs = os.path.join(d, "SinhalaMMLU"), os.path.join(d, "results"), os.path.join(d, "runs")
        easy = os.path.join(data, "TEST", "easy")
        for p in (easy, res, runs):
            os.makedirs(p)
        with open(os.path.join(data, "README.md"), "w") as fh:
            fh.write("test\n")
        files = {"Art_humanities_easy_f_3.json": ("Art", "humanities"), "science_stem_easy_f_3.json": ("science", "stem")}
        for name, (subject, category) in files.items():
            rows = [{"q_no": n, "question": f"ප්‍රශ්නය {n}", "choices": ["අ", "ආ", "ඇ", "ඈ"], "answer": str(1 + n % 4),
                     "subject": subject, "category": category, "metadata": {"grade": 6, "year": 2020, "difficulty": "easy"}}
                    for n in range(1, 4)]
            with open(os.path.join(easy, name), "w", encoding="utf-8") as fh:
                json.dump(rows, fh, ensure_ascii=False)
        with open(os.path.join(easy, "Geo_social_science_easy_fewshot.json"), "w") as fh:
            json.dump([], fh)
        items = MCQ.sinhala_mmlu_items(easy)
        assert len(items) == 6
        with open(os.path.join(res, "files.sha256"), "w") as fh:
            fh.write("# test\n")
            for rel in ["README.md"] + [f"TEST/easy/{n}" for n in sorted(os.listdir(easy))]:
                fh.write(f"{MCQ.sha256_file(os.path.join(data, rel))}  {PREFIX}{rel}\n")
            fh.write(f"{digest(items)}  {ITEM_FILE}\n")
        with open(os.path.join(res, "items.csv"), "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["id", "answer", "item_sha256"])
            for it in items:
                w.writerow([it["id"], it["answer"], hashlib.sha256(line(it).encode("utf-8")).hexdigest()])

        def write_run(stem, letters):
            with open(os.path.join(runs, stem + ".answers.jsonl"), "w", encoding="utf-8") as fh:
                for it, L in zip(items, letters):
                    fh.write(json.dumps({"id": it["id"], "reply": L, "prompt_tokens": 10}) + "\n")
            with open(os.path.join(runs, stem + ".run.json"), "w") as fh:
                json.dump({"items": ITEM_FILE, "items_sha256": digest(items)}, fh)

        right = [it["answer"] for it in items]
        write_run("m1.t", right)
        write_run("m2.t", right[:4] + ["", "A" if right[5] != "A" else "B"])
        with open(os.path.join(res, "sinhalammlu-easy.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["model", "scoring", "run", "items", "right", "accuracy_percent", "invalid_replies", "median_prompt_tokens"])
            w.writerow(["M1", "chat", "m1.t", 6, 6, 100.0, 0, 10])
            w.writerow(["M2", "chat", "m2.t", 6, 4, 66.7, 1, 10])
        with open(os.path.join(res, "sinhalammlu-easy-groups.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["run", "group", "value", "items", "right", "invalid_replies"])
            w.writerow(["m2.t", "category", "stem", 3, 1, 1])
            w.writerow(["m2.t", "subject", "Art", 3, 3, 0])
        with open(os.path.join(res, "model-pairs.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["run_a", "run_b", "right_a", "right_b", "right_only_a", "right_only_b", "same_letter", "mcnemar_exact_p"])
            w.writerow(["m1.t", "m2.t", 6, 4, 2, 0, 4, f"{mcnemar(2, 0):.3g}"])

        args = argparse.Namespace(data=data, tokenizer=None)
        lines = []
        assert check(args, res, runs, Report(lines.append)), lines
        assert lines[-1].startswith("\n14 same, 0 different, 0 skipped"), lines[-1]

        # A changed question, a changed reply and a lost reply must each be found.
        path = os.path.join(easy, "science_stem_easy_f_3.json")
        keep = open(path, encoding="utf-8").read()
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(keep.replace("ප්‍රශ්නය 2", "ප්‍රශ්නය 9"))
        lines = []
        assert not check(args, res, runs, Report(lines.append))
        assert sum(l.startswith("different") for l in lines) >= 4, lines   # file, item file, items.csv, runs
        assert not any(l.startswith("same      3. sinhalammlu") for l in lines), lines
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(keep)
        write_run("m1.t", right[:5] + ["A" if right[5] != "A" else "B"])
        lines = []
        assert not check(args, res, runs, Report(lines.append))
        assert any(l.startswith("different  3. sinhalammlu-easy.csv M1") for l in lines), lines
        assert any(l.startswith("different  3. model-pairs.csv") for l in lines), lines
        write_run("m1.t", right)
        with open(os.path.join(runs, "m1.t.answers.jsonl"), encoding="utf-8") as fh:
            rows = fh.readlines()
        with open(os.path.join(runs, "m1.t.answers.jsonl"), "w", encoding="utf-8") as fh:
            fh.writelines(rows[:-1])
        lines = []
        assert not check(args, res, runs, Report(lines.append))
        assert any(l.startswith("different  3. run m1.t") for l in lines), lines
        # Without the data, every check is skipped, not passed.
        lines = []
        check(argparse.Namespace(data=None, tokenizer=None), res, runs, Report(lines.append))
        assert lines[-1].startswith("\n0 same, 0 different"), lines[-1]
    print("self-test passed")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--data", help="the folder of the naist-nlp/SinhalaMMLU download (README.md and TEST/easy/)")
    p.add_argument("--tokenizer", action="append", help="a tokenizer.json, for check 4 (needs the tokenizers package)")
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()
    if a.self_test:
        return self_test()
    if not a.data or not os.path.isdir(a.data):
        sys.exit("give the folder of the SinhalaMMLU download with --data (see supplements/b3-sinhalammlu/CHECKING.md)")
    for path in a.tokenizer or []:
        if not os.path.isfile(path):
            sys.exit(f"{path}: file not found")
    sys.exit(0 if check(a, os.path.join(SUPPLEMENT, "results"), os.path.join(SUPPLEMENT, "runs"), Report()) else 1)


if __name__ == "__main__":
    main()
