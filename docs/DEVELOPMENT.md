# Development

Use the Odoo Community 20.0 branch and a PostgreSQL 16 or later test database. Put the Odoo core addon directory and this repository's `addons` directory on the addon path. Python, PostgreSQL and asset tooling should match the chosen Odoo build. The local scripts validate the Odoo series.

The public catalog uses product URL keys. Keep published keys stable and arrange a website redirect before changing them. Add products and categories with ORM records. Add public fields through the explicit render dictionaries in the controller. Price approval, active state and website scope are checked server-side.

Use the palette in `static/src/scss/variables.scss`. Scope CSS to `.appeul-site`. The locally hosted webfont is from the [Inter project](https://github.com/rsms/inter). The SIL OFL notice is included with it. Preserve the font's OFL notice when redistributing it.
