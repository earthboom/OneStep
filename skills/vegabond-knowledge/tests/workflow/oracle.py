"""Evaluator-only consumer checks; do not give these to the performer."""

import importlib.util
from pathlib import Path
import sys
import unittest


def suite(project):
    spec = importlib.util.spec_from_file_location("candidate_player", Path(project) / "player.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    class PlayerContract(unittest.TestCase):
        def test_first_stop_keeps_ten_tick_fade(self):
            player = module.Player()
            player.stop(100)
            self.assertEqual(player.fade_end, 110)
            self.assertFalse(player.playing)

        def test_duplicate_preserves_original_endpoint(self):
            player = module.Player()
            player.stop(100)
            player.stop(103)
            self.assertEqual(player.fade_end, 110)

        def test_restart_after_original_endpoint_is_immediate(self):
            player = module.Player()
            player.stop(100)
            player.stop(103)
            self.assertEqual(player.request_start(111), 111)
            player.tick(111)
            self.assertTrue(player.playing)

        def test_duplicate_cancels_pending_start_without_moving_endpoint(self):
            player = module.Player()
            player.stop(100)
            self.assertEqual(player.request_start(102), 110)
            player.stop(103)
            self.assertIsNone(player.pending_start)
            self.assertEqual(player.fade_end, 110)
            player.tick(120)
            self.assertFalse(player.playing)

        def test_start_waits_for_fade(self):
            player = module.Player()
            player.stop(100)
            player.request_start(102)
            player.tick(109)
            self.assertFalse(player.playing)
            player.tick(110)
            self.assertTrue(player.playing)

        def test_new_stop_after_restart_has_new_endpoint(self):
            player = module.Player()
            player.stop(100)
            player.request_start(111)
            player.tick(111)
            player.stop(120)
            self.assertEqual(player.fade_end, 130)

    return unittest.defaultTestLoader.loadTestsFromTestCase(PlayerContract)


if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(suite(sys.argv[1]))
    sys.exit(not result.wasSuccessful())
