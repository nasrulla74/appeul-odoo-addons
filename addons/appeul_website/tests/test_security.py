from odoo.exceptions import AccessError, ValidationError
from odoo.tests import TransactionCase


class TestSecurity(TransactionCase):

    def test_public_cannot_read_plan(self):
        user = self.env.ref("base.public_user")
        plan = self.env.ref("appeul_website.plan_starter").with_user(user)
        with self.assertRaises(AccessError):
            plan.read(["name", "price"])

    def test_reject_external_legal_links(self):
        site = self.env.ref("base.default_website")
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            site.appeul_terms_url = "//example.com/terms"
