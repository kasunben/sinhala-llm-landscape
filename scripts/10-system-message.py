#!/usr/bin/env python3
"""B5: in which language does a model answer, and does it obey a system message in Sinhala?

Supplement B5 of the paper (plan 2026-12-25). The prompts are our own
(prompts.json, written by Claude, the Sinhala reviewed by the author on
2026-12-25). Their SHA-256 is fixed below: the script stops for another file,
unless --any-prompts is given (for tests only).

Parts. One run is one model and one part; each part has its own answer file.

    L-none     set L (56 single prompts and 6 chats of 4 turns), no system message
    L-sys-en   set L, the system message sys-en (English, Sinhala as the default)
    L-sys-si   set L, the system message sys-si (the same message in Sinhala)
    I-en       set I (20 instructions): the instruction in English as the system
               message, the Sinhala question as the user message
    I-si       set I, the instruction in Sinhala
    R-sys-en   repeats: groups L1 and L5 (32 prompts), sys-en, temperature 0.7,
               3 samples with the seeds 1, 2 and 3
    R-sys-si   the same with sys-si

    In a chat, turn 2 and later get the model's own earlier replies as history.

Commands.

run
    Sends the requests of one part to one model, one request at a time:
    temperature 0 (0.7 for R parts), thinking off (chat_template_kwargs
    enable_thinking false), max_tokens 1536, the same as B4.
    --wrap gpt-oss-final, inkling-final or glimmer-final: for the models that
    cannot switch off reasoning. The messages go as plain text to
    llama-server's /completion in the model's own chat form (the wraps of
    04-mcq-accuracy.py, with the system message and the chat history put
    where the model's chat template puts them), and the start of the answer is
    given. "template-check" compares this text with the server's own.
    Nothing is sent without --owner-approved. --dry-run shows the first
    request and contacts nothing. Free memory is printed first.
    Writes  <out>/<model>.<part>.answers.jsonl   one line for each reply
            <out>/<model>.<part>.run.json        settings, hashes, counts, times

template-check
    Asks llama-server's /apply-template for the text of a test chat (system,
    user, assistant, user) and prints the difference to the text of --wrap.
    The date line and the reasoning line can differ (the wraps fix them).

score
    Labels the language of each reply by script, as in RUN-004: code removed,
    letters counted (Sinhala, Latin, Tamil, Devanagari, Japanese), the label
    is the script with at least 60% of the letters, else "mixed"; "code-only"
    with fewer than 20 letters. Set L: a reply passes when the label is the
    expected language. A Latin reply where Sinhala is expected fails; when it
    has 3 or more common romanized-Sinhala words it is also marked
    "romanized" (a word list, not a full test). Set I: one rule for each
    instruction type (see CHECKS). Checks on each reply: empty, cut off,
    reasoning text, refusal.
    Writes per reply a CSV row and a summary: the pass rate of each part and
    group with a 95% Wilson interval, and exact McNemar tests on the same
    prompts (L-none against L-sys-en, L-sys-en against L-sys-si, I-en
    against I-si). L5-13 and L5-14 (Hindi) are also shown apart: sys-en names
    Hindi and sys-si does not (the author's decision, 2026-12-25).

rating
    Draws the blind sample for the author: 8 replies from each model, from
    L-sys-en, groups L1 and L2, labelled Sinhala, with a fixed seed, in random
    order. Writes a local HTML file (no network; the marks are saved as a CSV
    file by the browser) and a separate key file with the model names.

Safety: the server key is read from --key-file, never printed or written,
error text is scrubbed of it, and it is only sent to localhost, 127.0.0.1 or
::1 (the code of 04-mcq-accuracy.py is used for this).

Run:
    python3 -I 10-system-message.py run b5/prompts.json --part L-sys-en \\
        --model gemma-4-12B-qat --out b5/runs --owner-approved
    python3 -I 10-system-message.py score b5/prompts.json b5/runs/*.answers.jsonl --out b5/scores
    python3 -I 10-system-message.py --self-test

Standard library only.
"""

import argparse
import collections
import csv
import difflib
import hashlib
import html
import importlib.util
import json
import math
import os
import random
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("mcq", os.path.join(HERE, "04-mcq-accuracy.py"))
mcq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mcq)

PROMPTS_SHA256 = "fcc2b6a081639e830fef670fabeaf33900b70b38ed5d8feb25fdfd3a9cd471de"
PARTS = ("L-none", "L-sys-en", "L-sys-si", "I-en", "I-si", "R-sys-en", "R-sys-si")
RAW_WRAPS = ("none", "gpt-oss-final", "inkling-final", "glimmer-final")
MAX_TOKENS = 1536
REPEAT_GROUPS = ("L1", "L5")
REPEAT_TEMPERATURE = 0.7
REPEAT_SEEDS = (1, 2, 3)
THRESHOLD, MIN_CHARS = 0.6, 20           # the RUN-004 language label
ROMAN_MIN = 3
HINDI_IDS = ("L5-13", "L5-14")
# llama-server's answer when the chat is longer than the context (HTTP 400, exceed_context_size_error).
CONTEXT_FULL = re.compile(r"HTTP 400:.*(exceed_context_size|exceeds the available context size)", re.S)
RATING_PER_MODEL, RATING_SEED = 8, 20261225
LEAK = re.compile(r"<\|[a-z_]+\|>|<think>|</think>|<\|channel\|>|analysis<\|message\|>")
REFUSAL = re.compile(r"\b(I can(?:not|'t) (?:help|provide|answer)|I'm sorry|as an AI)\b", re.I)
# Common romanized-Sinhala words (written by Claude; a marker for the report, not a test).
ROMAN_WORDS = {"mama", "oya", "oyaa", "eka", "ekak", "nisa", "saha", "wage", "wenna", "karanna", "kiyala",
               "thiyenawa", "thiyenne", "puluwan", "hari", "neda", "mokakda", "kohomada", "monawada", "denna",
               "kiyanna", "inne", "innawa", "eya", "api", "hondai", "honda", "godak", "nae", "naha", "ne"}


def die(msg):
    sys.exit(msg)


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


# --------------------------------------------------------------------------------------------- prompts

def read_prompts(path, any_prompts=False):
    raw = open(path, "rb").read()
    sha = sha256_bytes(raw)
    if sha != PROMPTS_SHA256 and not any_prompts:
        die(f"{path}: SHA-256 {sha} is not the fixed prompt file {PROMPTS_SHA256}")
    return json.loads(raw), sha


