# Security

Public requests resolve the website and commercial records server-side. Custom configuration models use Odoo 20.0 system administrator access. The catalog and forms expose explicit presentation fields. Draft prices are absent from render contexts unless the plan and site both permit their display.

Public submissions use Odoo HTTP CSRF checks, a scoped expiring session token, an allowlist of bounded fields, a honeypot, a short successful-submission interval, and database uniqueness to suppress replay. The session keeps up to eight recent form scopes. Each scope is tied to the website and form URL. Quotation and CRM access use Odoo's internal roles.

Deploy proxy rate and size limits to handle automated clients that rotate sessions. Treat submitted contact and turnover data as CRM personal data. Restrict CRM access, set an owner-approved retention policy, and use Odoo's CRM record management to remove data under that policy. Keep marketing, analytics and outbound email settings under owner control.
