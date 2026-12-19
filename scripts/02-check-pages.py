#!/usr/bin/env python3
"""Landscape report: does each figure and quote of a claim appear on the page it cites?

Step 2 of the page check described in Section 2 of the paper.

What it reads
    The claims CSV made by 01-extract-claims.py (--claims), and the public web pages the claims cite.

What it writes
    * --out (default: the claims file itself): the same CSV with the script columns filled in: status, matched, unmatched,
      pages, notes, checked_on. The two columns for a person (person_status, person_note) are kept as they were.
    * --cache DIR: one small JSON record per page (address, final address, HTTP status, content type, size, SHA-256, time)
      and the page body when it was readable text. Untrusted data: nothing here is ever run, and the folder stays out of git.

What a match means (read this before trusting a green row)
    A number of fewer than 4 digits (97.0, 3.6) is marked [short] when matched: on a long page it can be present by coincidence.
    Pages cited elsewhere in the same paragraph are tried only for numbers of 4 digits or more and for quotes.
    "matched" means the number or the quoted phrase is present in the text of the cited page. It does NOT mean the page says
    what the report says about it: the same number can be a different quantity. "not matched" means it was not found on the
    page as fetched, which is a reason to look (a wrong figure, a page that has changed, a number written another way such as
    95.5 for 0.955, or a page built by scripts that this script cannot read). A person checks the headline figures.

Rules for the fetching (politeness)
    One request per page, never repeated while the cache holds it. At least --delay seconds between two requests to the same
    host (default 3, which is arXiv's published limit). The host's robots.txt is read first and obeyed. A generic client name
    that says nothing about who runs it. Pages of 4 MB or more are cut. PDFs are not fetched. Nothing is sent but the address.
    A cited arXiv abstract page (arxiv.org/abs/ID) is read together with the paper's full-text page (arxiv.org/html/ID),
    because an abstract page holds few of the numbers a claim quotes.
    Fetching needs --owner-approved (the owner approved the page checks on 2026-12-19); --offline re-evaluates from the cache only.

Status of a claim row
    matched by script   every number and quote of the row was found on at least one of its cited pages
    matched elsewhere in paragraph   all were found, but some only on a page cited elsewhere in the same paragraph (the report
                        often cites a sentence one sentence later); a person should confirm it is the right source
    partly matched      some were
    not matched         none was, and at least one cited page was read
    unchecked: no page read    no cited page could be read (blocked, failed, PDF)
    no checkable number        the row has a link but no distinctive number or quote: a person decides
    no citation         the row has numbers or quotes but no link at all

How to run (from a working folder outside this checkout, because the page cache is untrusted data)
    python3 -I /path/to/sinhala-llm-landscape/scripts/02-check-pages.py --claims CLAIMS.csv --cache landscape/pages --dry-run
    python3 -I /path/to/sinhala-llm-landscape/scripts/02-check-pages.py --claims CLAIMS.csv --cache landscape/pages --owner-approved
    python3 -I 02-check-pages.py --selftest
"""
import argparse
import csv
import hashlib
import heapq
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from datetime import datetime, timezone
from html.parser import HTMLParser

UA = "claims-check/0.1 (reads each cited public page once to check a quoted figure)"
MAX_BYTES = 4_000_000
SCALE = re.compile(r"([\d.,]+) (million|billion|thousand)")
SCALES = {"thousand": 1e3, "million": 1e6, "billion": 1e9}
TEXT_TYPES = ("text/", "application/json", "application/xml", "application/xhtml", "application/ld+json")


class _Text(HTMLParser):
    SKIP = {"script", "style", "noscript", "template", "svg"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        self.parts.append(" ")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def page_texts(body, content_type):
    """(visible text, whole source with entities decoded). For JSON and plain text they are the same."""
    raw = body.decode("utf-8", errors="replace")
    if "html" in content_type.lower() or raw.lstrip()[:15].lower().startswith(("<!doctype", "<html")):
        p = _Text()
        try:
            p.feed(raw)
        except Exception:                               # broken markup: fall back to the source only
            return html.unescape(raw), html.unescape(raw)
        return " ".join("".join(p.parts).split()), html.unescape(raw)
    return raw, raw


def norm_numbers(text):
    text = text.replace(" ", " ").replace(" ", " ").replace(" ", " ")
    return re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text)


def norm_phrase(text):
    t = text.lower()
    for a, b in (("“", '"'), ("”", '"'), ("‘", "'"), ("’", "'"), ("–", "-"), ("—", "-"),
                 (" ", " "), ("*", ""), ("`", "")):
        t = t.replace(a, b)
    return " ".join(t.split())


