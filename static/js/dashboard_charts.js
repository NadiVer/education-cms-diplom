function readChartData(scriptId) {
    const element = document.getElementById(scriptId);
    if (!element) {
        return { labels: [], data: [] };
    }
    return JSON.parse(element.textContent);
}

function renderDashboardChart(canvasId, scriptId, chartType, label, options = {}) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || typeof Chart === "undefined") {
        return;
    }

    const chartData = readChartData(scriptId);
    const colors = [
        "#2563eb",
        "#16a34a",
        "#f59e0b",
        "#dc2626",
        "#7c3aed",
        "#0891b2",
        "#ea580c",
        "#475569",
    ];

    new Chart(canvas, {
        type: chartType,
        data: {
            labels: chartData.labels,
            datasets: [
                {
                    label,
                    data: chartData.data,
                    backgroundColor: chartType === "line" ? "rgba(37, 99, 235, .14)" : colors,
                    borderColor: chartType === "line" ? "#2563eb" : colors,
                    borderWidth: 2,
                    borderRadius: chartType === "bar" ? 8 : 0,
                    tension: .35,
                    fill: chartType === "line",
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: chartType !== "bar",
                    position: "bottom",
                },
            },
            scales: chartType === "doughnut" || chartType === "pie" ? {} : {
                y: {
                    beginAtZero: true,
                    suggestedMax: options.suggestedMax,
                    ticks: {
                        precision: 0,
                    },
                },
            },
        },
    });
}

document.addEventListener("DOMContentLoaded", () => {
    renderDashboardChart("usersByRoleCanvas", "usersByRoleData", "doughnut", "Пользователи");
    renderDashboardChart("coursesByCategoryCanvas", "coursesByCategoryData", "bar", "Курсы");
    renderDashboardChart("averageScoresCanvas", "averageScoresData", "bar", "Средний балл", { suggestedMax: 100 });
    renderDashboardChart("courseRatingsCanvas", "courseRatingsData", "bar", "Рейтинг", { suggestedMax: 5 });
    renderDashboardChart("progressByCourseCanvas", "progressByCourseData", "bar", "Прогресс", { suggestedMax: 100 });
    renderDashboardChart("testScoresCanvas", "testScoresData", "line", "Результат", { suggestedMax: 100 });
});
