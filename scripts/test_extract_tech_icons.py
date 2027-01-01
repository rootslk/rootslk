import unittest
import xml.etree.ElementTree as ET
from extract_tech_icons import build, markup, run, slug, validate_svg, Q

class TechIconTests(unittest.TestCase):
    def test_every_approved_icon_and_group(self):
        files, rows = build()
        self.assertEqual(len(files)-2, 95)
        self.assertEqual([sum(map(len,r["groups"])) for r in rows], [14,12,13,10,12,11,13,10])
        self.assertEqual([r["row"] for r in rows],list(range(1,9)))
        self.assertEqual(sum(len(g) for r in rows for g in r["groups"]),95)
        for row in rows:
            for group in row["groups"]:
                for item in group:
                    f=ET.fromstring(files[item["file"]])
                    self.assertEqual(f.findtext(Q("title")),item["label"])
                    self.assertEqual((f.attrib["width"],f.attrib["height"]),("48","48"))
                    self.assertNotIn("x",f.attrib)
                    self.assertNotIn("y",f.attrib)
        self.assertEqual(markup(rows).count('src="./assets/profile/tech-icons/'),95)
        self.assertEqual(markup(rows).count('<p align="center">'),8)
        self.assertNotIn("<table",markup(rows))
        self.assertIn("&nbsp; ",markup(rows))

    def test_current_committed_assets_and_readme(self):
        self.assertEqual(run(False),95)

    def test_bad_svg_refs_and_handlers(self):
        for body in ('<script/>','<image href="https://example.invalid/icon.png"/>','<path fill="url(#missing)"/>','<path fill="URL(https://example.invalid)"/>','<path style="fill:expression(x)"/>','<path onclick="alert(1)"/>','<image href="data:image/png;base64,AAAA"/>','<path id="x"/><path id="x"/>'):
            with self.subTest(body=body), self.assertRaises(ValueError):
                validate_svg(ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{body}</svg>'))

    def test_slug(self):
        self.assertEqual(slug("Next.js"),"nextjs")
        self.assertEqual(slug("Spring Boot"),"spring-boot")
        self.assertEqual(slug("Tailwind CSS"),"tailwindcss")
        self.assertEqual(slug("AWS"),"aws")
        with self.assertRaises(ValueError):
            slug("!!!")

if __name__=="__main__":
    unittest.main()
