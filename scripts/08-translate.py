#!/usr/bin/env python3
"""B4: how well do the served models translate English to Sinhala and Sinhala to English?

Supplement B4 of the paper (plan 2026-12-22). Data: FLORES+ devtest,
eng_Latn and sin_Sinh, 1,012 sentences, the same sentences in the same order.

Five steps.

prepare
    Pairs eng_Latn.jsonl and sin_Sinh.jsonl of FLORES+ by id. Checks that
    each pair has the same id, url, domain and topic. Writes one item file:
    one JSON line per sentence with id, eng, sin, domain and topic.
    The item file contains FLORES+ text: keep it on the machine (the FLORES+
    terms forbid a re-host that web crawlers can read).

run
    Asks ONE model to translate every item, in ONE direction (en-si or si-en):
    one user message (the fixed prompt below), no system message,
    temperature 0, thinking off (chat_template_kwargs enable_thinking false),
    max_tokens 1536, one sentence for each request.
    --wrap gpt-oss-final, inkling-final or glimmer-final: for models that
    cannot switch off reasoning. The prompt goes as plain text to
    llama-server's /completion in the model's own chat form, with the start of
    the answer given (the same wraps as 04-mcq-accuracy.py), and the model
    writes to its end token (n_predict = max_tokens).
    --parallel N sends N requests at a time (llama-server -np N). The order of
    the answer file is always the item order.
    Nothing is sent without --owner-approved. --dry-run shows the first
    request and contacts nothing. Free memory is printed first.
    Writes  <out>/<model>.<tag>.answers.jsonl   id, reply, finish, tokens, secs
            <out>/<model>.<tag>.run.json        settings, input hash, counts, times
    The answer files contain the model's text: keep them on the machine.

score   (needs sacrebleu 2.6.0)
    chrF++ (sacrebleu CHRF, word_order 2, other values default) at corpus
    level, with a 95% interval from 1,000 bootstrap samples of sentences
    (seed fixed). The reply is used as it is, with only the whitespace at the
    two ends removed. Checks on each reply: empty; cut off at max_tokens;
    reasoning text; a copy of the source; wrong script (less than half of the
    letters in the target script); ZWJ (U+200D) count against the reference
    (en-si); chrF++ with all ZWJ removed from both sides (en-si).
    --public <csv> writes one row per sentence with no text: id, chrF++ of
    the sentence, characters, SHA-256 of the reply, the checks, and the chrF++
    statistics of the sentence (the n-gram counts that sacrebleu adds up for
    the corpus score), so that the corpus score and the intervals can be
    calculated again without the text.
    With more than one answer file (the same direction and sentences), each
    file after the first also gets its corpus chrF++ difference to the first,
    with a paired bootstrap interval (the same resampled sentences for both).

comet   (needs unbabel-comet 2.2.7, in its own venv; see the B4 record)
    COMET (Unbabel/wmt22-comet-da) on the CPU for one answer file: the
    system score and the score of each sentence. Loads the checkpoint from a
    local folder in weights-only mode and the XLM-R config and tokenizer
    from a local folder, with no network.

same
    Compares the replies of two answer files id by id (for example a run with
    -np 1 against a run with -np 4) and prints how many are the same.

The prompt (fixed before any result was seen):
    Translate the following sentence from English to Sinhala. Reply with the translation only.
    <blank line> <sentence>
For si-en: "from Sinhala to English".

Safety: the server key is read from --key-file, never printed or written,
error text is scrubbed of it, and it is only sent to localhost, 127.0.0.1 or
::1 (the code of 04-mcq-accuracy.py is used for this).

Run:
    python3 -I 08-translate.py prepare b1/flores_plus b4/items/flores-devtest.jsonl
    python3 -I 08-translate.py run b4/items/flores-devtest.jsonl --direction en-si \
        --model gemma-4-12B-qat --tag flores-en-si --out b4/runs --owner-approved
    env-score/bin/python -I 08-translate.py score b4/items/flores-devtest.jsonl \
        b4/runs/gemma-4-12B-qat.flores-en-si.answers.jsonl --direction en-si
    python3 -I 08-translate.py --self-test

Standard library, plus sacrebleu for score and unbabel-comet for comet.
"""

import argparse
import concurrent.futures
import hashlib
import importlib.util
import json
import os
import random
import re
import sys
import tempfile
import threading
import time
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("mcq", os.path.join(HERE, "04-mcq-accuracy.py"))
mcq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mcq)

