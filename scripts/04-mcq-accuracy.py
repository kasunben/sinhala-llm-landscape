#!/usr/bin/env python3
"""B2: how accurately do the served models answer Sinhala multiple-choice questions?

Supplement B2 of the paper: supplements/b2-mcq-accuracy/README.md (method,
results, limits). The result tables are in supplements/b2-mcq-accuracy/results/.

Four steps.

prepare
    Turns a Belebele JSONL file, a Global-MMLU Parquet file or a SinhalaMMLU
    folder of JSON files into one item
    file: one JSON line per question with id, benchmark, passage (Belebele
    only), question, four options, the right letter, and for Global-MMLU the
    subject, its category and the cultural-sensitivity label. Item ids are the
    same in every language of a benchmark, so Sinhala and English can be paired.
    Reading Parquet needs pyarrow.
    SinhalaMMLU (B3, added 2026-12-22): the source is a folder such as
    TEST/easy of naist-nlp/SinhalaMMLU. Each *_f_<n>.json file is one subject;
    the *_fewshot.json files are not test questions and are skipped. The item
    id is <file name without .json>#<q_no>. The answer (1 to 4) becomes A to D.
    Subject and category come from the file (the subject spelling in a few
    rows differs; the most frequent spelling in the file is used). Grade and
    year are kept. Exactly four options are required.

sample
    A fixed subset of an item file (seed, file order kept), with its SHA-256.

run
    Asks ONE model, through LiteLLM, every item of an item file: one user
    message (the fixed prompt below), no system message, temperature 0,
    thinking off, max_tokens 32, one request at a time. Writes the replies as
    they come; scores nothing. Nothing is sent without --owner-approved: the
    first request may load the model, and loading a large model has frozen the
    machine that shares its memory with the GPU. Free memory is printed first. --dry-run shows the first
    message and contacts nothing.
    Writes  <out>/<model>.<tag>.answers.jsonl   id, reply, finish, tokens, secs
            <out>/<model>.<tag>.run.json        settings, input hash, counts, times

    --mode chooses how the answer is read:
      chat        (default) the model writes a reply; the answer rule below reads it
      probs-chat  the same chat message, max_tokens 1, top log-probabilities of the
                  first reply token; the answer is the most likely of A, B, C, D
      probs-raw   the prompt as plain text (no chat template) to llama-server's
                  /completion, n_predict 1, top log-probabilities; the answer is the
                  most likely of A, B, C, D. For base models, which do not follow
                  the instruction to reply with one letter.
    --wrap gpt-oss-final (probs-raw only) uses gpt-oss's own prompt form and
    starts the final channel, so gpt-oss answers with no reasoning first.
    --wrap inkling-final and --wrap glimmer-final do the same for Inkling 2 Mini
    and Muse Glimmer 1.5.
    --wrap alpaca (probs-raw only) puts the prompt in the Alpaca form,
    "### Instruction:\n<prompt>\n\n### Response:\n", for an instruction-tuned
    model that has no chat template (SinLlama-Instruct-BactrianX: Bactrian-X
    data is in this form; that its training used exactly this text is an
    assumption).
    In the probs modes a reply is invalid when none of A to D is among the top
    TOP_N tokens. It is also invalid when the server sends no probabilities
    (finish "probs-missing"; llama-server does this when the first reply token
    is part of a UTF-8 character): it counts as no letter, not as an error,
    so the run does not stop (both modes since 2026-12-22; probs-raw before). With --key-file none no key is read or sent (a local
    llama-server started without one).

score
    Reads an item file and one or more answer files and prints a Markdown
    table: accuracy with a 95% Wilson interval, invalid replies (no letter
    A to D found; counted as wrong), and for Global-MMLU the culturally
    sensitive and culturally agnostic questions apart; for SinhalaMMLU each
    category apart.

The prompt (fixed before any result was seen; the same in every language):
    Read the passage and answer the question. Reply with one letter only: A, B, C or D.
    <blank line> Passage: ... <blank line> Question: ... <blank line>
    A. ... B. ... C. ... D. ... (one per line) <blank line> Answer:
    Without a passage the first sentence is "Answer the question."
The answer is a reply that is one letter A to D, or begins with one: it may
have markup around it (**C**, (D)) and may go on after a full stop, a closing
bracket or a colon and a space ("A. Colombo"). Any other reply is invalid,
including a letter inside an explanation ("None of the options (A, B, C or D)")
and a list ("A, B and D are mentioned"). This rule replaced, on 2026-12-19,
a first rule that took the first standalone letter anywhere in the reply.

Safety: the server key is read from
--key-file, never printed or written, error text is scrubbed of it, and it is
only sent to localhost, 127.0.0.1 or ::1.

Run (PY: a Python with pyarrow; the server is llama-server or LiteLLM):
    $PY -I 04-mcq-accuracy.py prepare belebele b2/data/sin_Sinh.jsonl b2/items/belebele-si.jsonl
    $PY -I 04-mcq-accuracy.py sample b2/items/belebele-si.jsonl b2/items/belebele-si-100 --n 100
    $PY -I 04-mcq-accuracy.py run b2/items/belebele-si-100.jsonl --model gemma-4-12B-qat \
        --tag belebele-si-100 --out b2/runs --owner-approved
    $PY -I 04-mcq-accuracy.py score b2/items/belebele-si-100.jsonl b2/runs/gemma-4-12B-qat.belebele-si-100.answers.jsonl
    $PY -I 04-mcq-accuracy.py --self-test

Standard library, and pyarrow for Parquet only.
"""

