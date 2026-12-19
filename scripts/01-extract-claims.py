#!/usr/bin/env python3
"""Landscape report: list every checkable claim (a sentence or table row with figures or quotes) and its cited pages.

Step 1 of the page check described in Section 2 of the paper.

What it reads
    The report (markdown) given with --report. Nothing else. No network.

What it writes
    A CSV (--out), one row per sentence or table row that has a link, a distinctive number or a quoted phrase.
    Columns: id, section, kind (sentence or table row), inherited (yes when the row had no link of its own and uses the
    links of the sentence before it, or of the paragraph before a table), text, items, urls, para_urls (every page cited
    anywhere in the same paragraph, or for a table row the paragraph before the table too), report_marks, then the columns
    that 02-check-pages.py fills (status, matched, unmatched, pages, notes, checked_on) and two for a person
    (person_status, person_note), which this script leaves empty.

What counts as an item to check
    * A distinctive number: has a decimal point, or has three or more digits, and is not a year, and does not sit
      inside a model or product name (the character before it is not a letter, and not a hyphen after a letter).
      So 97.0, 3.324, 7,044 and 140 are items; 2026, 31, "GPT-5.5" and "Qwen3.5" are not.
    * A number followed by million, billion or thousand is kept with its word ("512.5 million"), so the checker can accept
      a page that gives the exact figure (512,453,069).
    * A quoted phrase of 12 or more characters in double quotes.
    The report's own marks, such as *(search summary only)*, are copied to report_marks so they are not lost.

Limits
    Sentence splitting is simple (a full stop, then space, then a capital letter or an opening bracket); an odd sentence
    can be merged with its neighbour. A claim with no distinctive number and no quote is not listed unless it has a link;
    most of those are judgments that only a person can check.

How to run (from a working folder outside this checkout, because the page cache is untrusted data)
    python3 -I /path/to/sinhala-llm-landscape/scripts/01-extract-claims.py \
        --report REPORT.md \
        --out CLAIMS.csv
    python3 -I 01-extract-claims.py --selftest
"""
import argparse
import csv
import re
import sys

COLUMNS = ["id", "section", "kind", "inherited", "text", "items", "urls", "para_urls", "report_marks",
           "status", "matched", "unmatched", "pages", "notes", "checked_on", "person_status", "person_note"]
LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
MARK = re.compile(r"\*\(([^)]*)\)\*")
QUOTE = re.compile(r"[\"“]([^\"“”]{12,200})[\"”]")
NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"“(\[*\d])")
SEP_ROW = re.compile(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")


def distinctive_numbers(text):
    """Numbers worth looking for on a page; see the header for the rule. Returns them as written, without commas."""
    found = []
    for m in NUMBER.finditer(text):
        tok = m.group(0).rstrip(",")
        start = m.start()
        before = text[start - 1] if start > 0 else " "
        before2 = text[start - 2] if start > 1 else " "
        if before.isalpha() or (before in "-/_" and before2.isalpha()):
            continue                                    # part of a name: Qwen3.5, GPT-5.5, Llama-3.1-8B, o200k
        plain = tok.replace(",", "")
        if "." not in plain and len(plain) < 3:
            continue                                    # a small whole number says too little
        scale = re.match(r"\s+(million|billion|thousand)\b", text[m.end():])
        if scale:
            plain += " " + scale.group(1)
        if re.fullmatch(r"(19|20)\d\d", plain):
            continue                                    # a year
        if plain not in found:
            found.append(plain)
    return found


def clean(text):
    return re.sub(r"\s+", " ", text.replace("**", "").replace(" ", " ")).strip()


def split_sentences(text):
    return [s for s in SENT_SPLIT.split(text) if s.strip()]


def make_row(cid, section, kind, text, links, inherited, para_links=()):
    plain = LINK.sub(lambda m: m.group(1), text)
    marks = MARK.findall(plain)
    plain = clean(MARK.sub("", plain))
    items = distinctive_numbers(plain) + ["“%s”" % q.strip() for q in QUOTE.findall(plain)]
    urls = []
    for u in links:
        u = u.split("#")[0]
        if u not in urls:
            urls.append(u)
    if not items and not urls:
        return None
    row = {c: "" for c in COLUMNS}
    para = []
    for u in list(para_links):
        u = u.split("#")[0]
        if u not in para and u not in urls:
            para.append(u)
    row.update(id=cid, section=section, kind=kind, inherited="yes" if inherited else "", text=plain,
               items=" | ".join(items), urls=" ".join(urls), para_urls=" ".join(para), report_marks=" | ".join(marks),
               status="unchecked")
    return row


def extract(markdown):
    rows, section = [], ""
    para_lines, table_lines = [], []
    last_para_links = []
    n = [0]

    def new_id():
        n[0] += 1
        return "C%03d" % n[0]

    def flush_para():
        nonlocal last_para_links
        if not para_lines:
            return
        text = " ".join(para_lines)
        para_lines.clear()
        prev_links = []
        para_links = []
        sentences = split_sentences(text)
        all_links = [m.group(2) for s in sentences for m in LINK.finditer(s)]
        for sent in sentences:
            links = [m.group(2) for m in LINK.finditer(sent)]
            inherited = False
            if not links and prev_links and (distinctive_numbers(LINK.sub(lambda m: m.group(1), sent)) or QUOTE.search(sent)):
                links, inherited = prev_links, True
            row = make_row(new_id(), section, "sentence", sent, links, inherited, all_links)
            if row:
                rows.append(row)
            else:
                n[0] -= 1
            own = [m.group(2) for m in LINK.finditer(sent)]
            if own:
                prev_links = own
                para_links += own
        last_para_links = para_links or last_para_links

    def flush_table():
        if not table_lines:
            return
        data = []
        for i, line in enumerate(table_lines):
            if SEP_ROW.match(line):
                continue
            data.append(line)
        # the first data row is the header
        for line in data[1:]:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            text = " ; ".join(cells)
            links = [m.group(2) for m in LINK.finditer(text)]
            inherited = False
            if not links:
                links, inherited = last_para_links, True
            row = make_row(new_id(), section, "table row", text, links, inherited, last_para_links)
            if row:
                rows.append(row)
            else:
                n[0] -= 1
        table_lines.clear()

    for line in markdown.splitlines():
        s = line.rstrip()
        if s.startswith("#"):
            flush_para()
            flush_table()
            section = s.lstrip("#").strip()
        elif not s.strip():
            flush_para()
            flush_table()
        elif s.lstrip().startswith("|"):
            flush_para()
            table_lines.append(s)
        else:
            flush_table()
            para_lines.append(s.strip())
    flush_para()
    flush_table()
    return rows


def write_csv(rows, path):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)


