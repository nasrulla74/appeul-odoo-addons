import re
from urllib.parse import urlencode

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

PREFIX = "/appeul"

SOCIAL_URLS = {
    "facebook": r"https://(?:www\.)?facebook\.com/([\w.]+)",
    "instagram": r"https://(?:www\.)?instagram\.com/((?:p|reel)/[\w-]+)",
    "tiktok": r"https://(?:www\.)?tiktok\.com/(@[\w.]+/video/([0-9]+))",
}


class Website(models.Model):
    _inherit = "website"

    appeul_enabled = fields.Boolean(string="Enable Appeul corporate pages")
    appeul_logo = fields.Image(string="Approved Appeul logo", max_width=1024, max_height=512)
    appeul_use_website_menu = fields.Boolean(string="Use this website's navigation menu")
    appeul_show_prices = fields.Boolean(string="Enable approved public prices")
    appeul_team_id = fields.Many2one("crm.team", string="Appeul intake team", check_company=True)
    appeul_privacy_url = fields.Char(string="Owner-managed privacy page")
    appeul_terms_url = fields.Char(string="Owner-managed terms page")
    appeul_footer_phone = fields.Char(string="Public phone")
    appeul_footer_email = fields.Char(string="Public email")
    appeul_facebook_url = fields.Char(string="Facebook Page URL")
    appeul_instagram_url = fields.Char(string="Instagram post or reel URL")
    appeul_tiktok_url = fields.Char(string="TikTok video URL")

    @api.constrains("appeul_facebook_url", "appeul_instagram_url", "appeul_tiktok_url")
    def _check_appeul_social_urls(self):
        for site in self:
            for provider in SOCIAL_URLS:
                url = site[f"appeul_{provider}_url"]
                if url and not site._appeul_social_match(provider, url):
                    raise ValidationError(_("Enter a public HTTPS URL for the Facebook Page, Instagram post or reel, or TikTok video."))

    def _appeul_social_match(self, provider, url):
        return re.fullmatch(SOCIAL_URLS[provider] + r"/?(?:[?#][^\s]*)?", url.strip(), re.ASCII)

    def _appeul_social_embeds(self):
        self.ensure_one()
        embeds = []
        for provider in SOCIAL_URLS:
            url = self[f"appeul_{provider}_url"]
            match = url and self._appeul_social_match(provider, url)
            if not match:
                continue
            if provider == "facebook":
                label = "Facebook"
                link = f"https://www.facebook.com/{match[1]}/"
                src = "https://www.facebook.com/plugins/page.php?" + urlencode({
                    "href": link, "tabs": "timeline", "width": 300, "height": 500,
                })
            elif provider == "instagram":
                label = "Instagram"
                link = f"https://www.instagram.com/{match[1]}/"
                src = link + "embed/"
            else:
                label = "TikTok"
                link = f"https://www.tiktok.com/{match[1]}"
                src = f"https://www.tiktok.com/player/v1/{match[2]}"
            embeds.append({"label": label, "url": link, "src": src})
        return embeds

    def _appeul_navigation(self, home):
        self.ensure_one()
        menus = self.menu_id.child_id
        home_links = menus.filtered(
            lambda menu: menu.is_visible and not menu.child_id and not menu.is_mega_menu
            and menu.url in ("/", PREFIX, PREFIX + "/")
        )
        primary = home_links.filtered(lambda menu: menu.url.rstrip("/") == home.rstrip("/"))[:1]
        return menus - (home_links - primary) if primary else menus

    @api.constrains("appeul_enabled", "appeul_privacy_url", "appeul_terms_url")
    def _check_appeul_settings(self):
        Page = self.env["website.page"].sudo()
        for site in self:
            for url in (site.appeul_privacy_url, site.appeul_terms_url):
                if url and (
                    not url.startswith("/") or url.startswith("//") or "\\" in url
                    or any(ord(char) <= 32 for char in url)
                ):
                    raise ValidationError(_("Enter a local website path, beginning with a single slash."))
            if site.appeul_enabled and Page.search_count([
                ("website_id", "in", [False, site.id]),
                "|", ("url", "=", PREFIX), ("url", "=like", PREFIX + "/%"),
            ], limit=1):
                raise ValidationError(_("Existing website pages use /appeul. Resolve these URLs before activation."))

    def action_appeul_add_navigation(self):
        """Add missing corporate links without editing shared or existing menus."""
        self.ensure_one()
        self.check_access("write")
        if not self.appeul_enabled or not self.menu_id:
            raise UserError(_("Enable Appeul and configure the website's root menu first."))
        existing = set(self.menu_id.child_id.mapped("url"))
        home = "/" if self.homepage_url == PREFIX else PREFIX
        links = [
            (_("Home"), home),
            (_("Products"), f"{PREFIX}/products"),
            (_("About Us"), f"{PREFIX}/about"),
            (_("Contact"), f"{PREFIX}/contact"),
        ]
        sequence = max(self.menu_id.child_id.mapped("sequence"), default=0)
        self.env["website.menu"].create([
            {
                "name": name,
                "manual_url": url,
                "website_id": self.id,
                "parent_id": self.menu_id.id,
                "sequence": sequence + position * 10,
            }
            for position, (name, url) in enumerate(links, 1)
            if url not in existing
        ])
