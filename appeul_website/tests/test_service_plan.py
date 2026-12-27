from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase


class TestServicePlan(TransactionCase):

    def test_prices_require_separate_approval(self):
        plan = self.env.ref("appeul_website.plan_starter")
        self.assertFalse(plan.published)
        self.assertEqual(plan.pricing_mode, "quote")
        plan.write({"price": 1234, "price_approved": True})
        self.assertFalse(plan.price_approved)
        plan.price_approved = True
        self.assertTrue(plan.price_approved)
        plan.price = 2345
        self.assertFalse(plan.price_approved)

    def test_reject_invalid_limits(self):
        plan = self.env.ref("appeul_website.plan_starter")
        for values in ({"price": -1}, {"turnover_limit": 2_000_001}, {"transaction_limit": -1}):
            with self.subTest(values=values), self.assertRaises(ValidationError), self.env.cr.savepoint():
                plan.write(values)
