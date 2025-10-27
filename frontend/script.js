// API endpoint base from your FastAPI backend
const API_BASE = "http://127.0.0.1:8000/api";

function buildApiUrl(path, region) {
    const url = new URL(API_BASE + path);
    if (region) url.searchParams.append("region", region);
    return url.toString();
}

// Fetch data and display chart + update AQI summary card
async function fetchAQIData(region = null) {
    try {
        const response = await fetch(buildApiUrl('/aqi_history', region));
        const data = await response.json();

        const aqiValueEl = document.getElementById("aqiValue");
        const aqiCategoryEl = document.getElementById("aqiCategory");
        const adviceEl = document.getElementById("latest-advice");
        const card = document.getElementById("aqiSummaryCard");

        if (!data || data.length === 0) {
            aqiValueEl.innerText = "--";
            aqiCategoryEl.innerText = "No data";
            adviceEl.innerText = "No data yet. Make a prediction first.";
            card.className = "aqi-summary-card";
            return;
        }

        // Extract chart data
        const timestamps = data.map(item => new Date(item.timestamp).toLocaleString());
        const aqiValues = data.map(item => item.predicted_AQI);

        // Get the latest record
        const latest = data[data.length - 1];
        aqiValueEl.innerText = latest.predicted_AQI;
        aqiCategoryEl.innerText = latest.category;
        adviceEl.innerText = getAdvice(latest.category);

        // Update colored card class based on category
        const mapClass = {
            "Good": "good",
            "Moderate": "moderate",
            "Unhealthy for Sensitive Groups": "unhealthy-sg",
            "Unhealthy": "unhealthy",
            "Very Unhealthy": "very-unhealthy"
        };
        const cls = mapClass[latest.category] || "";
        card.className = "aqi-summary-card" + (cls ? " " + cls : "");

        // Draw Chart.js Line Chart
        const ctx = document.getElementById("aqiChart").getContext("2d");
        new Chart(ctx, {
            type: "line",
            data: {
                labels: timestamps,
                datasets: [{
                    label: "Predicted AQI Over Time",
                    data: aqiValues,
                    borderColor: "rgba(54, 162, 235, 1)",
                    backgroundColor: "rgba(54, 162, 235, 0.2)",
                    borderWidth: 2,
                    fill: true,
                    tension: 0.3
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: { beginAtZero: true, title: { display: true, text: "AQI Value" } },
                    x: { title: { display: true, text: "Time" } }
                }
            }
        });

    } catch (error) {
        console.error("Error fetching AQI data:", error);
    }
}

// Simple health advice function
function getAdvice(category) {
    switch (category) {
        case "Good":
            return "Air quality is satisfactory — enjoy outdoor activities!";
        case "Moderate":
            return "Air quality is acceptable — sensitive people should take caution.";
        case "Unhealthy for Sensitive Groups":
            return "People with respiratory issues should limit outdoor activity.";
        case "Unhealthy":
            return "Avoid outdoor activities if possible.";
        case "Very Unhealthy":
            return "Health alert — stay indoors!";
        default:
            return "No health information available.";
    }
}

// Second chart (pollutant data)
async function fetchPollutantData(region = null) {
    try {
        const response = await fetch(buildApiUrl('/pollutant_summary', region));
        const data = await response.json();

        if (data.length === 0) return;

        // Pollutant names (include PM2.5)
        const labels = ["PM2_5", "PM10", "NO2", "SO2", "CO", "O3"];

        // Average pollutant levels across recent records (include PM2_5)
        const avg = { PM2_5: 0, PM10: 0, NO2: 0, SO2: 0, CO: 0, O3: 0 };
        data.forEach(item => {
            // guard for possibly missing fields
            avg.PM2_5 += (item.PM2_5 || 0);
            avg.PM10 += (item.PM10 || 0);
            avg.NO2 += (item.NO2 || 0);
            avg.SO2 += (item.SO2 || 0);
            avg.CO += (item.CO || 0);
            avg.O3 += (item.O3 || 0);
        });

        const n = data.length;
        const averages = [
            avg.PM2_5 / n,
            avg.PM10 / n,
            avg.NO2 / n,
            avg.SO2 / n,
            avg.CO / n,
            avg.O3 / n
        ];

        // Draw bar chart
        const ctx2 = document.getElementById("pollutantChart").getContext("2d");
        new Chart(ctx2, {
            type: "bar",
            data: {
                labels: labels,
                datasets: [{
                    label: "Average Pollutant Levels",
                    data: averages,
                    backgroundColor: [
                        "rgba(255, 99, 132, 0.6)",
                        "rgba(255, 206, 86, 0.6)",
                        "rgba(75, 192, 192, 0.6)",
                        "rgba(54, 162, 235, 0.6)",
                        "rgba(153, 102, 255, 0.6)"
                    ],
                    borderColor: [
                        "rgba(255, 99, 132, 1)",
                        "rgba(255, 206, 86, 1)",
                        "rgba(75, 192, 192, 1)",
                        "rgba(54, 162, 235, 1)",
                        "rgba(153, 102, 255, 1)"
                    ],
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: {
                        beginAtZero: true,
                        title: { display: true, text: "Concentration (µg/m³)" }
                    }
                }
            }
        });
    } catch (error) {
        console.error("Error fetching pollutant data:", error);
    }
}

// Region selector behavior (updates charts when changed)
document.addEventListener("DOMContentLoaded", () => {
    const regionSelect = document.getElementById("regionSelect");
    const regionDisplay = document.getElementById("currentRegion");
    const selectedRegion = regionSelect ? regionSelect.value : null;

    // initial render using selected region
    if (selectedRegion) {
        regionDisplay && (regionDisplay.innerText = regionSelect.options[regionSelect.selectedIndex].text);
    }
    fetchAQIData(selectedRegion);
    fetchPollutantData(selectedRegion);

    if (regionSelect && regionDisplay) {
        regionSelect.addEventListener("change", () => {
            const region = regionSelect.value;
            regionDisplay.innerText = regionSelect.options[regionSelect.selectedIndex].text;
            // re-fetch charts for the newly selected region
            fetchAQIData(region);
            fetchPollutantData(region);
            console.log("Region changed to", region);
        });
    }
});
