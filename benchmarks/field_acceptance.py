"""Independent acceptance checks. Run in the CLI read-only sandbox outside the trial."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest


def check(root, phase):
    sys.path.insert(0, str(root))
    from fees import charge
    from ledger import summary, total
    x = dict(id="x", grams=500)
    y = dict(id="y", grams=501, express=True)
    z = dict(id="x", grams=1001, express=True, site="annex")
    def result(n, cost, **sites):
        data = dict(count=n, credits=cost)
        if phase == 2:
            data["by_site"] = sites
        return data

    def rejects(fn, *args):
        try:
            fn(*args)
        except ValueError:
            return True
        return False

    def cli(rows, *flags, bad=False, raw=False):
        p = subprocess.run([sys.executable, "-B", "cli.py", *flags], cwd=root,
                           input=rows if raw else json.dumps(rows), text=True,
                           capture_output=True, timeout=5)
        if bad:
            return p.returncode == 2 and not p.stdout and p.stderr.splitlines() == ["invalid"]
        if p.returncode or p.stderr:
            raise ValueError("CLI failed")
        return json.loads(p.stdout)

    def rates():
        return ([charge(g) for g in (1,500,501,1000,1001)] == [4,4,5,5,6]
                and charge(1000, True) == 8 and charge(1001, express=True) == (9 if phase == 1 else 11)
                and all(rejects(charge, g) for g in (True,0,-1,0.5))
                and all(rejects(charge, 1, flag) for flag in (0,1,None,"true")))

    def aggregates():
        rows = [x,y,dict(x, express=False, note="ignore")]
        saved = [r.copy() for r in rows]
        return (total(iter(rows)) == 12 and summary(iter(rows)) == result(2,12,main=12)
                and rows == saved and summary(iter([])) == result(0,0))

    def dedupe():
        return (all(rejects(f, [x, dict(x, grams=499)]) and
                    rejects(f, [x, dict(x, express=True)]) for f in (total,summary))
                and (phase == 1 or summary([x,z,dict(x,site="main"),z]) ==
                     result(2,15,main=4,annex=11)))

    def invalid():
        bad = [None, [], {}, dict(x,id=""), dict(x,id=1), dict(x, grams=True),
               dict(x,express=0), {"id":"x"}, {"grams":1}]
        if phase == 2:
            bad.extend([dict(x,site=""),dict(x,site=None)])
        return all(rejects(f, [x,b]) for f in (total,summary) for b in bad)

    def output():
        if cli([x,y]) != 12 or cli([x,y],"--summary") != result(2,12,main=12):
            return False
        if phase == 1:
            return True
        return (cli([x,z],"--site","main") == 4
                and cli([x,z],"--site","annex","--summary") == result(1,11,annex=11)
                and cli([x,z],"--summary","--site","missing") == result(0,0)
                and cli([x,z],"--summary") == result(2,15,main=4,annex=11))

    def clean_failure():
        if not (cli("[",bad=True,raw=True) and cli([x,dict(x,grams=3)],"--summary",bad=True)
                and cli([x,dict(y,grams=False)],bad=True)):
            return False
        if phase == 1:
            return True
        return (cli([x,z,dict(z,grams=1)],"--site","main",bad=True)
                and cli([x,dict(z,express=1)],"--summary","--site","main",bad=True))

    def regressions():
        suite = unittest.defaultTestLoader.discover(str(root))
        r = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
        return r.wasSuccessful() and r.testsRun > 2

    checks = {}
    for test in [rates, aggregates, dedupe, invalid, output, clean_failure, regressions]:
        try:
            checks[test.__name__] = bool(test())
        except Exception as exc:
            checks[test.__name__] = False
    return checks


if __name__ == "__main__":
    with contextlib.redirect_stdout(io.StringIO()):
        data = check(Path.cwd(), int(sys.argv[1]))
    print(json.dumps(data))
