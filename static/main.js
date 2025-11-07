let chart;
let allData = [];

document.getElementById("exportBtn").addEventListener("click", exportCSV);

document.getElementById("filterForm").addEventListener("submit", (e) => {
  e.preventDefault();
  applyFilters();
});

document.getElementById("clearFilters").addEventListener("click", () => {
  document.getElementById("searchInput").value = "";
  document.getElementById("dateStart").value = "";
  document.getElementById("dateEnd").value = "";
  applyFilters();
});

async function fetchPredictions() {
  try {
    const res = await fetch("/api/predict");
    allData = await res.json();
    applyFilters();
    document.getElementById("results").classList.remove("d-none");
  } catch (err) {
    alert("Erreur de prédiction : " + err);
  }
}

function applyFilters() {
  const search = document.getElementById("searchInput").value.trim().toLowerCase();
  const dateStart = document.getElementById("dateStart").value;
  const dateEnd = document.getElementById("dateEnd").value;

  let filtered = allData;

  if (search) {
    filtered = filtered.filter(item => item.date.includes(search));
  }

  if (dateStart) {
    filtered = filtered.filter(item => item.date >= dateStart);
  }
  if (dateEnd) {
    filtered = filtered.filter(item => item.date <= dateEnd);
  }

  updateTableAndChart(filtered);
}

function updateTableAndChart(data) {
  const tbody = document.querySelector("#resultsTable tbody");
  tbody.innerHTML = "";
  data.forEach(item => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${item.date}</td>
      <td>${item.model_prediction}</td>
      <td>${item["PM2.5"]}</td>
      <td>${item["PM10"]}</td>
      <td>${item["CO"]}</td>
      <td>${item["O3"]}</td>
      <td>${item["SO2"]}</td>
    `;
    tbody.appendChild(row);
  });

  if (chart) chart.destroy();
  if (data.length === 0) return;

  const labels = data.map(item => item.date);
  const modelValues = data.map(item => item.model_prediction);
  const pm25 = data.map(item => item["PM2.5"]);
  const pm10 = data.map(item => item["PM10"]);
  const co = data.map(item => item["CO"]);
  const o3 = data.map(item => item["O3"]);
  const so2 = data.map(item => item["SO2"]);

  chart = new Chart(document.getElementById("airChart").getContext("2d"), {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          label: "Modèle (AOD / AQI)",
          data: modelValues,
          backgroundColor: "rgba(255,165,0,0.7)"
        },
        {
          label: "PM2.5",
          data: pm25,
          backgroundColor: "rgba(255, 99, 132, 0.7)"
        },
        {
          label: "PM10",
          data: pm10,
          backgroundColor: "rgba(153, 102, 255, 0.7)"
        },
        {
          label: "CO (ppm)",
          data: co,
          backgroundColor: "rgba(54, 162, 235, 0.7)"
        },
        {
          label: "O₃",
          data: o3,
          backgroundColor: "rgba(75, 192, 192, 0.7)"
        },
        {
          label: "SO₂",
          data: so2,
          backgroundColor: "rgba(165, 42, 42, 0.7)"
        }
      ]
    },
    options: {
      responsive: true,
      plugins: {
        tooltip: { mode: "index", intersect: false }
      },
      scales: {
        x: { stacked: false },
        y: {
          beginAtZero: true,
          title: { display: true, text: "Concentration / Valeur prédite" }
        }
      }
    }
  });
}

function exportCSV() {
  const headers = ["Date", "Modèle", "PM2.5", "PM10", "CO", "O3", "SO2"];
  const rows = [headers];

  document.querySelectorAll("#resultsTable tbody tr").forEach(tr => {
    const cols = [...tr.querySelectorAll("td")].map(td => td.innerText);
    rows.push(cols);
  });

  const csv = rows.map(r => r.join(",")).join("\n");
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "air_quality_predictions.csv";
  link.click();
}

// Lancer la prédiction automatiquement au chargement de la page
window.addEventListener("DOMContentLoaded", () => {
  fetchPredictions();
});
