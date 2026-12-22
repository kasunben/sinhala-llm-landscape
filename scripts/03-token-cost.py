#!/usr/bin/env python3
"""B1: what does Sinhala cost in tokens, tokenizer by tokenizer?

Supplement B1 of the paper: supplements/b1-token-cost/README.md (method,
results, limits). The result tables are in supplements/b1-token-cost/results/.

Three steps.

parallel (only for the Sinhala to English ratio)
    Reads two FLORES+ style JSONL files (keys "id" and "text"), pairs the
    sentences by id and writes <out>.si.txt and <out>.en.txt, line for line.
    The pair files are what --english in `measure` needs.

sample
    Draws a fixed sample of sentences from the TRAIN split of the Sinhala
    Wikipedia sentence files (never validation or test), with a fixed seed,
    and writes it as UTF-8 text, one sentence per line, plus its SHA-256.
    Reads  <train.usable.jsonl>   lines of {"id": ..., "gold": "<sentence>"}
           (the author's cleaned sentences of Sinhala Wikipedia 2023-11-01,
           split by article; not published. Any JSONL file of sentences with
           a "gold" field and "train" in its name works the same way; the
           supplement gives the SHA-256 of the sample used.)
    Writes <out>.txt and <out>.sha256

measure
    Counts tokens for the sample with each tokenizer named, and prints a
    Markdown table: tokens, tokens per word, characters per token, and, where
    the backend can decode, whether decoding gives back the exact text and
    keeps every zero-width joiner (ZWJ, U+200D). With --english (a file with
    the same content in English, line for line) it adds the Sinhala to English
    token ratio, the fairest comparison across tokenizers.
    Backends:
      --gguf NAME=PATH        a model's own vocabulary, via llama-tokenize
                              (vocabulary only: no weights are loaded into the
                              GPU, little memory). Count only, no decoding.
      --hf NAME=PATH          a Hugging Face tokenizer.json (needs `tokenizers`)
      --tiktoken NAME=ENC     an OpenAI encoding such as o200k_base (needs
                              `tiktoken`; it downloads the encoding file once)
      --word-bpe NAME=PATH    a word-level BPE vocabulary in the SinhalaLM form
                              (bpe_vocabulary.json: "stoi", "itos", "merges",
                              "merge_priority"), applied by this script's own
                              copy of the procedure (standard library only)
    Writes nothing except the table on stdout.

Method choices (stated in the table header too)
    - The sentences are joined with one space into one text, so each tokenizer
      sees running prose and no newline tokens are counted.
    - No BOS or other special tokens are added.
    - A word is a run of characters between whitespace.
    - The text is checked to be NFC; the script stops if it is not.

Run:
    python3 -I 03-token-cost.py sample train.usable.jsonl b1/sample-train-2000 \
        --n 2000 --seed 20261219
    python3 -I 03-token-cost.py parallel sin_Sinh.jsonl eng_Latn.jsonl b1/devtest
    python3 -I 03-token-cost.py measure b1/devtest.si.txt --english b1/devtest.en.txt \
        --hf Gemma3=path/to/gemma-3-27b-it/tokenizer.json \
        --tiktoken o200k=o200k_base \
        --gguf Gemma4=path/to/model.gguf --llama-bin path/to/llama.cpp/bin
    python3 -I 03-token-cost.py --self-test

Needs only the Python standard library; --hf needs the `tokenizers` package,
--tiktoken the `tiktoken` package, and --gguf the llama-tokenize program of
llama.cpp (--llama-bin names its folder).
"""

import argparse
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import unicodedata

ZWJ = "‍"
SINHALA = re.compile(r"[඀-෿]")


# ---------- sample ----------

def draw_sample(lines, n, seed):
    """Pick n distinct sentences with a fixed seed; return them in file order."""
    if n > len(lines):
        sys.exit(f"asked for {n} sentences, the file has {len(lines)}")
    picked = sorted(random.Random(seed).sample(range(len(lines)), n))
    return [lines[i] for i in picked]


def cmd_sample(args):
    if "train" not in os.path.basename(args.jsonl):
        sys.exit("B1 samples only the train split; the file name must contain 'train'")
    sentences = []
    with open(args.jsonl, encoding="utf-8") as fh:
        for line in fh:
            text = json.loads(line)["gold"].strip()
            if "\n" in text:
                sys.exit("a sentence contains a newline")
            sentences.append(text)
    chosen = draw_sample(sentences, args.n, args.seed)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    body = "\n".join(chosen) + "\n"
    with open(args.out + ".txt", "w", encoding="utf-8") as fh:
        fh.write(body)
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
    with open(args.out + ".sha256", "w") as fh:
        fh.write(f"{digest}  {os.path.basename(args.out)}.txt\n")
    print(f"{len(chosen)} of {len(sentences)} sentences, seed {args.seed}")
    print(f"SHA-256 {digest}")


