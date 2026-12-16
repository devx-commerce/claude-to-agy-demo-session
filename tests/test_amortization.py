import unittest
from decimal import Decimal
from lending.amortization import schedule

class TestSchedule(unittest.TestCase):
    def test_row_count(self):
        self.assertEqual(len(schedule(500_000, 10.5, 36)), 36)

    def test_schedule_closes_to_zero_for_25_year_loan(self):
        # LOS-1423: customer complaint, last instalment leaves ₹1.07 unpaid on a 25-year loan.
        rows = schedule(7_500_000, 8.5, 300)
        self.assertEqual(rows[-1]["closing"], Decimal("0.00"))
