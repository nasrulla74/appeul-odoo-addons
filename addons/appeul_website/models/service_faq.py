from odoo import fields, models


class ServiceFaq(models.Model):
    _name = "appeul.service.faq"
    _description = "Appeul Service FAQ"
    _order = "sequence, id"

    product_tmpl_id = fields.Many2one("product.template", required=True, ondelete="cascade")
    name = fields.Char(string="Question", required=True, translate=True)
    answer = fields.Text(required=True, translate=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    published = fields.Boolean(default=False)
