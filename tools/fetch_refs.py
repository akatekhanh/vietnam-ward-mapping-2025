#!/usr/bin/env python3
"""
Download the resolutions listed in refs/index.tsv and save their text as
Markdown in refs/. The texts are published in full by Đại biểu Nhân dân, the
National Assembly's newspaper (daibieunhandan.vn). Legal documents are not
protected by copyright in Vietnam (Luật Sở hữu trí tuệ, Điều 15), so the texts
are kept here as reference copies; the official text is the one in Công báo.

index.tsv columns: file, number, url. A file that already exists is skipped.
Usage: python3 tools/fetch_refs.py
"""

import csv
import datetime
import html
import re
import time
import unicodedata
import urllib.request
from pathlib import Path

REFS = Path(__file__).resolve().parent.parent / "refs"
USER_AGENT = "Mozilla/5.0 (compatible; vietnam-ward-mapping-2025 reference fetcher)"


def page_text(raw):
    """(title, body text) of a daibieunhandan.vn article page."""
    title = re.search(r"<h1[^>]*>(.*?)</h1>", raw, re.S).group(1)
    title = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", title))).strip()
    sapo = raw.index("sc-longform-header-sapo")
    start = raw.index("</p>", sapo) + 4               # the lead paragraph is the paper's, not the text
    body = raw[start:raw.rindex("<", start, raw.index("c-share-detail", start))]
    body = re.sub(r"(?is)<(script|style)\b.*?</\1>", "", body)
    body = re.sub(r"(?i)<br\s*/?>|</p>|</h\d>|</tr>|</li>|</div>", "\n", body)
    body = re.sub(r"(?i)</td>", " | ", body)
    body = html.unescape(re.sub(r"<[^>]+>", "", body))
    lines = (re.sub(r"\s+", " ", x).strip(" |") for x in body.split("\n"))
    return title, "\n\n".join(x for x in lines if x)


def main():
    with open(REFS / "index.tsv", encoding="utf-8", newline="") as f:
        index = list(csv.DictReader(f, delimiter="\t"))
    today = datetime.date.today().isoformat()
    for row in index:
        path = REFS / row["file"]
        if path.exists():
            continue
        req = urllib.request.Request(row["url"], headers={"User-Agent": USER_AGENT})
        raw = unicodedata.normalize("NFC", urllib.request.urlopen(req, timeout=60).read().decode("utf-8"))
        title, text = page_text(raw)
        number = f"Số hiệu: {row['number']}\n" if row["number"] else ""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"# {title}\n\n{number}Nguồn: {row['url']}\nTải về: {today}\n\n---\n\n{text}\n",
                        encoding="utf-8")
        print(f"  {row['file']}")
        time.sleep(1)


if __name__ == "__main__":
    main()
