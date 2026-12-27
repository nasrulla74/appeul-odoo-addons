from lxml import html

from odoo.exceptions import ValidationError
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
        self.assertIn("Focus on your business", home.text)
        dom = html.fromstring(home.content)
        self.assertFalse(dom.xpath("//header[@id='top']"))
        self.assertFalse(dom.xpath("//footer[@id='bottom']"))
        css_paths = dom.xpath("//link[@rel='stylesheet' and contains(@href, '/web/assets/')]/@href")
        stylesheets = [self.url_open(path) for path in css_paths]
        self.assertTrue(any(".appeul-site" in item.text for item in stylesheets if item.ok))
        self.assertEqual(self.url_open("/appeul/about").status_code, 200)
        self.assertIn("Accounting Essentials", self.url_open("/appeul/products").text)
        self.assertIn("Accounting Essentials", home.text)
        self.assertNotIn("987,654.31", home.text)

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
        self.assertIn("987,654.31", self.url_open("/appeul").text)

        plan.active = False
        self.assertNotIn(">Starter<", self.url_open(path).text)
        self.env.ref("appeul_website.product_accounting_essentials").appeul_published = False
        self.assertEqual(self.url_open(path).status_code, 404)

    def test_homepage_featured_sections(self):
        site = self.env.ref("base.default_website")
        self.assertEqual(self.url_open("/appeul/sections/products").status_code, 404)
        site.appeul_enabled = True
        path = "/appeul/sections/featured"
        self.assertIn("Accounting Essentials", self.url_open(path).text)
        product = self.env.ref("appeul_website.product_accounting_essentials")
        product.appeul_featured = False
        self.assertNotIn("Accounting Essentials", self.url_open(path).text)
        self.assertIn("Accounting Essentials", self.url_open("/appeul/products").text)
        self.assertEqual(self.url_open("/appeul/sections/unknown").status_code, 404)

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
        dom = html.fromstring(self.url_open("/appeul").content)
        links = dom.xpath("//ul[contains(@class, 'navbar-nav')]/li/a")
        self.assertIn("/appeul/products", [link.get("href") for link in links])
        self.assertTrue(all("nav-link" in link.get("class", "").split() for link in links))
        self.assertEqual(sum(link.get("href") in ("/", "/appeul") for link in links), 1)

    def test_footer_social_sources(self):
        site = self.env.ref("base.default_website")
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            site.appeul_tiktok_url = "https://www.tiktok.com.example/@user/video/123"
        site.write({
            "appeul_enabled": True,
            "appeul_facebook_url": "https://www.facebook.com/appeul/",
            "appeul_instagram_url": "https://www.instagram.com/reel/ABC_123/?igsh=share",
            "appeul_tiktok_url": "https://www.tiktok.com/@appeul/video/123",
        })
        dom = html.fromstring(self.url_open("/appeul").content)
        footer = dom.xpath("//footer[@class='appeul-footer']")[0]
        embeds = footer.xpath(".//details/@data-embed-url")
        self.assertEqual(len(embeds), 3)
        self.assertIn("tabs=timeline", embeds[0])
        self.assertEqual(embeds[1], "https://www.instagram.com/reel/ABC_123/embed/")
        self.assertEqual(embeds[2], "https://www.tiktok.com/player/v1/123")
        self.assertFalse(footer.xpath(".//iframe"))
