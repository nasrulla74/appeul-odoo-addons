from lxml import html

from odoo.tests import HttpCase, tagged


@tagged("post_install", "-at_install")
class TestWebsite(HttpCase):

    def test_activation_and_price_approval(self):
        site = self.env.ref("base.default_website")
        home_url = site.homepage_url
        self.assertEqual(self.url_open("/appeul").status_code, 404)
        site.appeul_enabled = True
        self.assertEqual(site.homepage_url, home_url)
        home = self.url_open("/appeul")
        self.assertIn("Professional Accounting", home.text)
        dom = html.fromstring(home.content)
        self.assertFalse(dom.xpath("//header[@id='top']"))
        self.assertFalse(dom.xpath("//footer[@id='bottom']"))
        css_paths = dom.xpath("//link[@rel='stylesheet' and contains(@href, '/web/assets/')]/@href")
        stylesheets = [self.url_open(path) for path in css_paths]
        self.assertTrue(any(".appeul-site" in item.text for item in stylesheets if item.ok))
        self.assertEqual(self.url_open("/appeul/about").status_code, 200)
        self.assertIn("Accounting Essentials", self.url_open("/appeul/products").text)

        path = "/appeul/products/accounting-essentials"
        plan = self.env.ref("appeul_website.plan_starter")
        plan.write({"published": True, "price": 987654.31, "pricing_mode": "fixed"})
        response = self.url_open(path)
        self.assertEqual(response.status_code, 200)
        self.assertIn("Starter", response.text)
        self.assertNotIn("987,654.31", response.text)
        site.appeul_show_prices = True
        self.assertNotIn("987,654.31", self.url_open(path).text)
        plan.price_approved = True
        self.assertIn("987,654.31", self.url_open(path).text)

        plan.active = False
        self.assertNotIn(">Starter<", self.url_open(path).text)
        self.env.ref("appeul_website.product_accounting_essentials").appeul_published = False
        self.assertEqual(self.url_open(path).status_code, 404)

    def test_native_menu_setup_keeps_existing_links(self):
        site = self.env.ref("base.default_website")
        site.appeul_enabled = True
        root = site.menu_id
        original = root.child_id
        site.action_appeul_add_navigation()
        configured = root.child_id
        self.assertTrue(original <= configured)
        self.assertIn("/appeul/products", configured.mapped("url"))
        site.action_appeul_add_navigation()
        self.assertEqual(configured, root.child_id)
        site.appeul_use_website_menu = True
        self.assertIn('href="/appeul/products"', self.url_open("/appeul").text)
