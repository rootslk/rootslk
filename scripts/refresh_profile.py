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
    if url in (f"https://github.com/users/{USER}/contributions", f"https://github.com/{USER}?tab=achievements"):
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


def ordinal(day):
    suffix = "th" if 11 <= day % 100 <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")
    return f"{day}{suffix}"



def integer(value):
    if type(value) is not int or not 0 <= value <= 100_000_000:
        raise ValueError("Invalid nonnegative count")
    return value


class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.cells = {}
        self.tips = {}
        self.tip_id = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and "ContributionCalendar-day" in a.get("class", "").split() and "data-date" in a:
            if a["id"] in self.cells:
                raise ValueError("Duplicate cell")
            level = int(a["data-level"])
            if level not in range(5):
                raise ValueError("Bad contribution level")
            self.cells[a["id"]] = (dt.date.fromisoformat(a["data-date"]), level)
        if tag == "tool-tip" and a.get("for"):
            self.tip_id = a["for"]
            if self.tip_id in self.tips:
                raise ValueError("Duplicate tooltip")
            self.tips[self.tip_id] = ""

    def handle_data(self, data):
        if self.tip_id:
            self.tips[self.tip_id] += data

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.tip_id = None


def calendar(text, today):
    p = CalendarParser()
    p.feed(text)
    p.close()
    days = {}
    for key, (date, level) in p.cells.items():
        if date > today:
            continue
        if date in days:
            raise ValueError("Duplicate date")
        tip = p.tips.get(key, "").strip()
        m = re.fullmatch(r"(No|[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+) contributions? on (.+)\.", tip)
        if not m:
            raise ValueError("Missing or unknown calendar tooltip")
        expected_date = f"{date.strftime('%B')} {ordinal(date.day)}"
        if m[2] != expected_date:
            raise ValueError("Calendar tooltip date mismatch")
        count = 0 if m[1] == "No" else integer(int(m[1].replace(",", "")))
        if (count == 0) != (level == 0):
            raise ValueError("Calendar count/level mismatch")
        days[date] = (count, level)
    if not 365 <= len(days) <= 371:
        raise ValueError("Unexpected calendar length")
    first, last = min(days), max(days)
    if (last - first).days + 1 != len(days) or not 0 <= (today - last).days <= 2:
        raise ValueError("Calendar gaps or stale data")
    return dict(sorted(days.items()))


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
    days = calendar(fetch(f"https://github.com/users/{USER}/contributions"), today)
    awards = achievements(fetch(f"https://github.com/{USER}?tab=achievements"))
    posts = blog_posts(fetch("https://rootslk.github.io/rss.xml"))
    return integer(user["followers"]), len(repos), stars, langs, days, today, awards, posts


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


def streaks(days, today):
    longest = run = 0
    for count, _ in days.values():
        run = run + 1 if count else 0
        longest = max(longest, run)
    values = list(days.values())
    # A day still in progress does not break the current streak until tomorrow.
    if values and next(reversed(days)) == today and values[-1][0] == 0:
        values.pop()
    current = 0
    for count, _ in reversed(values):
        if count == 0:
            break
        current += 1
    return current, longest


def escape(s):
    return html.escape(safe_label(str(s), 500), quote=True)