# ---------- parallel ----------

def align(rows_a, rows_b):
    """Pair two lists of {"id", "text"} rows by id; both must hold the same ids."""
    a = {r["id"]: r["text"] for r in rows_a}
    b = {r["id"]: r["text"] for r in rows_b}
    if len(a) != len(rows_a) or len(b) != len(rows_b):
        sys.exit("an id appears twice")
    if set(a) != set(b):
        sys.exit(f"the files hold different ids ({len(set(a) ^ set(b))} differ)")
    ids = sorted(a)
    return [a[i] for i in ids], [b[i] for i in ids]


def read_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            if "id" not in r or "text" not in r:
                sys.exit(f"{path}: expected the keys id and text, found {sorted(r)}")
            text = r["text"].strip()
            if "\n" in text:
                sys.exit(f"{path}: a text contains a newline")
            rows.append({"id": r["id"], "text": text})
    return rows


def cmd_parallel(args):
    """FLORES+ style JSONL files -> two text files, line for line by id."""
    si, en = align(read_jsonl(args.sinhala_jsonl), read_jsonl(args.english_jsonl))
    for path, lines in ((args.out + ".si.txt", si), (args.out + ".en.txt", en)):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
    print(f"{len(si)} sentence pairs -> {args.out}.si.txt and {args.out}.en.txt")


# ---------- measure ----------

def text_stats(text):
    return {
        "words": len(text.split()),
        "chars": len(text),
        "sinhala_chars": len(SINHALA.findall(text)),
        "zwj": text.count(ZWJ),
    }


def gguf_count(llama_bin, model, text):
    """Token count of `text` in `model`'s vocabulary, without a BOS token."""
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False) as tmp:
        tmp.write(text)
        path = tmp.name
    try:
        env = dict(os.environ, LD_LIBRARY_PATH=llama_bin)
        out = subprocess.run(
            [os.path.join(llama_bin, "llama-tokenize"), "-m", model, "-f", path,
             "--no-bos", "--show-count", "--log-disable"],
            capture_output=True, env=env, timeout=1800,
        )
    finally:
        os.unlink(path)
    log = (out.stdout + out.stderr).decode("utf-8", errors="replace")
    m = re.search(r"Total number of tokens:\s*(\d+)", log)
    if not m:
        sys.exit(f"could not read a token count for {model}:\n{log[-500:]}")
    return int(m.group(1)), None


def hf_count(path, text):
    from tokenizers import Tokenizer  # optional dependency
    tok = Tokenizer.from_file(path)
    if hasattr(tok, "encode"):  # tokenizers 0.x
        tok.no_truncation()
        tok.no_padding()
        ids = tok.encode(text, add_special_tokens=False).ids
    else:  # tokenizers 1.x encodes through a compiled tokenizer
        tok = tok.compile()
        ids = tok.encode(text, add_special_tokens=False, padding=None, truncation=None).ids
    # Truncation must never shorten the text; the round trip would show it too.
    return len(ids), tok.decode(list(ids), skip_special_tokens=False)


class WordBPE:
    """Word-level BPE as in SinhalaLM's FastBPETokenizer (modeling_sinhalalm.py
    of LankaAI/SinhalaLM-V.0.0.1-it, read 2026-12-22; written again here, not
    imported). The text is split on whitespace; each word is its Unicode code
    points plus "</w>"; the pair with the lowest merge priority is merged until
    none is left. A symbol not in the vocabulary becomes <UNK>. Decoding joins
    the tokens, drops the special tokens and turns each "</w>" into a space."""

    SPECIAL = ("<PAD>", "<UNK>", "<BOS>", "<EOS>")

    def __init__(self, data):
        def pair(k):
            return tuple(k.split("|||", 1)) if "|||" in k else tuple(k.split("|", 1))
        self.stoi = data["stoi"]
        self.itos = {int(k): v for k, v in data["itos"].items()}
        self.merges = {pair(k): v for k, v in data["merges"].items()}
        if "merge_priority" in data:
            self.priority = {pair(k): v for k, v in data["merge_priority"].items()}
        else:
            self.priority = {pr: i for i, pr in enumerate(self.merges)}
        self.cache = {}

    def word(self, w):
        if w not in self.cache:
            sym = list(w) + ["</w>"]
            while len(sym) > 1:
                best = None
                for i in range(len(sym) - 1):
                    p = self.priority.get((sym[i], sym[i + 1]))
                    if p is not None and (best is None or p < best[0]):
                        best = (p, i)
                if best is None:
                    break
                i = best[1]
                sym = sym[:i] + [self.merges[(sym[i], sym[i + 1])]] + sym[i + 2:]
            self.cache[w] = sym
        return self.cache[w]

    def encode(self, text):
        unk = self.stoi.get("<UNK>", 1)
        return [self.stoi.get(t, unk) for w in text.split() for t in self.word(w)]

    def decode(self, ids):
        toks = [self.itos.get(i, "<UNK>") for i in ids]
        return "".join(t for t in toks if t not in self.SPECIAL).replace("</w>", " ").strip()