DIRECTIONS = {"en-si": ("eng", "sin", "English", "Sinhala"), "si-en": ("sin", "eng", "Sinhala", "English")}
PROMPT = "Translate the following sentence from {src} to {tgt}. Reply with the translation only.\n\n{text}"
RAW_WRAPS = ("none", "gpt-oss-final", "inkling-final", "glimmer-final")
MAX_TOKENS = 1536
ZWJ = "‍"
BOOT_N = 1000
BOOT_SEED = 20261223
# Text that shows reasoning or template tokens in a reply.
LEAK = re.compile(r"<\|[a-z_]+\|>|<think>|</think>|<\|channel\|>|analysis<\|message\|>")
REFUSAL = re.compile(r"\b(I can(?:not|'t) (?:translate|help|provide)|I'm sorry|as an AI)\b", re.I)


def die(msg):
    sys.exit(msg)


# --------------------------------------------------------------------------------------------- items

def flores_items(folder):
    def rows(name):
        p = os.path.join(folder, name)
        return {r["id"]: r for r in (json.loads(x) for x in open(p, encoding="utf-8"))}
    en, si = rows("eng_Latn.jsonl"), rows("sin_Sinh.jsonl")
    if sorted(en) != sorted(si):
        die("eng_Latn and sin_Sinh have different ids")
    out = []
    for i in sorted(en):
        a, b = en[i], si[i]
        for k in ("url", "domain", "topic", "split"):
            if a.get(k) != b.get(k):
                die(f"id {i}: {k} differs between eng_Latn and sin_Sinh")
        if not a["text"].strip() or not b["text"].strip():
            die(f"id {i}: empty text")
        out.append({"id": i, "eng": a["text"], "sin": b["text"], "domain": a["domain"], "topic": a["topic"]})
    return out


def read_items(path):
    return [json.loads(x) for x in open(path, encoding="utf-8")]


def prompt(item, direction):
    s, _, sname, tname = DIRECTIONS[direction]
    return PROMPT.format(src=sname, tgt=tname, text=item[s])


# --------------------------------------------------------------------------------------------- run

def build_body(model, item, direction, max_tokens=MAX_TOKENS, wrap="none"):
    p = prompt(item, direction)
    if wrap != "none":
        return {"prompt": mcq.WRAPS[wrap].replace("{p}", p), "n_predict": max_tokens, "temperature": 0,
                "cache_prompt": False}
    return {"model": model, "messages": [{"role": "user", "content": p}], "temperature": 0,
            "max_tokens": max_tokens, "stream": False, "chat_template_kwargs": {"enable_thinking": False}}


def ask(base, key, body, timeout, raw, sleep=time.sleep):
    """One reply, or (None, reason). Chat uses 04-mcq-accuracy.ask; raw uses /completion with free text."""
    if not raw:
        return mcq.ask(base, key, body, timeout, sleep, "chat")
    url = re.sub(r"/v1$", "", base.rstrip("/")) + "/completion"
    last = "unknown"
    for attempt in range(mcq.RETRIES + 1):
        try:
            r = mcq.http_json(url, key, body, timeout)
            limit = bool(r.get("stopped_limit")) or r.get("stop_type") == "limit"
            return {"reply": r.get("content") or "", "finish": "length" if limit else "stop", "reasoning_chars": 0,
                    "served_model": r.get("model"), "prompt_tokens": r.get("tokens_evaluated"),
                    "completion_tokens": r.get("tokens_predicted")}, None
        except mcq.urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: " + mcq.scrub(e.read(2000).decode("utf-8", "replace"), key)[:200]
            if not (e.code in (408, 429) or e.code >= 500):
                break
        except (mcq.urllib.error.URLError, OSError, ValueError, KeyError, TypeError) as e:
            last = type(e).__name__ + ": " + mcq.scrub(str(e), key)[:200]
        if attempt < mcq.RETRIES:
            sleep(2 ** (attempt + 1))
    return None, last