import argparse
import datetime
import hashlib
import http.server
import json
import math
import os
import random
import re
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_URL = "http://localhost:8080/v1"
DEFAULT_KEY = "none"
LOCAL_HOSTS = ("localhost", "127.0.0.1", "::1")
LETTERS = "ABCD"
RETRIES = 2
STOP_AFTER = 5
MODES = ("chat", "probs-chat", "probs-raw")
# gpt-oss-final: the gpt-oss chat template's own text (read from the
# ggml-org GGUF, 2026-12-20) with a fixed date and "Reasoning: low", ending in
# the start of the final channel, so the next token is the answer, with no
# reasoning first. Must equal llama-server's /apply-template output with the
# date changed (checked before use; see Supplement B2, Validation).
GPTOSS_FINAL = ("<|start|>system<|message|>You are ChatGPT, a large language model trained by OpenAI.\n"
                "Knowledge cutoff: 2024-06\nCurrent date: 2026-12-20\n\nReasoning: low\n\n"
                "# Valid channels: analysis, commentary, final. Channel must be included for every message.<|end|>"
                "<|start|>user<|message|>{p}<|end|><|start|>assistant<|channel|>final<|message|>")
# inkling-final: the Inkling 2 Mini chat template's own text (read from
# llama-server's /apply-template, 2026-12-21) with reasoning_effort "none"
# (written as 0), then the start of a model message with text content. The model
# reasons even at 0, so the text content is started for it.
INKLING_FINAL = ("<|message_system|><|content_text|>Thinking effort level: 0<|end_message|>"
                 "<|message_user|><|content_text|>{p}<|end_message|><|message_model|><|content_text|>")
# glimmer-final: the Muse Glimmer 1.5 chat template's own text (read the same
# way, 2026-12-21) with that date fixed and reasoning_effort "low" (the lowest,
# written as 8), then the start of a message to the user, not to "self".
GLIMMER_FINAL = ("<|start|>system<|message|>You are an open source large language model trained by Meta Superintelligence Labs\n"
                 "\n"
                 "Knowledge cutoff: 2026-02-28.\n"
                 "\n"
                 "Current date: 2026-12-21.\n"
                 "\n"
                 "Reasoning strength: 8.\n"
                 "\n"
                 "Use the appropriate recipient for each message:\n"
                 "\n"
                 "- \"self\": private reasoning and tool planning.\n"
                 "- \"commentary\": user-visible intermediate updates while the assistant will continue working, including messages sent to the user before or between tool calls.\n"
                 "- \"user\": messages that end the assistant turn, such as a completed response or clarification question that waits for the user's reply; do not use for pre-tool updates or partial responses.\n"
                 "\n"
                 "# Valid recipients: \"self\", \"commentary\", \"user\".<|eot|><|start|>user<|message|>{p}<|eot|><|start|>assistant to=user<|message|>")
# Set by --hf-tokenizer (probs-raw only): the prompt is sent to llama-server as
# token ids made by the model's own Hugging Face tokenizer, BOS included, not as
# text. For SinLlama: its 11,336 Sinhala tokens are "added tokens", and
# llama.cpp matches added tokens in another order than Hugging Face does, so
# the same text gets other splits (Supplement B2, Validation).
ENCODE = None
ENCODE_INFO = None
WRAPS = {"none": "{p}", "alpaca": "### Instruction:\n{p}\n\n### Response:\n", "gpt-oss-final": GPTOSS_FINAL,
         "inkling-final": INKLING_FINAL, "glimmer-final": GLIMMER_FINAL}
TOP_N = 50
LETTER = re.compile(r"[\s*_(\[]*([ABCD])[*_)\].:]*(?:\s|$)")


def die(msg):
    sys.exit(msg)


def slug(name):
    return re.sub(r"[^A-Za-z0-9._-]", "_", name)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


# --------------------------------------------------------------------------------------------- items

def need(row, keys, path):
    missing = [k for k in keys if k not in row]
    if missing:
        die(f"{path}: missing {missing}; the row has {sorted(row)}")


def belebele_items(rows, path="belebele"):
    out = []
    for r in rows:
        need(r, ("link", "question_number", "flores_passage", "question", "mc_answer1", "mc_answer2",
                 "mc_answer3", "mc_answer4", "correct_answer_num"), path)
        n = int(r["correct_answer_num"])
        if n not in (1, 2, 3, 4):
            die(f"{path}: correct_answer_num {n!r}")
        out.append({"id": f"{r['link']}#{r['question_number']}", "benchmark": "belebele",
                    "passage": r["flores_passage"].strip(), "question": r["question"].strip(),
                    "options": [str(r[f"mc_answer{i}"]).strip() for i in range(1, 5)], "answer": LETTERS[n - 1]})
    return out


def gmmlu_items(rows, path="global-mmlu"):
    out = []
    for r in rows:
        need(r, ("sample_id", "question", "option_a", "option_b", "option_c", "option_d", "answer", "subject"), path)
        if r["answer"] not in LETTERS:
            die(f"{path}: answer {r['answer']!r}")
        out.append({"id": r["sample_id"], "benchmark": "global-mmlu", "passage": None,
                    "question": str(r["question"]).strip(),
                    "options": [str(r[f"option_{c}"]).strip() for c in "abcd"], "answer": r["answer"],
                    "subject": r["subject"], "category": r.get("subject_category"),
                    "cultural": r.get("cultural_sensitivity_label")})
    return out