def render(data, dark=False):
    followers, repos, stars, langs, days, today, awards, posts = data
    bg, border, fg, sub = ("#101b2e", "#334966", "#eaf4ff", "#b6cbdc") if dark else ("#f8fcff", "#d2e5ec", "#224870", "#416577")
    colors = ("#25354a", "#285f59", "#278c78", "#36b29c", "#86ddae") if dark else ("#e6eef3", "#c5ebdc", "#7bceb6", "#349f91", "#16796e")
    current, longest = streaks(days, today)
    total = sum(c for c, _ in days.values())
    first, last = next(iter(days)), next(reversed(days))
    sunday = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="820" height="477" viewBox="0 0 820 477" role="img" aria-labelledby="title desc">',
             '<title id="title">RootSLK GitHub activity</title>',
             f'<desc id="desc">{total} visible contributions, {repos} public repos, {followers} followers, {stars} stars; streak as of {last} is {current} days and longest streak {longest} days; {len(awards)} visible achievements.</desc>',
             '<style>@media (prefers-reduced-motion: reduce) { .trail { display:none } } .trail { stroke-dasharray:10 990; animation:trace 20s linear infinite } @keyframes trace { to { stroke-dashoffset:-1000 } }</style>',
             f'<rect x="1" y="1" width="818" height="475" rx="16" fill="{bg}" stroke="{border}"/>',
             f'<g font-family="system-ui, sans-serif" fill="{fg}">']
    def text(x, y, label, size=14, color=None, weight="400"):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color or fg}" font-weight="{weight}">{escape(label)}</text>')
    text(24, 32, "GitHub activity | RootSLK", 20, weight="700")
    text(24, 53, f"Calendar {first.isoformat()} to {last.isoformat()} | fetched {today.isoformat()} UTC", 12, sub)
    for x, label, value in zip((24, 154, 284, 414, 544, 674), ("Repositories", "Followers", "Stars (owned)", "Contributions", "Streak at date", "Longest streak"), (repos, followers, stars, total, f"{current}d", f"{longest}d")):
        text(x, 82, label, 12, sub)
        text(x, 111, value, 23, weight="700")
    text(24, 145, "Contribution map", 15, weight="700")
    text(584, 145, "Less", 11, sub)
    for i, color in enumerate(colors):
        parts.append(f'<rect x="{620+i*16}" y="136" width="11" height="11" rx="2" fill="{color}"/>' )
    text(705, 145, "More", 11, sub)
    coords = []
    for date, (count, level) in days.items():
        offset = (date - sunday).days
        x, y = 40 + (offset // 7) * 14, 180 + (offset % 7) * 14
        if date.day == 1:
            text(x, 172, date.strftime("%b"), 11, sub)
        parts.append(f'<rect x="{x}" y="{y}" width="11" height="11" rx="2" fill="{colors[level]}"><title>{date}: {count} contributions</title></rect>')
        coords.append((x + 5.5, y + 5.5))
    # A continuous animated trail traverses the actual grid, not fabricated activity.
    columns = collections.defaultdict(list)
    for x, y in coords:
        columns[x].append(y)
    path = []
    for i, x in enumerate(sorted(columns)):
        for y in sorted(columns[x], reverse=bool(i % 2)):
            path.append(f"{x:g},{y:g}")
    if path:
        parts.append(f'<polyline class="trail" pathLength="1000" points="{" ".join(path)}" fill="none" stroke="#9575d9" stroke-width="2.6" stroke-linecap="round" opacity="0.9"/>')
    text(24, 292, "Primary languages of owned, non-fork public repositories", 13, weight="700")
    lang = sorted(langs.items(), key=lambda item: (-item[1], item[0]))[:6]
    label = "  ·  ".join(f"{name[:25]} {count}" for name, count in lang) or "No language data"
    text(24, 314, label[:112], 12, sub)
    text(24, 336, "Visible GitHub achievements", 13, weight="700")
    text(24, 356, " | ".join(awards)[:112] or "No public achievements displayed", 12, sub)
    text(24, 380, "Latest published engineering notes", 13, weight="700")
    if posts:
        for index, title in enumerate(posts):
            short = title if len(title) <= 100 else title[:97] + "..."
            text(24, 400 + index * 16, short, 12, sub)
    else:
        text(24, 400, "No articles published in the public RSS feed yet", 12, sub)
    text(24, 462, "Sources: GitHub public profile/repo API + public RootSLK RSS. No private repo details.", 11, sub)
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
    print(f"Validated public calendar, {len(data[4])} days; generated {len(outputs)} SVGs.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Profile refresh failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise SystemExit(1)
