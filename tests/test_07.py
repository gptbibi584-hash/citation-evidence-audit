import unittest
from tests.common import example,reviewed
from scripts import audit
class Round07(unittest.TestCase):
    def test_pending_not_ready(self):
        r=audit.audit(example()); self.assertTrue(r["record_consistent"]); self.assertFalse(r["checked_delivery_eligible"])
    def test_synthetic_declared_review_gate(self):
        r=audit.audit(reviewed(example()))
        self.assertTrue(r["record_consistent"]); self.assertTrue(r["checked_delivery_eligible"])
        self.assertIn("neither source authenticity nor scientific truth",r["scope_notice"])
    def test_old_review_invalidated(self):
        x=reviewed(example()); x["scope"]["manuscript_version"]="v2"
        r=audit.audit(x); self.assertFalse(r["record_consistent"]); self.assertFalse(r["checked_delivery_eligible"])
    def test_fingerprint_does_not_establish_identity(self):
        x=reviewed(example()); x["review"]["independent"]=False
        self.assertFalse(audit.audit(x)["checked_delivery_eligible"])
    def test_coverage_required(self):
        x=reviewed(example()); x["review"]["coverage_checked"]=False
        self.assertFalse(audit.audit(x)["checked_delivery_eligible"])
    def test_coverage_note_required(self):
        x=reviewed(example()); x["review"]["coverage_note"]=""
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_bools_not_strings(self):
        x=reviewed(example()); x["review"]["independent"]="true"
        self.assertFalse(audit.audit(x)["record_consistent"])
