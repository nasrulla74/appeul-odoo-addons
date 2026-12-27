/** @odoo-module **/

function updateEligibility(form) {
    const annualSales = form.elements.annual_sales.value;
    const output = form.querySelector(".appeul-eligibility");
    const transactions = form.elements.transactions.value;
    if (!/^[0-9]{1,12}(\.[0-9]{1,2})?$/.test(annualSales)
        || (transactions && !/^[0-9]{1,9}$/.test(transactions))) {
        output.textContent = "";
        return;
    }
    const selected = form.elements.plan?.selectedOptions[0];
    const productLimit = Number(form.dataset.turnoverLimit);
    const planLimit = Number(selected?.dataset.turnover) || productLimit;
    const transactionLimit = Number(selected?.dataset.transactions);
    const withinTurnover = Number(annualSales) < Math.min(productLimit, planLimit);
    const withinTransactions = !transactionLimit || (transactions !== "" && Number(transactions) <= transactionLimit);
    output.textContent = withinTurnover && withinTransactions ? output.dataset.eligible : output.dataset.review;
}

document.addEventListener("input", (event) => {
    const form = event.target.closest?.(".appeul-form[data-turnover-limit]");
    if (form && ["annual_sales", "transactions", "plan"].includes(event.target.name)) {
        updateEligibility(form);
    }
});
