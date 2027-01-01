import copy, json, subprocess, sys, unittest
from pathlib import Path
from scripts import audit
from tests.common import example,reviewed
ROOT=Path(__file__).resolve().parents[1]
class Round10(unittest.TestCase):
    def test_full_fixture_files(self):
        ready=audit.parse_json((ROOT/"examples"/"synthetic-declared-reviewed.json").read_text("utf-8"))
        revised=audit.parse_json((ROOT/"examples"/"synthetic-stale-review.json").read_text("utf-8"))
        self.assertTrue(audit.audit(ready)["checked_delivery_eligible"])
        self.assertFalse(audit.audit(revised)["record_consistent"])
    def test_page_mutation_invalidates_review(self):
        x=reviewed(example()); x["sources"][0]["pages"][0]["text"]+=" Additional sentence."
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_metadata_missing_provenance(self):
        x=reviewed(example()); x["sources"][0]["metadata"]["source"]=""
        self.assertFalse(audit.audit(x)["record_consistent"])
    def test_does_not_process_source_path(self):
        x=example(); x["sources"][0]["location"]="/does/not/exist"
        r=audit.audit(x); self.assertTrue(r["record_consistent"])
    def test_cli_help(self):
        p=subprocess.run([sys.executable,"-B",str(ROOT/"scripts/audit.py"),"--help"],text=True,capture_output=True)
        self.assertEqual(p.returncode,0); self.assertIn("compare-metadata",p.stdout)
    def test_malformed_values_across_fields(self):
        for path in [("scope","coverage"),("sources",0,"publication","status"),("claims",0,"links",0,"basis"),("review","status")]:
            for value in ([],{},False,None):
                x=example(); node=x
                for k in path[:-1]: node=node[k]
                node[path[-1]]=value
                r=audit.audit(x)
                self.assertFalse(r["checked_delivery_eligible"])
    def test_skill_and_readme_contract(self):
        skill=(ROOT/"SKILL.md").read_text("utf-8"); readme=(ROOT/"README.md").read_text("utf-8")
        self.assertTrue(skill.startswith("---\nname: citation-evidence-audit\n"))
        self.assertIn("synthetic-stale-review.json",readme)
        self.assertIn("not a truth detector",readme)
