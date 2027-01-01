import unittest
from tests.common import example
from scripts import audit
class Round04(unittest.TestCase):
    def test_rewrite_scope_invalidates_old_verdict(self):
        x=example(); c=x["claims"][0]; c["action"]="revise"; c["final_text"]="62.5% of residents said the sign was easy to read."
        r=audit.audit(x); self.assertFalse(r["record_consistent"]); self.assertTrue(any("assessed_text" in e for e in r["consistency_errors"]))
    def test_source_version_mismatch(self):
        x=example(); x["claims"][0]["links"][0]["source_version"]="old-v0"
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_retain_text_must_match(self):
        x=example(); x["claims"][0]["final_text"]="new sentence"
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_removed_history_preserved(self):
        x=example(); x["claims"][0].update(action="remove",final_text=None)
        self.assertTrue(audit.audit(x)["record_consistent"])
    def test_source_version_fingerprint(self):
        x=example(); old=audit.fingerprint(x); x["sources"][0]["version"]="new-v2"
        self.assertNotEqual(old,audit.fingerprint(x))
