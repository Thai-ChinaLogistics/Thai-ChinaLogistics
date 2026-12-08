"""Regression tests for truthful, verifiable SEO/GEO business claims.

Runs offline. Does not certify shipping operations, customer reviews or Google indexing.
"""
from pathlib import Path
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PublicTrustClaimsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.home = (ROOT / "index.html").read_text(encoding="utf-8")
        # Batch 7 moved the homepage copy into site-translations.js; the
        # visible homepage is index.html + its translations dict.
        cls.site_js = (ROOT / "site-translations.js").read_text(encoding="utf-8")
        cls.home_text = cls.home + cls.site_js
        cls.entity = json.loads((ROOT / "ai-entity.json").read_text(encoding="utf-8"))

    def test_review_fabrication_and_unverified_rating_are_not_published(self):
        for marker in (
            "4.99", "reviews: [[", "window.createRatingSummaryCard",
            "window.createReviewCard", "window.refreshReviewMeta",
            "buildBalancedTwoWayReviews", "testimonialTrack",
        ):
            self.assertNotIn(marker, self.home)
        self.assertIn("当前暂不公开未经核验的客户评分和评价", self.home)
        # One empty reviews array per language dict (zh/en/th/ru); empty = no fabricated reviews.
        self.assertEqual(self.home_text.count("reviews: []"), 4)

    def test_fixed_transit_promises_removed_across_three_languages(self):
        for marker in (
            "48小时", "48 Hours", "48 ชม.",
            "7-15", "20-30",
            "空运、陆运和海运都可咨询",
        ):
            self.assertNotIn(marker, self.home)

    def test_sea_freight_direction_is_qualified(self):
        # Sea freight: unavailable Thailand->China, available China->Thailand
        # (15-20 days). Blanket "sea freight unavailable" wording is a
        #口径 error in bidirectional contexts (fixed 2026-12-09).
        self.assertNotIn("sea freight", self.entity["services"])
        self.assertIn("sea freight (China to Thailand only)", self.entity["services"])
        self.assertIn("sea freight from Thailand to China", self.entity["unavailableServices"])
        self.assertIn("泰国寄中国海运暂未开放", self.home_text)
        self.assertIn("中国寄泰国海运常规 15–20 天", self.home_text)
        self.assertNotIn("海运服务暂未开放", self.home_text)

    def test_homepage_seo_and_contact_structure_preserved(self):
        self.assertEqual(len(re.findall(r'<meta[^>]+name="viewport"', self.home)), 1)
        self.assertIn('<link rel="canonical" href="https://thai-chinalogistics.github.io/Thai-ChinaLogistics/">', self.home)
        self.assertIn('id="faq"', self.home)
        self.assertIn('onsubmit="submitInquiry(event)"', self.home)
        self.assertIn('id="reviews"', self.home)
        self.assertIn('"@type": "Organization"', self.home)


if __name__ == "__main__":
    unittest.main()
