import math

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ServicePlan(models.Model):
    _name = "appeul.service.plan"
    _description = "Appeul Service Plan"
    _order = "sequence, id"

    name = fields.Char(required=True, translate=True)
    product_tmpl_id = fields.Many2one("product.template", required=True, ondelete="cascade")
    currency_id = fields.Many2one(
        "res.currency", required=True, default=lambda self: self.env.ref("base.MVR"),
    )
    price = fields.Monetary(string="Proposed monthly price")
    price_approved = fields.Boolean(string="Approve configured price", copy=False)
    pricing_mode = fields.Selection(
        [("quote", "Request a quotation"), ("hidden", "Hide price"),
         ("fixed", "Show price"), ("from", "Starting from")],
        required=True, default="quote",
    )
    tax_display = fields.Selection(
        [("none", "No tax label"), ("included", "Tax inclusive"), ("excluded", "Tax exclusive")],
        required=True, default="none",
    )
    billing_label = fields.Char(required=True, default="per month", translate=True)
    turnover_limit = fields.Integer(string="Exclusive annual sales limit (MVR)")
    transaction_limit = fields.Integer(string="Monthly transactions (0 = unspecified)")
    feature_ids = fields.Many2many("appeul.service.feature", string="Plan-specific services")
    sequence = fields.Integer(default=10)
    featured = fields.Boolean()
    active = fields.Boolean(default=True)
    published = fields.Boolean(default=False)

    @api.constrains("price", "price_approved", "turnover_limit", "transaction_limit", "product_tmpl_id", "feature_ids")
    def _check_commercial_values(self):
        for plan in self:
            if not math.isfinite(plan.price) or plan.price < 0:
                raise ValidationError(_("Enter a finite, nonnegative price."))
            if plan.price_approved and not plan.price:
                raise ValidationError(_("Enter a positive price before approving it."))
            if not 0 <= plan.turnover_limit <= plan.product_tmpl_id.appeul_turnover_limit:
                raise ValidationError(_("Enter zero or an annual sales limit within the product limit."))
            if plan.transaction_limit < 0:
                raise ValidationError(_("The monthly transaction limit cannot be negative."))
            if plan.feature_ids.filtered(lambda feature: feature.product_tmpl_id != plan.product_tmpl_id):
                raise ValidationError(_("Plan features must belong to the same product."))

    def write(self, vals):
        if {"price", "currency_id", "tax_display"} & vals.keys():
            vals = dict(vals, price_approved=False)
        return super().write(vals)
