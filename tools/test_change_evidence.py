"""Git-backed policy integration. All command fixtures are local and harmless."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

import change_evidence
import code_risk
import test_verification_policy as fixtures


class CodePatterns(unittest.TestCase):
    def test_operation_changes(self):
        for suffix, before, after, expected in [
            (".cs", '[Authorize(Roles="Admin")]', '[Authorize(Roles="Guest")]', "access"),
            (".py", 'sql="SELECT 1"\ncur.execute(sql)', 'sql="DELETE FROM users"\ncur.execute(sql)', "data"),
            (".py", 'requests.request("GET", url)', 'requests.request("POST",url)', "external"),
            (".js", "sandbox.post(url);", "production.post(url);", "external"),
            (".ts", "", 'db.query("DROP TABLE x")', "data"),
            (".py", "os.unlink(p)", "os.unlink(p)\nos.unlink(p)", "data"),
        ]:
            with self.subTest(suffix=suffix, before=before):
                self.assertEqual([e["category"] for e in code_risk.changes(suffix, before, after)], [expected])

    def test_incidental_edits(self):
        for suffix, before, after in [
            (".ts", "fetch(url);", "fetch(url /* method: 'POST' */);"),
            (".sql", "DELETE FROM x -- old", "DELETE FROM x -- new"),
            (".js", "api.post(url)", 'api.post(url)\nconst msg = "ok";'),
            (".py", 'sql="DROP TABLE x"', 'sql="DROP TABLE other"\nprint(sql)'),
            (".cs", "", 'db.Execute("SELECT 1 -- DROP TABLE x")'),
        ]:
            with self.subTest(suffix=suffix, before=before):
                self.assertEqual(list(code_risk.changes(suffix, before, after)), [])


class CodeEvidence(unittest.TestCase):
    write = fixtures.VerificationLevels.write
    call = fixtures.VerificationLevels.call
    add = fixtures.VerificationLevels.add
    audit = fixtures.VerificationLevels.audit
    passed = fixtures.VerificationLevels.passed

    def git(self, *args):
        return subprocess.check_output(["git", "-c", "user.name=Tester", "-c", "user.email=t@example.invalid",
                                        "-c", "commit.gpgSign=false", "-c", "core.hooksPath=.no-hooks", *args],
                                       cwd=self.root, timeout=15, stderr=subprocess.PIPE).decode().strip()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="work tree ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "project folder"
        self.root.mkdir()
        self.git("init", "-q", "..")
        self.specs = {"A": dict(source="request", check="compare", scope="spelling",
                                proof="A.txt", targets=["app.py"], expected="ok")}
        self.write("A.txt", "ok")
        self.write("app.py", "print('ok')\n")

    def commit(self):
        self.git("add", "--", "app.py")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def test_control_reuse_and_scope(self):
        self.commit()
        self.add("B", depends_on=["A"])
        self.add("C")
        self.assertTrue(self.audit(self.passed())["complete"])
        self.write("app.py", "db.execute('DELETE FROM private_table')")
        rows = self.passed()
        plan = self.audit(rows, "--plan", code=1)
        self.assertIn("data in code", plan["issues"]["A"])
        self.assertEqual(plan["plan"]["B"]["action"], "wait")
        self.assertEqual(plan["plan"]["C"]["action"], "reuse")
        self.assertNotIn("private_table", json.dumps(plan))
        self.assertFalse(self.audit(rows, "--before", "B", code=1)["ready"])
        self.specs["A"]["control"] = dict(case="other", expected="different")
        self.write("A.txt", json.dumps(dict(primary="ok", control="different")))
        rows = self.passed()
        self.assertTrue(self.audit(rows)["complete"])
        self.commit()
        self.assertIn("stale", self.audit(rows, code=1)["issues"]["A"])

    def test_pinned_revision_and_guard_deletion(self):
        self.write("app.py", "@login_required\ndef get(): return 1")
        base = self.commit()
        self.write("app.py", "def get(): return 1")
        self.commit()
        self.assertEqual(self.call("--plan")["level"], "direct")
        self.specs["A"]["base_commit"] = base
        row = self.call("--plan", code=1)["plan"]["A"]
        self.assertEqual(row["signals"][0], dict(category="access", field="code", rule="guard",
                                                 line=1, change="removed", target=0))
        (self.root / "app.py").unlink()
        self.assertIn("A", self.call("--plan", code=1)["gaps"])

    def test_new_untracked_and_unborn(self):
        self.write("app.py", "requests.post('local-example')")
        self.assertEqual(self.call("--plan", code=1)["plan"]["A"]["signals"][0]["category"], "external")
        self.write("app.py", "print('ok')")
        self.commit()
        self.specs["A"]["targets"] = ["작업 파일.py"]
        self.write("작업 파일.py", "os.remove(name)")
        self.assertIn("A", self.call("--plan", code=1)["gaps"])
        self.assertEqual(self.git("ls-files", "--", "작업 파일.py"), "")

    def test_net_worktree_not_stale_index(self):
        self.commit()
        self.write("app.py", "os.remove(name)")
        self.git("add", "app.py")
        self.assertIn("A", self.call("--plan", code=1)["gaps"])
        self.write("app.py", "print('ok')\n")
        self.assertEqual(self.call("--plan")["plan"]["A"]["code"], dict(compared=1, changed=0))
        self.assertEqual(self.git("show", ":./app.py"), "os.remove(name)")

    def test_preflight_blocks_runner_and_recovery(self):
        self.commit()
        self.write("app.py", "open('ran', 'w').close()\nif False: os.remove(name)\nprint('ok')")
        spec = self.specs["A"]
        del spec["proof"]
        spec.update(run=["app.py"])
        error = self.call("A", "--out", "out", "--", "app.py", code=2, script="run_evidence.py")
        self.assertIn("data in code", error)
        self.assertFalse((self.root / "ran").exists())
        prior = json.dumps(dict(A=dict(status="BLOCKED")))
        self.write("prior", prior)
        error = self.call("A", "--results", "prior", "--trusted", hashlib.sha256(prior.encode()).hexdigest(),
                          "--out", "out", "--handler", "handler.py", code=2, script="recover_evidence.py")
        self.assertIn("data in code", error)
        self.assertFalse((self.root / "out").exists())
        # Retire the synthetic recovery record and unused proof before the full audit.
        (self.root / "prior").unlink()
        (self.root / "A.txt").unlink()
        self.write("app.py", """if False: os.remove(name)
