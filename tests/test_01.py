import unittest
from copy import deepcopy
from scripts import audit
from tests.common import example
class Round01(unittest.TestCase):
    def test_fingerprint_ignores_review_and_key_order(self):
        x=example(); y=deepcopy(dict(reversed(list(x.items())))); y["review"]={"status":"completed"}
        self.assertEqual(audit.fingerprint(x),audit.fingerprint(y))
        y["claims"][0]["text"]="different"
        self.assertNotEqual(audit.fingerprint(x),audit.fingerprint(y))
    def test_reject_duplicates(self):
        with self.assertRaises(ValueError): audit.parse_json('{"a":1,"a":2}')
    def test_nonfinite(self):
        for val in ["NaN","Infinity","-Infinity","1e999"]:
            with self.subTest(val=val), self.assertRaises(ValueError): audit.parse_json('{"x":'+val+'}')
    def test_root_schema(self):
        self.assertFalse(audit.audit({"schema_version":"wrong"})["record_consistent"])
    def test_utf8_fingerprint(self):
        x=example(); x["scope"]["manuscript_version"]="臺北 v1"
        self.assertEqual(len(audit.fingerprint(x)),64)
