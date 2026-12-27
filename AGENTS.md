# Development instructions

- Verify models, access declarations, assets and XML IDs against Odoo Community 20.0 before introducing integrations.
- Keep changes in this repository and use native Odoo flows. Preserve website, company and CRM access boundaries.
- Keep draft prices behind manager access. Public price display requires a published plan, individual price approval, an explicit display mode and website approval.
- Keep new records upgrade-safe. Seed owner-editable product content with `noupdate` and use stable XML IDs.
- Test installation, upgrades and HTTP flows on an isolated database. Leave production deployments and main-branch merges to explicitly approved work.
