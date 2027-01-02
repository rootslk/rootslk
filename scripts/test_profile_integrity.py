"""Offline checks for the committed public profile and its generated artifacts."""
import html
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NS = {"s": "http://www.w3.org/2000/svg"}


def tracked_path(base, link):
    relative = link.split("#", 1)[0]
    if not relative:
        return
    target = (base / relative).resolve()
    if not target.is_relative_to(ROOT):
        raise ValueError("Local link escapes repository")
    # Windows filesystem is case-insensitive, but GitHub repository paths are not.
    current = ROOT
    for part in target.relative_to(ROOT).parts:
        entries = {entry.name for entry in current.iterdir()}
        if part not in entries:
            raise ValueError(f"Missing or mis-cased relative link: {relative}")
        current = current / part
    if not current.is_file():
        raise ValueError(f"Expected file: {relative}")


class IntegrityTests(unittest.TestCase):
    def test_readme_asset_references(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for raw in re.findall(r'(?:src|srcset|href)="(\./[^" ]+)"', readme):
            tracked_path(ROOT, html.unescape(raw))
        self.assertNotIn("/blob/main/assets/", readme)
        for src in re.findall(r'<img\b[^>]*>', readme):
            self.assertRegex(src, r'alt="[^"]+"')

    def test_native_contribution_map_only(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        cards = (
            "https://github-profile-summary-cards.vercel.app/api/cards/stats?username=rootslk&",
            "https://github-profile-summary-cards.vercel.app/api/cards/repos-per-language?username=rootslk&",
            "https://github-profile-summary-cards.vercel.app/api/cards/most-commit-language?username=rootslk&",
            "https://github-profile-summary-cards.vercel.app/api/cards/productive-time?username=rootslk&",
        )
        decoded = html.unescape(readme)
        for card in cards:
            self.assertEqual(decoded.count('src="' + card), 1, card)
        self.assertIn("utcOffset=5.5", decoded)
        self.assertNotIn("streak-stats.demolab.com", readme)
        self.assertNotIn("ghchart.rshah.org", readme)
        self.assertNotIn("contribution heatmap", readme.lower())
        self.assertIn("sole contribution map", readme)
        self.assertIn("Automatically Refreshed Public GitHub Overview", readme)
        self.assertIn("dashboard-light.svg", readme)
        self.assertIn("dashboard-dark.svg", readme)

    def test_skill_and_reference_links(self):
        root = ROOT / ".agents" / "skills" / "gh-profile"
        skill = (root / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill.startswith("---\nname: gh-profile\n"))
        self.assertIn("rootslk/rootslk", skill)
        for file in [root / "SKILL.md", *root.glob("references/*.md")]:
            for link in re.findall(r"\]\(([^\s)]+)\)", file.read_text(encoding="utf-8")):
                if not re.match(r"^(https?://|mailto:)", link):
                    tracked_path(file.parent, html.unescape(link))
        self.assertFalse((ROOT / ".agents" / "skills" / "rootslk-profile-maintenance").exists())

    def test_dashboard_pair(self):
        trees = []
        for mode in ("light", "dark"):
            file = ROOT / "assets" / "profile" / "generated" / f"dashboard-{mode}.svg"
            data = file.read_bytes()
            self.assertLess(len(data), 100_000)
            self.assertNotRegex(data, rb"<script|<foreignObject|<!DOCTYPE|\bhref=")
            tree = ET.fromstring(data)
            self.assertEqual(tree.tag, f"{{{NS['s']}}}svg")
            self.assertNotRegex(data, rb"<polyline|<rect[^>]*><title>")
            self.assertNotRegex(tree.find("s:desc", NS).text, r"(?i)contribution|streak|heatmap")
            self.assertEqual(len(tree.findall(".//s:rect", NS)), 1)
            labels = [el.text for el in tree.findall(".//s:text[@y='82']", NS)]
            self.assertEqual(labels, ["Public repositories", "Followers", "Stars (owned public repos)"])
            self.assertIn(b"Public repositories", data)
            trees.append((tree.find("s:desc", NS).text, [el.text for el in tree.findall(".//s:text", NS)]))
        self.assertEqual(*trees)

    def test_workflow_write_guard(self):
        wf = (ROOT / ".github" / "workflows" / "profile-refresh.yml").read_text(encoding="utf-8")
        self.assertIn("github.repository == 'rootslk/rootslk'", wf)
        self.assertIn("github.event.repository.private == false", wf)
        self.assertIn("github.ref == 'refs/heads/main'", wf)
        self.assertIn("github.event_name == 'schedule' || github.event_name == 'workflow_dispatch'", wf)
        self.assertNotIn("pull_request_target:", wf)
        self.assertRegex(wf, r"uses: actions/checkout@[0-9a-f]{40}")
        self.assertIn("persist-credentials: false", wf)
        staged = re.findall(r"git add -- ([^\n]+)", wf)
        self.assertEqual(staged, ["assets/profile/generated/dashboard-light.svg assets/profile/generated/dashboard-dark.svg"])
        self.assertIn("git push origin HEAD:main", wf)
        self.assertNotIn("--force", wf)


if __name__ == "__main__":
    unittest.main()