def run_items(model, base, key, items, items_path, out_dir, tag, direction, max_tokens=MAX_TOKENS, timeout=900,
              resume=False, wrap="none", parallel=1, sleep=time.sleep, log=print):
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.join(out_dir, f"{mcq.slug(model)}.{mcq.slug(tag)}")
    ans_path, run_path = stem + ".answers.jsonl", stem + ".run.json"
    if os.path.exists(run_path):
        die(f"{run_path} exists: that run is complete")
    kept = {}
    if os.path.exists(ans_path):
        if not resume:
            die(f"{ans_path} exists from an unfinished run; pass --resume to continue it")
        for line in open(ans_path, encoding="utf-8"):
            e = json.loads(line)
            if "error" not in e:
                kept[e["id"]] = e
    raw = wrap != "none"
    started, t_run = mcq.now(), time.monotonic()
    lock, count, stop = threading.Lock(), [0], threading.Event()
    streak = [0]

    def one(item):
        if item["id"] in kept:
            return kept[item["id"]]
        if stop.is_set():
            return None
        t0 = time.monotonic()
        got, why = ask(base, key, build_body(model, item, direction, max_tokens, wrap), timeout, raw, sleep)
        secs = round(time.monotonic() - t0, 2)
        e = {"id": item["id"], "reply": "", "error": why, "secs": secs} if got is None else {"id": item["id"], **got, "secs": secs}
        with lock:
            count[0] += 1
            streak[0] = streak[0] + 1 if got is None else 0
            if streak[0] >= mcq.STOP_AFTER:
                stop.set()
            log(f"{count[0]}/{len(items) - len(kept)} id {item['id']} " +
                (f"ERROR {why[:80]}" if got is None else f"{secs}s {got.get('completion_tokens')} tokens {got['finish']}"))
        return e

    entries = []
    # Each reply is written as soon as it and all replies before it are in (item order), so a
    # stopped run keeps its replies for --resume.
    with open(ans_path, "w", encoding="utf-8") as fh, \
            concurrent.futures.ThreadPoolExecutor(max_workers=max(1, parallel)) as ex:
        for e in ex.map(one, items):
            if e is None:
                continue
            entries.append(e)
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
            fh.flush()
    if stop.is_set():
        log(f"{mcq.STOP_AFTER} failures in a row: stopped; --resume continues later")
    done = [e for e in entries if "error" not in e]
    first = build_body(model, items[0], direction, max_tokens, wrap)
    run = {"script": "08-translate.py", "script_sha256": mcq.sha256_file(os.path.abspath(__file__)),
           "model": model, "tag": tag, "direction": direction, "base_url": base,
           "items": os.path.basename(items_path), "items_sha256": mcq.sha256_file(items_path),
           "item_ids": [it["id"] for it in items] if len(items) < 1012 else "all",
           "served_model_names": sorted({e["served_model"] for e in done if e.get("served_model")}),
           "wrap": wrap, "endpoint": "/completion" if raw else "/chat/completions", "temperature": 0,
           "max_tokens": max_tokens, "parallel": parallel,
           "chat_template_kwargs": None if raw else first["chat_template_kwargs"],
           "prompt_template_sha256": hashlib.sha256(PROMPT.encode()).hexdigest(),
           "requested": len(items), "answered": len(done), "errors": len(entries) - len(done),
           "not_asked": len(items) - len(entries),
           "cut_off_by_max_tokens": sum(1 for e in done if e.get("finish") == "length"),
           "with_reasoning_text": sum(1 for e in done if e.get("reasoning_chars")),
           "prompt_tokens": sum(e.get("prompt_tokens") or 0 for e in done),
           "completion_tokens": sum(e.get("completion_tokens") or 0 for e in done),
           "request_seconds": round(sum(e.get("secs") or 0 for e in entries), 1),
           "wall_seconds": round(time.monotonic() - t_run, 1), "started": started, "finished": mcq.now()}
    run["complete"] = len(done) == len(items)
    if run["complete"]:
        with open(run_path, "w", encoding="utf-8") as fh:
            json.dump(run, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        for p in (ans_path, run_path):
            os.chmod(p, 0o444)
    else:
        log(f"unfinished: {len(done)} of {len(items)} answered; no run record written; use --resume")
    return run


# --------------------------------------------------------------------------------------------- checks

def script_share(text, target):
    """Share of letters (L* and M* characters) that are in the target script: Sinhala block or Latin."""
    n = k = 0
    for ch in text:
        cat = unicodedata.category(ch)
        if not (cat.startswith("L") or cat.startswith("M")):
            continue
        n += 1
        if target == "sin" and "඀" <= ch <= "෿":
            k += 1
        elif target == "eng" and ch.isascii():
            k += 1
    return k / n if n else 0.0


def norm(text):
    return " ".join(text.split()).casefold()


def checks(item, entry, direction):
    s, t = DIRECTIONS[direction][:2]
    reply = (entry.get("reply") or "").strip()
    share = script_share(reply, t)
    return {"empty": not reply, "cut_off": entry.get("finish") == "length",
            "reasoning": bool(entry.get("reasoning_chars")) or bool(LEAK.search(reply)),
            "refusal": bool(REFUSAL.search(reply)), "copy": bool(reply) and norm(reply) == norm(item[s]),
            "wrong_script": bool(reply) and share < 0.5, "script_share": round(share, 3),
            "zwj_reply": reply.count(ZWJ), "zwj_ref": item[t].count(ZWJ)}


# --------------------------------------------------------------------------------------------- score

def chrf_metric():
    try:
        from sacrebleu.metrics import CHRF
    except ImportError:
        die("score needs sacrebleu 2.6.0 (the env-score venv)")
    return CHRF(word_order=2)


def corpus_stats(metric, hyps, refs):
    return metric._extract_corpus_statistics(hyps, [refs])


def from_stats(metric, rows):
    total = [sum(col) for col in zip(*rows)]
    return metric._compute_score_from_stats(total).score


def bootstrap(metric, stats, n=BOOT_N, seed=BOOT_SEED, other=None):
    """95% interval of corpus chrF++ (or of the difference to `other`, the same sentences) by resampling sentences."""
    rng = random.Random(seed)
    m = len(stats)
    vals = []
    for _ in range(n):
        idx = [rng.randrange(m) for _ in range(m)]
        v = from_stats(metric, [stats[i] for i in idx])
        if other is not None:
            v -= from_stats(metric, [other[i] for i in idx])
        vals.append(v)
    vals.sort()
    return vals[int(0.025 * n)], vals[int(0.975 * n) - 1]


def read_answers(path):
    return {e["id"]: e for e in (json.loads(x) for x in open(path, encoding="utf-8"))}


def score_one(items, ans, direction, metric):
    t = DIRECTIONS[direction][1]
    miss = [it["id"] for it in items if it["id"] not in ans or "error" in ans[it["id"]]]
    if miss:
        die(f"{len(miss)} items have no answer, for example id {miss[0]}")
    hyps = [(ans[it["id"]].get("reply") or "").strip() for it in items]
    refs = [it[t] for it in items]
    stats = corpus_stats(metric, hyps, refs)
    res = {"n": len(items), "chrf++": from_stats(metric, stats)}
    res["ci95"] = bootstrap(metric, stats)
    ck = [checks(it, ans[it["id"]], direction) for it in items]
    for k in ("empty", "cut_off", "reasoning", "refusal", "copy", "wrong_script"):
        res[k] = sum(c[k] for c in ck)
    if direction == "en-si":
        res["zwj_reply"] = sum(c["zwj_reply"] for c in ck)
        res["zwj_ref"] = sum(c["zwj_ref"] for c in ck)
        res["chrf++_no_zwj"] = metric.corpus_score([h.replace(ZWJ, "") for h in hyps],
                                                   [[r.replace(ZWJ, "") for r in refs]]).score
    res["signature"] = str(metric.get_signature())
    return res, stats, hyps, ck


def cmd_score(a):
    items = read_items(a.items)
    if a.first:
        items = items[:a.first]
    metric = chrf_metric()
    out = []
    first_stats = None
    for path in a.answers:
        ans = read_answers(path)
        if a.subset:
            keep = set(ans)
            items_here = [it for it in items if it["id"] in keep]
        else:
            items_here = items
        res, stats, hyps, ck = score_one(items_here, ans, a.direction, metric)
        res["answers"] = os.path.basename(path)
        if first_stats is None:
            first_stats = stats
        elif len(stats) == len(first_stats):
            d = from_stats(metric, stats) - from_stats(metric, first_stats)
            res["diff_to_first"] = d
            res["diff_ci95"] = bootstrap(metric, stats, other=first_stats)
        out.append(res)
        if a.public and len(a.answers) == 1:
            import csv
            with open(a.public, "w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow(["id", "chrf_pp", "chars", "reply_sha256", "empty", "cut_off", "reasoning", "refusal",
                            "copy", "wrong_script", "script_share", "zwj_reply", "zwj_ref", "chrf_stats"])
                t = DIRECTIONS[a.direction][1]
                for it, h, c, st in zip(items_here, hyps, ck, stats):
                    w.writerow([it["id"], round(metric.sentence_score(h, [it[t]]).score, 2), len(h),
                                hashlib.sha256(h.encode("utf-8")).hexdigest(), int(c["empty"]), int(c["cut_off"]),
                                int(c["reasoning"]), int(c["refusal"]), int(c["copy"]), int(c["wrong_script"]),
                                c["script_share"], c["zwj_reply"], c["zwj_ref"], " ".join(str(v) for v in st)])
    cols = ["answers", "n", "chrF++ (95%)", "empty", "cut off", "reasoning", "refusal", "copy", "wrong script"]
    if a.direction == "en-si":
        cols += ["ZWJ reply/ref", "chrF++ no ZWJ"]
    if len(out) > 1:
        cols += ["diff to first (95%)"]
    print("| " + " | ".join(cols) + " |")
    print("|" + "---|" * len(cols))
    for r in out:
        row = [r["answers"], str(r["n"]), f"{r['chrf++']:.2f} ({r['ci95'][0]:.2f}–{r['ci95'][1]:.2f})",
               *(str(r[k]) for k in ("empty", "cut_off", "reasoning", "refusal", "copy", "wrong_script"))]
        if a.direction == "en-si":
            row += [f"{r['zwj_reply']}/{r['zwj_ref']}", f"{r['chrf++_no_zwj']:.2f}"]
        if len(out) > 1:
            row += [f"{r['diff_to_first']:+.2f} ({r['diff_ci95'][0]:+.2f} to {r['diff_ci95'][1]:+.2f})"
                    if "diff_to_first" in r else ""]
        print("| " + " | ".join(row) + " |")
    print(f"\n{out[0]['signature']}; bootstrap {BOOT_N} samples, seed {BOOT_SEED}")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=2)
            fh.write("\n")