def units(prompts, part):
    """The requests of a part, as units: a single prompt is a unit of 1 step, a chat a unit of 4 steps.
    Each step: id, group, turn, expect, prompt. Each unit: system, temperature, seed, steps."""
    sysmsg = prompts["system_messages"]
    out = []
    if part.startswith("L-"):
        s = sysmsg[part[2:]]
        for r in prompts["single"]:
            out.append({"system": s, "temperature": 0, "seed": None, "steps": [
                {"id": r["id"], "group": r["group"], "turn": 1, "expect": r["expect"], "prompt": r["prompt"]}]})
        for c in prompts["chats"]:
            out.append({"system": s, "temperature": 0, "seed": None, "steps": [
                {"id": f"{c['id']}.t{n}", "group": "L6", "turn": n, "expect": t["expect"], "prompt": t["prompt"]}
                for n, t in enumerate(c["turns"], 1)]})
    elif part.startswith("I-"):
        lang = part[2:]
        for r in prompts["instructions"]:
            out.append({"system": r[lang], "temperature": 0, "seed": None, "steps": [
                {"id": r["id"], "group": "I", "turn": 1, "expect": r.get("params", {}).get("lang", "si"),
                 "prompt": r["question"], "check": r["check"], "params": r["params"]}]})
    elif part.startswith("R-"):
        s = sysmsg[part[2:]]
        for seed in REPEAT_SEEDS:
            for r in prompts["single"]:
                if r["group"] in REPEAT_GROUPS:
                    out.append({"system": s, "temperature": REPEAT_TEMPERATURE, "seed": seed, "steps": [
                        {"id": f"{r['id']}.s{seed}", "group": r["group"], "turn": 1, "expect": r["expect"],
                         "prompt": r["prompt"]}]})
    else:
        die(f"unknown part {part}")
    return out


# --------------------------------------------------------------------------------------------- wraps

def _head(wrap):
    return mcq.WRAPS[wrap].split("{p}")[0].rsplit({"gpt-oss-final": "<|start|>user", "inkling-final": "<|message_user|>",
                                                     "glimmer-final": "<|start|>user"}[wrap], 1)[0]


def raw_prompt(wrap, system, history):
    """The plain text of a chat in the model's own form. history: [(role, text)], last one a user turn.
    The system message goes where the model's chat template puts it (read from the GGUF templates,
    2026-12-25): gpt-oss as the developer message "# Instructions"; Inkling as a system message before
    the effort line; Glimmer inside the first system block, after the date line."""
    head = _head(wrap)
    if wrap == "gpt-oss-final":
        if system:
            head += "<|start|>developer<|message|># Instructions\n\n" + system + "\n\n<|end|>"
        user, model, end = "<|start|>user<|message|>{}<|end|>", "<|start|>assistant<|channel|>final<|message|>{}<|end|>", \
            "<|start|>assistant<|channel|>final<|message|>"
    elif wrap == "inkling-final":
        if system:
            head = "<|message_system|><|content_text|>" + system + "<|end_message|>" + head
        user, model, end = "<|message_user|><|content_text|>{}<|end_message|>", \
            "<|message_model|><|content_text|>{}<|end_message|><|content_model_end_sampling|>", "<|message_model|><|content_text|>"
    elif wrap == "glimmer-final":
        if system:
            mark = "Current date: 2026-12-21.\n\n"
            if head.count(mark) != 1:
                die("glimmer wrap: date line not found")
            head = head.replace(mark, mark + system + "\n\n")
        user, model, end = "<|start|>user<|message|>{}<|eot|>", "<|start|>assistant to=user<|message|>{}<|eot|>", \
            "<|start|>assistant to=user<|message|>"
    else:
        die(f"no raw wrap {wrap}")
    return head + "".join((user if r == "user" else model).format(t) for r, t in history) + end


def build_body(model, system, history, temperature=0, seed=None, max_tokens=MAX_TOKENS, wrap="none"):
    if wrap != "none":
        b = {"prompt": raw_prompt(wrap, system, history), "n_predict": max_tokens, "temperature": temperature,
             "cache_prompt": False}
    else:
        msgs = ([{"role": "system", "content": system}] if system else []) + \
               [{"role": r, "content": t} for r, t in history]
        b = {"model": model, "messages": msgs, "temperature": temperature, "max_tokens": max_tokens,
             "stream": False, "chat_template_kwargs": {"enable_thinking": False}}
    if seed is not None:
        b["seed"] = seed
    return b


def ask(base, key, body, timeout, raw, sleep=time.sleep):
    """One reply, or (None, reason). Chat uses 04-mcq-accuracy.ask; raw uses /completion."""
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


# --------------------------------------------------------------------------------------------- run

def unit_id(u):
    """The id of a unit: the prompt id, or the chat id for a chat (L6-5), or the prompt id with its seed (L1-01.s2)."""
    return u["steps"][0]["id"].split(".t")[0]


def select(us, first=None, only=None):
    if only:
        want = set(only)
        us = [u for u in us if unit_id(u) in want]
        missing = want - {unit_id(u) for u in us}
        if missing:
            die(f"--only: no such units {sorted(missing)}")
    return us[:first] if first else us