def sinhala_mmlu_items(folder):
    import collections
    names = sorted(f for f in os.listdir(folder) if f.endswith(".json") and not f.endswith("_fewshot.json"))
    if not names:
        die(f"{folder}: no SinhalaMMLU test files (*.json other than *_fewshot.json)")
    out = []
    for name in names:
        path = os.path.join(folder, name)
        with open(path, encoding="utf-8") as fh:
            rows = json.load(fh)
        if not isinstance(rows, list):
            die(f"{path}: expected a JSON list")
        subject = collections.Counter(str(r.get("subject", "")).strip() for r in rows).most_common(1)[0][0]
        for r in rows:
            need(r, ("q_no", "question", "choices", "answer", "category"), path)
            if len(r["choices"]) != 4:
                die(f"{path} q_no {r['q_no']}: {len(r['choices'])} options, expected 4")
            n = int(r["answer"])
            if n not in (1, 2, 3, 4):
                die(f"{path} q_no {r['q_no']}: answer {r['answer']!r}")
            meta = r.get("metadata") or {}
            out.append({"id": f"{name[:-5]}#{r['q_no']}", "benchmark": "sinhala-mmlu", "passage": None,
                        "question": str(r["question"]).strip(), "options": [str(c).strip() for c in r["choices"]],
                        "answer": LETTERS[n - 1], "subject": subject, "category": str(r["category"]).strip(),
                        "grade": meta.get("grade"), "year": meta.get("year"), "difficulty": meta.get("difficulty")})
    return out


def read_rows(path):
    if path.endswith(".parquet"):
        import pyarrow.parquet as pq  # optional dependency
        return pq.read_table(path).to_pylist()
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def write_items(items, path):
    ids = [it["id"] for it in items]
    if len(set(ids)) != len(ids):
        die("an item id appears twice")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    body = "".join(json.dumps(it, ensure_ascii=False) + "\n" for it in items)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(body)
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
    with open(path + ".sha256", "w") as fh:
        fh.write(f"{digest}  {os.path.basename(path)}\n")
    return digest


def read_items(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def draw_sample(items, n, seed):
    if n > len(items):
        die(f"asked for {n} items, the file has {len(items)}")
    keep = sorted(random.Random(seed).sample(range(len(items)), n))
    return [items[i] for i in keep]


# --------------------------------------------------------------------------------------------- prompt and parsing

def prompt(item):
    first = "Read the passage and answer the question." if item.get("passage") else "Answer the question."
    parts = [f"{first} Reply with one letter only: A, B, C or D."]
    if item.get("passage"):
        parts.append(f"Passage: {item['passage']}")
    parts.append(f"Question: {item['question']}")
    parts.append("\n".join(f"{L}. {o}" for L, o in zip(LETTERS, item["options"])))
    parts.append("Answer:")
    return "\n\n".join(parts)


def parse_letter(reply):
    m = LETTER.match((reply or "").strip())
    return m.group(1) if m else None


# --------------------------------------------------------------------------------------------- LiteLLM

def mem_available_gib():
    try:
        for line in open("/proc/meminfo"):
            if line.startswith("MemAvailable:"):
                return round(int(line.split()[1]) / 1048576, 1)
    except OSError:
        pass
    return None


def read_key(path):
    key = open(os.path.expanduser(path), encoding="utf-8").read().strip()
    if not key:
        die(f"{path} is empty")
    return key


def check_base_url(url):
    host = urllib.parse.urlparse(url).hostname
    if host not in LOCAL_HOSTS:
        die(f"the key is only sent to {', '.join(LOCAL_HOSTS)}, not to {host!r}")


def build_body(model, item, max_tokens, thinking="off", mode="chat", wrap="none", effort=None):
    if mode == "probs-raw":
        text = WRAPS[wrap].replace("{p}", prompt(item))
        return {"prompt": ENCODE(text) if ENCODE else text, "n_predict": 1, "n_probs": TOP_N, "temperature": 0, "cache_prompt": False}
    body = {"model": model, "messages": [{"role": "user", "content": prompt(item)}],
            "temperature": 0, "max_tokens": max_tokens, "stream": False}
    if mode == "probs-chat":
        body.update(max_tokens=1, logprobs=True, top_logprobs=TOP_N)
    if thinking == "off":
        body["chat_template_kwargs"] = {"enable_thinking": False}
    if effort:
        body.setdefault("chat_template_kwargs", {})["reasoning_effort"] = effort
    return body


def letter_from_top(tops):
    """tops: [(token text, log-probability)]. The most likely of A to D, its log-probability per letter, and the top token."""
    best = {}
    for tok, lp in tops:
        s = (tok or "").strip()
        if len(s) == 1 and s in LETTERS and (s not in best or lp > best[s]):
            best[s] = lp
    top = max(tops, key=lambda x: x[1])[0] if tops else None
    letter = max(best, key=best.get) if best else None
    return letter, best, top


def parse_probs(r, mode):
    if mode == "probs-chat" and not ((r.get("choices") or [{}])[0].get("logprobs") or {}).get("content"):
        # The same for the chat endpoint: no "logprobs" in the reply. Invalid, not an error.
        ch = (r.get("choices") or [{}])[0]
        return {"reply": "", "letter_logprobs": {}, "top_token": (ch.get("message") or {}).get("content"),
                "letter_is_top": False, "finish": "probs-missing", "reasoning_chars": 0, "served_model": r.get("model"),
                "prompt_tokens": (r.get("usage") or {}).get("prompt_tokens"), "completion_tokens": 1}
    if mode == "probs-chat":
        tops = [(x["token"], x["logprob"]) for x in r["choices"][0]["logprobs"]["content"][0]["top_logprobs"]]
    elif "completion_probabilities" not in r and r.get("tokens_predicted") == 1:
        # llama-server sends no probabilities when the generated token is an
        # incomplete UTF-8 sequence (part of a character). Then no letter can be
        # read: the item counts as invalid, and the reason is kept.
        return {"reply": "", "letter_logprobs": {}, "top_token": r.get("content"), "letter_is_top": False,
                "finish": "probs-missing", "reasoning_chars": 0, "served_model": r.get("model"),
                "prompt_tokens": r.get("tokens_evaluated"), "completion_tokens": 1}
    else:
        cp = r["completion_probabilities"][0]
        raw = cp.get("top_logprobs") or cp.get("probs") or []
        tops = [(x.get("token", x.get("tok_str")),
                 x["logprob"] if "logprob" in x else math.log(max(x["prob"], 1e-30))) for x in raw]
    letter, best, top = letter_from_top(tops)
    return {"reply": letter or "", "letter_logprobs": {k: round(v, 4) for k, v in sorted(best.items())},
            "top_token": top, "letter_is_top": bool(letter) and (top or "").strip() == letter,
            "finish": "probs", "reasoning_chars": 0, "served_model": r.get("model"),
            "prompt_tokens": (r.get("usage") or {}).get("prompt_tokens", r.get("tokens_evaluated")),
            "completion_tokens": 1}


def http_json(url, key, body=None, timeout=60):
    headers = {"Authorization": "Bearer " + key} if key else {}
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=timeout) as r:
        return json.load(r)


