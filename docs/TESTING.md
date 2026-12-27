# Testing

Use an isolated PostgreSQL database whose name starts with `appeul_test_`. Set `ODOO_BIN`, `ODOO_CORE_ADDONS`, `ODOO_CONFIG` and `ODOO_TEST_DB` per `.env.example`. Run `bash scripts/install-test.sh`, `bash scripts/upgrade-test.sh` and `bash scripts/run-tests.sh`. The last command selects the addon's Odoo tests.

The suite covers product and plan seed data, strict turnover limits, configuration validation, public model access, publication and price approval, CSRF, intake persistence and replay handling. Before deployment, use staging to check keyboard navigation, mobile menu behavior, legal links, template editing, translations, SMTP behavior and the full user-role quotation workflow. Verify that the reverse proxy does not cache personalized form responses.
