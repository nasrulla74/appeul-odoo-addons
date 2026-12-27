import { registry } from "@web/core/registry";
import { Interaction } from "@web/public/interaction";

class AppeulHomepageSection extends Interaction {
    static selector = "[data-appeul-section]";

    async willStart() {
        if (this.el.children.length) {
            return;
        }
        const section = encodeURIComponent(this.el.dataset.appeulSection);
        try {
            const response = await fetch(`/appeul/sections/${section}`);
            if (response.ok) {
                const template = document.createElement("template");
                template.innerHTML = await response.text();
                this.content = [...template.content.children];
            }
        } catch {
            // The section heading and the website's navigation remain available.
        }
    }

    start() {
        for (const element of this.content || []) {
            this.insert(element);
        }
    }
}

registry.category("public.interactions").add("appeul_website.homepage_section", AppeulHomepageSection);
