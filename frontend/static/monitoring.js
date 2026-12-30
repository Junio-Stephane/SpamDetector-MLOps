const REPORT_NAMES = {
    production: "API predictions",
    historique: "Historical batch (no drift expected)",
    derive: "Simulated drift"
};

const byId = (id) => document.getElementById(id);
const percent = (value) => `${Math.round(value * 100)}%`;
const formatDate = (value) => new Date(value).toLocaleString("en-GB");

function showReports(data) {
    const missing = data.minimum - data.total;

    byId("reportHint").textContent = missing > 0
        ? `${missing} more predictions needed before analyzing API data.`
        : "To refresh: python src/monitoring.py --source production";

    if (!data.reports.length) {
        const item = document.createElement("li");
        item.textContent = "No report generated yet.";
        byId("reports").replaceChildren(item);
        return;
    }

    byId("reports").replaceChildren(...data.reports.map((report) => {
        const item = document.createElement("li");
        const link = document.createElement("a");
        const date = document.createElement("span");
        link.href = `/monitoring/reports/${report.name}`;
        link.target = "_blank";
        link.rel = "noopener";
        link.textContent = REPORT_NAMES[report.name];
        date.textContent = formatDate(report.date);
        item.append(link, date);
        return item;
    }));
}

function showRecent(rows) {
    if (!rows.length) {
        const cell = document.createElement("td");
        const row = document.createElement("tr");
        cell.colSpan = 5;
        cell.textContent = "No prediction yet.";
        row.append(cell);
        byId("recent").replaceChildren(row);
        return;
    }

    byId("recent").replaceChildren(...rows.map((prediction) => {
        const row = document.createElement("tr");
        [
            formatDate(prediction.date),
            prediction.prediction === "spam" ? "Spam" : "Legitimate",
            percent(prediction.spam_probability),
            prediction.message_length,
            prediction.digit_count
        ].forEach((value) => {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.append(cell);
        });
        return row;
    }));
}

async function refresh() {
    try {
        const response = await fetch("/monitoring/stats");
        if (!response.ok) {
            throw new Error();
        }
        const data = await response.json();
        byId("statTotal").textContent = data.total;
        byId("statSpam").textContent = data.spam;
        byId("statHam").textContent = data.ham;
        byId("statRate").textContent = data.total ? percent(data.spam_rate) : "–";
        showReports(data);
        showRecent(data.recent);
        byId("monitoringError").classList.add("hidden");
    } catch {
        byId("monitoringError").textContent = "Unable to load monitoring data.";
        byId("monitoringError").classList.remove("hidden");
    }
}

refresh();
setInterval(refresh, 10000);
