import unittest
from decimal import Decimal
from lending.murabaha import selling_price, instalment

class TestMurabaha(unittest.TestCase):
    def test_selling_price_flat_profit(self):
        self.assertEqual(selling_price(145_000, 3.99, 48), Decimal("168142.00"))

    def test_instalment(self):
        self.assertEqual(instalment(145_000, 3.99, 48), Decimal("3502.96"))
