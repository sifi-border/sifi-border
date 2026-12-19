"""README.md の POSTS の区間を、ブログと Zenn の最新記事で書き換える。標準ライブラリのみ。"""
import html
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

FEEDS = os.environ.get(
    "FEEDS", "https://blog.sifi-border.net/rss.xml https://zenn.dev/sifi_border/feed").split()
MAX_POSTS = 5
JST = timezone(timedelta(hours=9))
README = Path(__file__).resolve().parent.parent / "README.md"
BLOCK = re.compile(r"(<!-- POSTS:START -->\n).*?(<!-- POSTS:END -->)", re.S)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "sifi-border-readme"})
    with urllib.request.urlopen(req, timeout=30) as res:
        return ET.fromstring(res.read())


def md(text):
    """記号が Markdown や HTML として解釈されないようにする。"""
    return re.sub(r"([\\`*_\[\]~|])", r"\\\1", html.escape(" ".join(text.split()), quote=False))


def main():
    posts = []
    for url in FEEDS:
        items = list(fetch(url).iter("item"))
        if not items:
            sys.exit(f"{url} に記事がないので、README は変更しない")
        posts += [(parsedate_to_datetime(i.findtext("pubDate")).astimezone(JST),
                   i.findtext("title"), i.findtext("link")) for i in items]
    today = datetime.now(JST).date()
    posts = sorted((p for p in posts if p[0].date() <= today), key=lambda p: p[0], reverse=True)
    rows = "<br>\n".join(f"<samp>{d:%Y-%m-%d}</samp>&emsp;[{md(t)}]({u})" for d, t, u in posts[:MAX_POSTS])
    text, n = BLOCK.subn(lambda m: f"{m[1]}\n{rows}\n\n{m[2]}", README.read_text(encoding="utf-8"))
    if n != 1:
        sys.exit("README に POSTS:START / POSTS:END の組がちょうど1つ必要")
    README.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
