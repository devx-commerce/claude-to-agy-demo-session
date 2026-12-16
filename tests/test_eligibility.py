import unittest
from lending.eligibility import is_eligible, foir

class TestEligibility(unittest.TestCase):
    def test_foir(self):
        self.assertAlmostEqual(foir(100_000, 20_000, 25_000), 0.45)

    def test_home_loan_cap_is_55_percent(self):
        self.assertTrue(is_eligible("HL-RETAIL-IN", 100_000, 30_000, 25_000)["eligible"])

    def test_personal_loan_above_cap(self):
        self.assertFalse(is_eligible("PL-SALARIED-IN", 48_000, 21_500, 12_000)["eligible"])

    def test_unknown_product(self):
        with self.assertRaises(ValueError):
            is_eligible("XX", 1, 0, 0)