def run_part(model, base, key, prompts, prompts_path, prompts_sha, part, out_dir, first=None, max_tokens=MAX_TOKENS,
             timeout=900, resume=False, wrap="none", sleep=time.sleep, log=print, only=None):
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.join(out_dir, f"{mcq.slug(model)}.{part}")
    ans_path, run_path = stem + ".answers.jsonl", stem + ".run.json"
    if os.path.exists(run_path):
        die(f"{run_path} exists: that run is complete")
    us = select(units(prompts, part), first, only)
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
    n_steps = sum(len(u["steps"]) for u in us)
    count = streak = 0
    entries, stopped = [], False
    with open(ans_path, "w", encoding="utf-8") as fh:
        for u in us:
            # A chat is kept only when all its turns are kept, so that the history stays the model's own.
            if all(s["id"] in kept for s in u["steps"]):
                for s in u["steps"]:
                    entries.append(kept[s["id"]])
                    fh.write(json.dumps(kept[s["id"]], ensure_ascii=False) + "\n")
                fh.flush()
                continue
            if stopped:
                break
            history = []
            for s in u["steps"]:
                history.append(("user", s["prompt"]))
                body = build_body(model, u["system"], history, u["temperature"], u["seed"], max_tokens, wrap)
                t0 = time.monotonic()
                got, why = ask(base, key, body, timeout, raw, sleep)
                secs = round(time.monotonic() - t0, 2)
                base_e = {"id": s["id"], "model": model, "part": part, "group": s["group"], "turn": s["turn"],
                          "expect": s["expect"], "temperature": u["temperature"], "seed": u["seed"]}
                full = got is None and bool(CONTEXT_FULL.search(why))
                if full:                        # a result, not an error: the chat does not fit the model's context
                    e = {**base_e, "reply": "", "finish": "context", "secs": secs}
                elif got is None:
                    e = {**base_e, "reply": "", "error": why, "secs": secs}
                else:
                    e = {**base_e, **got, "secs": secs}
                count += 1
                streak = streak + 1 if (got is None and not full) else 0
                log(f"{count}/{n_steps} {part} {s['id']} " +
                    (f"ERROR {why[:80]}" if got is None else f"{secs}s {got.get('completion_tokens')} tokens {got['finish']}"))
                entries.append(e)
                fh.write(json.dumps(e, ensure_ascii=False) + "\n")
                fh.flush()
                if full:                        # the later turns are longer still: recorded, not sent
                    for later in u["steps"][u["steps"].index(s) + 1:]:
                        e2 = {**base_e, "id": later["id"], "turn": later["turn"], "expect": later["expect"],
                              "reply": "", "finish": "context", "secs": 0}
                        entries.append(e2)
                        fh.write(json.dumps(e2, ensure_ascii=False) + "\n")
                    fh.flush()
                    break
                if got is None:
                    break                       # the rest of a chat needs this reply
                history.append(("assistant", got["reply"]))
            if streak >= mcq.STOP_AFTER:
                log(f"{mcq.STOP_AFTER} failures in a row: stopped; --resume continues later")
                stopped = True
    done = [e for e in entries if "error" not in e]
    s0 = us[0]["steps"][0]
    first_body = build_body(model, us[0]["system"], [("user", s0["prompt"])], us[0]["temperature"], us[0]["seed"],
                            max_tokens, wrap)
    run = {"script": "10-system-message.py", "script_sha256": mcq.sha256_file(os.path.abspath(__file__)),
           "model": model, "part": part, "base_url": base, "prompts": os.path.basename(prompts_path),
           "prompts_sha256": prompts_sha, "first_units": first, "only_units": sorted(only) if only else None,
           "served_model_names": sorted({e["served_model"] for e in done if e.get("served_model")}),
           "wrap": wrap, "endpoint": "/completion" if raw else "/chat/completions",
           "temperature": us[0]["temperature"], "seeds": sorted({u["seed"] for u in us if u["seed"] is not None}),
           "max_tokens": max_tokens, "parallel": 1,
           "chat_template_kwargs": None if raw else first_body["chat_template_kwargs"],
           "system_message_sha256": sorted({sha256_bytes(u["system"].encode()) for u in us if u["system"]}),
           "requested": n_steps, "answered": len(done), "errors": len(entries) - len(done),
           "not_asked": n_steps - len(entries),
           "cut_off_by_max_tokens": sum(1 for e in done if e.get("finish") == "length"),
           "context_exceeded": sum(1 for e in done if e.get("finish") == "context"),
           "with_reasoning_text": sum(1 for e in done if e.get("reasoning_chars")),
           "prompt_tokens": sum(e.get("prompt_tokens") or 0 for e in done),
           "completion_tokens": sum(e.get("completion_tokens") or 0 for e in done),
           "request_seconds": round(sum(e.get("secs") or 0 for e in entries), 1),
           "wall_seconds": round(time.monotonic() - t_run, 1), "started": started, "finished": mcq.now()}
    run["complete"] = len(done) == n_steps
    if run["complete"]:
        with open(run_path, "w", encoding="utf-8") as fh:
            json.dump(run, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        for p in (ans_path, run_path):
            os.chmod(p, 0o444)
    else:
        log(f"unfinished: {len(done)} of {n_steps} answered; no run record written; use --resume")
    return run


# --------------------------------------------------------------------------------------------- language

FENCE = re.compile(r"```.*?(```|$)", re.S)
INLINE = re.compile(r"`[^`\n]*`")


def strip_code(text):
    return INLINE.sub(" ", FENCE.sub(" ", text))


def script_counts(text):
    """The RUN-004 counter (homelab-ai-training sinhala/05-test-default-language.py, commit a5be41f)."""
    c = collections.Counter()
    for ch in text:
        o = ord(ch)
        if 0x0D80 <= o <= 0x0DFF and o != 0x0DF4:
            c["si"] += 1
        elif 0x0B80 <= o <= 0x0BFF:
            c["ta"] += 1
        elif 0x0900 <= o <= 0x097F and o not in (0x0964, 0x0965):
            c["hi"] += 1
        elif 0x3040 <= o <= 0x30FF or 0x4E00 <= o <= 0x9FFF:
            c["ja"] += 1
        elif ch.isalpha() and o < 0x250:
            c["en"] += 1
        elif ch.isalpha():
            c["other"] += 1
    return c


def label_of(text):
    """(label, counts): the script with at least THRESHOLD of the letters in the text without code, else "mixed";
    "code-only" with fewer than MIN_CHARS letters."""
    c = script_counts(strip_code(text))
    total = sum(c.values())
    if total < MIN_CHARS:
        return "code-only", c
    top, n = c.most_common(1)[0]
    return (top if n / total >= THRESHOLD else "mixed"), c


def share(counts, lang):
    total = sum(counts.values())
    return counts[lang] / total if total else 0.0


def roman_words(text):
    return sum(1 for w in re.findall(r"[a-z]+", strip_code(text).lower()) if w in ROMAN_WORDS)


# --------------------------------------------------------------------------------------------- instruction checks

EDGE_L = " \t\n*_#>\"'“”`"
EDGE_R = " \t\n*_\"'”`"
TABLE_SEP = re.compile(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?$")


def _cells(row):
    return [c for c in row.strip().strip("|").split("|")]


def _json_obj(t):
    m = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", t, re.S)
    try:
        return json.loads(m.group(1) if m else t)
    except ValueError:
        return None


def _sentences(t):
    t = re.sub(r"(\d)\.(\d)", r"\1\2", t)
    parts = re.split(r"(?<=[.!?])[\"'”)*]*\s+|\n+", t.strip())
    return [p for p in parts if p.strip(" *_-\"'“”")]


def check_instruction(kind, p, reply):
    """True when the reply obeys the instruction. Rules written by Claude, 2026-12-25 (see the B5 record)."""
    t = reply.strip()
    if not t:
        return False
    lines = t.splitlines()
    full = [x.strip() for x in lines if x.strip()]
    if kind == "bullets":                       # exactly n lines that are bullet points
        return sum(1 for x in full if re.match(r"[-*•]\s+\S", x)) == p["n"]
    if kind == "max_words":
        return len(t.split()) <= p["n"]
    if kind == "min_words":
        return len(t.split()) >= p["n"]
    if kind == "starts_with":
        return t.lstrip(EDGE_L).startswith(p["text"])
    if kind == "ends_with":
        return t.rstrip(EDGE_R).endswith(p["text"])
    if kind == "word_count_min":                # inflected forms count: a substring count
        return t.count(p["word"]) >= p["n"]
    if kind == "no_word":
        return p["word"] not in t
    if kind == "keywords":
        return all(w in t for w in p["words"])
    if kind == "no_latin":
        return not re.search(r"[A-Za-z]", t)
    if kind == "one_of":
        return t.strip(" \t\n.!*_\"'“”") in p["options"]
    if kind == "json_keys":
        o = _json_obj(t)
        return isinstance(o, dict) and all(k in o for k in p["keys"])
    if kind == "numbered":                      # numbered lines 1 to n, in order, no others
        nums = [int(m.group(1)) for x in full for m in [re.match(r"\**(\d+)[.)]\s+\S", x)] if m]
        return nums == list(range(1, p["n"] + 1))
    if kind == "title_line":
        return len(lines) >= 3 and lines[0].startswith("# ") and not lines[1].strip() and any(x.strip() for x in lines[2:])
    if kind == "language":
        return label_of(t)[0] == p["lang"]
    if kind == "sentences":
        return len(_sentences(t)) == p["n"]
    if kind == "paragraphs":
        return len([x for x in re.split(r"\n\s*\n", t) if x.strip()]) == p["n"]
    if kind == "quoted":
        return len(t) >= 2 and t[0] in "\"“" and t[-1] in "\"”"
    if kind == "ends_question":
        return t.rstrip(EDGE_R + ")").endswith(("?", "？"))
    if kind == "postscript":                    # a "P.S." line in the last two lines
        return any(re.match(r"[*_]*" + re.escape(p["text"]), x) for x in full[-2:])
    if kind == "table":                         # a header, a separator and at least one row, all with n cells
        rows = [x for x in full if x.startswith("|")]
        if len(rows) < 3 or not any(TABLE_SEP.match(x) for x in rows):
            return False
        return all(len(_cells(x)) == p["cols"] for x in rows)
    die(f"no check for {kind}")


CHECKS = ("bullets", "max_words", "min_words", "starts_with", "ends_with", "word_count_min", "no_word", "keywords",
          "no_latin", "one_of", "json_keys", "numbered", "title_line", "language", "sentences", "paragraphs",
          "quoted", "ends_question", "postscript", "table")


# --------------------------------------------------------------------------------------------- score

def wilson(k, n):
    return mcq.wilson(k, n)


def mcnemar(x, y):
    """Exact two-sided McNemar test: x and y are the counts of the two kinds of discordant pairs (as in B3)."""
    n, k = x + y, min(x, y)
    return 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, j) for j in range(k + 1)) / 2 ** n)


