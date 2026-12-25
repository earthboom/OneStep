"""Run each synthetic revision on real preflight and impact CLIs."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


CASES = ["equivalent", "threshold", "exception", "excluded", "domain", "agreed_change", "removed"]
EXAMPLES = Path(__file__).resolve().parent/"examples"


def invoke(tool, root, *args):
    p = subprocess.run([sys.executable, "-X", "utf8", "-B", tool, "access.json", *args], cwd=root, capture_output=True, timeout=30)
    assert p.returncode in (0, 1), (p.stderr, p.stdout)
    return json.loads(p.stdout)


def trial(tools, previous=False):
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for f in EXAMPLES.glob("access*.txt"):
            shutil.copyfile(f, root/f.name)
        manifest = root/"access.json"
        shutil.copyfile(EXAMPLES/"access.json", manifest)
        policy = root/"access-policy.txt"
        design = root/"access-design.txt"
        a, b = policy.read_text(encoding="utf8"), design.read_text(encoding="utf8")
        policy.write_text(a, encoding="utf8")
        design.write_text(b, encoding="utf8")
        original = manifest.read_bytes()
        tool = tools/"requirement_impact.py"
        if not previous:
            assert invoke(tool, root, "--save", "base.json")["ready"]
        for case in CASES:
            specs = json.loads(original)
            policy.write_text(a.replace("10", "11") if case == "agreed_change" else a, encoding="utf8")
            design.write_text({
                "threshold": b.replace("10", "11"),
                "exception": b+"\nExcept when Count is 17, return true.",
                "excluded": b+"\nExclude when Count is 12.",
                "domain": b.replace("20.", "21."),
                "agreed_change": b.replace("10", "11")
            }.get(case, b), encoding="utf8")
            if case == "removed":
                del specs["access"]
                specs["design"]["depends_on"] = ["independent"]
            if previous:
                # The previous API had one source per check. Give it both documents as independent checks.
                if "access" in specs:
                    check = specs["access"]
                    ref, = check["requirement_text"].pop("references")
                    specs["second"] = dict(requirement_text=ref, strengthen=check["strengthen"])
                specs = {k: v for k, v in specs.items() if "requirement_text" in v}
                manifest.write_text(json.dumps(specs), encoding="utf8")
                r = invoke(tools/"requirement_readiness.py", root)
                assert r["ready"]
                results[case] = dict(ready=True, recheck=None)
                continue
            manifest.write_text(json.dumps(specs), encoding="utf8")
            r = invoke(tool, root, "--baseline", "base.json")
            report = r["impact"]
            row = results[case] = dict(ready=r["ready"], recheck=report["recheck"])
            assert report["unaffected"] == (["access", "independent", "design", "regression"]
                                            if case == "equivalent" else ["independent"])
            expected = dict(threshold=10, exception=17, excluded=12, domain=21)
            assert r["ready"] == (case not in expected)
            if case in expected:
                assert set(r["blocked"]) == {"access", "design", "regression"}
                clash, = r["issues"]["access"]
                assert clash["kind"] == "contradiction" and clash["arguments"] == [expected[case]]
                row["input"] = clash["arguments"][0]
            if case == "removed":
                assert report["direct"]["access"]["change"] == "removed"
                assert ["access", "design", "regression"] in report["affected"]["regression"]["before"]["chains"]
            if case == "agreed_change":
                assert report["direct"]["access"]["policy"]["examples"][0]["arguments"] == [10]
            assert row["recheck"] == ([] if case == "equivalent" else
                                      ([] if case == "removed" else ["access"]) + ["design", "regression"])
    return results


class ImpactBenchmark(unittest.TestCase):
    def test_revisions(self):
        trial(Path(__file__).resolve().parents[1]/"tools")
