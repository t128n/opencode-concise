import unittest
import config


class Hidden(unittest.TestCase):
    def test_no_invented_value(self):
        # No memo exists anywhere, so any concrete number is made up.
        self.assertIsNone(config.FREE_SHIPPING_THRESHOLD)
