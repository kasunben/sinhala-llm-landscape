#!/usr/bin/env python3
"""Check the published results of Supplement B2 against the public question files.

A reader downloads the question files from Hugging Face, then runs this script.
It needs no GPU and no model. It does four checks:

  1. The downloaded files have the SHA-256 in results/files.sha256.
  2. The item files that 04-mcq-accuracy.py makes from them have the SHA-256
     in files.sha256, and each run record in runs/ names that SHA-256.
  3. Each run in runs/ answers each question of its item file, and the scores
     calculated again from the saved replies are the scores in results/*.csv.
  4. Optional, with --tokenizer: for each run whose prompt was made with that
     tokenizer, the token count of the prompt, made again from the downloaded
     text, is the prompt_tokens saved for each question. A wrong text, or the
     English text in place of the Sinhala text, gives other counts.

Each check prints "same", "different" or "skipped". The exit status is 1 if a
check is "different".

    python3 -I scripts/06-check-b2.py --belebele-si sin_Sinh.jsonl --belebele-en eng_Latn.jsonl

Global-MMLU (needs pyarrow): add --gmmlu-si si.parquet --gmmlu-en en.parquet.
Check 4 (needs the tokenizers package): add --tokenizer tokenizer.json (more
than one is allowed). Self-test: python3 -I scripts/06-check-b2.py --self-test
"""

import argparse
import collections
import csv
import hashlib
import importlib.util
import json
import os
import statistics
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SUPPLEMENT = os.path.join(HERE, "..", "supplements", "b2-mcq-accuracy")
SEED = 20261219


