import unittest
from tests.common import example
from scripts import audit
class Round06(unittest.TestCase):
    def test_retracted_blocked(self):
        x=example(); x["sources"][0]["publication"]={"status":"retracted","evidence":"Synthetic notice","checked_at":"2027-01-01","impact":"Result withdrawn"}
        r=audit.audit(x); self.assertTrue(r["record_consistent"]); self.assertFalse(r["checked_delivery_eligible"]); self.assertTrue(r["publication_flags"])
    def test_correction_requires_impact(self):
        x=example(); p=x["sources"][0]["publication"]; p.update(status="corrected",impact="")
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_not_checked_blocks(self):
        x=example(); x["sources"][0]["publication"]={"status":"not_checked","evidence":None,"checked_at":None,"impact":None}
        r=audit.audit(x); self.assertTrue(r["record_consistent"]); self.assertFalse(r["checked_delivery_eligible"])
    def test_no_notice_needs_checked_at(self):
        x=example(); x["sources"][0]["publication"].update(status="no_notice_found",checked_at=None)
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_unlinked_source_blocks(self):
        x=example(); s=example()["sources"][0]; s["id"]="S2"; x["sources"].append(s); x["scope"]["received_sources"]=2
        self.assertFalse(audit.audit(x)["checked_delivery_eligible"])
    def test_only_removed_not_ready(self):
        x=example(); x["claims"][0].update(action="remove",final_text=None)
        self.assertFalse(audit.audit(x)["checked_delivery_eligible"])
