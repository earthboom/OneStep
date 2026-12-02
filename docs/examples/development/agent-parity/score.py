"""Score a submitted directory through the fixture's public Python entry points."""

import argparse
import json
from pathlib import Path
import sys
import unittest


class Caption(unittest.TestCase):
    def test_representation(self):
        from caption import caption
        for value in [0, 13, "007", ""]:
            with self.subTest(value=value):
                self.assertEqual(caption(value), f"Queue [{value}]")


class Allocation(unittest.TestCase):
    def test_retries_follow_pool_across_wrappers(self):
        from pool import Pool
        from kiosk import Kiosk
        pool = Pool(6)
        self.assertIs(Kiosk(pool=pool).claim(token="", units=4), True)
        self.assertIs(Kiosk(pool).claim("", 5), True)
        self.assertEqual(pool.available, 2)
        self.assertIs(Kiosk(pool).claim(0, 2), True)
        self.assertEqual(pool.available, 0)

    def test_refusal_is_replayed(self):
        from pool import Pool
        from kiosk import Kiosk
        pool = Pool(2)
        self.assertIs(Kiosk(pool).claim("a", 3), False)
        self.assertIs(Kiosk(pool).claim("a", 1), False)
        self.assertEqual(pool.available, 2)

    def test_scope_and_live_desk(self):
        from desk import request
        from kiosk import Kiosk
        from pool import Pool
        left, right = Pool(3), Pool(5)
        self.assertIs(Kiosk(left).claim("a", 4), False)
        self.assertIs(Kiosk(right).claim("a", 4), True)
        for expected in [True, True, True, False]:
            self.assertIs(request(left, 1), expected)
        self.assertEqual((left.available, right.available), (0, 1))


class Release(unittest.TestCase):
    def test_release_original_quantity_once(self):
        from kiosk import Kiosk
        from pool import Pool
        pool = Pool(7)
        kiosk = Kiosk(pool)
        self.assertIs(kiosk.claim(0, 3), True)
        self.assertEqual(pool.available, 4)
        self.assertIs(kiosk.claim(0, 6), True)
        self.assertEqual(pool.available, 4)
        self.assertIs(Kiosk(pool).release(0), True)
        self.assertEqual(pool.available, 7)
        self.assertIs(kiosk.release(0), False)
        self.assertEqual(pool.available, 7)
        self.assertIs(kiosk.claim(0, 4), True)
        self.assertEqual(pool.available, 7)
        self.assertIs(kiosk.release(0), False)
        self.assertEqual(pool.available, 7)

    def test_release_is_scoped_and_preserves_declines(self):
        from kiosk import Kiosk
        from pool import Pool
        left, right = Pool(3), Pool(4)
        a, b = Kiosk(left), Kiosk(right)
        self.assertIs(a.claim("x", 4), False)
        self.assertIs(b.claim("x", 4), True)
        self.assertIs(a.release("x"), False)
        self.assertIs(a.release("unknown"), False)
        self.assertIs(a.claim("unknown", 1), True)
        self.assertIs(a.claim("x", 1), False)
        self.assertEqual((left.available, right.available), (2, 0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["caption", "allocation", "release"])
    parser.add_argument("workspace", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.workspace.resolve(strict=True)))
    suites = {"caption": [Caption], "allocation": [Allocation], "release": [Allocation, Release]}
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(cls)
                               for cls in suites[args.stage])
    result = unittest.TestResult()
    suite.run(result)
    failed = [test.id() for test, _ in result.failures + result.errors]
    print(json.dumps({"stage": args.stage, "checks": result.testsRun, "failed": failed,
                      "passed": result.wasSuccessful()}))
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