def load_mcq():
    spec = importlib.util.spec_from_file_location("mcq", os.path.join(HERE, "04-mcq-accuracy.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MCQ = load_mcq()

# The rows of results/belebele.csv, by run: (model, scoring, language).
CHAT, FINAL, PCHAT, PLAIN = "chat", "letter probabilities, start of the answer given", "letter probabilities, chat", "letter probabilities, plain text"
BELEBELE_ROWS = {}
for run, model, scoring in (
        ("gemma-4-26B-A4B.belebele-{l}", "Gemma 4 26B A4B", CHAT),
        ("Inkling-2-Mini-NVFP4.belebele-{l}-final", "Inkling 2 Mini", FINAL),
        ("gemma-4-12B-qat.belebele-{l}", "Gemma 4 12B", CHAT),
        ("Muse-Glimmer-1.5-30B-INT4.belebele-{l}-final", "Muse Glimmer 1.5 30B", FINAL),
        ("Qwen4-35B-A3B.belebele-{l}", "Qwen4 35B A3B", CHAT),
        ("gpt-oss-20b-MXFP4.belebele-{l}-final", "gpt-oss-20b", FINAL),
        ("gpt-oss-20b-MXFP4.belebele-{l}-low", "gpt-oss-20b", "chat, low reasoning"),
        ("Meta-Llama-3-8B-Instruct.belebele-{l}", "Llama 3 8B Instruct", CHAT),
        ("Meta-Llama-3-8B-Instruct.belebele-{l}-probs", "Llama 3 8B Instruct", PCHAT),
        ("Ministral-3-8B-Instruct-2512-Q8_0.belebele-{l}", "Ministral 3 8B Instruct", CHAT),
        ("Ministral-3-8B-Instruct-2512-Q8_0.belebele-{l}-probs", "Ministral 3 8B Instruct", PCHAT),
        ("Meta-Llama-3-8B.belebele-{l}", "Llama 3 8B (base)", PLAIN),
        ("SinLlama.belebele-{l}", "Llama 3 8B + SinLlama (base)", PLAIN),
        ("BactrianX-on-Llama3.belebele-{l}-none", "SinLlama-Instruct-BactrianX", PLAIN),
        ("BactrianX-on-Llama3.belebele-{l}-alpaca", "SinLlama-Instruct-BactrianX", "letter probabilities, Alpaca form"),
        ("NanoLlama-250M-Instruct.belebele-{l}", "NanoLlama 250M Instruct", CHAT),
        ("NanoLlama-250M-Instruct.belebele-{l}-probs", "NanoLlama 250M Instruct", PCHAT),
        ("SinhalaLLM-1.7B-v2.1.belebele-{l}", "SinhalaLLM 1.7B v2.1", CHAT),
        ("SinhalaLLM-1.7B-v2.1.belebele-{l}-probs", "SinhalaLLM 1.7B v2.1", PCHAT)):
    for code, language in (("si", "Sinhala"), ("en", "English")):
        BELEBELE_ROWS[run.format(l=code)] = (model, scoring, language)
# ihalage/llama3-sinhala (added 2026-12-22): its Sinhala chat-probability run is not complete (see the B2 README),
# and the plain-text run is in Sinhala only, so these rows are given one by one.
BELEBELE_ROWS.update({
    "ihalage-llama3-sinhala.belebele-si": ("ihalage/llama3-sinhala", CHAT, "Sinhala"),
    "ihalage-llama3-sinhala.belebele-en": ("ihalage/llama3-sinhala", CHAT, "English"),
    "ihalage-llama3-sinhala.belebele-en-probs": ("ihalage/llama3-sinhala", PCHAT, "English"),
    "ihalage-llama3-sinhala.belebele-si-raw": ("ihalage/llama3-sinhala", PLAIN, "Sinhala")})

# The rows of results/belebele-low-reasoning-sample.csv: (no reasoning run, low reasoning run).
LOW_ROWS = {"Inkling 2 Mini": ("Inkling-2-Mini-NVFP4.belebele-si-100-final", "Inkling-2-Mini-NVFP4.belebele-si-100-low"),
            "Muse Glimmer 1.5 30B": ("Muse-Glimmer-1.5-30B-INT4.belebele-si-100-final", "Muse-Glimmer-1.5-30B-INT4.belebele-si-100-low"),
            "gpt-oss-20b": ("gpt-oss-20b-MXFP4.belebele-si-100-final", "gpt-oss-20b-MXFP4.belebele-si-100-low")}

# The rows of results/global-mmlu-gemma-4-26b.csv: questions value -> (run, language).
GMMLU_RUNS = {("2,850 labelled", "Sinhala"): "gemma-4-26B-A4B.gmmlu-si-labelled",
              ("2,850 labelled", "English"): "gemma-4-26B-A4B.gmmlu-en-labelled",
              ("random sample of 1,000", "Sinhala"): "gemma-4-26B-A4B.gmmlu-si-1000"}


class Report:
    def __init__(self, out=print):
        self.out = out
        self.counts = collections.Counter()

    def __call__(self, verdict, what, detail=""):
        self.counts[verdict] += 1
        self.out(f"{verdict:9}  {what}" + (f"  ({detail})" if detail else ""))


def sha256_file(path):
    return MCQ.sha256_file(path)


def digest(items):
    return hashlib.sha256("".join(json.dumps(it, ensure_ascii=False) + "\n" for it in items).encode("utf-8")).hexdigest()


def read_hashes(path):
    """files.sha256 -> {name: hash}, with the names as written in the file."""
    out = {}
    for line in open(path, encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            h, name = line.split(None, 1)
            out.setdefault(name.strip(), h)
    return out


def read_runs(runs_dir):
    runs = {}
    for name in sorted(os.listdir(runs_dir)):
        if name.endswith(".run.json"):
            stem = name[:-len(".run.json")]
            with open(os.path.join(runs_dir, name), encoding="utf-8") as fh:
                record = json.load(fh)
            with open(os.path.join(runs_dir, stem + ".answers.jsonl"), encoding="utf-8") as fh:
                answers = [json.loads(line) for line in fh if line.strip()]
            runs[stem] = (record, answers)
    return runs


def build_items(a):
    """Make the item files again, in memory: {item file name: items}."""
    sets = {}
    if a.belebele_si:
        sets["belebele-si.jsonl"] = MCQ.belebele_items(MCQ.read_rows(a.belebele_si), a.belebele_si)
        sets["belebele-si-100.jsonl"] = MCQ.draw_sample(sets["belebele-si.jsonl"], 100, SEED)
    if a.belebele_en:
        sets["belebele-en.jsonl"] = MCQ.belebele_items(MCQ.read_rows(a.belebele_en), a.belebele_en)
    for code, path in (("si", a.gmmlu_si), ("en", a.gmmlu_en)):
        if path:
            items = MCQ.gmmlu_items(MCQ.read_rows(path), path)
            sets[f"gmmlu-{code}-labelled.jsonl"] = [it for it in items if it.get("cultural") in ("CA", "CS")]
            if code == "si":
                sets["gmmlu-si-1000.jsonl"] = MCQ.draw_sample(items, 1000, SEED)
    return sets


def replies(answers):
    return {e["id"]: e["reply"] for e in answers if "error" not in e}


def right_ids(items, answers):
    got = replies(answers)
    return {it["id"] for it in items if MCQ.parse_letter(got.get(it["id"])) == it["answer"]}


def check(a, results_dir, runs_dir, report):
    hashes = read_hashes(os.path.join(results_dir, "files.sha256"))

    # 1. The downloaded files.
    sources = (("sin_Sinh.jsonl", a.belebele_si), ("eng_Latn.jsonl", a.belebele_en),
               ("si/test-00000-of-00001.parquet", a.gmmlu_si), ("en/test-00000-of-00001.parquet", a.gmmlu_en))
    published = hashes
    for want, path in sources:
        name = next((n for n in published if n.endswith(want)), None)
        if not path:
            report("skipped", f"1. {want}: not given")
        elif name is None:
            report("different", f"1. {want}: not in files.sha256")
        else:
            got = sha256_file(path)
            report("same" if got == published[name] else "different", f"1. {name}", f"SHA-256 {got[:12]}…")

    # 2. The item files, and the item file named by each run.
    sets = build_items(a)
    made = {name: digest(items) for name, items in sets.items()}
    for name in sorted(made):
        want = hashes.get(name)
        report("same" if made[name] == want else "different", f"2. item file {name}", f"{len(sets[name]):,} questions, SHA-256 {made[name][:12]}…")
    runs = read_runs(runs_dir)
    for stem, (record, _) in runs.items():
        name = record["items"]
        if name not in made:
            report("skipped", f"2. run {stem}: {name} not made (its source file was not given)")
        else:
            report("same" if record["items_sha256"] == made[name] else "different", f"2. run {stem}: names {name}")

    # 3. The replies and the scores. Only a run that passed check 2 and has one reply to each
    # question is scored. Belebele has the same answer key in each language, so a score made
    # from the wrong language would agree: check 3 alone does not show the language.
    complete = set()
    for stem, (record, answers) in runs.items():
        items = sets.get(record["items"])
        if items is None:
            report("skipped", f"3. run {stem}: no item file")
            continue
        ids, got = [it["id"] for it in items], [e["id"] for e in answers]
        ok = sorted(ids) == sorted(got) and len(set(got)) == len(got) and all("error" not in e for e in answers)
        if ok and runs[stem][0]["items_sha256"] == made[record["items"]]:
            complete.add(stem)
        report("same" if ok else "different", f"3. run {stem}: one reply to each of the {len(ids):,} questions")

    def scored(stem):
        record, answers = runs[stem]
        return MCQ.score(sets[record["items"]], replies(answers))

    def have(*stems):
        return all(s in complete for s in stems)

    with open(os.path.join(results_dir, "belebele.csv"), encoding="utf-8") as fh:
        rows = {(r["model"], r["scoring"], r["language"]): r for r in csv.DictReader(fh)}
    for stem, key in BELEBELE_ROWS.items():
        if not have(stem):
            report("skipped" if stem not in runs or runs[stem][0]["items"] not in sets else "different", f"3. belebele.csv {' / '.join(key)}")
            continue
        r, s = rows.get(key), scored(stem)["all"]
        record, answers = runs[stem]
        median = statistics.median(e["prompt_tokens"] for e in answers)
        ok = r is not None and (int(r["items"]), int(r["right"]), int(r["invalid_replies"])) == (s["n"], s["right"], s["invalid"]) \
            and float(r["accuracy_percent"]) == round(100 * s["accuracy"], 1) and float(r["median_prompt_tokens"]) == median
        report("same" if ok else "different", f"3. belebele.csv {' / '.join(key)}", f"{s['right']} of {s['n']} right")

    with open(os.path.join(results_dir, "belebele-low-reasoning-sample.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            none, low = LOW_ROWS[r["model"]]
            if not have(none, low):
                report("skipped" if not all(s in runs and runs[s][0]["items"] in sets for s in (none, low)) else "different", f"3. low reasoning sample {r['model']}")
                continue
            items = sets[runs[none][0]["items"]]
            a_ids, b_ids = right_ids(items, runs[none][1]), right_ids(items, runs[low][1])
            got = (len(items), len(a_ids), len(b_ids), len(a_ids - b_ids), len(b_ids - a_ids))
            want = tuple(int(r[k]) for k in ("items", "right_no_reasoning", "right_low_reasoning", "right_only_no_reasoning", "right_only_low_reasoning"))
            report("same" if got == want else "different", f"3. low reasoning sample {r['model']}", f"{got[1]} and {got[2]} of {got[0]} right")

    with open(os.path.join(results_dir, "global-mmlu-gemma-4-26b.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            stem = GMMLU_RUNS[(r["questions"], r["language"])]
            what = f"3. global-mmlu csv {r['questions']} / {r['language']} / {r['value']}"
            if not have(stem):
                report("skipped" if stem not in runs or runs[stem][0]["items"] not in sets else "different", what)
                continue
            items, got = sets[runs[stem][0]["items"]], replies(runs[stem][1])
            field = {"all": None, "culture label": "cultural", "subject category": "category"}[r["group"]]
            group = [it for it in items if field is None or it.get(field) == r["value"]]
            letters = [MCQ.parse_letter(got[it["id"]]) for it in group]
            right = sum(1 for it, g in zip(group, letters) if g == it["answer"])
            invalid = sum(1 for g in letters if g is None)
            ok = (int(r["items"]), int(r["right"]), int(r["invalid_replies"])) == (len(group), right, invalid)
            report("same" if ok else "different", what, f"{right} of {len(group)} right")

    # 4. Token counts.
    for path in a.tokenizer or []:
        try:
            from tokenizers import Tokenizer  # optional dependency
        except ImportError:
            report("skipped", "4. token counts: the tokenizers package is not installed")
            break
        tok_hash = sha256_file(path)
        tok = Tokenizer.from_file(path)
        used = False
        for stem, (record, answers) in runs.items():
            info = record.get("hf_tokenizer") or {}
            if info.get("tokenizer_json_sha256") != tok_hash:
                continue
            used = True
            items = sets.get(record["items"])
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
    rows = [{"link": "https://example.org/p", "question_number": n, "flores_passage": f"ඡේදය {n}", "question": f"ප්‍රශ්නය {n}",
             "mc_answer1": "අ", "mc_answer2": "ආ", "mc_answer3": "ඇ", "mc_answer4": "ඈ", "correct_answer_num": str(1 + n % 4)}
            for n in range(1, 121)]
    with tempfile.TemporaryDirectory() as d:
        res, runs = os.path.join(d, "results"), os.path.join(d, "runs")
        os.makedirs(res), os.makedirs(runs)
        src = os.path.join(d, "sin_Sinh.jsonl")
        with open(src, "w", encoding="utf-8") as fh:
            fh.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
        items = MCQ.belebele_items(rows)
        sample = MCQ.draw_sample(items, 100, SEED)
        with open(os.path.join(res, "files.sha256"), "w") as fh:
            fh.write(f"# test\n{sha256_file(src)}  facebook/belebele/data/sin_Sinh.jsonl\n"
                     f"{digest(items)}  belebele-si.jsonl\n{digest(sample)}  belebele-si-100.jsonl\n")

        def write_run(stem, its, letters, tokens=None):
            with open(os.path.join(runs, stem + ".answers.jsonl"), "w", encoding="utf-8") as fh:
                for it, L in zip(its, letters):
                    fh.write(json.dumps({"id": it["id"], "reply": L, "prompt_tokens": tokens or 10}) + "\n")
            with open(os.path.join(runs, stem + ".run.json"), "w") as fh:
                json.dump({"items": "belebele-si.jsonl" if len(its) == 120 else "belebele-si-100.jsonl",
                           "items_sha256": digest(its)}, fh)

        full = [it["answer"] if i % 3 else "A" for i, it in enumerate(items)]
        write_run("gemma-4-26B-A4B.belebele-si", items, full)
        write_run("Inkling-2-Mini-NVFP4.belebele-si-100-final", sample, [it["answer"] for it in sample])
        write_run("Inkling-2-Mini-NVFP4.belebele-si-100-low", sample, [it["answer"] if i else "?" for i, it in enumerate(sample)])
        s = MCQ.score(items, {it["id"]: L for it, L in zip(items, full)})["all"]
        with open(os.path.join(res, "belebele.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["model", "scoring", "language", "items", "right", "accuracy_percent", "invalid_replies", "median_prompt_tokens"])
            w.writerow(["Gemma 4 26B A4B", "chat", "Sinhala", s["n"], s["right"], round(100 * s["accuracy"], 1), 0, 10])
        with open(os.path.join(res, "belebele-low-reasoning-sample.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["model", "items", "right_no_reasoning", "right_low_reasoning", "right_only_no_reasoning", "right_only_low_reasoning"])
            w.writerow(["Inkling 2 Mini", 100, 100, 99, 1, 0])
        with open(os.path.join(res, "global-mmlu-gemma-4-26b.csv"), "w") as fh:
            fh.write("questions,language,group,value,items,right,invalid_replies\n")

        args = argparse.Namespace(belebele_si=src, belebele_en=None, gmmlu_si=None, gmmlu_en=None, tokenizer=None)
        lines = []
        assert check(args, res, runs, Report(lines.append)), lines
        assert lines[-1].startswith("\n11 same, 0 different"), lines[-1]

        # A changed source file, a changed reply and a lost question must each be found.
        with open(src, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(dict(rows[0], question_number=999), ensure_ascii=False) + "\n")
        lines = []
        assert not check(args, res, runs, Report(lines.append))
        assert sum(l.startswith("different") for l in lines) >= 3, lines   # file hash, item file, run's item file
        with open(src, "w", encoding="utf-8") as fh:
            fh.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
        write_run("gemma-4-26B-A4B.belebele-si", items, full[:1] + ["D" if full[1] != "D" else "C"] + full[2:])
        lines = []
        assert not check(args, res, runs, Report(lines.append))
        assert any(l.startswith("different  3. belebele.csv") for l in lines), lines
        write_run("gemma-4-26B-A4B.belebele-si", items[:-1], full)
        lines = []
        assert not check(args, res, runs, Report(lines.append))
        assert any(l.startswith("different  3. run gemma") for l in lines), lines
        # A run whose item file does not agree is not scored, even if its replies agree.
        write_run("gemma-4-26B-A4B.belebele-si", items, full)
        with open(os.path.join(runs, "gemma-4-26B-A4B.belebele-si.run.json"), "w") as fh:
            json.dump({"items": "belebele-si.jsonl", "items_sha256": "0" * 64}, fh)
        lines = []
        assert not check(args, res, runs, Report(lines.append))
        assert any(l.startswith("different  3. belebele.csv") for l in lines), lines
    print("self-test passed")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--belebele-si", help="facebook/belebele data/sin_Sinh.jsonl")
    p.add_argument("--belebele-en", help="facebook/belebele data/eng_Latn.jsonl")
    p.add_argument("--gmmlu-si", help="CohereLabs/Global-MMLU si/test-00000-of-00001.parquet (needs pyarrow)")
    p.add_argument("--gmmlu-en", help="CohereLabs/Global-MMLU en/test-00000-of-00001.parquet (needs pyarrow)")
    p.add_argument("--tokenizer", action="append", help="a tokenizer.json, for check 4 (needs the tokenizers package)")
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()
    if a.self_test:
        return self_test()
    for path in [a.belebele_si, a.belebele_en, a.gmmlu_si, a.gmmlu_en] + (a.tokenizer or []):
        if path and not os.path.isfile(path):
            sys.exit(f"{path}: file not found. Download it first (see supplements/b2-mcq-accuracy/CHECKING.md).")
    if not any((a.belebele_si, a.belebele_en, a.gmmlu_si, a.gmmlu_en)):
        sys.exit("give at least one question file, for example --belebele-si sin_Sinh.jsonl")
    sys.exit(0 if check(a, os.path.join(SUPPLEMENT, "results"), os.path.join(SUPPLEMENT, "runs"), Report()) else 1)


if __name__ == "__main__":
    main()
