import unittest
from lending.kyc import mask_pan, mask_emirates_id, is_valid_pan

class TestKyc(unittest.TestCase):
    def test_mask_pan(self):
        self.assertEqual(mask_pan("AAAPZ1001K"), "XXXXX1001X")

    def test_invalid_pan(self):
        self.assertFalse(is_valid_pan("1234"))

    def test_mask_emirates_id(self):
        self.assertEqual(mask_emirates_id("784-1988-1234567-1"), "784-XXXX-XXXXXXX-1")