# --------------------------------------------------------------------------------------------- comet

def cmd_comet(a):
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    os.environ["TORCH_FORCE_WEIGHTS_ONLY_LOAD"] = "1"
    try:
        from comet.models import str2model
    except ImportError:
        die("comet needs unbabel-comet 2.2.7 (the env-comet venv)")
    items = read_items(a.items)
    ans = read_answers(a.answers)
    items = [it for it in items if it["id"] in ans]
    s, t = DIRECTIONS[a.direction][:2]
    data = [{"src": it[s], "mt": (ans[it["id"]].get("reply") or "").strip(), "ref": it[t]} for it in items]
    ckpt = os.path.join(a.comet_dir, "checkpoints", "model.ckpt")
    t0 = time.monotonic()
    model = str2model["regression_metric"].load_from_checkpoint(
        checkpoint_path=ckpt, load_pretrained_weights=False, pretrained_model=a.xlmr_dir,
        local_files_only=True, map_location="cpu", strict=False)
    o = model.predict(data, batch_size=a.batch_size, gpus=0, progress_bar=False)
    res = {"answers": os.path.basename(a.answers), "n": len(items), "comet": o.system_score,
           "model": "Unbabel/wmt22-comet-da", "checkpoint_sha256": mcq.sha256_file(ckpt),
           "seconds": round(time.monotonic() - t0, 1)}
    print(json.dumps(res))
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            for it, sc in zip(items, o.scores):
                fh.write(json.dumps({"id": it["id"], "comet": round(sc, 4)}) + "\n")