def num_regex(tok):
    """The number as a whole number on the page: not inside a longer number, trailing zeros allowed (96.4 matches 96.40)."""
    tok = tok.replace(",", "")
    if "." in tok:
        whole, frac = tok.split(".", 1)
        frac = frac.rstrip("0")
    else:
        whole, frac = tok, ""
    if frac:
        return re.compile(r"(?<!\d)(?<!\d\.)%s\.%s0*(?!\d)" % (re.escape(whole), re.escape(frac)))
    return re.compile(r"(?<!\d)(?<!\d\.)%s(?:\.0+)?(?!\.?\d)" % re.escape(whole))


class Page:
    def __init__(self, meta, text="", source=""):
        self.meta, self.readable = meta, bool(text or source)
        self.nt, self.ns = norm_numbers(text), norm_numbers(source)
        self.pt, self.ps = norm_phrase(text), norm_phrase(source)

    def _big(self, which):
        text = self.nt if which == "text" else self.ns
        return [float(t) for t in re.findall(r"(?<![\d.])\d{4,}(?:\.\d+)?(?![\d])", text)]

    def find(self, item):
        """'text', 'source' or None."""
        sm = SCALE.fullmatch(item)
        if sm:                                          # '512.5 million': the number itself, or an exact figure that rounds to it
            value = sm.group(1).replace(",", "")
            decimals = len(value.split(".")[1]) if "." in value else 0
            for which in ("text", "source"):
                if num_regex(value).search(self.nt if which == "text" else self.ns):
                    return which
                if any(abs(round(n / SCALES[sm.group(2)], decimals) - float(value)) < 1e-9 for n in self._big(which)):
                    return which
            return None
        if item.startswith("“"):
            phrase = norm_phrase(item.strip("“”"))
            if phrase in self.pt:
                return "text"
            return "source" if phrase in self.ps else None
        rx = num_regex(item)
        if rx.search(self.nt):
            return "text"
        return "source" if rx.search(self.ns) else None


def page_status_text(meta):
    if meta.get("skipped"):
        return "skipped(%s)" % meta["skipped"]
    if meta.get("error"):
        return "error(%s)" % meta["error"][:40]
    return str(meta.get("http"))


def aliases(url):
    """Other pages of the same thing that hold more of its text: the full-text page of an arXiv abstract."""
    m = re.fullmatch(r"https://arxiv\.org/abs/(\d{4}\.\d{4,5})(v\d+)?", url)
    return ["https://arxiv.org/html/" + m.group(1) + (m.group(2) or "")] if m else []


def strong(item):
    """A quote, or a number of at least 4 digits: unlikely to be on a page by coincidence."""
    if item.startswith("\u201c"):
        return True
    return len(re.sub(r"\D", "", item.split(" ")[0])) >= 4


def evaluate(rows, pages, today):
    """Fill the script columns of every row. pages: url -> Page (or None when it was never asked for)."""
    for r in rows:
        urls = r["urls"].split()
        para = [u for u in r.get("para_urls", "").split() if u not in urls]
        items = [i for i in r["items"].split(" | ") if i]
        got = []                                        # (label, url, page) of the row's own cited pages and their aliases
        for i, u in enumerate(urls, 1):
            got.append((str(i), u, pages.get(u)))
            got += [("%d/html" % i, a, pages.get(a)) for a in aliases(u) if pages.get(a) is not None]
        own = [(n, p) for n, u, p in got if p is not None and p.readable]
        other = []
        for u in para:
            for x in [u] + aliases(u):
                p = pages.get(x)
                if p is not None and p.readable:
                    other.append(("para:" + urllib.parse.urlsplit(x).netloc + urllib.parse.urlsplit(x).path[:40], p))
        matched, unmatched, notes = [], [], []
        for item in items:
            hit = None
            for n, p in own + (other if strong(item) else []):
                how = p.find(item)
                if how:
                    hit = "%s@%s%s%s" % (item, n, "" if strong(item) else " [short]", "" if how == "text" else " (page source only)")
                    break
            (matched if hit else unmatched).append(hit or item)
        elsewhere = any("@para:" in m for m in matched)
        if not urls and not para:
            status = "no citation" if items else ""
        elif not items:
            status = "no checkable number"
        elif not own and not other:
            status = "unchecked: no page read"
        elif not unmatched:
            status = "matched elsewhere in paragraph" if elsewhere else "matched by script"
        elif matched:
            status = "partly matched"
        else:
            status = "not matched"
        if r.get("inherited") == "yes" and urls:
            notes.append("citation inherited from the sentence or paragraph before")
        if not urls and para and items:
            notes.append("the row has no link of its own; pages are those cited elsewhere in the paragraph")
        if any("[short]" in m for m in matched):
            notes.append("short numbers can match by coincidence")
        if any("page source only" in m for m in matched):
            notes.append("some found only in the page source, not its visible text")
        r["status"] = status
        r["matched"] = " | ".join(matched)
        r["unmatched"] = " | ".join(unmatched)
        r["pages"] = " ".join("%s:%s" % (n, page_status_text(p.meta) if p else "not asked") for n, u, p in got)
        r["notes"] = "; ".join(notes)
        r["checked_on"] = today
    return rows


