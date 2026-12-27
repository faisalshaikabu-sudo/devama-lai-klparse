"""Three small checks for the Task 3 payment calculation."""

import unittest
from decimal import Decimal

from payment_run import payment_for


class PaymentForTests(unittest.TestCase):
    def test_ten_kg(self):
        self.assertEqual(payment_for(Decimal("10")), Decimal("245.00"))

    def test_zero_kg(self):
        self.assertEqual(payment_for(Decimal("0")), Decimal("0.00"))

    def test_half_up_rounding(self):
        self.assertEqual(payment_for(Decimal("0.001")), Decimal("0.02"))


if __name__ == "__main__":
    unittest.main()
