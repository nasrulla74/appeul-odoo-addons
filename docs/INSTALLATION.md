# Installation

1. In a local or staging environment, use Odoo Community 20.0 and append the absolute path to this repository's `addons` directory to your configured addon paths.
2. Update the Apps list and install **Appeul Corporate Website**. For CLI installation on a test database, use `bash scripts/install-test.sh`.
3. Open **Appeul Website > Website Activation**, select the intended website and enable the Appeul pages. Visit `/appeul` on that website to preview.
4. For upgrades, update the repository checkout and upgrade `appeul_website` through Odoo. The seed records use `noupdate` to preserve manager edits.

For a disabled website, the addon page routes normally return HTTP 404. Native pages that already use the same paths take precedence, and activation checks the namespace for conflicts.