def scrub(text, key):
    return text.replace(key, "<key>") if key else text


def ask(base, key, body, timeout, sleep=time.sleep, mode="chat"):
    """One reply, or (None, reason). Retries connection problems, timeouts and HTTP 408, 429, 5xx."""
    last = "unknown"
    url = base.rstrip("/") + "/chat/completions"
    if mode == "probs-raw":
        url = re.sub(r"/v1$", "", base.rstrip("/")) + "/completion"
    for attempt in range(RETRIES + 1):
        try:
            r = http_json(url, key, body, timeout)
            if mode != "chat":
                return parse_probs(r, mode), None
            ch = r["choices"][0]
            m = ch["message"]
            usage = r.get("usage") or {}
            return {"reply": m.get("content") or "", "finish": ch.get("finish_reason"),
                    "reasoning_chars": len(m.get("reasoning_content") or ""), "served_model": r.get("model"),
                    "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens")}, None
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: " + scrub(e.read(2000).decode("utf-8", "replace"), key)[:200]
            if not (e.code in (408, 429) or e.code >= 500):
                break
        except (urllib.error.URLError, OSError, ValueError, KeyError, IndexError, TypeError) as e:
            last = type(e).__name__ + ": " + scrub(str(e), key)[:200]
        if attempt < RETRIES:
            sleep(2 ** (attempt + 1))
    return None, last


def run_items(model, base, key, items, items_path, out_dir, tag, max_tokens=32, timeout=900, resume=False,
              sleep=time.sleep, log=print, mode="chat", wrap="none", effort=None):
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.join(out_dir, f"{slug(model)}.{slug(tag)}")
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
    started, t_run, entries, streak = now(), time.monotonic(), {}, 0
    with open(ans_path, "w", encoding="utf-8") as fh:
        for item in items:
            if item["id"] in kept:
                e = kept[item["id"]]
            else:
                t0 = time.monotonic()
                got, why = ask(base, key, build_body(model, item, max_tokens, mode=mode, wrap=wrap, effort=effort), timeout, sleep, mode)
                secs = round(time.monotonic() - t0, 2)
                e = {"id": item["id"], "reply": "", "error": why, "secs": secs} if got is None else {"id": item["id"], **got, "secs": secs}
                streak = streak + 1 if got is None else 0
                log(f"{len(entries) + 1}/{len(items)} " + (f"ERROR {why[:80]}" if got is None else f"{secs}s {got['reply'][:20]!r}"))
            entries[item["id"]] = e
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
            fh.flush()
            if streak >= STOP_AFTER:
                log(f"{STOP_AFTER} failures in a row: stopping; --resume continues later")
                break
    done = [e for e in entries.values() if "error" not in e]
    run = {"script": "04-mcq-accuracy.py", "model": model, "tag": tag, "base_url": base,
           "items": os.path.basename(items_path), "items_sha256": sha256_file(items_path),
           "served_model_names": sorted({e["served_model"] for e in done if e.get("served_model")}),
           "mode": mode, "wrap": wrap, "hf_tokenizer": ENCODE_INFO, "top_n": TOP_N if mode != "chat" else None,
           "temperature": 0, "max_tokens": max_tokens if mode == "chat" else 1,
           "chat_template_kwargs": None if mode == "probs-raw" else build_body(model, items[0], 1, mode=mode, effort=effort)["chat_template_kwargs"],
           "letter_is_top": sum(1 for e in done if e.get("letter_is_top")) if mode != "chat" else None,
           "requested": len(items), "answered": len(done), "errors": len(entries) - len(done),
           "not_asked": len(items) - len(entries),
           "cut_off_by_max_tokens": sum(1 for e in done if e.get("finish") == "length"),
           "with_reasoning_text": sum(1 for e in done if e.get("reasoning_chars")),
           "prompt_tokens": sum(e.get("prompt_tokens") or 0 for e in done),
           "completion_tokens": sum(e.get("completion_tokens") or 0 for e in done),
           "request_seconds": round(sum(e.get("secs") or 0 for e in entries.values()), 1),
           "wall_seconds": round(time.monotonic() - t_run, 1), "started": started, "finished": now()}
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


