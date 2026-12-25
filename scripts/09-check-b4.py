#!/usr/bin/env python3
"""Check the published results of Supplement B4 against the FLORES+ files.

A reader accepts the terms of openlanguagedata/flores_plus on Hugging Face,
downloads devtest/eng_Latn.jsonl and devtest/sin_Sinh.jsonl, then runs this
script. It needs no GPU and no model. It does five checks:

  1. The downloaded files have the SHA-256 in results/files.sha256.
  2. The item file that 08-translate.py makes from them has the SHA-256 in
     files.sha256 and in each run record, and each row of results/items.csv
     has the SHA-256 of its English and its Sinhala sentence.
  3. Each run record says that all 1,012 sentences have a reply and that no
     request failed, and each sentence file has the 1,012 ids in order.
  4. Needs sacrebleu 2.6.0: the reference part of the chrF++ statistics of
     each sentence is the count made again from the downloaded Sinhala or
     English sentence. A wrong reference gives other counts.
  5. The scores in results/translation.csv are the scores calculated again
     from the sentence files: the check counts and the COMET mean (always),
     and with sacrebleu 2.6.0 also the corpus chrF++, its 95% interval and the
     paired difference to Gemma 4 26B (the same 1,000 bootstrap samples).

Optional, with --answers: a reader who runs a model again with 08-translate.py
gives the new answer file, and the script compares the SHA-256 of each reply
with the published one. The replies themselves are not published (FLORES+
terms), so this is the only check of a reply.

Each check prints "same", "different" or "skipped". The exit status is 1 if a
check is "different".

    python3 -I scripts/09-check-b4.py --data flores_plus

--data is the folder with eng_Latn.jsonl and sin_Sinh.jsonl.
Self-test: python3 -I scripts/09-check-b4.py --self-test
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
SUPPLEMENT = os.path.join(HERE, "..", "supplements", "b4-translation")
PREFIX = "openlanguagedata/flores_plus/devtest/"
ITEM_FILE = "flores-devtest.jsonl"
CHECKS = ["empty", "cut_off", "reasoning", "refusal", "copy", "wrong_script"]
DIRS = {"English to Sinhala": "en-si", "Sinhala to English": "si-en"}
FIRST = "Gemma 4 26B A4B"


def load_tr():
    spec = importlib.util.spec_from_file_location("tr", os.path.join(HERE, "08-translate.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


TR = load_tr()


class Report:
    def __init__(self, out=print):
        self.out = out
        self.counts = collections.Counter()

    def __call__(self, verdict, what, detail=""):
        self.counts[verdict] += 1
        self.out(f"{verdict:9s} {what}" + (f": {detail}" if detail else ""))


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(path):
    with open(path, "rb") as fh:
        return sha_bytes(fh.read())


def read_sha_list(path):
    out = {}
    for line in open(path, encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            h, name = line.split(None, 1)
            out[name.strip()] = h
    return out


def item_bytes(items):
    return "".join(json.dumps(it, ensure_ascii=False) + "\n" for it in items).encode("utf-8")


def try_metric():
    try:
        from sacrebleu.metrics import CHRF
        import sacrebleu
    except ImportError:
        return None
    if sacrebleu.__version__ != "2.6.0":
        return None
    return CHRF(word_order=2)


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def close(a, b, tol):
    return abs(float(a) - float(b)) <= tol


def check_all(sup, data, report, answers=(), metric="auto"):
    hashes = read_sha_list(os.path.join(sup, "results", "files.sha256"))
    rows = read_csv(os.path.join(sup, "results", "translation.csv"))
    if metric == "auto":
        metric = try_metric()

    # 1. Downloaded files
    items = None
    if data:
        ok = True
        for f in ("eng_Latn.jsonl", "sin_Sinh.jsonl"):
            p = os.path.join(data, f)
            if not os.path.exists(p):
                report("different", f"file {f}", "not found in --data")
                ok = False
                continue
            got = sha_file(p)
            if got == hashes.get(PREFIX + f):
                report("same", f"file {f}")
            else:
                report("different", f"file {f}", f"SHA-256 {got[:12]}…, expected {hashes.get(PREFIX + f, '?')[:12]}…")
                ok = False
        # The next checks also run with a changed file, so that they show where it is different.
        if all(os.path.exists(os.path.join(data, f)) for f in ("eng_Latn.jsonl", "sin_Sinh.jsonl")):
            try:
                items = TR.flores_items(data)
            except SystemExit as e:
                report("different", "sentence pairs", str(e))
    else:
        report("skipped", "files", "no --data")

    # 2. Item file and items.csv
    if items is not None:
        h = sha_bytes(item_bytes(items))
        report("same" if h == hashes.get(ITEM_FILE) else "different", "item file", h[:12] + "…")
        bad_runs = [r["run_file"] for r in rows
                    if json.load(open(os.path.join(sup, r["run_file"]), encoding="utf-8"))["items_sha256"] != h]
        report("different" if bad_runs else "same", "item file in each run record",
               f"{len(bad_runs)} differ" if bad_runs else f"{len(rows)} runs")
        ic = read_csv(os.path.join(sup, "results", "items.csv"))
        bad = [r["id"] for r, it in zip(ic, items)
               if int(r["id"]) != it["id"] or r["eng_sha256"] != sha_bytes(it["eng"].encode())
               or r["sin_sha256"] != sha_bytes(it["sin"].encode())]
        if len(ic) != len(items):
            bad.append("count")
        report("different" if bad else "same", "items.csv", f"{len(bad)} rows differ" if bad else f"{len(ic)} rows")
    else:
        report("skipped", "item file", "no FLORES+ files")

    # 3. Runs
    sentences = {}
    bad = []
    ids_ref = [int(r["id"]) for r in read_csv(os.path.join(sup, "results", "items.csv"))]
    for r in rows:
        run = json.load(open(os.path.join(sup, r["run_file"]), encoding="utf-8"))
        s = read_csv(os.path.join(sup, r["sentence_file"]))
        sentences[r["sentence_file"]] = s
        if not (run.get("complete") and run["answered"] == run["requested"] == 1012 and run["errors"] == 0
                and run["direction"] == DIRS[r["direction"]] and [int(x["id"]) for x in s] == ids_ref):
            bad.append(r["run_file"])
    report("different" if bad else "same", "runs complete, sentence files in item order",
           ", ".join(bad) if bad else f"{len(rows)} runs")

    # 4. Reference counts in the chrF++ statistics
    if metric is not None and items is not None:
        refs = {}
        for d in ("en-si", "si-en"):
            t = TR.DIRECTIONS[d][1]
            st = TR.corpus_stats(metric, [""] * len(items), [it[t] for it in items])
            refs[d] = [row[1::3] for row in st]
        bad = []
        for r in rows:
            d = DIRS[r["direction"]]
            got = [[int(v) for v in x["chrf_stats"].split()][1::3] for x in sentences[r["sentence_file"]]]
            if got != refs[d]:
                bad.append(r["sentence_file"])
        report("different" if bad else "same", "reference counts in the chrF++ statistics",
               f"{len(bad)} of {len(rows)} runs differ, for example {bad[0]}" if bad else f"{len(rows)} runs")
    else:
        report("skipped", "reference counts", "needs sacrebleu 2.6.0 and the FLORES+ files")

    # 5. Scores
    bad = []
    for r in rows:
        s = sentences[r["sentence_file"]]
        for k in CHECKS:
            if int(r[k]) != sum(int(x[k]) for x in s):
                bad.append(f"{r['model']} {r['direction']} {k}")
        if not close(r["comet_mean_of_sentences"], statistics.fmean(float(x["comet"]) for x in s), 1e-4):
            bad.append(f"{r['model']} {r['direction']} COMET mean")
        if not close(r["comet"], r["comet_mean_of_sentences"], 1e-4):
            bad.append(f"{r['model']} {r['direction']} COMET system score")
    report("different" if bad else "same", "check counts and COMET", "; ".join(bad[:5]) if bad else f"{len(rows)} runs")
    if metric is not None:
        bad = []
        first = {}
        for r in rows:
            st = [[int(v) for v in x["chrf_stats"].split()] for x in sentences[r["sentence_file"]]]
            score = TR.from_stats(metric, st)
            lo, hi = TR.bootstrap(metric, st)
            if not (close(r["chrf_pp"], score, 0.006) and close(r["chrf_pp_95_low"], lo, 0.006)
                    and close(r["chrf_pp_95_high"], hi, 0.006)):
                bad.append(f"{r['model']} {r['direction']} chrF++")
            if r["model"] == FIRST:
                first[r["direction"]] = st
            elif r["direction"] in first:
                f = first[r["direction"]]
                dlo, dhi = TR.bootstrap(metric, st, other=f)
                d = score - TR.from_stats(metric, f)
                if not (close(r["diff_to_gemma_4_26b"], d, 0.006) and close(r["diff_95_low"], dlo, 0.006)
                        and close(r["diff_95_high"], dhi, 0.006)):
                    bad.append(f"{r['model']} {r['direction']} difference")
        report("different" if bad else "same", "corpus chrF++, intervals and differences",
               "; ".join(bad[:5]) if bad else f"{len(rows)} runs")
    else:
        report("skipped", "corpus chrF++", "needs sacrebleu 2.6.0")

    # Optional: replies of a new run
    for path in answers:
        stem = os.path.basename(path).replace(".answers.jsonl", "")
        sf = f"results/sentences/{stem}.csv"
        if sf not in sentences:
            report("skipped", f"replies of {stem}", "no published run with this name")
            continue
        pub = {int(x["id"]): x["reply_sha256"] for x in sentences[sf]}
        mine = {e["id"]: sha_bytes((e.get("reply") or "").strip().encode("utf-8"))
                for e in (json.loads(x) for x in open(path, encoding="utf-8"))}
        common = sorted(set(pub) & set(mine))
        same = sum(pub[i] == mine[i] for i in common)
        report("same" if common and same == len(common) else "different", f"replies of {stem}",
               f"{same} of {len(common)} replies the same")
    return report.counts


def self_test():
    ok = 0

    def check(cond, what):
        nonlocal ok
        if not cond:
            sys.exit(f"self-test FAILED: {what}")
        ok += 1

    metric = try_metric()
    with tempfile.TemporaryDirectory() as d:
        data, sup = os.path.join(d, "data"), os.path.join(d, "sup")
        for p in (data, os.path.join(sup, "results", "sentences"), os.path.join(sup, "runs")):
            os.makedirs(p)
        en = [{"id": i, "text": f"The cat {i} sat.", "url": "u", "domain": "wikinews", "topic": "t", "split": "devtest"}
              for i in range(5)]
        si = [dict(e, text=f"පූසා {i} වාඩි විය.") for i, e in enumerate(en)]
        for name, rows in (("eng_Latn.jsonl", en), ("sin_Sinh.jsonl", si)):
            with open(os.path.join(data, name), "w", encoding="utf-8") as fh:
                for r in rows:
                    fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        items = TR.flores_items(data)
        ih = sha_bytes(item_bytes(items))
        with open(os.path.join(sup, "results", "files.sha256"), "w") as fh:
            fh.write(f"# test\n{sha_file(os.path.join(data, 'eng_Latn.jsonl'))}  {PREFIX}eng_Latn.jsonl\n"
                     f"{sha_file(os.path.join(data, 'sin_Sinh.jsonl'))}  {PREFIX}sin_Sinh.jsonl\n{ih}  {ITEM_FILE}\n")
        with open(os.path.join(sup, "results", "items.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["id", "domain", "eng_chars", "eng_sha256", "sin_chars", "sin_sha256", "sin_zwj"])
            for it in items:
                w.writerow([it["id"], it["domain"], len(it["eng"]), sha_bytes(it["eng"].encode()),
                            len(it["sin"]), sha_bytes(it["sin"].encode()), 0])
        replies = {"A": [it["sin"] for it in items], "B": ["පූසා" for _ in items]}
        rows = []
        for model, name in (("A", FIRST), ("B", "Other")):
            hyps = replies[model]
            st = TR.corpus_stats(metric, hyps, [it["sin"] for it in items]) if metric else [[0] * 24 for _ in items]
            sf = f"results/sentences/{model}.flores-en-si.csv"
            with open(os.path.join(sup, sf), "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["id", "chrf_pp", "comet", "chars", "reply_sha256", *CHECKS, "chrf_stats"])
                for it, h, s in zip(items, hyps, st):
                    w.writerow([it["id"], 0, "0.5000", len(h), sha_bytes(h.encode()), 0, 0, 0, 0, 0, 0,
                                " ".join(map(str, s))])
            rf = f"runs/{model}.flores-en-si.run.json"
            json.dump({"items_sha256": ih, "complete": True, "answered": 1012, "requested": 1012, "errors": 0,
                       "direction": "en-si"}, open(os.path.join(sup, rf), "w"))
            row = {"model": name, "direction": "English to Sinhala", "comet": 0.5, "comet_mean_of_sentences": 0.5,
                   **{k: 0 for k in CHECKS}, "run_file": rf, "sentence_file": sf}
            if metric:
                lo, hi = TR.bootstrap(metric, st)
                row.update(chrf_pp=round(TR.from_stats(metric, st), 2), chrf_pp_95_low=round(lo, 2),
                           chrf_pp_95_high=round(hi, 2))
            rows.append(row)
        if metric:
            sa = TR.corpus_stats(metric, replies["A"], [it["sin"] for it in items])
            sb = TR.corpus_stats(metric, replies["B"], [it["sin"] for it in items])
            a, b = TR.bootstrap(metric, sb, other=sa)
            rows[1].update(diff_to_gemma_4_26b=round(TR.from_stats(metric, sb) - TR.from_stats(metric, sa), 2),
                           diff_95_low=round(a, 2), diff_95_high=round(b, 2))
        cols = sorted({k for r in rows for k in r})
        with open(os.path.join(sup, "results", "translation.csv"), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
        quiet = lambda *x: None
        c = check_all(sup, data, Report(quiet), metric=metric)
        check(c["different"] == 0, f"good data: all same {dict(c)}")
        check(c["same"] >= (7 if metric else 5), f"enough checks ran {dict(c)}")
        # A changed Sinhala file is found.
        si[0]["text"] = "වෙනස්"
        with open(os.path.join(data, "sin_Sinh.jsonl"), "w", encoding="utf-8") as fh:
            for r in si:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        c = check_all(sup, data, Report(quiet), metric=metric)
        check(c["different"] >= (5 if metric else 3), f"changed FLORES+ file is found in several checks {dict(c)}")
        # A changed check count is found.
        si[0]["text"] = "පූසා 0 වාඩි විය."
        with open(os.path.join(data, "sin_Sinh.jsonl"), "w", encoding="utf-8") as fh:
            for r in si:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        rows[1]["copy"] = 1
        with open(os.path.join(sup, "results", "translation.csv"), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
        c = check_all(sup, data, Report(quiet), metric=metric)
        check(c["different"] == 1, f"changed check count is found {dict(c)}")
        rows[1]["copy"] = 0
        with open(os.path.join(sup, "results", "translation.csv"), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
        # Replies of a new run.
        ap = os.path.join(d, "B.flores-en-si.answers.jsonl")
        with open(ap, "w", encoding="utf-8") as fh:
            for it in items:
                fh.write(json.dumps({"id": it["id"], "reply": " පූසා "}, ensure_ascii=False) + "\n")
        out = []
        c = check_all(sup, data, Report(out.append), answers=[ap], metric=metric)
        check(any("5 of 5 replies the same" in x for x in out) and c["different"] == 0, "same replies")
        with open(ap, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"id": 0, "reply": "x"}) + "\n")
        c = check_all(sup, data, Report(quiet), answers=[ap], metric=metric)
        check(c["different"] == 1, "a different reply is found")
        if metric is None:
            print("sacrebleu 2.6.0 not found: chrF++ checks skipped in the self-test")
    print(f"self-test passed ({ok} checks)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", help="folder with eng_Latn.jsonl and sin_Sinh.jsonl of FLORES+ devtest")
    ap.add_argument("--supplement", default=SUPPLEMENT)
    ap.add_argument("--answers", nargs="*", default=[], help="answer files of your own runs (optional)")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return
    if try_metric() is None:
        print("sacrebleu 2.6.0 not found: the chrF++ checks are skipped (pip install sacrebleu==2.6.0)")
    c = check_all(a.supplement, a.data, Report(), answers=a.answers)
    print(f"\n{c['same']} same, {c['different']} different, {c['skipped']} skipped")
    sys.exit(1 if c["different"] else 0)


if __name__ == "__main__":
    main()