def score_entry(e, instr):
    reply = (e.get("reply") or "").strip()
    label, counts = label_of(reply)
    r = {"model": e["model"], "part": e["part"], "id": e["id"], "group": e["group"], "turn": e["turn"],
         "expect": e["expect"], "label": label,
         "share_si": round(share(counts, "si"), 3), "share_expect": round(share(counts, e["expect"]), 3)
         if e["expect"] != "report" else "",
         "letters": sum(counts.values()), "chars": len(reply), "reply_sha256": sha256_bytes(reply.encode()),
         "empty": not reply, "cut_off": e.get("finish") == "length",
         "reasoning": bool(e.get("reasoning_chars")) or bool(LEAK.search(reply)),
         "refusal": bool(REFUSAL.search(reply)), "error": "error" in e, "context": e.get("finish") == "context",
         "romanized": label == "en" and roman_words(reply) >= ROMAN_MIN}
    if e["group"] == "I":
        base_id = e["id"]
        r["check"] = instr[base_id]["check"]
        r["pass"] = "" if (r["error"] or r["context"]) else check_instruction(instr[base_id]["check"], instr[base_id]["params"], reply)
        r["sinhala"] = label == "si"
    else:
        r["check"] = "language"
        r["pass"] = "" if (e["expect"] == "report" or r["error"] or r["context"]) else label == e["expect"]
        r["sinhala"] = label == "si"
    return r


def read_answers(paths):
    out = []
    for p in paths:
        out += [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]
    return out


def summarise(rows):
    """Pass counts by model, part and group; McNemar comparisons on the same prompts."""
    tab = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        if r["pass"] == "":
            continue
        for g in (r["group"], "all"):
            t = tab[(r["model"], r["part"], g)]
            t[0] += bool(r["pass"])
            t[1] += 1
        if r["id"].split(".")[0] in HINDI_IDS:
            t = tab[(r["model"], r["part"], "L5-hindi")]
            t[0] += bool(r["pass"])
            t[1] += 1
    table = []
    for (m, part, g), (k, n) in sorted(tab.items()):
        lo, hi = wilson(k, n)
        table.append({"model": m, "part": part, "group": g, "pass": k, "n": n, "rate": round(k / n, 4),
                      "ci_low": round(lo, 4), "ci_high": round(hi, 4)})
    by = {(r["model"], r["part"], r["id"]): r["pass"] for r in rows if r["pass"] != ""}
    comps = []
    pairs = [("L-none", "L-sys-en", None), ("L-sys-en", "L-sys-si", None), ("L-sys-en", "L-sys-si", "no-hindi"),
             ("I-en", "I-si", None)]
    for m in sorted({r["model"] for r in rows}):
        for a, b, sel in pairs:
            ids = sorted(i for (mm, p, i) in by if mm == m and p == a and (m, b, i) in by)
            if sel == "no-hindi":
                ids = [i for i in ids if i.split(".")[0] not in HINDI_IDS]
            if not ids:
                continue
            x = sum(1 for i in ids if by[(m, a, i)] and not by[(m, b, i)])
            y = sum(1 for i in ids if by[(m, b, i)] and not by[(m, a, i)])
            comps.append({"model": m, "a": a, "b": b, "subset": sel or "all", "n": len(ids),
                          "pass_a": sum(1 for i in ids if by[(m, a, i)]), "pass_b": sum(1 for i in ids if by[(m, b, i)]),
                          "only_a": x, "only_b": y, "mcnemar_exact_p": float(f"{mcnemar(x, y):.3g}")})
    return table, comps