# --------------------------------------------------------------------------------------------- scoring

def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def score(items, answers):
    """Accuracy per group. answers: {id: reply}. Every item must have a reply."""
    missing = [it["id"] for it in items if it["id"] not in answers]
    if missing:
        die(f"{len(missing)} items have no answer (first: {missing[0]})")
    groups = {"all": items}
    for label in sorted({it.get("cultural") for it in items if it.get("cultural")}):
        groups[f"cultural {label}"] = [it for it in items if it.get("cultural") == label]
    if any(it.get("benchmark") == "sinhala-mmlu" for it in items):
        for label in sorted({it.get("category") for it in items if it.get("category")}):
            groups[f"category {label}"] = [it for it in items if it.get("category") == label]
    out = {}
    for name, its in groups.items():
        got = [parse_letter(answers[it["id"]]) for it in its]
        right = sum(1 for it, g in zip(its, got) if g == it["answer"])
        lo, hi = wilson(right, len(its))
        out[name] = {"n": len(its), "right": right, "invalid": sum(1 for g in got if g is None),
                     "accuracy": right / len(its), "low": lo, "high": hi}
    return out


def score_table(rows):
    lines = ["| Answers | Group | Items | Right | Accuracy | 95% interval | Invalid replies |",
             "|---|---|---|---|---|---|---|"]
    for name, res in rows:
        for g, r in res.items():
            lines.append(f"| {name} | {g} | {r['n']:,} | {r['right']:,} | {100 * r['accuracy']:.1f}% | "
                         f"{100 * r['low']:.1f} to {100 * r['high']:.1f}% | {r['invalid']:,} |")
    return "\n".join(lines)


# --------------------------------------------------------------------------------------------- commands

def cmd_prepare(a):
    if a.benchmark == "sinhala-mmlu":
        items = sinhala_mmlu_items(a.source)
    else:
        rows = read_rows(a.source)
        items = belebele_items(rows, a.source) if a.benchmark == "belebele" else gmmlu_items(rows, a.source)
    digest = write_items(items, a.out)
    print(f"{len(items)} items -> {a.out}  SHA-256 {digest}")


def cmd_sample(a):
    items = draw_sample(read_items(a.items), a.n, a.seed)
    digest = write_items(items, a.out + ".jsonl")
    print(f"{len(items)} items, seed {a.seed} -> {a.out}.jsonl  SHA-256 {digest}")


def set_hf_tokenizer(path):
    global ENCODE, ENCODE_INFO
    from transformers import AutoTokenizer  # not in the standard library: run with the app's Python
    tok = AutoTokenizer.from_pretrained(path)
    ENCODE = lambda text: tok(text)["input_ids"]
    ENCODE_INFO = {"path": path, "tokenizer_json_sha256": sha256_file(os.path.join(path, "tokenizer.json")),
                   "bos_first": ENCODE("a")[:1] == [tok.bos_token_id]}
    if not ENCODE_INFO["bos_first"]:
        die("the tokenizer does not put BOS first")


def cmd_run(a):
    items = read_items(a.items)
    if a.first:
        items = items[:a.first]
    print(f"model {a.model}; {len(items)} items from {a.items}; mode {a.mode}; temperature 0; thinking off; reasoning_effort {a.reasoning_effort or '-'}; max_tokens {a.max_tokens if a.mode == 'chat' else 1}")
    print(f"free memory now: {mem_available_gib()} GiB")
    if a.wrap != "none" and a.mode != "probs-raw":
        die("--wrap is for --mode probs-raw only")
    if a.hf_tokenizer:
        if a.mode != "probs-raw":
            die("--hf-tokenizer is for --mode probs-raw only")
        set_hf_tokenizer(a.hf_tokenizer)
    if a.reasoning_effort and a.mode == "probs-raw":
        die("--reasoning-effort is for the chat modes; gpt-oss-final sets it in the prompt")
    if a.dry_run:
        print("--- first message ---\n" + prompt(items[0]))
        return
    if not a.owner_approved:
        die("not sent: the first request may load a large model. Check the free memory, then pass --owner-approved.")
    check_base_url(a.base_url)
    key = "" if a.key_file == "none" else read_key(a.key_file)
    try:
        models = [m["id"] for m in http_json(a.base_url.rstrip("/") + "/models", key, timeout=30)["data"]]
    except (urllib.error.URLError, OSError, ValueError, KeyError) as e:
        die(f"could not list the models: {type(e).__name__}")
    if a.model not in models:
        die(f"{a.model!r} is not listed by the server ({', '.join(models)})")
    run = run_items(a.model, a.base_url, key, items, a.items, a.out, a.tag, a.max_tokens, a.timeout, a.resume, mode=a.mode, wrap=a.wrap, effort=a.reasoning_effort)
    print(json.dumps({k: run[k] for k in ("answered", "errors", "cut_off_by_max_tokens", "with_reasoning_text",
                                          "request_seconds", "complete")}))


