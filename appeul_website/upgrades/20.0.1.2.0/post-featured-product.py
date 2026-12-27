from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    product = env.ref("appeul_website.product_accounting_essentials", raise_if_not_found=False)
    if product and product.exists():
        product.appeul_featured = True
