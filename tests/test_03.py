import unittest
from tests.common import example
from scripts import audit
class Round03(unittest.TestCase):
    def test_wrong_pdf_page(self):
        x=example(); x["claims"][0]["links"][0]["pdf_page"]=7
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_printed_page_mismatch(self):
        x=example(); x["claims"][0]["links"][0]["printed_page"]="1"
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_quote_not_found(self):
        x=example(); x["claims"][0]["links"][0]["quote"]="All residents agreed."
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_quote_whitespace(self):
        x=example(); x["sources"][0]["pages"][0]["text"]="Of the 24 survey\nrespondents, 15 said the sign was easy to read."
        self.assertTrue(audit.audit(x)["record_consistent"])
    def test_duplicate_pdf_page(self):
        x=example(); x["sources"][0]["pages"]*=2
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_unknown_source(self):
        x=example(); x["claims"][0]["links"][0]["source_id"]="S999"
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_printed_pdf_pages_distinct(self):
        r=audit.audit(example())
        self.assertEqual(r["rows"][0]["printed_page"],"7")
        self.assertEqual(r["rows"][0]["pdf_page"],1)
        self.assertEqual(r["rows"][0]["literal_quote"],"located")
