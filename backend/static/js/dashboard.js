// ---------------- OVERVIEW ---------------- //

async function loadOverview() {
    const response = await fetch("/api/overview");
    const data = await response.json();

    document.getElementById("totalRecords").innerText = data.total_users;
    document.getElementById("totalSuspicious").innerText = data.high_risk;
    document.getElementById("avgRisk").innerText = data.avg_risk.toFixed(2);
    document.getElementById("totalUsers").innerText = data.total_users;
}


// ---------------- TOP USERS ---------------- //

async function loadTopUsers() {
    const response = await fetch("/api/top_users");
    const data = await response.json();

    const table = document.getElementById("topUsersTable");
    table.innerHTML = "";

    data.forEach(row => {
        const tr = document.createElement("tr");

        if (row.risk_level === "High") {
            tr.classList.add("table-danger");
        } else if (row.risk_level === "Medium") {
            tr.classList.add("table-warning");
        }

        let badgeColor = {
            "High": "danger",
            "Medium": "warning",
            "Low": "success"
        };

        tr.innerHTML = `
            <td>
                <a href="/user/${row.user}" class="text-info fw-bold">
                    ${row.user}
                </a>
            </td>
            <td>
                <span class="badge bg-${badgeColor[row.risk_level]}">
                    ${row.risk_level}
                </span>
            </td>
            <td>${row.risk_score.toFixed(3)}</td>
            <td style="max-width:300px;">${row.reason}</td>
        `;

        table.appendChild(tr);
    });
}


// ---------------- RISK DISTRIBUTION ---------------- //

async function loadRiskDistribution() {
    const response = await fetch("/api/risk_distribution");
    const data = await response.json();

    const ctx = document.getElementById("riskPieChart").getContext("2d");

    new Chart(ctx, {
        type: "pie",
        data: {
            labels: ["High", "Medium", "Low"],
            datasets: [{
                data: [data.High, data.Medium, data.Low],
                backgroundColor: ["#ef4444", "#f59e0b", "#22c55e"]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });
}


// ---------------- RISK BAR CHART ---------------- //

async function loadRiskBarChart() {
    const response = await fetch("/api/overview");
    const data = await response.json();

    const ctx = document.getElementById("riskBarChart").getContext("2d");

    new Chart(ctx, {
        type: "bar",
        data: {
            labels: ["Average Risk Score"],
            datasets: [{
                label: "Risk",
                data: [data.avg_risk],
                backgroundColor: "#3b82f6"
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 1
                }
            }
        }
    });
}


// ---------------- ALERTS ---------------- //

async function loadAlerts() {
    const response = await fetch("/api/alerts");
    const data = await response.json();

    const list = document.getElementById("alertsList");
    if (!list) return;

    list.innerHTML = "";

    data.forEach(alert => {
        const item = document.createElement("li");
        item.className = "list-group-item bg-dark text-danger";

        item.innerHTML = `
        <strong>${alert.user}</strong><br>
        <span class="text-warning">${alert.reason}</span>
        <br><small>Risk Score: ${alert.risk_score.toFixed(3)}</small>
`;

        list.appendChild(item);
    });
}


// ---------------- INSIGHT ---------------- //
async function loadInsight() {
    const res = await fetch("/api/insights");
    const data = await res.json();

    const el = document.getElementById("insightText");
    if (!el) return;

    el.innerHTML =
        `<strong>${data.top_user}</strong> is the highest risk user due to:<br>
        <span class="text-warning">${data.reason}</span>`;
}

// ---------------- SEARCH ---------------- //

const searchInput = document.getElementById("searchUser");

if (searchInput) {
    searchInput.addEventListener("keyup", function () {
        const value = this.value.toLowerCase();
        const rows = document.querySelectorAll("#topUsersTable tr");

        rows.forEach(row => {
            row.style.display = row.innerText.toLowerCase().includes(value)
                ? ""
                : "none";
        });
    });
}


// ---------------- LOAD ALL ---------------- //

loadOverview();
loadTopUsers();
loadRiskDistribution();
loadRiskBarChart();
loadAlerts();
loadInsight();