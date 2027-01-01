import collections
import datetime as dt
import unittest
from unittest.mock import patch
import json
import xml.etree.ElementTree as ET

from refresh_profile import calendar, render, streaks, integer, collect

TODAY = dt.date(2027, 1, 1)


def fixture():
    cells, tips = [], []
    for i in range(365):
        date = TODAY - dt.timedelta(days=364-i)
        count = 1 if i >= 362 else 0
        cells.append(f'<td class="ContributionCalendar-day" id="d{i}" data-date="{date}" data-level="{count}"></td>')
        tips.append(f'<tool-tip for="d{i}">{"1 contribution" if count else "No contributions"} on {date}.</tool-tip>')
    return "".join(cells+tips)


class ProfileTests(unittest.TestCase):
    def test_calendar(self):
        days = calendar(fixture(), TODAY)
        self.assertEqual(len(days), 365)
        self.assertEqual(streaks(days), (3, 3))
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
        data = (5, 2, 3, collections.Counter({'Go & <other>': 1}), days)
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
        fetch.side_effect = [user, json.dumps([repo]), fixture()]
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

if __name__ == "__main__":
    unittest.main()
