# Deployment

Run the installation and upgrade gates first in an isolated Odoo Community 20.0 environment. Stage the addon on a copy of the intended database, confirm existing pages and menus, and verify the deployment-specific Website, CRM and Sales settings. Back up the database and filestore before the approved upgrade and retain the previous addon revision.

Configure TLS, trusted proxy headers, request body limits and rate limiting for the public POST routes. Confirm logs omit request bodies and form contents. For rollback, disable Appeul pages for the website and restore the previous homepage URL if it was changed. Use a tested database and filestore restore if a deployment rollback requires reversing a schema change.

Launch needs explicit owner approval for production deployment, the Homepage switch, published offers and draft price approval. Keep this repository private.