def word_bpe_count(path, text):
    with open(path, encoding="utf-8") as fh:
        tok = WordBPE(json.load(fh))
    ids = tok.encode(text)
    return len(ids), tok.decode(ids)


def tiktoken_count(encoding, text):
    import tiktoken  # optional dependency
    enc = tiktoken.get_encoding(encoding)
    ids = enc.encode(text, disallowed_special=())
    return len(ids), enc.decode(ids)


def row(name, backend, si_text, si_n, si_decoded, en_n=None):
    s = text_stats(si_text)
    out = {
        "name": name, "backend": backend, "tokens": si_n,
        "per_word": si_n / s["words"], "chars_per_token": s["chars"] / si_n,
        "round_trip": None, "zwj_kept": None, "ratio": None, "en_tokens": en_n,
    }
    if si_decoded is not None:
        out["round_trip"] = si_decoded == si_text
        out["zwj_kept"] = si_decoded.count(ZWJ) == s["zwj"]
    if en_n:
        out["ratio"] = si_n / en_n
    return out


def yes_no(v):
    return "not tested" if v is None else ("yes" if v else "**no**")


def table(rows, stats, have_english):
    lines = [
        f"Sample: {stats['words']:,} words, {stats['chars']:,} characters "
        f"({stats['sinhala_chars']:,} Sinhala letters and signs, {stats['zwj']:,} ZWJ). "
        "Sentences joined with one space; no BOS or special tokens; words split on whitespace.",
        "",
        "| Tokenizer | Backend | Tokens | Tokens per word | Characters per token"
        + (" | English tokens | Sinhala ÷ English tokens" if have_english else "")
        + " | Exact round trip | ZWJ kept |",
        "|---|---|---|---|---" + ("|---|---" if have_english else "") + "|---|---|",
    ]
    for r in rows:
        ratio = (f" | {r['en_tokens']:,} | {r['ratio']:.2f}×" if r["ratio"] else " | n/a | n/a") if have_english else ""
        lines.append(
            f"| {r['name']} | {r['backend']} | {r['tokens']:,} | {r['per_word']:.2f} | "
            f"{r['chars_per_token']:.2f}{ratio} | {yes_no(r['round_trip'])} | {yes_no(r['zwj_kept'])} |"
        )
    return "\n".join(lines)


def read_as_prose(path):
    with open(path, encoding="utf-8") as fh:
        lines = [l.strip() for l in fh if l.strip()]
    text = " ".join(lines)
    if unicodedata.normalize("NFC", text) != text:
        sys.exit(f"{path} is not NFC")
    return text, len(lines)


def cmd_measure(args):
    si_text, si_lines = read_as_prose(args.sample)
    en_text = None
    if args.english:
        en_text, en_lines = read_as_prose(args.english)
        if en_lines != si_lines:
            sys.exit(f"--english has {en_lines} lines, the sample {si_lines}")
    rows = []
    for spec in args.gguf or []:
        name, _, path = spec.partition("=")
        n, dec = gguf_count(args.llama_bin, path, si_text)
        en = gguf_count(args.llama_bin, path, en_text)[0] if en_text else None
        rows.append(row(name, "GGUF vocabulary", si_text, n, dec, en))
    for spec in args.hf or []:
        name, _, path = spec.partition("=")
        n, dec = hf_count(path, si_text)
        en = hf_count(path, en_text)[0] if en_text else None
        rows.append(row(name, "tokenizer.json", si_text, n, dec, en))
    for spec in args.tiktoken or []:
        name, _, enc = spec.partition("=")
        n, dec = tiktoken_count(enc, si_text)
        en = tiktoken_count(enc, en_text)[0] if en_text else None
        rows.append(row(name, f"tiktoken {enc}", si_text, n, dec, en))
    for spec in args.word_bpe or []:
        name, _, path = spec.partition("=")
        n, dec = word_bpe_count(path, si_text)
        en = word_bpe_count(path, en_text)[0] if en_text else None
        rows.append(row(name, "word BPE (own copy)", si_text, n, dec, en))
    if not rows:
        sys.exit("name at least one tokenizer (--gguf, --hf, --tiktoken or --word-bpe)")
    print(table(rows, text_stats(si_text), bool(en_text)))


