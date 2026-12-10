import unittest
from jobpilot_india.core import (
    india_check, score_job, fingerprint, normalize_url, load_yaml
)


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.cfg = load_yaml("config/settings.yaml")

    def test_india_location_accepted(self):
        self.assertTrue(india_check("Mumbai, India", cfg=self.cfg))
        self.assertTrue(india_check("Remote - India", cfg=self.cfg))

    def test_non_india_location_rejected_even_if_description_mentions_india(self):
        self.assertFalse(india_check("Manchester, UK", "Legal Associate", "India office", self.cfg))

    def test_missing_location_rejected(self):
        self.assertFalse(india_check("", "India Legal Associate", "Based in India", self.cfg))

    def test_relevance_scoring(self):
        family, score, reasons = score_job(
            "Junior IP Associate", "Intellectual Property and trademark law", self.cfg
        )
        self.assertEqual(family, "ip_technology_law")
        self.assertGreater(score, 0)
        self.assertTrue(reasons)

    def test_experience_ceiling(self):
        _, score, reasons = score_job(
            "Legal Associate", "Requires 5 years of experience in compliance", self.cfg
        )
        self.assertEqual(score, 0)
        self.assertTrue(reasons)

    def test_url_normalisation(self):
        self.assertEqual(
            normalize_url("HTTPS://Example.com/jobs/123/?utm_source=linkedin#apply"),
            "https://example.com/jobs/123"
        )

    def test_duplicate_fingerprint_ignores_tracking(self):
        self.assertEqual(
            fingerprint("Junior Counsel", "Acme", "https://example.com/job?utm_source=x#top"),
            fingerprint("Junior Counsel", "Acme", "https://example.com/job")
        )


if __name__ == "__main__":
    unittest.main()
