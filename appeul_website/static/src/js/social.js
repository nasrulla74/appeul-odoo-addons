/** @odoo-module **/

document.addEventListener("toggle", (event) => {
    const panel = event.target;
    if (!panel.matches(".appeul-social[data-embed-url]") || !panel.open
        || panel.querySelector("iframe")) {
        return;
    }
    const frame = document.createElement("iframe");
    frame.title = panel.dataset.embedTitle;
    frame.referrerPolicy = "strict-origin-when-cross-origin";
    frame.allowFullscreen = true;
    frame.src = panel.dataset.embedUrl;
    panel.append(frame);
}, true);
