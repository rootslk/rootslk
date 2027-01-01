import collections
import datetime as dt
import unittest
from unittest.mock import patch
import json
import xml.etree.ElementTree as ET

from refresh_profile import calendar, render, streaks, integer, collect, ordinal, achievements, blog_posts, source_kind, DenyRedirect, safe_label

TODAY = dt.date(2027, 1, 1)
ACH = '<meta name="octolytics-dimension-user_login" content="rootslk"><meta name="route-controller" content="profiles_achievements"><a href="/rootslk?achievement=pull-shark&amp;tab=achievements"><img alt="Achievement: Pull Shark"></a>'
RSS = '<rss><channel><link>https://rootslk.github.io/</link></channel></rss>'


def fixture():
    cells, tips = [], []
    for i in range(365):
        date = TODAY - dt.timedelta(days=364-i)
        count = 1 if i >= 362 else 0
        cells.append(f'<td class="ContributionCalendar-day" id="d{i}" data-date="{date}" data-level="{count}"></td>')
        display_date = f"{date.strftime('%B')} {ordinal(date.day)}"
        tips.append(f'<tool-tip for="d{i}">{"1 contribution" if count else "No contributions"} on {display_date}.</tool-tip>')
    return "".join(cells+tips)


class ProfileTests(unittest.TestCase):
    def test_calendar(self):
        days = calendar(fixture(), TODAY)
        self.assertEqual(len(days), 365)
        self.assertEqual(streaks(days, TODAY), (3, 3))
        self.assertEqual(sum(count for count, _ in days.values()), 3)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            calendar(fixture()+fixture(), TODAY)

    def test_missing_tip(self):
        with self.assertRaises(ValueError):
            calendar(fixture().replace('for="d0"', 'for="missing"'), TODAY)

    def test_inconsistent_count(self):
        with self.assertRaises(ValueError):
            calendar(fixture().replace('data-level="0"', 'data-level="1"', 1), TODAY)

    def test_stale(self):
        with self.assertRaises(ValueError):
            calendar(fixture(), TODAY+dt.timedelta(days=3))

    def test_malformed_count(self):
        with self.assertRaises(ValueError):
            integer(True)

    def test_svg_escaping_and_modes(self):
        days = calendar(fixture(), TODAY)
        data = (5, 2, 3, collections.Counter({'Go & <other>': 1}), days, TODAY, ('Pull Shark',), ())
        for dark in (False, True):
            svg = render(data, dark)
            root = ET.fromstring(svg)
            self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
            self.assertIn(b"Go &amp; &lt;other&gt;", svg)
            self.assertNotIn(b"<script", svg)
            self.assertIn(b"prefers-reduced-motion", svg)
            self.assertEqual(svg, render(data, dark))


    @patch("refresh_profile.fetch")
    def test_public_identity_and_repository_guard(self, fetch):
        user = json.dumps({"login": "rootslk", "followers": 1, "public_repos": 1})
        repo = {"id": 1234567890, "private": False, "owner": {"login": "rootslk"}, "fork": False, "language": "Go", "stargazers_count": 2}
        fetch.side_effect = [user, json.dumps([repo]), fixture(), ACH, RSS]
        data = collect(TODAY)
        self.assertEqual(data[:3], (1, 1, 2))
        self.assertEqual(data[3], {"Go": 1})
        for altered in ({**repo, "private": True}, {**repo, "owner": {"login": "other"}}):
            fetch.side_effect = [user, json.dumps([altered])]
            with self.assertRaises(ValueError):
                collect(TODAY)

    @patch("refresh_profile.fetch")
    def test_repo_count_mismatch(self, fetch):
        fetch.side_effect = [json.dumps({"login": "rootslk", "followers": 1, "public_repos": 1}), "[]"]
        with self.assertRaises(ValueError):
            collect(TODAY)

    def test_streak_zero_today_vs_completed_day(self):
        days = {TODAY-dt.timedelta(days=2): (1, 1), TODAY-dt.timedelta(days=1): (1, 1), TODAY: (0, 0)}
        self.assertEqual(streaks(days, TODAY), (2, 2))
        self.assertEqual(streaks(days, TODAY+dt.timedelta(days=1)), (0, 2))

    def test_tooltip_date_and_short_calendar(self):
        with self.assertRaises(ValueError):
            calendar(fixture().replace("January 1st.", "January 2nd."), TODAY)
        short = fixture().replace('<td class="ContributionCalendar-day" id="d0"', '<td class="not-calendar" id="d0"')
        with self.assertRaises(ValueError):
            calendar(short, TODAY)

    def test_unsafe_sources_and_redirect(self):
        for url in ("https://api.github.com.evil.example/users/rootslk", "https://api.github.com/repos/other/private", "https://github.com/users/rootslk/contributions?foo=1", "https://rootslk.github.io/rss.xml?x=1"):
            with self.assertRaises(ValueError):
                source_kind(url)
        self.assertEqual(source_kind("https://api.github.com/users/rootslk/repos?per_page=100&page=10&type=owner"), "application/json")
        with self.assertRaises(ValueError):
            DenyRedirect().redirect_request(None, None, 302, "", {}, "https://untrusted.example/")

    def test_bad_xml_label(self):
        for label in ("bad"+chr(1), "bad"+chr(0xd800), "bad"+chr(0xffff)):
            with self.assertRaises(ValueError):
                safe_label(label)

    def test_achievements_public_only(self):
        self.assertEqual(achievements(ACH), ("Pull Shark",))
        with self.assertRaises(ValueError):
            achievements(ACH.replace('content="rootslk"', 'content="other"'))
        conflict = ACH+'<a href="/rootslk?achievement=pull-shark&amp;tab=achievements"><img alt="Achievement: Different"></a>'
        with self.assertRaises(ValueError):
            achievements(conflict)

    def test_blog_safe_public_feed(self):
        self.assertEqual(blog_posts(RSS), ())
        article = RSS.replace("</channel>", "<item><title>Architecture &amp; tradeoffs</title><link>https://rootslk.github.io/articles/example</link></item></channel>")
        self.assertEqual(blog_posts(article), ("Architecture & tradeoffs",))
        with self.assertRaises(ValueError):
            blog_posts(article.replace("https://rootslk.github.io/articles/example", "https://other.example/post"))
        with self.assertRaises(ValueError):
            blog_posts("<!DOCTYPE rss>"+RSS)


if __name__ == "__main__":
    unittest.main()
