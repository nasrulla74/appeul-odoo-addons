from odoo import fields, models


class ServiceFeature(models.Model):
    _name = "appeul.service.feature"
    _description = "Appeul Service Feature"
    _order = "sequence, id"

    name = fields.Char(required=True, translate=True)
    product_tmpl_id = fields.Many2one("product.template", required=True, ondelete="cascade")
    kind = fields.Selection(
        [("included", "Included"), ("optional", "Optional"), ("excluded", "Excluded")],
        required=True, default="included",
    )
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    published = fields.Boolean(default=False)
