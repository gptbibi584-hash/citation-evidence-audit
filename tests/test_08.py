import unittest,subprocess,sys,json,io,csv
from tests.common import example,reviewed
from scripts import audit
class Round08(unittest.TestCase):
    def test_report_has_anchor_digests(self):
        r=audit.audit(example()); row=r["rows"][0]
        self.assertEqual(len(row["page_sha256"]),64); self.assertEqual(len(row["claim_sha256"]),64)
    def test_cli_basic(self):
        cmd=[sys.executable,"-B","scripts/audit.py","check","-"]
        p=subprocess.run(cmd,input=json.dumps(example()),text=True,capture_output=True)
        self.assertEqual(p.returncode,0); self.assertFalse(json.loads(p.stdout)["checked_delivery_eligible"])
    def test_cli_require_ready(self):
        cmd=[sys.executable,"-B","scripts/audit.py","check","-","--require-ready"]
        p=subprocess.run(cmd,input=json.dumps(example()),text=True,capture_output=True)
        self.assertEqual(p.returncode,2)
        p=subprocess.run(cmd,input=json.dumps(reviewed(example())),text=True,capture_output=True)
        self.assertEqual(p.returncode,0)
    def test_malformed_cli(self):
        p=subprocess.run([sys.executable,"-B","scripts/audit.py","check","-"],input='{"x":1,"x":2}',text=True,capture_output=True)
        self.assertEqual(p.returncode,1); self.assertIn("input_error",json.loads(p.stdout))
    def test_csv_formula_safe(self):
        x=example(); x["claims"][0]["id"]="=HYPERLINK(1)"
        output=audit.report_csv(audit.audit(x))
        rows=list(csv.DictReader(io.StringIO(output)))
        self.assertTrue(rows[0]["claim_id"].startswith("'="))
    def test_malformed_shape_never_exits_as_ready(self):
        x=example(); x["claims"][0]["links"][0]["source_id"]=[]
        self.assertFalse(audit.audit(x)["record_consistent"])
