from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

PREFIX = "/appeul"


class Website(models.Model):
    _inherit = "website"

    appeul_enabled = fields.Boolean(string="Enable Appeul corporate pages")
    appeul_logo = fields.Image(string="Approved Appeul logo", max_width=1024, max_height=512)
    appeul_use_website_menu = fields.Boolean(string="Use this website's navigation menu")
    appeul_show_prices = fields.Boolean(string="Enable approved public prices")
    appeul_team_id = fields.Many2one("crm.team", string="Appeul intake team", check_company=True)
    appeul_privacy_url = fields.Char(string="Owner-managed privacy page")
    appeul_terms_url = fields.Char(string="Owner-managed terms page")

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
