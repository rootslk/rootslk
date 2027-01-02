"""Render RootSLK's public-visible GitHub profile dashboard without credentials."""
from __future__ import annotations

import collections
import datetime as dt
import html
import json
import re
import sys
import urllib.request
import urllib.error
import urllib.parse
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "profile" / "generated"
USER = "rootslk"
MAX_BYTES = 4_000_000


def source_kind(url):
    if url == f"https://api.github.com/users/{USER}":
        return "application/json"
    if re.fullmatch(r"https://api\.github\.com/users/rootslk/repos\?per_page=100&page=(?:[1-9]|10)&type=owner", url):
        return "application/json"
    if url == f"https://github.com/{USER}?tab=achievements":
        return "text/html"
    if url == "https://rootslk.github.io/rss.xml":
        return "xml"
    raise ValueError("Unexpected source")


class DenyRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Unexpected redirect; source not contacted")


def fetch(url):
    # Public endpoints only: no authorization, cookies, proxy environment, redirects.
    kind = source_kind(url)
    accept = "application/rss+xml, application/xml, text/xml" if kind == "xml" else kind
    req = urllib.request.Request(url, headers={"User-Agent": "RootSLK-profile-refresh", "Accept": accept, "Accept-Language": "en-US"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), DenyRedirect())
    with opener.open(req, timeout=25) as response:
        if response.geturl() != url or response.status != 200:
            raise ValueError("Unexpected response")
        mime = response.headers.get_content_type()
        if (kind == "xml" and mime not in ("application/rss+xml", "application/xml", "text/xml")) or (kind != "xml" and mime != kind):
            raise ValueError("Unexpected response content type")
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Source exceeds size cap")
    return data.decode("utf-8", errors="strict")


def safe_label(value, max_len=120):
    if not isinstance(value, str) or not value.strip() or len(value) > max_len:
        raise ValueError("Invalid label")
    if any(ord(c) < 32 or 0x7f <= ord(c) <= 0x9f or 0xd800 <= ord(c) <= 0xdfff or ord(c) in (0xfffe, 0xffff) for c in value):
        raise ValueError("Invalid label characters")
    return value.strip()


def integer(value):
    if type(value) is not int or not 0 <= value <= 100_000_000:
        raise ValueError("Invalid nonnegative count")
    return value