def cache_paths(cache, url):
    key = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]
    return os.path.join(cache, key + ".json"), os.path.join(cache, key + ".body")


def load_cached(cache, url):
    jp, bp = cache_paths(cache, url)
    if not os.path.exists(jp):
        return None
    meta = json.load(open(jp, encoding="utf-8"))
    if os.path.exists(bp):
        text, source = page_texts(open(bp, "rb").read(), meta.get("content_type", ""))
        return Page(meta, text, source)
    return Page(meta)


def save_cached(cache, url, meta, body):
    jp, bp = cache_paths(cache, url)
    if body is not None:
        with open(bp, "wb") as f:
            f.write(body)
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1, sort_keys=True)


def robots_ok(url, robots):
    parts = urllib.parse.urlsplit(url)
    host = parts.scheme + "://" + parts.netloc
    if host not in robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            req = urllib.request.Request(host + "/robots.txt", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=15) as resp:
                rp.parse(resp.read(300_000).decode("utf-8", errors="replace").splitlines())
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                rp.disallow_all = True
            else:
                rp.allow_all = True
        except Exception:
            rp.allow_all = True                         # could not read it: no rule to obey
        robots[host] = rp
    return robots[host].can_fetch(UA, url)


def fetch(url):
    """(meta, body or None). Never raises."""
    meta = {"url": url, "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    if urllib.parse.urlsplit(url).path.lower().endswith(".pdf"):
        meta["skipped"] = "PDF"
        return meta, None
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/json,text/plain;q=0.9,*/*;q=0.5"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read(MAX_BYTES + 1)
            meta.update(http=resp.status, final_url=resp.geturl(), content_type=resp.headers.get("Content-Type", ""))
    except urllib.error.HTTPError as e:
        meta.update(http=e.code, final_url=url, content_type=(e.headers.get("Content-Type", "") if e.headers else ""))
        return meta, None
    except Exception as e:
        meta["error"] = "%s: %s" % (type(e).__name__, e)
        return meta, None
    meta["truncated"] = len(body) > MAX_BYTES
    body = body[:MAX_BYTES]
    meta["bytes"] = len(body)
    meta["sha256"] = hashlib.sha256(body).hexdigest()
    ctype = meta["content_type"].lower()
    if "pdf" in ctype:
        meta["skipped"] = "PDF"
        return meta, None
    if ctype and not ctype.startswith(TEXT_TYPES):
        meta["skipped"] = "not text: " + ctype.split(";")[0]
        return meta, None
    return meta, body


def fetch_all(urls, cache, delay, log, fetcher=fetch, allowed=robots_ok, sleep=time.sleep, clock=time.monotonic):
    """Fetch every url not in the cache, interleaving hosts so that one host is never asked twice within `delay` seconds."""
    os.makedirs(cache, exist_ok=True)
    queues = {}
    for u in urls:
        if not os.path.exists(cache_paths(cache, u)[0]):
            queues.setdefault(urllib.parse.urlsplit(u).netloc, []).append(u)
    heap = [(0.0, h) for h in sorted(queues)]
    heapq.heapify(heap)
    robots = {}
    start = clock()
    done = 0
    total = sum(len(q) for q in queues.values())
    while heap:
        due, host = heapq.heappop(heap)
        wait = due - (clock() - start)
        if wait > 0:
            sleep(wait)
        url = queues[host].pop(0)
        if not allowed(url, robots):
            meta, body = {"url": url, "skipped": "robots.txt", "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}, None
        else:
            meta, body = fetcher(url)
            if body is not None and meta.get("http") != 200:
                body = None
        save_cached(cache, url, meta, body)
        done += 1
        log("[%d/%d] %s -> %s%s" % (done, total, url[:110], page_status_text(meta), " %d bytes" % meta["bytes"] if meta.get("bytes") else ""))
        if queues[host]:
            heapq.heappush(heap, (clock() - start + delay, host))
    return done


def read_claims(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_claims(rows, path):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def summary(rows):
    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return counts


def selftest():
    import tempfile
    # numbers: boundaries and writing
    assert num_regex("97.0").search("score 97.0% best") and num_regex("97.0").search("score 97 best")
    assert not num_regex("97.0").search("score 197.05") and not num_regex("97.0").search("97.5")
    assert num_regex("96.4").search("96.40") and not num_regex("96.4").search("196.4") and not num_regex("96.4").search("96.45")
    assert num_regex("7044").search(norm_numbers("7,044 questions")) and not num_regex("7044").search("17044")
    assert num_regex("140").search("140+ languages") and not num_regex("140").search("1400") and not num_regex("140").search("140.5")
    assert num_regex("0.955").search("0.955") and not num_regex("0.955").search("95.5")
    # html: visible text vs source
    body = b"<html><head><script>var x=99.9;</script><style>.a{}</style></head><body><p>Score <b>97.0</b>%</p><div data-props='{&quot;n&quot;:73.86}'>x</div></body></html>"
    text, source = page_texts(body, "text/html")
    assert "97.0" in text and "99.9" not in text and "73.86" not in text and "73.86" in source, (text, source)
    assert page_texts(b'{"a": 1}', "application/json") == ('{"a": 1}', '{"a": 1}')
    page = Page({"http": 200}, text, source)
    assert page.find("97.0") == "text" and page.find("73.86") == "source" and page.find("5.55") is None
    assert norm_phrase("“Annotated  Bibliographies”") == '"annotated bibliographies"'
    p2 = Page({"http": 200}, "arXiv says they are little more than annotated bibliographies today", "")
    assert p2.find("“annotated bibliographies”") == "text" and p2.find("“annotated lists”") is None
    # figures with a scale word: rounding of the exact figure on the page
    big = Page({"http": 200}, "512,453,069 words in 1,185,323 documents, 880,289,097 tokens, 7.96e8 words", "")
    assert big.find("512.5 million") == "text" and big.find("1.19 million") == "text" and big.find("880 million") == "text"
    assert big.find("1.2 million") == "text" and big.find("512.4 million") is None and big.find("1.3 million") is None
    assert aliases("https://arxiv.org/abs/2407.21330") == ["https://arxiv.org/html/2407.21330"]
    assert aliases("https://arxiv.org/abs/2601.14958v3") == ["https://arxiv.org/html/2601.14958v3"] and aliases("https://x.org/abs/1") == []
    # evaluate: every status
    rows = [dict(id="C1", urls="u1", items="97.0 | 12.5", inherited="yes"),
            dict(id="C2", urls="u1", items="97.0", inherited=""),
            dict(id="C3", urls="u1", items="55.5", inherited=""),
            dict(id="C4", urls="u1 u2", items="73.86", inherited=""),
            dict(id="C5", urls="u3", items="97.0", inherited=""),
            dict(id="C6", urls="u1", items="", inherited=""),
            dict(id="C7", urls="", items="97.0", inherited=""),
            dict(id="C8", urls="u4", items="97.0", inherited="")]
    for r in rows:
        r.update(status="", matched="", unmatched="", pages="", notes="", checked_on="")
    rows += [dict(id="C9", urls="", para_urls="u1", items="73.86", inherited=""),                       # row without a link: paragraph pages
             dict(id="C10", urls="u4", para_urls="u1", items="73.86 | 12.5", inherited=""),             # own page unreadable, paragraph page used
             dict(id="C11", urls="https://arxiv.org/abs/2407.21330", para_urls="", items="97.0 | 77.7", inherited=""),
             dict(id="C12", urls="u4", para_urls="u5", items="97.0", inherited="")]
    for r in rows[8:]:
        r.update(status="", matched="", unmatched="", pages="", notes="", checked_on="")
    pages = {"u1": page, "u2": None, "u3": Page({"skipped": "PDF"}), "u4": Page({"http": 403}),
             "https://arxiv.org/abs/2407.21330": Page({"http": 200}, "abstract 77.7 only", ""),
             "https://arxiv.org/html/2407.21330": Page({"http": 200}, "full text with 97.0 inside", "")}
    evaluate(rows, pages, "2026-12-19")
    got = {r["id"]: r["status"] for r in rows}
    assert got == {"C1": "partly matched", "C2": "matched by script", "C3": "not matched", "C4": "matched by script",
                   "C5": "unchecked: no page read", "C6": "no checkable number", "C7": "no citation",
                   "C8": "unchecked: no page read", "C9": "matched elsewhere in paragraph",
                   "C10": "partly matched", "C11": "matched by script", "C12": "unchecked: no page read"}, got
    assert rows[8]["matched"].startswith("73.86@para:") and "no link of its own" in rows[8]["notes"], rows[8]
    assert rows[10]["matched"] == "97.0@1/html [short] | 77.7@1 [short]" and rows[10]["pages"] == "1:200 1/html:200", rows[10]
    assert rows[0]["unmatched"] == "12.5" and rows[0]["matched"] == "97.0@1 [short]" and "inherited" in rows[0]["notes"]
    assert "page source only" in rows[3]["matched"] and rows[3]["pages"] == "1:200 2:not asked", rows[3]
    assert rows[4]["pages"] == "1:skipped(PDF)"
    # fetching: interleaving, spacing, cache, robots, no repeat; with a fake clock and a fake fetcher
    with tempfile.TemporaryDirectory() as d:
        now = [0.0]
        waited, asked = [], []

        def sleep(s):
            waited.append(s)
            now[0] += s

        def fake_fetch(url):
            asked.append((round(now[0], 1), url))
            return {"url": url, "http": 200, "content_type": "text/html", "bytes": 5, "fetched_at": "t"}, b"97.0 x"

        def allowed(url, robots):
            return "private" not in url

        urls = ["https://a.org/1", "https://a.org/2", "https://b.org/1", "https://a.org/3", "https://c.org/private"]
        n = fetch_all(urls, d, 3.0, lambda s: None, fake_fetch, allowed, sleep, lambda: now[0])
        assert n == 5 and len(asked) == 4, asked              # the private one was not asked
        times = {}
        for t, u in asked:
            times.setdefault(u.split("/")[2], []).append(t)
        assert all(b - a >= 3.0 for ts in times.values() for a, b in zip(ts, ts[1:])), times
        assert max(t for t, _ in asked) <= 6.0, asked        # hosts were interleaved, so it did not take 3 x 3 x 2 seconds
        again = fetch_all(urls, d, 3.0, lambda s: None, fake_fetch, allowed, sleep, lambda: now[0])
        assert again == 0 and len(asked) == 4                # all in the cache now, including the refused one
        assert load_cached(d, "https://a.org/1").find("97.0") == "text"
        assert load_cached(d, "https://c.org/private").meta["skipped"] == "robots.txt"
    print("self-test passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--claims")
    ap.add_argument("--out")
    ap.add_argument("--cache")
    ap.add_argument("--delay", type=float, default=3.0)
    ap.add_argument("--limit", type=int, help="only the first N pages (a trial)")
    ap.add_argument("--dry-run", action="store_true", help="list the pages and hosts, fetch nothing")
    ap.add_argument("--offline", action="store_true", help="evaluate from the cache only; fetch nothing")
    ap.add_argument("--owner-approved", action="store_true", help="the owner approved fetching the cited pages")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return
    if not a.claims or not a.cache:
        ap.error("--claims and --cache are required")
    rows = read_claims(a.claims)
    urls = []
    for r in rows:
        for u in r["urls"].split() + r.get("para_urls", "").split():
            for x in [u] + aliases(u):
                if x not in urls:
                    urls.append(x)
    if a.limit:
        urls = urls[:a.limit]
    hosts = {}
    for u in urls:
        hosts.setdefault(urllib.parse.urlsplit(u).netloc, []).append(u)
    todo = [u for u in urls if not os.path.exists(cache_paths(a.cache, u)[0])]
    print("%d claims; %d pages cited; %d not in the cache yet; %d hosts; busiest: %s"
          % (len(rows), len(urls), len(todo), len(hosts),
             ", ".join("%s %d" % (h, len(v)) for h, v in sorted(hosts.items(), key=lambda x: -len(x[1]))[:5])))
    print("at %.0f s between requests to one host, the fetching takes at least %.0f s" % (a.delay, a.delay * max([len([u for u in todo if urllib.parse.urlsplit(u).netloc == h]) for h in hosts] or [0])))
    if a.dry_run:
        return
    if not a.offline:
        if not a.owner_approved:
            sys.exit("refusing to fetch without --owner-approved (or use --offline, or --dry-run)")
        fetch_all(urls, a.cache, a.delay, lambda s: print(s, flush=True))
    pages = {u: load_cached(a.cache, u) for u in urls}
    evaluate(rows, pages, datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    write_claims(rows, a.out or a.claims)
    print("statuses:", json.dumps(summary(rows), indent=1))
    print("wrote", a.out or a.claims)


if __name__ == "__main__":
    sys.exit(main())
