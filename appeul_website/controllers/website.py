from odoo import fields, http
from odoo.http import request
from odoo.tools import format_amount

PREFIX = "/appeul"


def existing_page():
    """Give native Website pages priority even if they were added after activation."""
    return request.env["ir.http"]._serve_page()


def current_site():
    site = request.env.website.sudo()
    if not site.appeul_enabled:
        raise request.not_found()
    return site


def catalog(site, slug=None, featured=False):
    domain = [
        ("active", "=", True), ("appeul_published", "=", True),
        ("type", "=", "service"), ("sale_ok", "=", True),
        ("company_id", "in", [False, site.company_id.id]),
        "|", ("appeul_website_ids", "=", False), ("appeul_website_ids", "in", [site.id]),
    ]
    if slug is not None:
        domain += [("appeul_slug", "=", slug)]
    if featured:
        domain += [("appeul_featured", "=", True)]
    return request.env["product.template"].sudo().search(
        domain, order="appeul_sequence, name, id", limit=1 if slug is not None else None,
    )


def public_product(product):
    url = f"{PREFIX}/products/{product.appeul_slug}"
    return {
        "name": product.name,
        "category": product.categ_id.name,
        "category_id": product.categ_id.id,
        "headline": product.appeul_headline,
        "subtitle": product.appeul_subtitle,
        "summary": product.appeul_summary,
        "audience": (product.appeul_audience or "").splitlines(),
        "turnover_limit": product.appeul_turnover_limit,
        "url": url,
        "apply_url": f"{url}/apply",
    }


def published_plans(product):
    return product.appeul_plan_ids.filtered(lambda plan: plan.active and plan.published)


def public_faqs(product):
    return [(faq.name, faq.answer) for faq in product.appeul_faq_ids if faq.active and faq.published]


def featured_catalog(site):
    products = catalog(site, featured=True)
    cards = []
    for product in products:
        card = public_product(product)
        card["price"] = next((
            price for plan in published_plans(product)
            if (price := public_plan(site, plan))["amount"]
        ), None)
        cards.append(card)
    return products, cards


def public_plan(site, plan):
    mode = plan.pricing_mode
    amount = None
    # Keep prices out of the template context unless both approvals are present.
    if site.appeul_show_prices and plan.price_approved and mode in ("fixed", "from"):
        amount = format_amount(request.env, plan.price, plan.currency_id)
    return {
        "id": plan.id, "name": plan.name, "featured": plan.featured,
        "amount": amount, "starting_from": mode == "from",
        "show_quote": mode != "hidden", "billing_label": plan.billing_label,
        "tax_display": plan.tax_display,
        "turnover_limit": min(plan.turnover_limit, plan.product_tmpl_id.appeul_turnover_limit)
        if plan.turnover_limit else 0,
        "transaction_limit": plan.transaction_limit,
        "features": [
            feature.name for feature in plan.feature_ids
            if feature.active and feature.published and feature.kind != "excluded"
            and feature.product_tmpl_id == plan.product_tmpl_id
        ],
    }


def render(page, site, **values):
    first_product = catalog(site)[:1]
    home = "/" if site.homepage_url == PREFIX else PREFIX
    links = {
        "appeul_logo": bool(site.appeul_logo),
        "appeul_logo_url": f"{PREFIX}/logo",
        "appeul_home": home,
        "appeul_use_menu": site.appeul_use_website_menu,
        "appeul_menu": request.env.website._appeul_navigation(home) if site.appeul_use_website_menu else (),
        "appeul_footer_phone": site.appeul_footer_phone,
        "appeul_footer_email": site.appeul_footer_email,
        "appeul_copyright_year": fields.Date.today().year,
        "appeul_social_embeds": site._appeul_social_embeds(),
        "appeul_privacy": site.appeul_privacy_url,
        "appeul_terms": site.appeul_terms_url,
        "appeul_start": public_product(first_product)["apply_url"] if first_product else f"{PREFIX}/contact",
        "appeul_footer_product": public_product(first_product) if first_product else None,
    }
    return request.render(f"appeul_website.{page}", {**links, **values})


class AppeulWebsite(http.Controller):

    @http.route(PREFIX, auth="public", website=True, methods=["GET"], sitemap=False)
    def home(self):
        page = existing_page()
        if page:
            return page
        site = current_site()
        _, cards = featured_catalog(site)
        return render("homepage", site, product=cards[0] if cards else None, homepage_cards=cards)

    @http.route(PREFIX + "/sections/<string:section>", auth="public", website=True,
                methods=["GET"], sitemap=False)
    def homepage_section(self, section):
        site = current_site()
        views = {
            "products": "homepage_product_cards",
            "featured": "homepage_featured_card",
            "pricing": "plan_cards",
            "faq": "faq_items",
        }
        if section not in views:
            raise request.not_found()
        featured, cards = featured_catalog(site)
        product = featured[:1]
        values = {"homepage_cards": cards, "product": cards[0] if cards else None, "plans": [], "faqs": []}
        if product and section == "pricing":
            values["plans"] = [public_plan(site, plan) for plan in published_plans(product)]
        if product and section == "faq":
            values["faqs"] = public_faqs(product)
        return request.render(f"appeul_website.{views[section]}", values)

    @http.route(PREFIX + "/products", auth="public", website=True, methods=["GET"], sitemap=False)
    def products(self, category=None, **kwargs):
        page = existing_page()
        if page:
            return page
        site = current_site()
        products = [public_product(product) for product in catalog(site)]
        categories = sorted(
            {(product["category_id"], product["category"]) for product in products},
            key=lambda item: item[1],
        )
        category_ids = {str(category_id) for category_id, name in categories}
        active_category = category if category in category_ids else None
        if active_category:
            products = [product for product in products if str(product["category_id"]) == active_category]
        return render("products", site, products=products, categories=categories,
                      active_category=active_category)

    @http.route(PREFIX + "/products/<string:slug>", auth="public", website=True,
                methods=["GET"], sitemap=False)
    def product(self, slug):
        page = existing_page()
        if page:
            return page
        site = current_site()
        product = catalog(site, slug)
        if not product:
            raise request.not_found()
        return render(
            "product_detail", site, product=public_product(product),
            features=[
                (feature.kind, feature.name) for feature in product.appeul_feature_ids
                if feature.active and feature.published
            ],
            plans=[public_plan(site, plan) for plan in published_plans(product)],
            faqs=public_faqs(product),
        )

    @http.route(PREFIX + "/about", auth="public", website=True, methods=["GET"], sitemap=False)
    def about(self):
        page = existing_page()
        if page:
            return page
        return render("about", current_site())

    @http.route(PREFIX + "/logo", auth="public", website=True, methods=["GET"], sitemap=False)
    def logo(self):
        page = existing_page()
        if page:
            return page
        site = current_site()
        if not site.appeul_logo:
            raise request.not_found()
        return request.env["ir.binary"]._get_image_stream_from(site, "appeul_logo").get_response()
