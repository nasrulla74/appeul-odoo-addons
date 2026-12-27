#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
odoo_bin="${ODOO_BIN:-odoo}"
: "${ODOO_CONFIG:?Set ODOO_CONFIG to your local test Odoo configuration}"
: "${ODOO_CORE_ADDONS:?Set ODOO_CORE_ADDONS to the Odoo core addons path}"
: "${ODOO_TEST_DB:?Set ODOO_TEST_DB to a disposable test database name}"
if [[ ! "$ODOO_TEST_DB" =~ ^appeul_test_[a-zA-Z0-9_]+$ ]]; then
    echo "Use a disposable database named appeul_test_*." >&2
    exit 2
fi
if ! "$odoo_bin" --version | grep -Eq 'Odoo (Server )?20\.0([[:space:]-]|$)'; then
    echo "Odoo Community 20.0 is required." >&2
    exit 2
fi
exec "$odoo_bin" -c "$ODOO_CONFIG" -d "$ODOO_TEST_DB" \
    --addons-path="$ODOO_CORE_ADDONS,$root/addons" --stop-after-init --without-demo=all \
    -u appeul_website --test-tags /appeul_website
