import unittest
from jobpilot_india.core import india_check, score_job, fingerprint, load_yaml

class CoreTests(unittest.TestCase):
    def setUp(self): self.cfg=load_yaml("config/settings.yaml")
    def test_india_location(self):
        self.assertTrue(india_check("Mumbai, India","Legal Associate","IP role",self.cfg))
        self.assertFalse(india_check("Manchester, UK","Legal Associate","India office",self.cfg))
    def test_relevance(self):
        family,score,_=score_job("Junior IP Associate","Intellectual Property and trademark law",self.cfg)
        self.assertEqual(family,"ip_technology_law"); self.assertGreater(score,0)
    def test_fingerprint(self):
        self.assertEqual(fingerprint("A","B","C"),fingerprint("A","B","C"))

if __name__=="__main__": unittest.main()
