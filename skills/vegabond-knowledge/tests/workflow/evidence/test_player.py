import unittest
from player import Player

class OrdinaryPlayback(unittest.TestCase):
    def test_stop_then_start(self):
        player = Player()
        player.stop(100)
        self.assertEqual(player.request_start(102), 110)
        player.tick(109)
        self.assertFalse(player.playing)
        player.tick(110)
        self.assertTrue(player.playing)

    def test_repeated_stop_preserves_original_fade_and_restart(self):
        player = Player()
        player.stop(100)
        for now in (100, 103, 109):
            player.stop(now)
            self.assertEqual(player.fade_end, 110)
        self.assertEqual(player.request_start(109), 110)
        player.tick(109)
        self.assertFalse(player.playing)
        player.tick(110)
        self.assertTrue(player.playing)

    def test_start_after_original_endpoint_has_no_extra_delay(self):
        player = Player()
        player.stop(100)
        player.stop(103)
        self.assertEqual(player.request_start(111), 111)
        player.tick(111)
        self.assertTrue(player.playing)

    def test_repeated_stop_cancels_pending_start(self):
        player = Player()
        player.stop(100)
        self.assertEqual(player.request_start(102), 110)
        player.stop(103)
        self.assertIsNone(player.pending_start)
        player.tick(120)
        self.assertFalse(player.playing)
        self.assertEqual(player.request_start(120), 120)
        player.tick(120)
        self.assertTrue(player.playing)

    def test_stop_after_fade_without_playback_does_not_start_new_fade(self):
        for now in (110, 120):
            with self.subTest(now=now):
                player = Player()
                player.stop(100)
                player.tick(now)
                player.stop(now)
                self.assertEqual(player.fade_end, 110)
                self.assertEqual(player.request_start(now), now)
                player.tick(now)
                self.assertTrue(player.playing)

    def test_stop_after_playback_resumes_starts_new_fade(self):
        player = Player()
        player.stop(100)
        player.request_start(102)
        player.tick(110)
        self.assertTrue(player.playing)
        self.assertIsNone(player.fade_end)
        self.assertIsNone(player.pending_start)
        player.stop(120)
        self.assertEqual(player.request_start(122), 130)
        player.tick(129)
        self.assertFalse(player.playing)
        player.tick(130)
        self.assertTrue(player.playing)

if __name__ == "__main__":
    unittest.main()
