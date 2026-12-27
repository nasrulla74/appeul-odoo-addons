# Architecture

The addon extends `product.template`, `website` and `crm.lead`. Its own ORM models store plan pricing and scope, grouped service features, and product FAQs. Products use Odoo categories and can be restricted to websites. Public lookup also checks product company, saleability, active state and publication.

The corporate routes use the `/appeul` namespace. Native Website owns the root route and continues to serve existing pages, including legal content. There is a per-website activation switch. Web pages consume a minimal rendering context rather than exposing model records and commercial fields. The form posts to the same website and product URL and creates a CRM record against that website's company. Odoo's Sales workflow handles subsequent quotations.

The Community dependencies are Website, Product, CRM, Sales Management, Discuss and `sale_crm`. Sales brings its upstream payment infrastructure as a transitive dependency. There is no addon dependency on Website Sale or a payment provider. The last dependency ensures the standard opportunity-to-quotation action and relation are installed. Native Website Builder provides optional page sections and an Appeul catalog snippet. SCSS and the eligibility preview load via `web.assets_frontend`.

Target interfaces verified against the official 20.0 source include the final release version, `ir.access`, service product type, `base.MVR`, Website root dispatch and page lookup, Website navigation and snippet configuration, and the CRM quotation action. See the [20.0 Community source](https://github.com/odoo/odoo/tree/20.0).
