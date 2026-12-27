import re
from decimal import Decimal

MAX_ANNUAL_SALES = 2_000_000


def parse_turnover(value):
    """Accept nonnegative MVR amounts with up to two decimal places."""
    if not isinstance(value, str) or len(value) > 16:
        raise ValueError("Invalid annual sales amount")
    value = value.strip()
    if not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,2})?", value):
        raise ValueError("Invalid annual sales amount")
    return Decimal(value)


def assessment(turnover, product_limit, plan_limit=0, transactions=None, transaction_limit=0):
    effective_limit = min(MAX_ANNUAL_SALES, product_limit, plan_limit or product_limit)
    if turnover >= effective_limit:
        return "review"
    if transaction_limit and (transactions is None or transactions > transaction_limit):
        return "review"
    return "eligible"
