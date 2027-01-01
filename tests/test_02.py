import unittest
from tests.common import example
from scripts import audit
class Round02(unittest.TestCase):
    def test_duplicate_id(self):
        x=example(); x["sources"]*=2
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_unknown_count_partial(self):
        x=example(); x["scope"].update(coverage="partial",received_claims=None,limitations=["Missing draft chapter"])
        r=audit.audit(x); self.assertTrue(r["record_consistent"]); self.assertFalse(r["checked_delivery_eligible"])
    def test_complete_count_mismatch(self):
        x=example(); x["scope"]["received_sources"]=2
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_bool_count(self):
        x=example(); x["scope"]["received_sources"]=True
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_doi_normalization(self):
        self.assertEqual(audit.normalize_doi("https://doi.org/10.1234/ABC"),"10.1234/abc")
        self.assertIsNone(audit.normalize_doi("https://evil.example/10.1234/ABC"))
    def test_same_doi_wrong_title(self):
        x=example(); s=x["sources"][0]; s["reference"]["doi"]="10.1234/demo"; s["metadata"]["record"]["doi"]="10.1234/demo"; s["metadata"]["record"]["title"]="Different article"
        r=audit.audit(x); self.assertFalse(r["record_consistent"])
    def test_doi_absent_is_not_invalid(self):
        self.assertTrue(audit.audit(example())["record_consistent"])
    def test_pending_is_consistent_not_ready(self):
        x=example(); x["sources"][0]["metadata"]={"status":"pending","source":"request timed out","checked_at":None,"record":None}
        r=audit.audit(x); self.assertTrue(r["record_consistent"]); self.assertFalse(r["checked_delivery_eligible"])