# --------------------------------------------------------------------------------------------- other commands

def cmd_prepare(a):
    items = flores_items(a.source)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        for it in items:
            fh.write(json.dumps(it, ensure_ascii=False) + "\n")
    print(f"{len(items)} items -> {a.out}  sha256 {mcq.sha256_file(a.out)}")


def cmd_run(a):
    items = read_items(a.items)
    if a.first:
        items = items[:a.first]
    raw = a.wrap != "none"
    body = build_body(a.model, items[0], a.direction, a.max_tokens, a.wrap)
    print(f"free memory: {mcq.mem_available_gib()} GiB; {len(items)} items; {a.direction}; wrap {a.wrap}; parallel {a.parallel}")
    if a.dry_run:
        print(json.dumps(body, ensure_ascii=False, indent=2)[:3000])
        return
    if not a.owner_approved:
        die("not sent: pass --owner-approved (the first request may load the model)")
    key = None
    if a.key_file != "none":
        mcq.check_base_url(a.base_url)
        key = mcq.read_key(a.key_file)
    run = run_items(a.model, a.base_url, key, items, a.items, a.out, a.tag, a.direction, a.max_tokens, a.timeout,
                    a.resume, a.wrap, a.parallel)
    print(json.dumps({k: run[k] for k in ("requested", "answered", "errors", "cut_off_by_max_tokens",
                                           "with_reasoning_text", "completion_tokens", "wall_seconds")}))