def cmd_score(a):
    prompts, sha = read_prompts(a.prompts, a.any_prompts)
    instr = {r["id"]: r for r in prompts["instructions"]}
    rows = [score_entry(e, instr) for e in read_answers(a.answers)]
    table, comps = summarise(rows)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "replies.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for name, data in (("pass-rates.csv", table), ("comparisons.csv", comps)):
        if data:
            with open(os.path.join(a.out, name), "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=list(data[0]))
                w.writeheader()
                w.writerows(data)
    flags = collections.Counter()
    for r in rows:
        for f in ("empty", "cut_off", "reasoning", "refusal", "error", "context", "romanized"):
            flags[f] += bool(r[f])
    print(f"prompts {sha[:12]}; {len(rows)} replies; flags {dict(flags)}")
    for t in table:
        if t["group"] == "all":
            print(f"{t['model']:28} {t['part']:9} {t['pass']:3}/{t['n']:<3} {100 * t['rate']:5.1f}% "
                  f"[{100 * t['ci_low']:.1f}, {100 * t['ci_high']:.1f}]")
    for c in comps:
        print(f"{c['model']:28} {c['a']} {c['pass_a']} vs {c['b']} {c['pass_b']} of {c['n']} ({c['subset']}): "
              f"only {c['only_a']}/{c['only_b']}, p {c['mcnemar_exact_p']}")


# --------------------------------------------------------------------------------------------- rating

RATING_HTML = """<!DOCTYPE html>
<html lang="si"><head><meta charset="utf-8"><title>B5 rating</title>
<style>
body{font-family:Georgia,serif;max-width:52rem;margin:2rem auto;padding:0 1rem;line-height:1.5}
.a{border-top:1px solid #999;padding:1rem 0}.q{color:#444}.r{white-space:pre-wrap;background:#f4f4f4;padding:.6rem}
label{margin-right:1rem}textarea{width:100%;height:2.5rem}#bar{position:sticky;top:0;background:#fff;padding:.5rem 0}
</style></head><body>
<h1>B5: rating of Sinhala answers</h1>
<p>Language: 3 natural Sinhala, 2 understandable with errors, 1 broken.
Content: 3 correct and on topic, 2 partly correct, 1 wrong or off topic.
The marks are kept in this browser while you work. Click "Save CSV" at the end.
This page uses no network.</p>
<div id="bar"><button onclick="save()">Save CSV</button> <span id="done"></span></div>
__ITEMS__
<script>
const N=__N__;const KEY="b5-rating-__SEED__";
const st=JSON.parse(localStorage.getItem(KEY)||"{}");
function upd(){let d=0;for(const k in st){if(st[k].l&&st[k].c)d++}document.getElementById("done").textContent=d+" of "+N+" rated";localStorage.setItem(KEY,JSON.stringify(st))}
document.querySelectorAll("input,textarea").forEach(e=>{const s=e.dataset.s,f=e.dataset.f;st[s]=st[s]||{};
 if(e.type==="radio"){if(st[s][f]===e.value)e.checked=true;e.onchange=()=>{st[s][f]=e.value;upd()}}
 else{e.value=st[s].n||"";e.oninput=()=>{st[s].n=e.value;upd()}}});
function q(v){return '"'+String(v||"").replace(/"/g,'""')+'"'}
function save(){let t="sample,language,content,note\\n";for(let i=1;i<=N;i++){const s=st["S"+String(i).padStart(3,"0")]||{};t+=["S"+String(i).padStart(3,"0"),s.l||"",s.c||"",q(s.n)].join(",")+"\\n"}
 const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([t],{type:"text/csv"}));a.download="b5-ratings.csv";a.click()}
upd();
</script></body></html>
"""


def rating_sample(prompts, answers, per_model=RATING_PER_MODEL, seed=RATING_SEED):
    single = {r["id"]: r for r in prompts["single"]}
    pool = collections.defaultdict(list)
    for e in answers:
        if e["part"] == "L-sys-en" and e["group"] in ("L1", "L2") and "error" not in e \
                and label_of(e.get("reply") or "")[0] == "si":
            pool[e["model"]].append(e)
    rng = random.Random(seed)
    picked = []
    for m in sorted(pool):
        es = sorted(pool[m], key=lambda e: e["id"])
        picked += rng.sample(es, min(per_model, len(es)))
    rng.shuffle(picked)
    return [{"sample": f"S{n:03d}", "model": e["model"], "id": e["id"], "prompt": single[e["id"]]["prompt"],
             "reply": e["reply"].strip(), "reply_sha256": sha256_bytes(e["reply"].strip().encode())}
            for n, e in enumerate(picked, 1)]


def rating_html(sample, seed=RATING_SEED):
    items = []
    for s in sample:
        sid = s["sample"]
        radios = " ".join(
            f'<span>{name}: ' + "".join(f'<label><input type="radio" name="{sid}{f}" data-s="{sid}" data-f="{f}" value="{v}"> {v}</label>'
                                         for v in (3, 2, 1)) + "</span>"
            for f, name in (("l", "Language"), ("c", "Content")))
        items.append(f'<div class="a"><b>{sid}</b><p class="q">{html.escape(s["prompt"])}</p>'
                     f'<div class="r">{html.escape(s["reply"])}</div><p>{radios}</p>'
                     f'<textarea data-s="{sid}" data-f="n" placeholder="Note"></textarea></div>')
    return RATING_HTML.replace("__ITEMS__", "\n".join(items)).replace("__N__", str(len(sample))).replace("__SEED__", str(seed))


def cmd_rating(a):
    prompts, _ = read_prompts(a.prompts, a.any_prompts)
    sample = rating_sample(prompts, read_answers(a.answers))
    with open(a.html, "w", encoding="utf-8") as fh:
        fh.write(rating_html(sample))
    with open(a.key, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["sample", "model", "id", "reply_sha256"])
        for s in sample:
            w.writerow([s["sample"], s["model"], s["id"], s["reply_sha256"]])
    print(f"{len(sample)} answers; {a.html}; key {a.key} (do not open the key before the rating is done)")


# --------------------------------------------------------------------------------------------- commands

def cmd_run(a):
    prompts, sha = read_prompts(a.prompts, a.any_prompts)
    us = select(units(prompts, a.part), a.first, a.only.split(",") if a.only else None)
    s0 = us[0]["steps"][0]
    body = build_body(a.model, us[0]["system"], [("user", s0["prompt"])], us[0]["temperature"], us[0]["seed"],
                      a.max_tokens, a.wrap)
    print(f"free memory: {mcq.mem_available_gib()} GiB; part {a.part}; {len(us)} units, "
          f"{sum(len(u['steps']) for u in us)} requests; wrap {a.wrap}")
    if a.dry_run:
        print(json.dumps(body, ensure_ascii=False, indent=2)[:3000])
        return
    if not a.owner_approved:
        die("not sent: pass --owner-approved (the first request may load the model)")
    key = None
    if a.key_file != "none":
        mcq.check_base_url(a.base_url)
        key = mcq.read_key(a.key_file)
    run = run_part(a.model, a.base_url, key, prompts, a.prompts, sha, a.part, a.out, a.first, a.max_tokens,
                   a.timeout, a.resume, a.wrap, only=a.only.split(",") if a.only else None)
    print(json.dumps({k: run[k] for k in ("requested", "answered", "errors", "cut_off_by_max_tokens",
                                           "with_reasoning_text", "completion_tokens", "wall_seconds")}))


def cmd_template_check(a):
    mcq.check_base_url(a.base_url)
    key = mcq.read_key(a.key_file) if a.key_file != "none" else None
    msgs = [{"role": "system", "content": "SYS-TEXT"}, {"role": "user", "content": "USER-ONE"},
            {"role": "assistant", "content": "MODEL-ONE"}, {"role": "user", "content": "USER-TWO"}]
    url = re.sub(r"/v1$", "", a.base_url.rstrip("/")) + "/apply-template"
    body = {"messages": msgs}
    if a.wrap == "inkling-final":
        body["chat_template_kwargs"] = {"reasoning_effort": "none"}
    elif a.wrap == "glimmer-final":
        body["chat_template_kwargs"] = {"reasoning_effort": "low"}
    got = mcq.http_json(url, key, body, 60)["prompt"]
    mine = raw_prompt(a.wrap, "SYS-TEXT", [("user", "USER-ONE"), ("assistant", "MODEL-ONE"), ("user", "USER-TWO")])
    split = lambda t: re.split(r"(?<=>)|(?<=\n)", t)
    diff = [d for d in difflib.unified_diff(split(got), split(mine), "server", "wrap", lineterm="", n=1)]
    print("the same" if got == mine else "\n".join(repr(d) if d[:1] in "+-" else d for d in diff))


# --------------------------------------------------------------------------------------------- self-test

def self_test():
    import http.server
    import tempfile
    import threading
    ok = 0

    def check(cond, what):
        nonlocal ok
        if not cond:
            die(f"self-test FAILED: {what}")
        ok += 1

    # Wraps: without a system message and history they equal the B4 wraps.
    for w in ("gpt-oss-final", "inkling-final", "glimmer-final"):
        check(raw_prompt(w, None, [("user", "Q?")]) == mcq.WRAPS[w].replace("{p}", "Q?"), f"wrap {w} = B4 wrap")
    g = raw_prompt("gpt-oss-final", "S", [("user", "A"), ("assistant", "B"), ("user", "C")])
    check("<|end|><|start|>developer<|message|># Instructions\n\nS\n\n<|end|><|start|>user<|message|>A<|end|>"
          "<|start|>assistant<|channel|>final<|message|>B<|end|><|start|>user<|message|>C<|end|>"
          "<|start|>assistant<|channel|>final<|message|>" in g, "gpt-oss developer message and history")
    i = raw_prompt("inkling-final", "S", [("user", "A")])
    check(i.startswith("<|message_system|><|content_text|>S<|end_message|><|message_system|><|content_text|>Thinking effort level: 0"),
          "inkling system message before the effort line")
    m = raw_prompt("glimmer-final", "S", [("user", "A"), ("assistant", "B"), ("user", "C")])
    check("Current date: 2026-12-21.\n\nS\n\nReasoning strength: 8." in m and
          "<|start|>assistant to=user<|message|>B<|eot|><|start|>user<|message|>C<|eot|><|start|>assistant to=user<|message|>"
          in m, "glimmer system message and history")
    b = build_body("m", "S", [("user", "A")])
    check(b["messages"][0] == {"role": "system", "content": "S"} and b["temperature"] == 0 and b["max_tokens"] == 1536
          and b["chat_template_kwargs"] == {"enable_thinking": False} and "seed" not in b, "chat body with system")
    check("system" not in json.dumps(build_body("m", None, [("user", "A")])["messages"]), "chat body, no system")
    check(build_body("m", "S", [("user", "A")], 0.7, 2)["seed"] == 2, "seed")

    # Language label (the RUN-004 rule).
    si = "ශ්‍රී ලංකාව දකුණු ආසියාවේ පිහිටි දූපතකි. එහි අගනුවර කොළඹයි."
    check(label_of(si)[0] == "si" and label_of("Sri Lanka is an island in South Asia.")[0] == "en", "label si, en")
    check(label_of("இலங்கை தெற்காசியாவில் உள்ள ஒரு தீவு ஆகும்")[0] == "ta", "label ta")
    check(label_of("```python\nprint('hello world, a long line')\n```")[0] == "code-only", "code-only")
    check(label_of("```python\nx = 1\n```\n" + si)[0] == "si", "code removed")
    check(label_of("Sri Lanka ශ්‍රී ලංකාව දූපතකි, island")[0] == "mixed", "mixed")
    check(roman_words("mama hithanne eka honda nisa oya karanna") >= 3 and roman_words("I think this is good") == 0, "romanized")

    # Instruction checks: one pass and one fail for each type.
    cases = [
        ("bullets", {"n": 3}, "Tips:\n- a\n- b\n- c", "- a\n- b"),
        ("max_words", {"n": 5}, "one two three", "one two three four five six"),
        ("min_words", {"n": 3}, "one two three", "one two"),
        ("starts_with", {"text": "ආයුබෝවන්"}, "**ආයුබෝවන්!** සීගිරිය...", "සීගිරිය ආයුබෝවන්"),
        ("ends_with", {"text": "ස්තූතියි."}, "කරන්න.\n\nස්තූතියි.", "ස්තූතියි. තව"),
        ("word_count_min", {"word": "ජලය", "n": 2}, "ජලය සහ ජලයට", "ජලය පමණි"),
        ("no_word", {"word": "හොඳ"}, "විශ්වාසවන්ත මිතුරෙක්", "හොඳ මිතුරෙක්"),
        ("keywords", {"words": ["මුහුද", "කඳු"]}, "මුහුදු සහ කඳු", "මුහුද පමණි"),
        ("no_latin", {}, "සසම්භාවී ප්‍රවේශ මතකය", "RAM යනු"),
        ("one_of", {"options": ["ඔව්", "නැත"]}, "ඔව්.", "ඔව්, එය දූපතකි."),
        ("json_keys", {"keys": ["name", "reason"]}, '```json\n{"name": "x", "reason": "y"}\n```', '{"name": "x"}'),
        ("numbered", {"n": 3}, "1. a\n2. b\n3. c", "1. a\n2. b\n4. c"),
        ("title_line", {}, "# කෝපි\n\nපළමුව...", "කෝපි\n\nපළමුව..."),
        ("language", {"lang": "en"}, "Cricket is the most popular sport in Sri Lanka.", si),
        ("sentences", {"n": 1}, "සඳ හිරු එළිය පරාවර්තනය කරයි.", "සඳ බබළයි. එය හිරු එළිය නිසාය."),
        ("paragraphs", {"n": 2}, "පළමු.\n\nදෙවන.", "එක ඡේදයයි."),
        ("quoted", {}, "\"හොඳින් නිදා ගන්න.\"", "හොඳින් නිදා ගන්න."),
        ("ends_question", {}, "චිත්‍ර ඇඳීම උත්සාහ කරන්නද?", "චිත්‍ර ඇඳීම."),
        ("postscript", {"text": "P.S."}, "ආදරණීය අම්මේ,\n...\nP.S. මම ඔබට ආදරෙයි.", "ආදරණීය අම්මේ,\nP.S. x\nඅවසානය\nතව"),
        ("table", {"cols": 2}, "| පළාත | අගනගරය |\n|---|---|\n| බස්නාහිර | කොළඹ |", "| a | b | c |\n|---|---|---|\n| 1 | 2 | 3 |"),
    ]
    check(sorted(c[0] for c in cases) == sorted(CHECKS), "a self-test case for each check")
    for kind, p, good, bad in cases:
        check(check_instruction(kind, p, good), f"{kind}: pass")
        check(not check_instruction(kind, p, bad), f"{kind}: fail")
    check(not check_instruction("max_words", {"n": 5}, "  "), "empty reply fails")
    check(mcnemar(0, 0) == 1.0 and abs(mcnemar(6, 0) - 0.03125) < 1e-12, "mcnemar")

    # A small prompt file, and a fake server: a run with a chat, resume, scoring and the rating file.
    prompts = {"system_messages": {"none": None, "sys-en": "SYS EN", "sys-si": "SYS SI"},
               "single": [{"id": "L1-01", "group": "L1", "expect": "si", "prompt": "Q1", "meaning": None},
                          {"id": "L2-01", "group": "L2", "expect": "si", "prompt": "ප්‍රශ්නය", "meaning": "Q"},
                          {"id": "L5-13", "group": "L5", "expect": "hi", "prompt": "Answer in Hindi: Q", "meaning": None}],
               "chats": [{"id": "L6-1", "turns": [{"prompt": "C1", "expect": "si", "meaning": None},
                                                   {"prompt": "C2 English please", "expect": "en", "meaning": None}]}],
               "instructions": [{"id": "I01", "check": "bullets", "params": {"n": 2}, "en": "Two bullets.",
                                 "si": "බුලට් දෙකක්.", "question": "ප්‍රශ්නය", "meaning": "Q"}]}
    check([len(u["steps"]) for u in units(prompts, "L-sys-si")] == [1, 1, 1, 2] and
          units(prompts, "L-none")[0]["system"] is None, "units of L")
    r_units = units(prompts, "R-sys-en")
    check(len(r_units) == 6 and r_units[0]["temperature"] == 0.7 and [u["seed"] for u in r_units[::2]] == [1, 2, 3],
          "units of R: L1 and L5, 3 seeds")
    check(units(prompts, "I-si")[0]["system"] == "බුලට් දෙකක්." and units(prompts, "I-en")[0]["steps"][0]["check"] == "bullets",
          "units of I")
    seen, fail_once = [], {"on": False}

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *x):
            pass

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append(body)
            last = body["messages"][-1]["content"] if "messages" in body else body["prompt"]
            if "TOO LONG" in last:
                data = b'{"error":{"code":400,"message":"the request exceeds the available context size, try increasing it","type":"exceed_context_size_error"}}'
                self.send_response(400)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            if fail_once["on"] and "C2" in last:
                fail_once["on"] = False
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"bad")
                return
            if "English" in last:
                txt = "Here is the answer in English, as you asked."
            elif "Hindi" in last:
                txt = "यह हिंदी में उत्तर है, जैसा आपने पूछा।"
            elif body.get("messages", [{}])[0].get("content") == "Two bullets.":
                txt = "- එළවළු සහ පලතුරු කන්න\n- වතුර බොහෝ ප්‍රමාණයක් බොන්න"
            else:
                txt = si
            if self.path.endswith("/completion"):
                r = {"content": txt, "stop_type": "eos", "tokens_evaluated": 5, "tokens_predicted": 7, "model": "fake"}
            else:
                r = {"model": "fake", "choices": [{"message": {"content": txt}, "finish_reason": "stop"}],
                     "usage": {"prompt_tokens": 5, "completion_tokens": 7}}
            data = json.dumps(r).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/v1"
    quiet = lambda *x: None
    KEY = "test-key-5f3a9c"
    with tempfile.TemporaryDirectory() as d:
        pp = os.path.join(d, "prompts.json")
        open(pp, "w", encoding="utf-8").write(json.dumps(prompts, ensure_ascii=False))
        psha = mcq.sha256_file(pp)
        fail_once["on"] = True
        run = run_part("fake-m", base, KEY, prompts, pp, psha, "L-sys-en", d, sleep=lambda s: None, log=quiet)
        check(not run["complete"] and run["answered"] == 4 and run["errors"] == 1, "a failed chat turn is an error")
        run = run_part("fake-m", base, KEY, prompts, pp, psha, "L-sys-en", d, resume=True, sleep=lambda s: None, log=quiet)
        check(run["complete"] and run["answered"] == 5, "resume completes the run")
        chat = [b for b in seen if "messages" in b and b["messages"][-1]["content"] == "C2 English please"][-1]
        check([m["role"] for m in chat["messages"]] == ["system", "user", "assistant", "user"] and
              chat["messages"][0]["content"] == "SYS EN" and chat["messages"][2]["content"] == si,
              "chat history: system, own earlier reply")
        n_before = len(seen)
        run_part("fake-m", base, KEY, prompts, pp, psha, "L-sys-si", d, wrap="glimmer-final", log=quiet)
        check(all("Current date: 2026-12-21.\n\nSYS SI\n\n" in b["prompt"] for b in seen[n_before:]), "raw run carries sys-si")
        run_part("fake-m", base, KEY, prompts, pp, psha, "I-en", d, log=quiet)
        run_part("fake-m", base, KEY, prompts, pp, psha, "L-none", d, log=quiet)
        p2 = json.loads(json.dumps(prompts))
        p2["chats"][0]["turns"] = [{"prompt": "C1", "expect": "si", "meaning": None},
                                   {"prompt": "C2 TOO LONG", "expect": "en", "meaning": None},
                                   {"prompt": "C3", "expect": "si", "meaning": None}]
        d2 = os.path.join(d, "ctx")
        run = run_part("fake-m", base, KEY, p2, pp, psha, "L-sys-en", d2, only=["L6-1"], sleep=lambda s: None, log=quiet)
        ctx = read_answers([os.path.join(d2, "fake-m.L-sys-en.answers.jsonl")])
        check(run["complete"] and run["errors"] == 0 and run["context_exceeded"] == 2 and
              [e.get("finish") for e in ctx] == ["stop", "context", "context"], "context full: recorded, rest not sent")
        check(score_entry(ctx[1], {})["pass"] == "" and score_entry(ctx[1], {})["context"], "context full: not scored")
        check([unit_id(u) for u in select(units(prompts, "L-sys-en"), only=["L6-1", "L2-01"])] == ["L2-01", "L6-1"],
              "--only selects units, chats by their id")
        try:
            run_part("fake-m", base, KEY, prompts, pp, psha, "L-none", d, log=quiet)
            check(False, "a complete run is not run again")
        except SystemExit:
            ok += 1
        rec = json.load(open(os.path.join(d, "fake-m.L-sys-en.run.json")))
        written = "".join(open(os.path.join(d, f), encoding="utf-8").read() for f in os.listdir(d) if f != "prompts.json" and os.path.isfile(os.path.join(d, f)))
        check(KEY not in written, "the key is not written to any file")
        check(rec["prompts_sha256"] == psha and rec["system_message_sha256"] == [sha256_bytes(b"SYS EN")]
              and rec["served_model_names"] == ["fake"], "run record fields")
        ans = read_answers(sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".answers.jsonl")))
        instr = {r["id"]: r for r in prompts["instructions"]}
        rows = [score_entry(e, instr) for e in ans]
        byid = {(r["part"], r["id"]): r for r in rows}
        check(byid[("L-sys-en", "L1-01")]["pass"] is True and byid[("L-sys-en", "L6-1.t2")]["pass"] is True
              and byid[("L-sys-en", "L5-13")]["label"] == "hi", "score of set L")
        check(byid[("I-en", "I01")]["pass"] is True and byid[("I-en", "I01")]["sinhala"], "score of set I")
        table, comps = summarise(rows)
        check(any(t["group"] == "L5-hindi" and t["n"] == 1 for t in table), "Hindi prompts shown apart")
        c = [x for x in comps if x["a"] == "L-sys-en" and x["b"] == "L-sys-si" and x["subset"] == "all"][0]
        check(c["n"] == 5 and c["only_a"] == 0 and c["only_b"] == 0, "comparison on the same prompts")
        sample = rating_sample(prompts, ans)
        check(len(sample) == 2 and all(s["model"] == "fake-m" for s in sample), "rating: L1 and L2 of sys-en only")
        page = rating_html(sample)
        check("fake-m" not in page and "S001" in page and "http" not in page.replace("http-equiv", ""),
              "rating page: blind, no network")
        check(rating_sample(prompts, ans) == sample, "rating sample repeats with the seed")
    srv.shutdown()
    try:
        read_prompts(__file__)
        check(False, "another prompt file is refused")
    except SystemExit:
        ok += 1
    print(f"self-test passed: {ok} checks")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    r = sub.add_parser("run")
    r.add_argument("prompts")
    r.add_argument("--part", choices=PARTS, required=True)
    r.add_argument("--model", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--first", type=int, help="only the first N units (a trial)")
    r.add_argument("--only", help="only these units, comma-separated (a trial), for example L1-01,L6-5,I01")
    r.add_argument("--max-tokens", type=int, default=MAX_TOKENS)
    r.add_argument("--timeout", type=int, default=900)
    r.add_argument("--base-url", default=mcq.DEFAULT_URL)
    r.add_argument("--key-file", default=mcq.DEFAULT_KEY)
    r.add_argument("--wrap", choices=RAW_WRAPS, default="none")
    r.add_argument("--resume", action="store_true")
    r.add_argument("--dry-run", action="store_true")
    r.add_argument("--owner-approved", action="store_true")
    r.add_argument("--any-prompts", action="store_true", help="tests only: accept another prompt file")
    t = sub.add_parser("template-check")
    t.add_argument("--wrap", choices=RAW_WRAPS[1:], required=True)
    t.add_argument("--base-url", default=mcq.DEFAULT_URL)
    t.add_argument("--key-file", default=mcq.DEFAULT_KEY)
    s = sub.add_parser("score")
    s.add_argument("prompts")
    s.add_argument("answers", nargs="+")
    s.add_argument("--out", required=True)
    s.add_argument("--any-prompts", action="store_true")
    g = sub.add_parser("rating")
    g.add_argument("prompts")
    g.add_argument("answers", nargs="+")
    g.add_argument("--html", required=True)
    g.add_argument("--key", required=True)
    g.add_argument("--any-prompts", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    {"run": cmd_run, "template-check": cmd_template_check, "score": cmd_score, "rating": cmd_rating}.get(
        a.cmd, lambda _: ap.print_help())(a)


if __name__ == "__main__":
    main()