print('{"primary":"ok","control":"other"}')""")
        spec["control"] = dict(case="another input", expected="other")
        run = self.call("A", "--out", "out", "--", "app.py", script="run_evidence.py")
        audit = self.call("--results", "out", "--trusted", run["sha256"], "--plan")
        self.assertTrue(audit["complete"])
        self.assertEqual(audit["level"], "expanded")

    def test_untrusted_fields_and_unreadable_source(self):
        self.commit()
        original = self.specs["A"]
        for bad in (dict(_code={}), dict(base_commit="HEAD~1"), dict(base_commit="f"*40),
                    dict(targets=["../outside.py"])):
            self.specs["A"] = dict(original, **bad)
            self.call("--plan", code=2)
        self.specs["A"] = original
        for data in ("if :", "version https://git-lfs.github.com/spec/v1", "bad\0source"):
            self.write("app.py", data)
            self.call("--plan", code=2)

    def test_readiness_only_reads_required_sources(self):
        self.commit()
        self.add("B", depends_on=["A"])
        self.add("C")
        self.specs["B"]["targets"] = ["in_progress.py"]
        self.write("in_progress.py", "if :")
        before = self.call("--snapshot", "A")
        rows = {"A": dict(status="PASS", observed="ok", snapshot=before["A"])}
        self.assertTrue(self.audit(rows, "--before", "B")["ready"])
        self.assertTrue(self.audit(rows, "--before", "C")["ready"])
        self.call("--plan", code=2)

    def test_target_mutation_after_comparison(self):
        self.commit()
        spec = change_evidence.bind(self.root, self.specs)["A"]
        with self.assertRaisesRegex(ValueError, "changed"):
            change_evidence.check_digest(spec, "app.py", hashlib.sha256(b"changed").hexdigest())


if __name__ == "__main__":
    unittest.main()
