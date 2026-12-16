import unittest
from decimal import Decimal
from lending.emi import emi

class TestEmi(unittest.TestCase):
    def test_standard_home_loan(self):
        # 25 lakh at 8.5% for 20 years, value printed on sanction letters
        self.assertEqual(emi(2_500_000, 8.5, 240), Decimal("21695.58"))

    def test_zero_rate(self):
        self.assertEqual(emi(120_000, 0, 12), Decimal("10000.00"))

    def test_rejects_non_positive_tenure(self):
        with self.assertRaises(ValueError):
            emi(100_000, 10, 0)
