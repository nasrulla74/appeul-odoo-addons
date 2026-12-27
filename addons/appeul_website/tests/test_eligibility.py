from decimal import Decimal

from odoo.tests import TransactionCase

from ..services.eligibility import assessment, parse_turnover


class TestEligibility(TransactionCase):

    def test_strict_maximum(self):
        self.assertEqual(assessment(Decimal("1999999.99"), 2_000_000), "eligible")
        self.assertEqual(assessment(Decimal("2000000.00"), 2_000_000), "review")
        self.assertEqual(assessment(Decimal("100001"), 2_000_000, 100_000), "review")

    def test_volume_and_bad_input(self):
        self.assertEqual(assessment(0, 2_000_000, transactions=10, transaction_limit=10), "eligible")
        self.assertEqual(assessment(0, 2_000_000, transactions=None, transaction_limit=10), "review")
        self.assertEqual(assessment(0, 2_000_000, transactions=11, transaction_limit=10), "review")
        self.assertEqual(parse_turnover("0.10"), Decimal("0.10"))
        for value in (None, "-1", "1e6", "NaN", "1,000", "1.001", "?", "1" * 20):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_turnover(value)
