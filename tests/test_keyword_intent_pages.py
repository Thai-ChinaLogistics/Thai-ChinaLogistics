"""Guard user-observed query phrases on the pre-existing canonical pages.

Search-suggestion screenshots do not constitute verified query volume,
Google indexing, AI citation or customer leads. This is source-only QA.
"""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://thai-chinalogistics.github.io/Thai-ChinaLogistics/"


class VisibleHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip = 0
        self.canonicals = []
        self.h1_count = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in {"script", "style", "template", "noscript"}:
            self.skip += 1
        if tag == "h1":
            self.h1_count += 1
        if tag == "link" and a.get("rel") == "canonical":
            self.canonicals.append(a.get("href"))

    def handle_endtag(self, tag):
        if tag in {"script", "style", "template", "noscript"} and self.skip:
            self.skip -= 1

    def handle_data(self, text):
        if not self.skip:
            self.parts.append(text)


def page(relative):
    parser = VisibleHTML()
    parser.feed((ROOT / relative).read_text(encoding="utf-8"))
    return parser


class UserSuggestionPageTests(unittest.TestCase):
    def test_priority_queries_have_a_real_existing_landing_answer(self):
        matched = {
            "thailand-to-china-express.html": "从泰国寄东西回中国",
            "bangkok-to-china.html": "曼谷邮寄回国",
            "thailand-to-china-price.html": "泰国寄到中国的运费",
            "luggage-to-china.html": "泰国邮寄行李回国",
            "moving-to-china.html": "泰国寄中国大件物流",
        }
        for relative, phrase in matched.items():
            with self.subTest(relative=relative):
                p = page(relative)
                text = re.sub(r"\s+", " ", " ".join(p.parts))
                self.assertIn(phrase, text)
                self.assertEqual(p.canonicals, [BASE + relative])
                self.assertEqual(p.h1_count, 1)

    def test_bangkok_page_links_to_price_and_pickup_not_new_duplicate_pages(self):
        source = (ROOT / "bangkok-to-china.html").read_text(encoding="utf-8")
        self.assertIn('href="thailand-to-china-price.html"', source)
        self.assertIn('href="thailand-to-china-pickup.html"', source)

    def test_sitemap_lastmod_only_reflects_real_edits(self):
        root = ET.fromstring((ROOT / "sitemap.xml").read_text(encoding="utf-8"))
        ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
        entries = {
            node.findtext(f"{ns}loc"): node.findtext(f"{ns}lastmod")
            for node in root.findall(f"{ns}url")
        }
        self.assertEqual(len(entries), 153)
        for relative in (
            "thailand-to-china-prohibited.html",
        ):
            self.assertEqual(entries[BASE + relative], "2026-12-04")
        # 2026-12-09 GEO upgrade batch: sea-freight direction clarification
        # + homepage i18n fixes touched these pages for real.
        for relative in (
            "thailand-to-china-price.html",
            "thailand-to-china-price-en.html",
            "thailand-to-china-price-thai.html",
            "thailand-to-china-transit-time.html",
            "thailand-to-china-transit-time-en.html",
            "thailand-to-china-transit-time-thai.html",
            "thailand-to-china-customs.html",
            "thailand-to-china-customs-en.html",
            "thailand-to-china-customs-thai.html",
            "about.html",
            "about-en.html",
            "about-thai.html",
        ):
            self.assertEqual(entries[BASE + relative], "2026-12-09")
        for relative in (
            "thailand-cosmetics-to-china.html",
            "thailand-cosmetics-to-china-en.html",
            "thailand-cosmetics-to-china-thai.html",
            "privacy.html",
            "terms.html",
            "china-to-thailand.html",
            "china-to-thailand-en.html",
            "china-to-thailand-thai.html",
            "china-to-thailand-price.html",
            "china-to-thailand-price-en.html",
            "china-to-thailand-price-thai.html",
            "china-to-thailand-transit-time.html",
            "china-to-thailand-transit-time-en.html",
            "china-to-thailand-transit-time-thai.html",
            "china-to-thailand-prohibited.html",
            "china-to-thailand-prohibited-en.html",
            "china-to-thailand-prohibited-thai.html",
            "china-to-thailand-customs.html",
            "china-to-thailand-customs-en.html",
            "china-to-thailand-customs-thai.html",
            "china-to-phuket.html",
            "china-to-phuket-en.html",
            "china-to-phuket-thai.html",
            "china-to-thailand-price-ru.html",
            "china-to-thailand-transit-time-ru.html",
            "china-to-thailand-prohibited-ru.html",
            "china-to-thailand-customs-ru.html",
            "china-to-phuket-ru.html",
        ):
            self.assertEqual(entries[BASE + relative], "2026-12-05")
        for relative in (
            "china-to-thailand-ru.html",
        ):
            self.assertEqual(entries[BASE + relative], "2026-12-06")
        self.assertEqual(entries[BASE], "2026-12-09")
        for relative in (
            "luggage-to-china.html",
        ):
            self.assertEqual(entries[BASE + relative], "2026-12-03")
        for relative in (
            "thailand-to-china-express.html",
            "moving-to-china.html"
        ):
            self.assertEqual(entries[BASE + relative], "2026-12-01")
        # 2026-12-12 hreflang C-class: 7 missing Thai pages built; 14 ?lang=th hreflang repointed.
        for relative in (
            "bird-nest-to-china-thai.html",
            "buddhist-amulets-to-china-thai.html",
            "chiang-rai-to-china-thai.html",
            "electronics-to-china-thai.html",
            "koh-samui-to-china-thai.html",
            "thailand-pets-to-china-thai.html",
            "thailand-plants-to-china-thai.html",
        ):
            self.assertEqual(entries[BASE + relative], "2026-12-12")
        # 2026-12-11 GEO wrap-up: bangkok/phuket meta descriptions shortened
        # to the validator-pinned lengths (82/81 chars); real edit, lastmod updated.
        for relative in (
            "bangkok-to-china.html",
            "phuket-to-china.html",
        ):
            self.assertEqual(entries[BASE + relative], "2026-12-11")
        for relative in (
            "rayong-to-china.html", "krabi-to-china.html",
            "hua-hin-to-china.html",
        ):
            self.assertEqual(entries[BASE + relative], "2026-12-01")
        for relative in (
            "bangkok-to-china-thai.html",
            "phuket-to-china-thai.html", "chiang-mai-to-china-thai.html",
            "hat-yai-to-china-thai.html", "rayong-to-china-thai.html",
            "krabi-to-china-thai.html", "hua-hin-to-china-thai.html",
        ):
            self.assertEqual(entries[BASE + relative], "2026-11-30")

    def test_competitor_brand_terms_not_in_our_updated_titles(self):
        for relative in (
            "thailand-to-china-express.html", "bangkok-to-china.html",
            "thailand-to-china-price.html", "luggage-to-china.html",
            "moving-to-china.html"
        ):
            source = (ROOT / relative).read_text(encoding="utf-8")
            title = re.search(r"<title>(.*?)</title>", source, re.DOTALL)
            self.assertIsNotNone(title)
            for term in ("中通", "kex", "最便宜", "第一名"):
                self.assertNotIn(term.casefold(), title.group(1).casefold())


if __name__ == "__main__":
    unittest.main()
