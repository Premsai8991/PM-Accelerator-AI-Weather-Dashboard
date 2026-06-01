const API_BASE_URL = "http://127.0.0.1:8000";

let weatherChart = null;

function cToF(celsius) {
    if (celsius === null || celsius === undefined || isNaN(celsius)) {
        return "--";
    }
    return ((celsius * 9) / 5 + 32).toFixed(1);
}

async function searchWeather() {
    const location = document.getElementById("locationInput").value.trim();
    const startDate = document.getElementById("startDateInput").value;
    const endDate = document.getElementById("endDateInput").value;
    const errorBox = document.getElementById("errorBox");
    const loadingMessage = document.getElementById("loadingMessage");

    errorBox.textContent = "";
    loadingMessage.textContent = "";

    if (!location || !startDate || !endDate) {
        errorBox.textContent = "Please enter location, start date, and end date.";
        return;
    }

    if (location.length < 3) {
        errorBox.textContent = "Please enter a valid city or location.";
        return;
    }

    if (new Date(startDate) > new Date(endDate)) {
        errorBox.textContent = "Start date cannot be after end date.";
        return;
    }

    const start = new Date(startDate);
    const end = new Date(endDate);
    const differenceInDays = (end - start) / (1000 * 60 * 60 * 24);

    if (differenceInDays < 4) {
        errorBox.textContent = "Please select at least a 5-day date range.";
        return;
    }

    try {
        loadingMessage.textContent = "Loading weather forecast...";

        const url = `${API_BASE_URL}/weather?location=${encodeURIComponent(location)}&start_date=${startDate}&end_date=${endDate}`;

        const response = await fetch(url, {
            method: "POST"
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail ||
                "Unable to fetch weather data. Please try a valid city or location."
            );
        }

        loadingMessage.textContent = "";
        displayWeather(data);
        loadHistory();

    } catch (error) {
        loadingMessage.textContent = "";
        errorBox.textContent = error.message;
    }
}

function displayWeather(data) {
    document.getElementById("weatherResult").classList.remove("hidden");

    const avgF = cToF(data.average_temperature);
    const maxF = cToF(data.max_temperature);
    const minF = cToF(data.min_temperature);

    document.getElementById("resultLocation").textContent = data.location;

    document.getElementById("weatherSummary").textContent =
        `The forecast shows an average temperature of ${avgF}°F, with a high of ${maxF}°F and a low of ${minF}°F.`;

    document.getElementById("avgTemp").textContent = `${avgF}°F`;
    document.getElementById("maxTemp").textContent = `${maxF}°F`;
    document.getElementById("minTemp").textContent = `${minF}°F`;

    const mapsLink = document.getElementById("mapsLink");
    mapsLink.href = data.google_maps_link;

    const daily = data.weather_data.daily;
    const forecastCards = document.getElementById("forecastCards");

    forecastCards.innerHTML = "";

    const maxTempsF = daily.temperature_2m_max.map(temp => Number(cToF(temp)));
    const minTempsF = daily.temperature_2m_min.map(temp => Number(cToF(temp)));

    daily.time.forEach((date, index) => {
        const card = document.createElement("div");
        card.className = "forecast-card";

        card.innerHTML = `
            <h4>${date}</h4>
            <p>🌡️ High: ${maxTempsF[index]}°F</p>
            <p>❄️ Low: ${minTempsF[index]}°F</p>
            <p>🌧️ Rain: ${daily.precipitation_sum[index]} mm</p>
        `;

        forecastCards.appendChild(card);
    });

    renderChart(daily.time, maxTempsF, minTempsF);
}

function renderChart(labels, maxTemps, minTemps) {
    const ctx = document.getElementById("weatherChart");

    if (weatherChart) {
        weatherChart.destroy();
    }

    weatherChart = new Chart(ctx, {
        type: "line",
        data: {
            labels: labels,
            datasets: [
                {
                    label: "Max Temperature (°F)",
                    data: maxTemps,
                    borderWidth: 2,
                    tension: 0.3
                },
                {
                    label: "Min Temperature (°F)",
                    data: minTemps,
                    borderWidth: 2,
                    tension: 0.3
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: "bottom"
                }
            }
        }
    });
}

function useCurrentLocation() {
    const errorBox = document.getElementById("errorBox");
    errorBox.textContent = "";

    if (!navigator.geolocation) {
        errorBox.textContent = "Geolocation is not supported by this browser.";
        return;
    }

    navigator.geolocation.getCurrentPosition(
        function(position) {
            const latitude = position.coords.latitude;
            const longitude = position.coords.longitude;

            document.getElementById("locationInput").value = `${latitude},${longitude}`;

            errorBox.textContent =
                "Current location detected. Please choose start and end dates, then click Search Weather.";
        },
        function() {
            errorBox.textContent =
                "Unable to access current location. Please allow location permission or enter a city manually.";
        }
    );
}

async function loadHistory() {
    const historyTable = document.getElementById("historyTable");

    try {
        const response = await fetch(`${API_BASE_URL}/weather`);
        const data = await response.json();

        if (!data.records || data.records.length === 0) {
            historyTable.innerHTML = "<p>No saved weather records yet.</p>";
            return;
        }

        let tableHTML = `
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Location</th>
                        <th>Date Range</th>
                        <th>Avg Temp</th>
                        <th>Max</th>
                        <th>Min</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody>
        `;

        data.records.forEach(record => {
            tableHTML += `
                <tr>
                    <td>${record.id}</td>
                    <td>${record.location}</td>
                    <td>${record.start_date} to ${record.end_date}</td>
                    <td>${cToF(record.average_temperature)}°F</td>
                    <td>${cToF(record.max_temperature)}°F</td>
                    <td>${cToF(record.min_temperature)}°F</td>
                    <td>
                        <button class="delete-btn" onclick="deleteRecord(${record.id})">Delete</button>
                    </td>
                </tr>
            `;
        });

        tableHTML += `
                </tbody>
            </table>
        `;

        historyTable.innerHTML = tableHTML;

    } catch (error) {
        historyTable.innerHTML = `<p class="error-box">${error.message}</p>`;
    }
}

async function deleteRecord(recordId) {
    if (!confirm("Are you sure you want to delete this record?")) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/weather/${recordId}`, {
            method: "DELETE"
        });

        if (!response.ok) {
            throw new Error("Unable to delete record.");
        }

        loadHistory();

    } catch (error) {
        alert(error.message);
    }
}

async function exportJSON() {
    const response = await fetch(`${API_BASE_URL}/export/json`);
    const data = await response.json();
    alert(data.message);
}

async function exportCSV() {
    try {
        const response = await fetch(`${API_BASE_URL}/export/csv`);
        const data = await response.json();

        alert(
            `${data.message}\nFile saved in ${data.file_path}\nTotal records exported: ${data.total_records}`
        );

    } catch (error) {
        alert("Failed to export CSV.");
    }
}

window.onload = loadHistory;