def cmd_score(a):
    items = read_items(a.items)
    rows = []
    for path in a.answers:
        answers = {}
        for line in open(path, encoding="utf-8"):
            e = json.loads(line)
            if "error" not in e:
                answers[e["id"]] = e["reply"]
        rows.append((os.path.basename(path).replace(".answers.jsonl", ""), score(items, answers)))
    print(score_table(rows))


# --------------------------------------------------------------------------------------------- self-test

class Fake(http.server.BaseHTTPRequestHandler):
    """A fake LiteLLM. The model name picks the reply."""
    key = "FAKE-KEY-0123456789"
    seen = []

    def log_message(self, *a):
        pass

    def send(self, code, obj):
        raw = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        self.send(200, {"data": [{"id": n} for n in ("alwaysB", "wordy", "sinhala", "broken")]})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        Fake.seen.append(body)
        if self.path.endswith("/completion"):     # llama-server's own endpoint; started without a key
            if "Authorization" in self.headers:
                return self.send(400, {"error": "a key was sent"})
            return self.send(200, {"content": " C", "tokens_evaluated": 40, "completion_probabilities": [
                {"token": " C", "logprob": -0.4, "top_logprobs": [{"token": "\n", "logprob": -0.2},
                 {"token": " C", "logprob": -0.4}, {"token": "C", "logprob": -0.9}, {"token": " A", "logprob": -2.0},
                 {"token": " Apple", "logprob": -0.1}]}]})
        if self.headers.get("Authorization") != "Bearer " + self.key:
            return self.send(401, {"error": "bad key"})
        model = body["model"]
        if model == "broken":
            return self.send(500, {"error": "boom " + self.headers.get("Authorization")})
        if body.get("logprobs") and model == "probsMissing":
            return self.send(200, {"model": model, "choices": [{"message": {"content": "\ufffd"}, "finish_reason": "length"}],
                             "usage": {"prompt_tokens": 50, "completion_tokens": 1}})
        if body.get("logprobs"):
            tops = {"probsD": [("D", -0.1), ("B", -2.5), (" A", -3.0)], "probsNone": [("The", -0.1), ("I", -1.0)]}[model]
            return self.send(200, {"model": model, "choices": [{"message": {"content": tops[0][0]}, "finish_reason": "length",
                             "logprobs": {"content": [{"token": tops[0][0], "logprob": tops[0][1],
                                                       "top_logprobs": [{"token": a, "logprob": b} for a, b in tops]}]}}],
                             "usage": {"prompt_tokens": 50, "completion_tokens": 1}})
        reply = {"alwaysB": "B", "wordy": "The answer is C.", "sinhala": "පිළිතුර දෙවැන්නයි"}[model]
        self.send(200, {"model": model, "choices": [{"message": {"content": reply}, "finish_reason": "stop"}],
                        "usage": {"prompt_tokens": 50, "completion_tokens": 2}})


