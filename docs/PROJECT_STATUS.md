# Project Status

## Homepage and Website Builder review

The homepage phase started from clean `main` at `3a047e2` in `nasrulla74/appeul-odoo-addons`. Work is on `feature/appeul-homepage-builder`. The existing add-on already provides the catalog, eligibility and CRM intake. This phase updates the homepage, reusable Website Builder blocks and featured product selection.

The routes remain under `/appeul` so the native homepage and unrelated website routes can continue to operate. Appeul must be activated on the selected website. Catalog sections use the same site, company and publication filters as the existing public catalog. Public prices still require plan publication, individual approval, an explicit display mode and website approval.

Verification used a disposable Odoo Community 20.0-20261223 instance with PostgreSQL 17 and the manifest dependencies `website`, `product`, `crm`, `sale_management`, `sale_crm` and `mail`. The installation run completed with 13 post-install tests and zero failures. The upgrade run completed with four website post-install tests and zero failures. A website-specific block saved through Odoo's editor persistence API survived the upgrade and rendered in Chrome. All nine blocks rendered in the native Website Builder chooser. Headless Chrome checked the homepage at 360, 390, 768, 1024, 1440 and 1920 pixels, including primary action visibility, horizontal overflow, mobile navigation and dynamic FAQ rendering.

The screenshots use the wordmark fallback because the isolated test site has no owner-supplied logo. Review approved logo and footer details on staging. Lighthouse and the full later-phase CRM and backend visual acceptance suite remain pending. Owner approval is required before beginning the next phase or merging and deploying this branch.

Phase 1 covers the standalone addon, opt-in corporate pages and editable navigation. Phase 2 covers the product catalog, features, pricing configuration and FAQs. Phase 3 covers eligibility, CRM intake and native Sales quotation preparation.

The starter plans are named Starter, Growth and Plus. All three are drafts. Prices and specific plan limits were absent from the supplied brief, so plan amounts are unset for commercial purposes, and only the product's MVR 2 million cutoff applies initially. The official logo is pending and the draft uses a text wordmark. Owner validation of legal content, commercial settings and production activation is pending.

The addon was installed and upgraded on the official Odoo Community 20.0-20261223 image with PostgreSQL 17. The Odoo suite passed all 11 tests, including frontend asset compilation, public price gating, native menu setup, CSRF checks, CRM replay protection and the Sales quotation handoff.

Headless Chrome verified the desktop and mobile layouts, native homepage routing, mobile menu and live eligibility preview. A separate contact-form smoke test created one CRM record and reached the confirmation page. The configured GitHub repository was verified as private.
