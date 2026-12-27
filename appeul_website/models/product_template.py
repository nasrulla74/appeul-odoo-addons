import re

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

from ..services.eligibility import MAX_ANNUAL_SALES


class ProductTemplate(models.Model):
    _inherit = "product.template"

    appeul_published = fields.Boolean(string="Publish in Appeul catalog")
    appeul_featured = fields.Boolean(string="Feature on Appeul homepage")
    appeul_website_ids = fields.Many2many("website", string="Limit to websites")
    appeul_slug = fields.Char(string="Catalog URL key", copy=False)
    appeul_subtitle = fields.Char(translate=True)
    appeul_headline = fields.Char(translate=True)
    appeul_summary = fields.Text(translate=True)
    appeul_audience = fields.Text(translate=True)
    appeul_sequence = fields.Integer(default=10)
    appeul_turnover_limit = fields.Integer(
        string="Exclusive annual sales limit (MVR)", default=MAX_ANNUAL_SALES
    )
    appeul_plan_ids = fields.One2many("appeul.service.plan", "product_tmpl_id")
    appeul_feature_ids = fields.One2many("appeul.service.feature", "product_tmpl_id")
    appeul_faq_ids = fields.One2many("appeul.service.faq", "product_tmpl_id")

    _appeul_slug_unique = models.Constraint(
        "UNIQUE(appeul_slug)", "The Appeul catalog URL key must be unique."
    )

    @api.constrains("appeul_published", "appeul_slug", "appeul_turnover_limit", "type", "sale_ok")
    def _check_appeul_catalog(self):
        for product in self:
            if product.appeul_slug and not re.fullmatch(
                r"[a-z0-9]+(?:-[a-z0-9]+)*", product.appeul_slug
            ):
                raise ValidationError(_("Use lowercase letters, digits and single hyphens in the URL key."))
            if product.appeul_published and (
                not product.appeul_slug or product.type != "service" or not product.sale_ok
            ):
                raise ValidationError(_("Publish a sellable service with a catalog URL key."))
            if not 0 < product.appeul_turnover_limit <= MAX_ANNUAL_SALES:
                raise ValidationError(_("The standard package limit must be between MVR 1 and 2,000,000."))
