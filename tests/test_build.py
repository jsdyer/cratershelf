from pathlib import Path
import json
import re
import sys
import tempfile
import shutil
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build import build
from refresh import extract


class PublicationTests(unittest.TestCase):
    def test_offline_canonical_profiles(self):
        config = json.loads((ROOT / "web/config.json").read_text())
        data = json.loads((ROOT / "web/data/catalogue.json").read_text())
        tool = json.loads((ROOT / "tool.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "web", root / "web")
            shutil.copy(ROOT / "tool.json", root)
            shutil.copy(ROOT / "README.md", root)
            count = build(root)
            out = root / "dist"
            urls = [
                n.text
                for n in ET.parse(out / "sitemap.xml").iter()
                if n.tag.endswith("}loc")
            ]
            self.assertEqual(len(urls), len(set(urls)))
            self.assertEqual(count, len(urls))
            base = "https://coolcode.ca" + tool["url"]
            for url in urls:
                self.assertTrue(url.startswith(base))
                page = (out / url.removeprefix(base) / "index.html").read_text()
                self.assertIn(f'<link rel="canonical" href="{url}">', page)
                self.assertNotIn("{{", page)
            home = (out / "index.html").read_text()
            graph = json.loads(
                re.search(
                    r'<script type="application/ld\+json">(.*?)</script>', home
                ).group(1)
            )["@graph"]
            self.assertEqual(len(urls), len(data["records"]) + 3)
            compare = (out / "compare/index.html").read_text()
            self.assertIn(base + "compare/", urls)
            self.assertIn("twice as wide", home)
            self.assertIn('transform="scale(0.5)"', compare)
            self.assertEqual(compare.count("data-against="), len(data["records"]))
            self.assertIn("36 m", compare)
            self.assertIn("Table 1, row 197", compare)
            self.assertIn("../../compare/#a=montagnais&amp;b=sudbury",
                          (out / "results/montagnais/index.html").read_text())
            dataset = next(item for item in graph if item["@type"] == "Dataset")
            self.assertEqual(len(dataset["creator"]), 2)
            self.assertEqual(
                dataset["license"], "https://creativecommons.org/licenses/by/4.0/"
            )
            self.assertIn(
                "51.1 ± 1.6 Ma", (out / "results/montagnais/index.html").read_text()
            )
            self.assertEqual(len(data["records"]), 31)

    def test_all_age_qualifiers_come_from_published_edition(self):
        from profiles import age

        snapshot = json.loads((ROOT / "web/data/catalogue.json").read_text())
        records = snapshot["records"]
        self.assertTrue(any("±" in r["age"] for r in records))
        self.assertTrue(any("<" in r["age"] or ">" in r["age"] for r in records))
        for r in records:
            self.assertTrue(age(r).startswith(r["age"]))
            self.assertTrue(r["reference"])

    def test_extra_structure_and_invalid_diameter(self):
        from diameters import comparison

        config = json.loads((ROOT / "web/config.json").read_text())
        data = json.loads((ROOT / "web/data/catalogue.json").read_text())
        extra = dict(data["records"][0], id="extra", name="Test & more", diameter=400)
        data["records"].append(extra)
        chart = comparison(data, config, full=True)
        self.assertIn("Test &amp; more", chart)
        self.assertIn("The full width is 400 km", chart)
        self.assertIn('data-against="extra"', chart)
        extra["diameter"] = 0
        with self.assertRaises(ValueError):
            comparison(data, config)
