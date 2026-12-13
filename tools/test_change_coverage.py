"""Public Git inventory and completion gates, with real temporary worktrees."""
import hashlib
import unittest
from unittest.mock import patch

import change_coverage
import test_change_evidence as fixtures


class Coverage(unittest.TestCase):
    setUp = fixtures.CodeEvidence.setUp
    git = fixtures.CodeEvidence.git
    commit = fixtures.CodeEvidence.commit
    write = fixtures.CodeEvidence.write
    call = fixtures.CodeEvidence.call
    passed = fixtures.CodeEvidence.passed
    audit = fixtures.CodeEvidence.audit

    def test_omission_after_capture_reopens_only_the_handoff(self):
        self.commit()
        rows = self.passed()
        self.assertTrue(self.audit(rows)["complete"])
        self.write("extra.py", "db.execute('DELETE FROM private_table')")
        before = (self.root.parent / ".git/index").read_bytes()
        report = self.audit(rows, "--plan", code=1)
        self.assertFalse(report["complete"])
        self.assertEqual(report["plan"]["A"]["action"], "reuse")
        self.assertEqual(report["level"], "expanded")
        self.assertEqual(report["coverage"]["omitted"], {"project folder/extra.py": {"status": "??"}})
        self.assertNotIn("private_table", str(report))
        self.assertFalse(self.audit(rows, code=1)["complete"])
        self.assertTrue(self.audit(rows, "--before", "A")["ready"])
        self.assertEqual(before, (self.root.parent / ".git/index").read_bytes())
        self.specs["A"]["targets"].append("extra.py")
        report = self.audit(rows, "--plan", code=1)
        self.assertEqual(report["coverage"]["status"], "complete")
        self.assertIn("stale", report["issues"]["A"])
        self.assertIn("data in code", self.audit(self.passed(), code=1)["issues"]["A"])

    def test_rename_covers_both_paths_and_proves_absence(self):
        self.write("app.py", "@login_required\ndef show(): return 1")
        self.commit()
        (self.root / "app.py").rename(self.root / "replacement.py")
        self.git("add", "-A", "--", "app.py", "replacement.py")
        spec = self.specs["A"]
        spec["targets"] = ["replacement.py"]
        self.assertIn("project folder/app.py", self.call("--plan", code=1)["coverage"]["omitted"])
        spec["removed_targets"] = ["app.py"]
        plan = self.call("--plan", code=1)
        self.assertEqual(plan["coverage"]["covered"], 2)
        self.assertEqual(plan["plan"]["A"]["signals"][0]["change"], "removed")
        spec["control"] = dict(case="anonymous access", expected="denied")
        self.write("A.txt", '{"primary":"ok","control":"denied"}')
        rows = self.passed()
        self.assertTrue(self.audit(rows)["complete"])
        self.write("app.py", "pass")
        self.assertIn("absent", self.audit(rows, code=2))

    def test_exclusion_requires_same_unstaged_content(self):
        self.commit()
        self.write("other.txt", "earlier")
        name = "project folder/other.txt"
        digest = hashlib.sha256(b"earlier").hexdigest()
        self.specs["A"]["excluded_changes"] = {name: dict(reason="prior work", sha256=digest)}
        rows = self.passed()
        self.assertEqual(self.audit(rows)["coverage"]["excluded"], [name])
        self.write("other.txt", "later")
        self.assertIn(name, self.audit(rows, code=1)["coverage"]["omitted"])
        self.write("other.txt", "earlier")
        self.git("add", "other.txt")
        self.assertIn(name, self.audit(rows, code=1)["coverage"]["omitted"])

    def test_unborn_unicode_and_outside_requirements_folder(self):
        (self.root.parent / "작업 [1].cfg").write_text("value", encoding="utf8")
        coverage = self.call("--plan", code=1)["coverage"]
        self.assertEqual(list(coverage["omitted"]), ["작업 [1].cfg"])
        self.assertEqual(coverage["covered"], 1)
        self.assertCountEqual(coverage["evidence"], ["project folder/A.txt", "project folder/spec.json"])

    def test_pinned_change_requires_owner_with_that_base(self):
        self.write("earlier.sql", "SELECT 1;")
        self.git("add", "earlier.sql")
        base = self.commit()
        self.write("earlier.sql", "DELETE FROM users;")
        self.git("commit", "-qam", "change")
        self.specs["A"]["base_commit"] = base
        self.specs["B"] = dict(source="request", check="compare", targets=["earlier.sql"],
                               expected="ok", proof="B.txt")
        coverage = self.call("--plan", code=1)["coverage"]
        self.assertEqual(coverage["omitted"]["project folder/earlier.sql"]["bases"], [base])
        self.specs["B"]["base_commit"] = base
        plan = self.call("--plan", code=1)
        self.assertFalse(plan["coverage"]["omitted"])
        self.assertIn("B", plan["gaps"])

    def test_malformed_exclusions_and_deletion_rejected(self):
        self.commit()
        for name in ("../a", "project folder/app.py", "/absolute", "x/../a"):
            self.specs["A"]["excluded_changes"] = {name: dict(reason="prior", sha256="0"*64)}
            self.call("--plan", code=2)
        del self.specs["A"]["excluded_changes"]
        for paths in (["../file"], ["missing"], ["app.py"], "string", [None]):
            self.specs["A"]["removed_targets"] = paths
            self.call("--plan", code=2)

    def test_modified_proof_is_not_silently_ignored(self):
        self.git("add", "A.txt")
        self.commit()
        self.write("A.txt", "changed")
        self.assertIn("project folder/A.txt", self.call("--plan", code=1)["coverage"]["omitted"])
        self.write("ignored.py", "pass")
        self.specs["A"]["proof"] = "ignored.py"
        self.assertIn("project folder/ignored.py", self.call("--plan", code=1)["coverage"]["omitted"])

    def test_inventory_warning_and_conflict_block_even_for_listed_target(self):
        self.commit()
        def status(repo, bases, warnings):
            warnings.append("incomplete inventory")
            return {"project folder/app.py": dict(status="UU")}
        with patch.object(change_coverage, "inventory", status):
            output = dict(complete=True)
            change_coverage.apply(output, self.root / "spec.json", self.specs, self.root / "results")
            self.assertFalse(output["complete"])
            self.assertEqual(output["coverage"]["conflicts"], ["project folder/app.py"])
            self.assertTrue(output["coverage"]["warnings"])

    def test_no_git_fallback(self):
        self.assertEqual(change_coverage.assess(self.root / "spec.json", self.specs)["status"], "complete")
        with patch.object(change_coverage, "repository", return_value=None):
            report = change_coverage.assess(self.root / "spec.json", self.specs)
            self.assertEqual(report["status"], "not-git")

    def test_display_limit_does_not_limit_comparison(self):
        self.commit()
        for i in range(25):
            self.write(f"extra-{i:02}.txt", "unlisted")
        small = self.call("--plan", code=1)["coverage"]
        self.assertEqual(small["omitted_count"], 25)
        self.assertEqual(len(small["omitted"]), 20)
        self.assertTrue(small["truncated"])
        full = self.call("--plan", "--all-changes", code=1)["coverage"]
        self.assertEqual(len(full["omitted"]), 25)
        self.assertIn("project folder/extra-24.txt", full["omitted"])
        self.call("--snapshot", "--all-changes", code=2)


if __name__ == "__main__":
    unittest.main()
