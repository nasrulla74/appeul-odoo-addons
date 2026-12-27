from lxml import html

from odoo.tests import HttpCase, tagged


@tagged("post_install", "-at_install")
class TestCrmIntake(HttpCase):

    def test_application_validates_csrf_and_creates_one_lead(self):
        site = self.env.ref("base.default_website")
        site.appeul_enabled = True
        path = "/appeul/products/accounting-essentials/apply"
        self.assertEqual(self.url_open(path, data={"name": "Test Applicant"}).status_code, 400)
        response = self.url_open(path)
        self.assertEqual(response.status_code, 200)
        doc = html.fromstring(response.content)
        data = {
            field: doc.xpath(f"//input[@name='{field}']/@value")[0]
            for field in ("csrf_token", "submission_key")
        }
        data.update({
            "name": "Test Applicant", "email": "appeul-test@example.com",
            "annual_sales": "2000000", "message": "<b>plain text</b>",
        })
        withheld_plan = self.env.ref("appeul_website.plan_starter")
        bad_selection = self.url_open(path, data=dict(data, plan=str(withheld_plan.id)))
        self.assertEqual(bad_selection.status_code, 422)
        self.assertEqual(self.url_open(path, data=data, allow_redirects=False).status_code, 303)
        self.assertEqual(self.url_open(path, data=data, allow_redirects=False).status_code, 303)
        leads = self.env["crm.lead"].search([("email_from", "=", data["email"])])
        self.assertEqual(len(leads), 1)
        self.assertEqual(leads.appeul_assessment, "review")
        self.assertEqual(leads.appeul_website_id, site)
        self.assertIn("&lt;b&gt;", leads.description)

        customer = self.env["res.partner"].create({"name": data["name"], "email": data["email"]})
        leads.write({"partner_id": customer.id, "type": "opportunity"})
        action = leads.action_sale_quotations_new()
        self.assertEqual(action["res_model"], "sale.order")
        self.assertEqual(action["context"]["default_opportunity_id"], leads.id)
        self.assertEqual(action["context"]["default_partner_id"], customer.id)
