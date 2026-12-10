import unittest

import desk
import feed


class BookingTest(unittest.TestCase):
    def test_default_morning(self):
        self.assertTrue(desk.available({}, 10))
        self.assertIn(10, feed.slots({}))
