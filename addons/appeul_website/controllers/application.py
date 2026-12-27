import re
import secrets
import time

from markupsafe import Markup
from psycopg2.errors import UniqueViolation

from odoo import _, http
from odoo.http import request
from odoo.tools import email_normalize

from ..services.eligibility import assessment, parse_turnover
from .website import PREFIX, catalog, current_site, existing_page, public_product, published_plans, render

FIELD_LIMITS = {
    "name": 120, "email": 254, "business": 160, "phone": 60,
    "message": 3000, "annual_sales": 16, "transactions": 9, "plan": 12,
}
FORM_LIFETIME = 3600
SUBMISSION_INTERVAL = 15


class AppeulApplication(http.Controller):

    @http.route(PREFIX + "/contact", auth="public", website=True, type="http",
                methods=["GET", "POST"], csrf=True, sitemap=False)
    def contact(self, **params):
        return self._form("contact", params)

    @http.route(PREFIX + "/products/<string:slug>/apply", auth="public", website=True,
                type="http", methods=["GET", "POST"], csrf=True, sitemap=False)
    def apply(self, slug, **params):
        return self._form("application", params, slug=slug)

    @http.route(PREFIX + "/thank-you", auth="public", website=True, methods=["GET"], sitemap=False)
    def thank_you(self):
        page = existing_page()
        if page:
            return page
        return render("thank_you", current_site())

    def _form(self, kind, params, slug=None):
        posting = request.httprequest.method == "POST"
        page = existing_page()
        if page:
            if posting:
                raise request.not_found()
            return page
        site = current_site()
        product = catalog(site, slug) if slug else None
        if slug and not product:
            raise request.not_found()
        plans = published_plans(product) if product else ()
        scope = f"{site.id}:{kind}:{slug or ''}"
        values = {}
        errors = []
        now = int(time.time())
        status = 200
        session = request.session
        forms = {
            key: candidate for key, candidate in session.get("appeul_forms", {}).items()
            if now - candidate["created"] <= FORM_LIFETIME
        }
        form = forms.get(scope)
        if posting:
            params = request.httprequest.form
            if params.get("website_url"):
                return request.redirect(PREFIX + "/thank-you", code=303)
            submitted_key = params.get("submission_key", "")
            if (
                not form
                or not isinstance(submitted_key, str) or submitted_key != form["key"]
            ):
                errors.append(_("This form expired. Please review your details and submit again."))
            for field, limit in FIELD_LIMITS.items():
                value = params.get(field, "")
                if not isinstance(value, str) or len(value) > limit or "\x00" in value:
                    errors.append(_("One or more fields exceed the allowed length or contain invalid characters."))
                    continue
                values[field] = value.strip()
            if not values.get("name"):
                errors.append(_("Enter your name."))
            email = email_normalize(values.get("email") or "")
            if not email:
                errors.append(_("Enter a valid email address."))
            if not product and not values.get("message"):
                errors.append(_("Enter a message."))
            details = self._application_values(product, plans, values, errors) if product else {}
            Lead = request.env["crm.lead"].sudo().with_company(site.company_id)
            if not errors and Lead.search_count([("appeul_submission_key", "=", form["key"])], limit=1):
                return request.redirect(PREFIX + "/thank-you", code=303)
            if not errors and now - session.get("appeul_last_submission", 0) < SUBMISSION_INTERVAL:
                errors.append(_("Please wait a few seconds before sending another request."))
                status = 429
            if not errors:
                self._create_lead(Lead, site, product, values, email, details, form["key"])
                forms[scope] = dict(form, submitted=True)
                session["appeul_forms"] = forms
                session["appeul_last_submission"] = now
                return request.redirect(PREFIX + "/thank-you", code=303)
            status = status if status == 429 else 422
        else:
            selected = params.get("plan")
            if any(str(plan.id) == selected for plan in plans):
                values["plan"] = selected

        if not form or (not posting and form.get("submitted")):
            form = {"key": secrets.token_urlsafe(32), "created": now}
            forms[scope] = form
            session["appeul_forms"] = dict(list(forms.items())[-8:])
        public = public_product(product) if product else None
        response = render(
            kind, site, product=public, values=values, errors=errors,
            plans=[(plan.id, plan.name, plan.turnover_limit, plan.transaction_limit) for plan in plans],
            submission_key=form["key"], form_url=public["apply_url"] if public else PREFIX + "/contact",
        )
        response.status_code = status
        response.headers["Cache-Control"] = "private, no-store"
        return response

    def _application_values(self, product, plans, values, errors):
        chosen = values.get("plan")
        plan = next((item for item in plans if str(item.id) == chosen), None)
        if chosen and not plan:
            errors.append(_("Choose an available service plan."))
        try:
            annual_sales = parse_turnover(values.get("annual_sales"))
        except ValueError:
            errors.append(_("Enter annual sales in MVR using up to two decimal places."))
            return {}
        raw_transactions = values.get("transactions", "")
        if raw_transactions and not re.fullmatch(r"[0-9]{1,9}", raw_transactions):
            errors.append(_("Enter a whole, nonnegative number of monthly transactions."))
            return {}
        transactions = int(raw_transactions) if raw_transactions else None
        return {
            "appeul_product_id": product.id,
            "appeul_plan_id": plan.id if plan else False,
            "appeul_plan_name": plan.name if plan else False,
            "appeul_turnover": float(annual_sales),
            "appeul_currency_id": request.env.ref("base.MVR").id,
            "appeul_transactions": transactions or 0,
            "appeul_transactions_known": transactions is not None,
            "appeul_assessment": assessment(
                annual_sales, product.appeul_turnover_limit, plan.turnover_limit if plan else 0,
                transactions, plan.transaction_limit if plan else 0,
            ),
        }

    def _create_lead(self, Lead, site, product, values, email, details, key):
        business = values.get("business") or values["name"]
        subject = product.name if product else _("Website enquiry")
        message = Markup("<p>{}</p>").format(values.get("message", ""))
        try:
            with request.env.cr.savepoint():
                Lead.create({
                    "name": f"{subject} - {business}",
                    "type": "lead" if site.appeul_team_id.use_leads else "opportunity",
                    "company_id": site.company_id.id, "team_id": site.appeul_team_id.id,
                    "user_id": False,
                    "contact_name": values["name"], "partner_name": values.get("business"),
                    "email_from": email, "phone": values.get("phone"), "description": message,
                    "appeul_website_id": site.id, "appeul_submission_key": key,
                    **details,
                })
        except UniqueViolation as error:
            if error.diag.constraint_name != "crm_lead_appeul_submission_unique":
                raise
