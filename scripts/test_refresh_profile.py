import collections
import datetime as dt
import unittest
from unittest.mock import patch
import json
import xml.etree.ElementTree as ET

from refresh_profile import render, integer, collect, achievements, blog_posts, source_kind, DenyRedirect, safe_label

TODAY = dt.date(2027, 1, 1)
ACH = '<meta name="octolytics-dimension-user_login" content="rootslk"><meta name="route-controller" content="profiles_achievements"><a href="/rootslk?achievement=pull-shark&amp;tab=achievements"><img alt="Achievement: Pull Shark"></a>'
RSS = '<rss><channel><link>https://rootslk.github.io/</link></channel></rss>'


class ProfileTests(unittest.TestCase):
    def test_malformed_count(self):
        with self.assertRaises(ValueError):
            integer(True)

    def test_svg_escaping_and_modes(self):
        data = (5, 2, 3, collections.Counter({'Go & <other>': 1}), TODAY, ('Pull Shark',), ())
        for dark in (False, True):
            svg = render(data, dark)
            root = ET.fromstring(svg)
            self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
            self.assertIn(b"Go &amp; &lt;other&gt;", svg)
            self.assertNotIn(b"<script", svg)
            self.assertNotRegex(svg, rb"<polyline|<script|<rect[^>]*><title>")
            self.assertNotRegex(root.find("{http://www.w3.org/2000/svg}desc").text, r"(?i)contribution|streak|heatmap")
            self.assertIn(b"Public repositories", svg)
            self.assertEqual(svg, render(data, dark))


    def test_public_overview_metrics_and_article_slots(self):
        ns = {"s": "http://www.w3.org/2000/svg"}
        data = (12, 34, 56, collections.Counter({"Go": 2}), TODAY,
                ("Pull Shark",), ("Contribution maps explained", "Article 2", "Article 3"))
        for dark in (False, True):
            tree = ET.fromstring(render(data, dark))
            slots = {(int(t.get("x")), int(t.get("y"))): t.text for t in tree.findall(".//s:text", ns)}
            self.assertEqual([slots[(x, 111)] for x in (24, 290, 556)], ["34", "12", "56"])
            self.assertEqual([slots[(x, 82)] for x in (24, 290, 556)],
                             ["Public repositories", "Followers", "Stars (owned public repos)"])
            self.assertEqual([slots[(24, y)] for y in (251, 267, 283)], list(data[-1]))
            self.assertEqual(len(tree.findall(".//s:rect", ns)), 1)
            self.assertFalse(tree.findall(".//s:polyline", ns))
            self.assertLess(max(y for _, y in slots), int(tree.get("height")))

    @patch("refresh_profile.fetch")
    def test_public_identity_and_repository_guard(self, fetch):
        user = json.dumps({"login": "rootslk", "followers": 1, "public_repos": 1})
        repo = {"id": 1234567890, "private": False, "owner": {"login": "rootslk"}, "fork": False, "language": "Go", "stargazers_count": 2}
        fetch.side_effect = [user, json.dumps([repo]), ACH, RSS]
        data = collect(TODAY)
        self.assertEqual(data[:3], (1, 1, 2))
        self.assertEqual(data[3], {"Go": 1})
        self.assertEqual(fetch.call_count, 4)
        self.assertFalse(any("contributions" in call.args[0] for call in fetch.call_args_list))
        for altered in ({**repo, "private": True}, {**repo, "owner": {"login": "other"}}):
            fetch.side_effect = [user, json.dumps([altered])]
            with self.assertRaises(ValueError):
                collect(TODAY)

    @patch("refresh_profile.fetch")
    def test_repo_count_mismatch(self, fetch):
        fetch.side_effect = [json.dumps({"login": "rootslk", "followers": 1, "public_repos": 1}), "[]"]
        with self.assertRaises(ValueError):
            collect(TODAY)

    def test_unsafe_sources_and_redirect(self):
        for url in ("https://api.github.com.evil.example/users/rootslk", "https://api.github.com/repos/other/private", "https://github.com/users/rootslk/contributions", "https://github.com/users/rootslk/contributions?foo=1", "https://rootslk.github.io/rss.xml?x=1"):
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