# ---------- self-test ----------

def self_test():
    # sampling is fixed by the seed and keeps file order
    lines = [f"s{i}" for i in range(100)]
    a, b = draw_sample(lines, 10, 7), draw_sample(lines, 10, 7)
    assert a == b and len(set(a)) == 10 and a == sorted(a, key=lambda x: int(x[1:]))
    assert draw_sample(lines, 10, 8) != a
    # stats count words, Sinhala signs and joiners
    s = text_stats("ශ්‍රී ලංකාව is")
    assert s["words"] == 3 and s["zwj"] == 1 and s["sinhala_chars"] == 9, s
    # a row: per word, per character, round trip and ZWJ
    text = "ශ්‍රී ලංකාව"
    r = row("t", "x", text, 6, text, en_n=3)
    assert r["per_word"] == 3 and abs(r["chars_per_token"] - len(text) / 6) < 1e-9
    assert r["round_trip"] and r["zwj_kept"] and r["ratio"] == 2
    r = row("t", "x", text, 6, text.replace(ZWJ, ""))
    assert r["round_trip"] is False and r["zwj_kept"] is False and r["ratio"] is None
    r = row("t", "x", text, 6, None)
    assert r["round_trip"] is None and "not tested" in table([r], text_stats(text), False)
    assert "**no**" in table([row("t", "x", text, 6, "x")], text_stats(text), False)
    # parallel files pair by id, whatever their order
    si, en = align([{"id": 2, "text": "b"}, {"id": 1, "text": "a"}],
                   [{"id": 1, "text": "A"}, {"id": 2, "text": "B"}])
    assert si == ["a", "b"] and en == ["A", "B"]
    # word-level BPE: lowest priority first, unknown symbols become <UNK>
    v = ["<PAD>", "<UNK>", "<BOS>", "<EOS>", "a", "b", "</w>", "ab", "b</w>", "ab</w>"]
    tok = WordBPE({"stoi": {t: i for i, t in enumerate(v)}, "itos": {str(i): t for i, t in enumerate(v)},
                   "merges": {"a|||b": "ab", "b|||</w>": "b</w>", "ab|||</w>": "ab</w>"},
                   "merge_priority": {"a|||b": 1, "b|||</w>": 0, "ab|||</w>": 2}})
    assert tok.word("ab") == ["a", "b</w>"]          # b</w> (0) is merged before ab (1)
    assert tok.word("aab") == ["a", "a", "b</w>"]
    assert tok.encode("ab  ax") == [4, 8, 4, 1, 6]   # "x" is unknown; "</w>" stays alone
    assert tok.decode(tok.encode("ab ab")) == "ab ab"
    assert tok.decode(tok.encode("ab ax")) != "ab ax"  # the unknown symbol is lost
    print("self-test passed")


def main():
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample")
    s.add_argument("jsonl")
    s.add_argument("out", help="output path without extension")
    s.add_argument("--n", type=int, default=2000)
    s.add_argument("--seed", type=int, default=20261219)
    p = sub.add_parser("parallel")
    p.add_argument("sinhala_jsonl")
    p.add_argument("english_jsonl")
    p.add_argument("out", help="output path without extension")
    m = sub.add_parser("measure")
    m.add_argument("sample")
    m.add_argument("--english", help="the same content in English, line for line")
    m.add_argument("--gguf", action="append", metavar="NAME=PATH")
    m.add_argument("--hf", action="append", metavar="NAME=PATH")
    m.add_argument("--tiktoken", action="append", metavar="NAME=ENCODING")
    m.add_argument("--word-bpe", action="append", metavar="NAME=PATH")
    m.add_argument("--llama-bin", default="/opt/llama.cpp/bin")
    args = ap.parse_args()
    {"sample": cmd_sample, "parallel": cmd_parallel, "measure": cmd_measure}[args.cmd](args)


if __name__ == "__main__":
    main()
