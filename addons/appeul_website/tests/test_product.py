from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase


class TestProduct(TransactionCase):

    def test_seed_is_sellable_service(self):
        product = self.env.ref("appeul_website.product_accounting_essentials")
        self.assertEqual(product.type, "service")
        self.assertTrue(product.sale_ok)
        self.assertTrue(product.appeul_published)
        self.assertEqual(len(product.appeul_plan_ids), 3)

    def test_bad_slug_and_limit(self):
        product = self.env.ref("appeul_website.product_accounting_essentials")
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            product.appeul_slug = "../bad"
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            product.appeul_turnover_limit = 2_000_001
