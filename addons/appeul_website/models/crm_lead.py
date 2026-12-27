from odoo import fields, models


class CrmLead(models.Model):
    _inherit = "crm.lead"

    appeul_website_id = fields.Many2one("website", readonly=True, copy=False)
    appeul_product_id = fields.Many2one("product.template", readonly=True, copy=False)
    appeul_plan_id = fields.Many2one("appeul.service.plan", readonly=True, copy=False,
                                    groups="base.group_system")
    appeul_plan_name = fields.Char(string="Requested plan", readonly=True, copy=False)
    appeul_transactions_known = fields.Boolean(readonly=True, copy=False)
    appeul_turnover = fields.Monetary(
        currency_field="appeul_currency_id", readonly=True, copy=False,
    )
    appeul_currency_id = fields.Many2one("res.currency", readonly=True, copy=False)
    appeul_transactions = fields.Integer(readonly=True, copy=False)
    appeul_assessment = fields.Selection(
        [("eligible", "Standard package candidate"), ("review", "Manual review")],
        readonly=True, copy=False,
    )
    appeul_submission_key = fields.Char(copy=False, groups="base.group_system")
    _appeul_submission_unique = models.Constraint(
        "UNIQUE(appeul_submission_key)", "This Appeul submission has already been received."
    )