def collect(today):
    user = json.loads(fetch(f"https://api.github.com/users/{USER}"))
    if user.get("login", "").lower() != USER:
        raise ValueError("User mismatch")
    repos = []
    for page in range(1, 11):
        batch = json.loads(fetch(f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}&type=owner"))
        if not isinstance(batch, list) or len(batch) > 100:
            raise ValueError("Bad repository list")
        repos.extend(batch)
        if len(batch) < 100:
            break
    else:
        raise ValueError("Repository pagination exceeds cap")
    seen, langs = set(), collections.Counter()
    stars = 0
    for repo in repos:
        if repo.get("private") is not False or repo.get("owner", {}).get("login", "").lower() != USER:
            raise ValueError("Nonpublic or unrelated repository")
        rid = repo["id"]
        if type(rid) is not int or rid <= 0:
            raise ValueError("Invalid repository id")
        if rid in seen:
            raise ValueError("Duplicate repository")
        seen.add(rid)
        stars += integer(repo["stargazers_count"])
        if repo.get("fork") is False and isinstance(repo.get("language"), str) and repo["language"]:
            langs[safe_label(repo["language"], 64)] += 1
    if integer(user["public_repos"]) != len(repos):
        raise ValueError("Repository count changed during fetch; retry later")
    awards = achievements(fetch(f"https://github.com/{USER}?tab=achievements"))
    posts = blog_posts(fetch("https://rootslk.github.io/rss.xml"))
    return integer(user["followers"]), len(repos), stars, langs, today, awards, posts


class AchievementParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.identity = False
        self.route = False
        self.slug = None
        self.awards = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and a.get("name") == "octolytics-dimension-user_login":
            self.identity = a.get("content") == USER
        if tag == "meta" and a.get("name") == "route-controller":
            self.route = a.get("content") == "profiles_achievements"
        if tag == "a":
            match = re.fullmatch(r"/rootslk\?achievement=([a-z0-9-]{1,64})&tab=achievements", a.get("href", ""))
            self.slug = match[1] if match else None
        if tag == "img" and self.slug and a.get("alt", "").startswith("Achievement: "):
            label = safe_label(a["alt"].removeprefix("Achievement: "), 64)
            if self.slug in self.awards and self.awards[self.slug] != label:
                raise ValueError("Conflicting public achievement labels")
            self.awards[self.slug] = label

    def handle_endtag(self, tag):
        if tag == "a":
            self.slug = None


def achievements(source):
    p = AchievementParser()
    p.feed(source)
    p.close()
    if not p.identity or not p.route or len(p.awards) > 40:
        raise ValueError("Unknown achievement page")
    return tuple(label for slug, label in sorted(p.awards.items()))


def blog_posts(source):
    if re.search(r"<!\s*(?:DOCTYPE|ENTITY)", source, re.I):
        raise ValueError("Unsafe feed declaration")
    root = ET.fromstring(source)
    channel = root.find("channel")
    if root.tag != "rss" or channel is None or channel.findtext("link") != "https://rootslk.github.io/":
        raise ValueError("Unknown public blog feed")
    items = channel.findall("item")
    if len(items) > 100:
        raise ValueError("Too many public blog entries")
    titles = []
    for item in items[:3]:
        link = item.findtext("link", "")
        parsed = urllib.parse.urlsplit(link)
        if (parsed.scheme, parsed.netloc) != ("https", "rootslk.github.io") or not parsed.path.startswith("/"):
            raise ValueError("Unexpected published article link")
        titles.append(safe_label(item.findtext("title"), 180))
    return tuple(titles)


def escape(s):
    return html.escape(safe_label(str(s), 500), quote=True)


def render(data, dark=False):
    followers, repos, stars, langs, today, awards, posts = data
    bg, border, fg, sub = ("#101b2e", "#334966", "#eaf4ff", "#b6cbdc") if dark else ("#f8fcff", "#d2e5ec", "#224870", "#416577")
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="820" height="326" viewBox="0 0 820 326" role="img" aria-labelledby="title desc">',
             '<title id="title">RootSLK public GitHub overview</title>',
             f'<desc id="desc">{repos} public repos, {followers} followers, {stars} stars on owned public repositories; {len(awards)} visible achievements.</desc>',
             f'<rect x="1" y="1" width="818" height="324" rx="16" fill="{bg}" stroke="{border}"/>',
             f'<g font-family="system-ui, sans-serif" fill="{fg}">']
    def text(x, y, label, size=14, color=None, weight="400"):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color or fg}" font-weight="{weight}">{escape(label)}</text>')
    text(24, 32, "Public GitHub overview | RootSLK", 20, weight="700")
    text(24, 53, f"Fetched {today.isoformat()} UTC | public repositories only", 12, sub)
    for x, label, value in zip((24, 290, 556), ("Public repositories", "Followers", "Stars (owned public repos)"), (repos, followers, stars)):
        text(x, 82, label, 12, sub)
        text(x, 111, value, 23, weight="700")
    text(24, 141, "Primary languages of owned, non-fork public repositories", 13, weight="700")
    lang = sorted(langs.items(), key=lambda item: (-item[1], item[0]))[:6]
    label = "  ·  ".join(f"{name[:25]} {count}" for name, count in lang) or "No language data"
    text(24, 163, label[:112], 12, sub)
    text(24, 187, "Visible GitHub achievements", 13, weight="700")
    text(24, 207, " | ".join(awards)[:112] or "No public achievements displayed", 12, sub)
    text(24, 231, "Latest published engineering notes", 13, weight="700")
    if posts:
        for index, title in enumerate(posts):
            short = title if len(title) <= 100 else title[:97] + "..."
            text(24, 251 + index * 16, short, 12, sub)
    else:
        text(24, 251, "No articles published in the public RSS feed yet", 12, sub)
    text(24, 309, "Sources: GitHub public profile/repo API + public RootSLK RSS. No private repo details.", 11, sub)
    parts.extend(["</g>", "</svg>"])
    return ("\n".join(parts) + "\n").encode()


def main():
    today = dt.datetime.now(dt.timezone.utc).date()
    data = collect(today)
    outputs = {"dashboard-light.svg": render(data), "dashboard-dark.svg": render(data, True)}
    for content in outputs.values():
        ET.fromstring(content)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, content in outputs.items():
        tmp = OUTPUT / (name + ".tmp")
        tmp.write_bytes(content)
        tmp.replace(OUTPUT / name)
    print(f"Validated public repository metrics; generated {len(outputs)} SVGs.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Profile refresh failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise SystemExit(1)