def selftest():
    md = (
        "# Title\n\n## Part one\n\n"
        "Accuracy is **97.0%** for Claude-Opus-4.6 and 92.7% for GPT-5.5 ([Bench](https://example.org/a)). "
        "Qwen3.5-4B scored 67.2 in 2026. A later sentence has 7,044 questions. No numbers here.\n\n"
        "The table follows ([Table source](https://example.org/b)).\n\n"
        "| Model | Score |\n|---|---|\n| Alpha | 12.5 |\n| Beta ([B](https://example.org/c)) | 0.955 |\n\n"
        "Arxiv calls it \"annotated bibliographies\" ([post](https://example.org/d#frag)) *(search summary only)*. "
        "Short \"quote\" is ignored (see [x](https://example.org/e)).\n"
    )
    rows = extract(md)
    by = {r["id"]: r for r in rows}
    assert len(rows) == 8, [(r["id"], r["text"][:30]) for r in rows]
    r1 = by["C001"]
    assert r1["items"] == "97.0 | 92.7" and r1["urls"] == "https://example.org/a", r1
    r2 = by["C002"]                                     # 67.2 with no link of its own inherits the one before
    assert r2["items"] == "67.2" and r2["inherited"] == "yes" and r2["urls"] == "https://example.org/a", r2
    r3 = by["C003"]
    assert r3["items"] == "7,044".replace(",", "") and r3["inherited"] == "yes", r3
    assert by["C004"]["items"] == "" and by["C004"]["urls"] == "https://example.org/b"
    r5 = by["C005"]                                     # table row without link inherits the paragraph before the table
    assert r5["kind"] == "table row" and r5["items"] == "12.5" and r5["inherited"] == "yes" and r5["urls"] == "https://example.org/b", r5
    r6 = by["C006"]
    assert r6["items"] == "0.955" and r6["urls"] == "https://example.org/c" and r6["inherited"] == "", r6
    r7 = by["C007"]
    assert r7["items"] == "“annotated bibliographies”" and r7["urls"] == "https://example.org/d", r7
    assert r7["report_marks"] == "search summary only", r7
    assert by["C008"]["items"] == "" and by["C008"]["urls"] == "https://example.org/e", by["C008"]
    assert r1["para_urls"] == "" and r2["para_urls"] == "", (r1, r2)
    fwd = extract("A figure of 12.5 appears here. The next sentence cites it ([P](https://example.org/p)).\n")
    assert fwd[0]["urls"] == "" and fwd[0]["para_urls"] == "https://example.org/p", fwd[0]
    assert distinctive_numbers("holds 512.5 million words and 3 million more and 1,185,323 docs") == ["512.5 million", "1185323"], distinctive_numbers("holds 512.5 million words and 3 million more and 1,185,323 docs")
    assert distinctive_numbers("GPT-5.5 and Llama-3.1-8B and o200k and Qwen3 in 2026 with 31 and 140 and 1,499,950 and 0.5") \
        == ["140", "1499950", "0.5"], distinctive_numbers("GPT-5.5 and Llama-3.1-8B and o200k and Qwen3 in 2026 with 31 and 140 and 1,499,950 and 0.5")
    print("self-test passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--report")
    ap.add_argument("--out")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return
    if not a.report or not a.out:
        ap.error("--report and --out are required")
    markdown = open(a.report, encoding="utf-8").read()
    rows = extract(markdown)
    write_csv(rows, a.out)
    n_links = len(LINK.findall(markdown))
    urls = {u for r in rows for u in r["urls"].split()}
    print("%d claims; %d with a distinctive number or quote; %d distinct cited URLs in the claims (%d links in the report)"
          % (len(rows), sum(1 for r in rows if r["items"]), len(urls), n_links))
    uncovered = {m.group(2).split("#")[0] for m in LINK.finditer(markdown)} - urls
    print("links in the report that no claim row carries: %d" % len(uncovered))
    print("wrote", a.out)


if __name__ == "__main__":
    sys.exit(main())