def self_test():
    # parsing
    assert parse_letter("B") == "B" and parse_letter("**C**") == "C" and parse_letter("(D) because") == "D"
    assert parse_letter("A. Colombo") == "A" and parse_letter(" B\n") == "B" and parse_letter("D: because") == "D"
    assert parse_letter("The answer is A.") is None and parse_letter("A, B, and D are all mentioned") is None
    assert parse_letter("None of the options provided (A, B, C, or D) are correct") is None
    assert parse_letter("Apple") is None and parse_letter("AB") is None and parse_letter("E") is None
    assert parse_letter("As said, Because") is None and parse_letter("") is None and parse_letter(None) is None
    assert parse_letter("පිළිතුර B යි") is None
    # items
    bb = belebele_items([{"link": "x", "question_number": 1, "flores_passage": " p ", "question": "q",
                          "mc_answer1": "a", "mc_answer2": "b", "mc_answer3": "c", "mc_answer4": "d",
                          "correct_answer_num": "3"}])
    assert bb[0]["id"] == "x#1" and bb[0]["answer"] == "C" and bb[0]["passage"] == "p"
    gm = gmmlu_items([{"sample_id": "s/0", "question": "q", "option_a": "a", "option_b": "b", "option_c": "c",
                       "option_d": "d", "answer": "D", "subject": "x", "subject_category": "STEM",
                       "cultural_sensitivity_label": "CA"}])
    assert gm[0]["answer"] == "D" and gm[0]["cultural"] == "CA" and gm[0]["passage"] is None
    with tempfile.TemporaryDirectory() as d:
        row = {"q_no": 1, "subject": "Arts", "category": "humanities", "question": " q ", "choices": ["a", "b", "c", "d"],
               "answer": 2, "metadata": {"grade": 6, "year": 2022, "difficulty": "easy"}}
        with open(os.path.join(d, "Arts_humanities_easy_f_2.json"), "w", encoding="utf-8") as fh:
            json.dump([row, dict(row, q_no=2, subject="Arts_", answer=4)], fh)
        with open(os.path.join(d, "Geo_social_science_easy_fewshot.json"), "w", encoding="utf-8") as fh:
            json.dump([dict(row, subject="Geo")], fh)
        sm = sinhala_mmlu_items(d)
        assert [x["id"] for x in sm] == ["Arts_humanities_easy_f_2#1", "Arts_humanities_easy_f_2#2"]
        assert [x["answer"] for x in sm] == ["B", "D"] and {x["subject"] for x in sm} == {"Arts"}
        assert sm[0]["question"] == "q" and sm[0]["passage"] is None and sm[0]["grade"] == 6 and sm[0]["category"] == "humanities"
        assert prompt(sm[0]).startswith("Answer the question. Reply with one letter only")
        res = score(sm, {"Arts_humanities_easy_f_2#1": "B", "Arts_humanities_easy_f_2#2": "A"})
        assert res["all"]["right"] == 1 and res["category humanities"]["n"] == 2
        with open(os.path.join(d, "Arts_humanities_easy_f_2.json"), "w", encoding="utf-8") as fh:
            json.dump([dict(row, choices=["a", "b", "c"])], fh)
        try:
            sinhala_mmlu_items(d)
            raise AssertionError("accepted three options")
        except SystemExit:
            pass
    p = prompt(bb[0])
    assert p.startswith("Read the passage and answer the question. Reply with one letter only: A, B, C or D.\n\nPassage: p\n\nQuestion: q\n\nA. a\nB. b\nC. c\nD. d\n\nAnswer:"), p
    assert prompt(gm[0]).startswith("Answer the question. Reply") and "Passage" not in prompt(gm[0])
    # sampling is fixed by the seed and keeps order
    items = [dict(bb[0], id=f"i{k}", answer=LETTERS[k % 4], cultural=("CS" if k < 4 else "CA")) for k in range(12)]
    s = draw_sample(items, 5, 7)
    assert s == draw_sample(items, 5, 7) and [x["id"] for x in s] == sorted((x["id"] for x in s), key=lambda v: int(v[1:]))
    # scoring: 12 items, answers A B C D repeating; "B" is right for 3; Wilson interval
    res = score(items, {it["id"]: "B" for it in items})
    assert res["all"]["right"] == 3 and res["all"]["invalid"] == 0 and res["cultural CS"]["n"] == 4
    lo, hi = wilson(3, 12)
    assert abs(lo - 0.0893) < 1e-3 and abs(hi - 0.5323) < 1e-3, (lo, hi)
    assert score(items, {it["id"]: "no idea" for it in items})["all"]["invalid"] == 12
    # runs against a fake server
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base, key = f"http://127.0.0.1:{srv.server_address[1]}/v1", Fake.key
    quiet, nosleep = (lambda *a: None), (lambda s: None)
    with tempfile.TemporaryDirectory() as d:
        ip = os.path.join(d, "items.jsonl")
        write_items(items, ip)
        run = run_items("alwaysB", base, key, items, ip, d, "t", log=quiet, sleep=nosleep)
        assert run["complete"] and run["answered"] == 12 and run["max_tokens"] == 32
        b = Fake.seen[0]
        assert b["temperature"] == 0 and b["chat_template_kwargs"] == {"enable_thinking": False}
        assert b["messages"] == [{"role": "user", "content": prompt(items[0])}] and b["max_tokens"] == 32
        ans = {json.loads(l)["id"]: json.loads(l)["reply"] for l in open(os.path.join(d, "alwaysB.t.answers.jsonl"))}
        assert score(items, ans)["all"]["right"] == 3
        run = run_items("wordy", base, key, items, ip, d, "t", log=quiet, sleep=nosleep)
        ans = {json.loads(l)["id"]: json.loads(l)["reply"] for l in open(os.path.join(d, "wordy.t.answers.jsonl"))}
        assert score(items, ans)["all"]["invalid"] == 12 and score(items, ans)["all"]["right"] == 0
        run_items("sinhala", base, key, items, ip, d, "t", log=quiet, sleep=nosleep)
        ans = {json.loads(l)["id"]: json.loads(l)["reply"] for l in open(os.path.join(d, "sinhala.t.answers.jsonl"))}
        assert score(items, ans)["all"]["invalid"] == 12
        run = run_items("broken", base, key, items, ip, d, "t", log=quiet, sleep=nosleep)
        assert not run["complete"] and run["errors"] == STOP_AFTER
        text = open(os.path.join(d, "broken.t.answers.jsonl")).read()
        assert key not in text and "<key>" in text
        try:
            run_items("alwaysB", base, key, items, ip, d, "t", log=quiet)
            raise AssertionError("overwrote a finished run")
        except SystemExit:
            pass
        try:
            check_base_url("https://example.com/v1")
            raise AssertionError("accepted a remote host")
        except SystemExit:
            pass
        # probability modes
        assert letter_from_top([(" B", -1.0), ("B", -0.5), ("A.", -0.2), ("x", -0.1)])[:1] == ("B",)
        assert letter_from_top([("x", -0.1)])[0] is None and letter_from_top([])[0] is None
        Fake.seen.clear()
        run = run_items("probsD", base, key, items, ip, d, "p", log=quiet, sleep=nosleep, mode="probs-chat")
        b = Fake.seen[0]
        assert b["max_tokens"] == 1 and b["logprobs"] is True and b["top_logprobs"] == TOP_N and b["temperature"] == 0
        assert run["complete"] and run["mode"] == "probs-chat" and run["letter_is_top"] == 12 and run["max_tokens"] == 1
        ans = [json.loads(l) for l in open(os.path.join(d, "probsD.p.answers.jsonl"), encoding="utf-8")]
        assert ans[0]["reply"] == "D" and ans[0]["letter_logprobs"] == {"A": -3.0, "B": -2.5, "D": -0.1}
        assert score(items, {e["id"]: e["reply"] for e in ans})["all"]["right"] == 3
        run_items("probsNone", base, key, items, ip, d, "p", log=quiet, sleep=nosleep, mode="probs-chat")
        ans = {json.loads(l)["id"]: json.loads(l)["reply"] for l in open(os.path.join(d, "probsNone.p.answers.jsonl"))}
        assert score(items, ans)["all"]["invalid"] == 12
        Fake.seen.clear()
        run = run_items("raw", base, "", items, ip, d, "r", log=quiet, sleep=nosleep, mode="probs-raw")
        b = Fake.seen[0]
        assert b["prompt"] == prompt(items[0]) and b["n_predict"] == 1 and b["n_probs"] == TOP_N and "messages" not in b
        assert run["complete"] and run["letter_is_top"] == 0 and run["chat_template_kwargs"] is None
        ans = [json.loads(l) for l in open(os.path.join(d, "raw.r.answers.jsonl"), encoding="utf-8")]
        assert ans[0]["reply"] == "C" and ans[0]["top_token"] == " Apple" and ans[0]["letter_logprobs"] == {"A": -2.0, "C": -0.4}
        Fake.seen.clear()
        run = run_items("raw", base, "", items[:2], ip, d, "w", log=quiet, sleep=nosleep, mode="probs-raw", wrap="alpaca")
        assert Fake.seen[0]["prompt"] == "### Instruction:\n" + prompt(items[0]) + "\n\n### Response:\n" and run["wrap"] == "alpaca"
        run = run_items("probsMissing", base, key, items, ip, d, "m", log=quiet, sleep=nosleep, mode="probs-chat")
        assert run["complete"] and run["errors"] == 0 and run["answered"] == 12
        ans = [json.loads(l) for l in open(os.path.join(d, "probsMissing.m.answers.jsonl"), encoding="utf-8")]
        assert all(e["finish"] == "probs-missing" and e["reply"] == "" for e in ans)
        assert score(items, {e["id"]: e["reply"] for e in ans})["all"]["invalid"] == 12
        p = parse_probs({"content": " \ufffd", "tokens_predicted": 1, "tokens_evaluated": 9}, "probs-raw")
        assert p["reply"] == "" and p["finish"] == "probs-missing"
        global ENCODE
        ENCODE = lambda text: [1] + [ord(c) for c in text]
        b = build_body("m", items[0], 1, mode="probs-raw", wrap="alpaca")
        ENCODE = None
        assert b["prompt"][0] == 1 and "".join(map(chr, b["prompt"][1:])).startswith("### Instruction:\n")
        assert build_body("m", items[0], 32, effort="low")["chat_template_kwargs"] == {"enable_thinking": False, "reasoning_effort": "low"}
        assert build_body("m", items[0], 1, mode="probs-raw", wrap="gpt-oss-final")["prompt"].endswith(
            "<|start|>user<|message|>" + prompt(items[0]) + "<|end|><|start|>assistant<|channel|>final<|message|>")
        assert build_body("m", items[0], 1, mode="probs-raw", wrap="inkling-final")["prompt"].endswith(
            "<|message_user|><|content_text|>" + prompt(items[0]) + "<|end_message|><|message_model|><|content_text|>")
        assert build_body("m", items[0], 1, mode="probs-raw", wrap="glimmer-final")["prompt"].endswith(
            "<|start|>user<|message|>" + prompt(items[0]) + "<|eot|><|start|>assistant to=user<|message|>")
    srv.shutdown()
    print("self-test passed")


