import unittest
from scripts import audit
class Round09(unittest.TestCase):
    def setUp(self):
        self.ref={"title":"Demo Report","authors":["Ada Example"],"year":2025,"doi":"10.1234/demo"}
    def test_crossref_snapshot(self):
        raw={"status":"ok","message":{"DOI":"10.1234/demo","title":["Demo Report"],"author":[{"given":"Ada","family":"Example"}],"issued":{"date-parts":[[2025]]},"container-title":["Demo Journal"]}}
        r=audit.compare_snapshot(self.ref,"crossref",raw)
        self.assertEqual(r["status"],"metadata_fields_match"); self.assertFalse(r["identity_verified"])
    def test_crossref_wrong_author(self):
        raw={"status":"ok","message":{"DOI":"10.1234/demo","title":["Demo Report"],"author":[{"given":"Other","family":"Example"}],"issued":{"date-parts":[[2025]]}}}
        r=audit.compare_snapshot(self.ref,"crossref",raw)
        self.assertEqual(r["status"],"metadata_mismatch"); self.assertIn("authors",r["differences"])
    def test_datacite_snapshot(self):
        raw={"data":{"attributes":{"doi":"10.1234/demo","titles":[{"title":"Demo Report"}],"creators":[{"givenName":"Ada","familyName":"Example","name":"Example, Ada"}],"publicationYear":2025,"state":"findable"}}}
        r=audit.compare_snapshot(self.ref,"datacite",raw)
        self.assertEqual(r["status"],"metadata_fields_match")
    def test_error_response_not_nonexistent(self):
        r=audit.compare_snapshot(self.ref,"datacite",{"errors":[{"status":"404"}]})
        self.assertEqual(r["status"],"unverified_snapshot")
    def test_crossref_retraction_hint(self):
        raw={"status":"ok","message":{"DOI":"10.1234/demo","title":["Demo Report"],"author":[{"given":"Ada","family":"Example"}],"issued":{"date-parts":[[2025]]},"update-to":[{"type":"retraction","DOI":"10.1234/notice"}]}}
        r=audit.compare_snapshot(self.ref,"crossref",raw)
        self.assertTrue(r["publication_notice_hint"]); self.assertFalse(r["publication_status_verified"])
    def test_snapshot_no_match_missing_fields(self):
        r=audit.compare_snapshot(self.ref,"crossref",{"status":"ok","message":{"DOI":"10.1234/demo"}})
        self.assertEqual(r["status"],"unverified_snapshot")
