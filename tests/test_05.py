import unittest
from tests.common import example
from scripts import audit
class Round05(unittest.TestCase):
    def test_metadata_cannot_support_claim(self):
        x=example(); x["claims"][0]["links"][0]["basis"]="metadata"
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_unlocated_is_diagnostic_not_invalid(self):
        x=example(); l=x["claims"][0]["links"][0]; l.update(support="not_located",quote=None,rationale="Searched printed page 7; claim absent.")
        r=audit.audit(x); self.assertTrue(r["record_consistent"]); self.assertFalse(r["checked_delivery_eligible"])
    def test_contradiction_not_ready(self):
        x=example(); l=x["claims"][0]["links"][0]; l["support"]="contradicts"; l["role"]="counterevidence"
        r=audit.audit(x); self.assertTrue(r["record_consistent"]); self.assertFalse(r["checked_delivery_eligible"])
    def test_empty_links_block(self):
        x=example(); x["claims"][0]["links"]=[]
        self.assertFalse(audit.audit(x)["checked_delivery_eligible"])
    def test_abstract_causal_block(self):
        x=example(); x["sources"][0]["access"]="abstract"; x["claims"][0]["kind"]="causal"; x["claims"][0]["links"][0]["basis"]="abstract"
        r=audit.audit(x); self.assertTrue(r["record_consistent"]); self.assertFalse(r["checked_delivery_eligible"])
    def test_support_basis_above_access_invalid(self):
        x=example(); x["claims"][0]["links"][0]["basis"]="fulltext_relevant_read"
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_no_rationale(self):
        x=example(); x["claims"][0]["links"][0]["rationale"]="　"
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_unknown_role(self):
        x=example(); x["claims"][0]["links"][0]["role"]="proof"
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_synthesis_explanation_needed(self):
        x=example(); x["claims"][0]["kind"]="synthesis"
        self.assertFalse(audit.audit(x)["record_consistent"])