def cmd_same(a):
    x, y = read_answers(a.first_answers), read_answers(a.second_answers)
    ids = sorted(set(x) & set(y))
    diff = [i for i in ids if (x[i].get("reply") or "") != (y[i].get("reply") or "")]
    print(f"{len(ids) - len(diff)} of {len(ids)} replies the same; different ids: {diff[:20]}")


# --------------------------------------------------------------------------------------------- self-test

def self_test():
    import http.server
    ok = 0

    def check(cond, what):
        nonlocal ok
        if not cond:
            die(f"self-test FAILED: {what}")
        ok += 1

    it = {"id": 7, "eng": "The cat sat.", "sin": "පූසා වාඩි විය.",
          "domain": "d", "topic": "t"}
    p = prompt(it, "en-si")
    check(p == "Translate the following sentence from English to Sinhala. Reply with the translation only.\n\nThe cat sat.", "prompt en-si")
    check(prompt(it, "si-en").startswith("Translate the following sentence from Sinhala to English."), "prompt si-en")
    b = build_body("m", it, "en-si")
    check(b["temperature"] == 0 and b["max_tokens"] == 1536 and b["chat_template_kwargs"] == {"enable_thinking": False}
          and "system" not in json.dumps(b["messages"]), "chat body")
    rb = build_body("m", it, "si-en", wrap="gpt-oss-final")
    check(rb["n_predict"] == 1536 and rb["prompt"].endswith("<|channel|>final<|message|>") and it["sin"] in rb["prompt"], "raw body")

    check(script_share(it["sin"], "sin") == 1.0 and script_share("The cat", "sin") == 0.0, "script share")
    check(script_share("Colombo ක", "eng") > 0.8, "script share eng")
    c = checks(it, {"reply": " The cat sat. ", "finish": "stop"}, "si-en")
    check(not c["copy"] and not c["wrong_script"], "checks: good reply")
    c = checks(it, {"reply": it["sin"], "finish": "length"}, "si-en")
    check(c["copy"] and c["wrong_script"] and c["cut_off"], "checks: copy, wrong script, cut off")
    c = checks(it, {"reply": "<|channel|>analysis x", "finish": "stop"}, "en-si")
    check(c["reasoning"], "checks: template text")
    check(checks(it, {"reply": "ශ්‍රී", "finish": "stop"}, "en-si")["zwj_reply"] == 1, "zwj count")

    # A fake llama-server: chat and /completion; replies depend only on the request, so order can be checked.
    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *x):
            pass

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            time.sleep(0.01)
            if self.path.endswith("/completion"):
                r = {"content": "raw:" + body["prompt"][-12:], "stopped_limit": body["n_predict"] < 5,
                     "tokens_evaluated": 9, "tokens_predicted": 3, "model": "fake"}
            else:
                txt = body["messages"][0]["content"].split("\n\n", 1)[1]
                if txt == "FAIL":
                    self.send_response(400)
                    self.end_headers()
                    self.wfile.write(b"bad")
                    return
                r = {"model": "fake", "choices": [{"message": {"content": "T:" + txt}, "finish_reason": "stop"}],
                     "usage": {"prompt_tokens": 9, "completion_tokens": 3}}
            d = json.dumps(r).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(d)))
            self.end_headers()
            self.wfile.write(d)

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/v1"
    items = [{"id": i, "eng": f"sentence {i}", "sin": f"වාක්‍ය {i}", "domain": "d", "topic": "t"}
             for i in range(12)]
    with tempfile.TemporaryDirectory() as d:
        ip = os.path.join(d, "items.jsonl")
        with open(ip, "w", encoding="utf-8") as fh:
            for x in items:
                fh.write(json.dumps(x, ensure_ascii=False) + "\n")
        quiet = lambda *x: None
        r1 = run_items("m", base, None, items, ip, d, "p1", "en-si", parallel=1, log=quiet)
        r4 = run_items("m", base, None, items, ip, d, "p4", "en-si", parallel=4, log=quiet)
        check(r1["complete"] and r4["complete"] and r4["parallel"] == 4, "runs complete")
        a1 = [json.loads(x) for x in open(os.path.join(d, "m.p1.answers.jsonl"), encoding="utf-8")]
        a4 = [json.loads(x) for x in open(os.path.join(d, "m.p4.answers.jsonl"), encoding="utf-8")]
        check([e["id"] for e in a4] == list(range(12)), "parallel keeps item order")
        check([e["reply"] for e in a1] == [e["reply"] for e in a4] == [f"T:sentence {i}" for i in range(12)], "replies")
        rr = run_items("m", base, None, items[:2], ip, d, "raw", "si-en", max_tokens=3, wrap="inkling-final", log=quiet)
        check(rr["endpoint"] == "/completion" and rr["cut_off_by_max_tokens"] == 2, "raw run and cut-off")
        bad = items[:3] + [{"id": 99, "eng": "FAIL", "sin": "x", "domain": "d", "topic": "t"}]
        rb = run_items("m", base, None, bad, ip, d, "bad", "en-si", log=quiet, sleep=lambda s: None)
        check(not rb["complete"] and rb["errors"] == 1 and not os.path.exists(os.path.join(d, "m.bad.run.json")), "error run")

        try:
            metric = chrf_metric()
        except SystemExit:
            metric = None
        if metric is not None:
            hyps = ["the cat sat", "a dog ran fast", "hello", ""]
            refs = ["the cat sat down", "the dog ran", "hello there", "nothing"]
            st = corpus_stats(metric, hyps, refs)
            check(abs(from_stats(metric, st) - metric.corpus_score(hyps, [refs]).score) < 1e-9, "stats sum = corpus chrF++")
            lo, hi = bootstrap(metric, st, n=200)
            check(lo <= from_stats(metric, st) <= hi, "bootstrap interval holds the score")
            lo, hi = bootstrap(metric, st, n=200, other=st)
            check(lo == hi == 0, "paired bootstrap of a run with itself is 0")
            check(str(metric.get_signature()) == "nrefs:1|case:mixed|eff:yes|nc:6|nw:2|space:no|version:2.6.0", "signature")
        else:
            print("sacrebleu not found: score checks skipped")
    srv.shutdown()
    print(f"self-test passed ({ok} checks)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("prepare")
    p.add_argument("source", help="folder with eng_Latn.jsonl and sin_Sinh.jsonl")
    p.add_argument("out")
    r = sub.add_parser("run")
    r.add_argument("items")
    r.add_argument("--model", required=True)
    r.add_argument("--direction", choices=sorted(DIRECTIONS), required=True)
    r.add_argument("--tag", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--first", type=int)
    r.add_argument("--max-tokens", type=int, default=MAX_TOKENS)
    r.add_argument("--timeout", type=int, default=900)
    r.add_argument("--base-url", default=mcq.DEFAULT_URL)
    r.add_argument("--key-file", default=mcq.DEFAULT_KEY)
    r.add_argument("--wrap", choices=RAW_WRAPS, default="none")
    r.add_argument("--parallel", type=int, default=1)
    r.add_argument("--resume", action="store_true")
    r.add_argument("--dry-run", action="store_true")
    r.add_argument("--owner-approved", action="store_true")
    s = sub.add_parser("score")
    s.add_argument("items")
    s.add_argument("answers", nargs="+")
    s.add_argument("--direction", choices=sorted(DIRECTIONS), required=True)
    s.add_argument("--first", type=int)
    s.add_argument("--subset", action="store_true", help="score only the items in the answer file (a trial)")
    s.add_argument("--public", help="one answer file: write a per-sentence CSV with no text")
    s.add_argument("--json")
    c = sub.add_parser("comet")
    c.add_argument("items")
    c.add_argument("answers")
    c.add_argument("--direction", choices=sorted(DIRECTIONS), required=True)
    c.add_argument("--comet-dir", required=True)
    c.add_argument("--xlmr-dir", required=True)
    c.add_argument("--batch-size", type=int, default=16)
    c.add_argument("--out")
    m = sub.add_parser("same")
    m.add_argument("first_answers")
    m.add_argument("second_answers")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    {"prepare": cmd_prepare, "run": cmd_run, "score": cmd_score, "comet": cmd_comet, "same": cmd_same}.get(
        a.cmd, lambda _: ap.print_help())(a)


if __name__ == "__main__":
    main()
