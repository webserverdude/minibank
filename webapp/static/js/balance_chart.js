window.addEventListener("load", function () {
    const ctx = document.getElementById("balanceChart");

    if (!ctx || !window.Chart) {
        console.warn("Chart not initialized");
        return;
    }

    // Read data injected via HTML
    const labels = JSON.parse(ctx.dataset.labels || "[]");
    const values = JSON.parse(ctx.dataset.values || "[]");

    if (labels.length === 0 || values.length === 0) {
        console.warn("No chart data available");
        return;
    }

    new Chart(ctx, {
        type: "line",
        data: {
            labels: labels,
            datasets: [{
                label: "Balance",
                data: values,
                borderColor: "#2563eb",
                backgroundColor: "rgba(37,99,235,0.15)",
                tension: 0.3,
                fill: true,
                pointRadius: 4
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: { grid: { display: false } },
                y: { beginAtZero: false }
            }
        }
    });
});