def main():
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("benchmark", choices=("belebele", "global-mmlu", "sinhala-mmlu"))
    p.add_argument("source")
    p.add_argument("out")
    s = sub.add_parser("sample")
    s.add_argument("items")
    s.add_argument("out", help="output path without .jsonl")
    s.add_argument("--n", type=int, default=100)
    s.add_argument("--seed", type=int, default=20261219)
    r = sub.add_parser("run")
    r.add_argument("items")
    r.add_argument("--model", required=True)
    r.add_argument("--tag", required=True, help="names the run, for example belebele-si-100")
    r.add_argument("--out", required=True)
    r.add_argument("--first", type=int)
    r.add_argument("--max-tokens", type=int, default=32)
    r.add_argument("--timeout", type=int, default=900, help="seconds for one reply; the first may include loading the model")
    r.add_argument("--base-url", default=DEFAULT_URL)
    r.add_argument("--key-file", default=DEFAULT_KEY)
    r.add_argument("--resume", action="store_true")
    r.add_argument("--dry-run", action="store_true")
    r.add_argument("--owner-approved", action="store_true")
    r.add_argument("--mode", choices=MODES, default="chat")
    r.add_argument("--wrap", choices=sorted(WRAPS), default="none", help="probs-raw only")
    r.add_argument("--hf-tokenizer", help="probs-raw only: folder with the model's tokenizer.json; send token ids, not text")
    r.add_argument("--reasoning-effort", choices=("low", "medium", "high"), help="chat modes; for gpt-oss, which cannot turn reasoning off")
    c = sub.add_parser("score")
    c.add_argument("items")
    c.add_argument("answers", nargs="+")
    a = ap.parse_args()
    {"prepare": cmd_prepare, "sample": cmd_sample, "run": cmd_run, "score": cmd_score}[a.cmd](a)


if __name__ == "__main__":
    main()
