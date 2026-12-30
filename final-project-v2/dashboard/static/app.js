const state = { charts: {}, map: null, mapLayer: null, loaded: false };

const palette = ["#2563eb", "#d97706", "#0f9f6e", "#7c3aed", "#db2777", "#0891b2", "#64748b"];
const dayColors = { "Hari kerja": "#2563eb", Sabtu: "#d97706", Minggu: "#0f9f6e" };
const number = new Intl.NumberFormat("id-ID");
const compact = new Intl.NumberFormat("id-ID", { notation: "compact", maximumFractionDigits: 1 });

const $ = (selector) => document.querySelector(selector);
const escapeHtml = (value) => String(value ?? "").replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[char]);
const rupiah = (value) => (value === null || value === undefined ? "—" : value === 0 ? "Gratis" : `Rp${number.format(value)}`);
const hourLabel = (hour) => `${String(hour).padStart(2, "0")}:00`;

async function api(path, params = {}) {
  const query = new URLSearchParams(Object.entries(params).filter(([, value]) => value !== "" && value !== null && value !== undefined));
  const response = await fetch(`${path}?${query}`);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || `API error ${response.status}`);
  }
  return response.json();
}

function setLoading(loading) {
  $("#refresh-button").disabled = loading;
  $("#refresh-button span").textContent = loading ? "Memuat…" : "Refresh data";
  document.querySelectorAll(".kpi-card strong").forEach((node) => node.classList.toggle("loading", loading));
}

function setChart(name, elementId, config) {
  if (state.charts[name]) state.charts[name].destroy();
  state.charts[name] = new Chart(document.getElementById(elementId).getContext("2d"), config);
}

function chartOptions() {
  const dark = document.documentElement.dataset.theme === "dark";
  const textColor = dark ? "#a9b6cb" : "#5f6b7d";
  const gridColor = dark ? "rgba(169,182,203,.13)" : "rgba(95,107,125,.12)";
  return {
    responsive: true,
    maintainAspectRatio: false,
    interaction: { mode: "index", intersect: false },
    plugins: {
      legend: { position: "top", align: "end", labels: { color: textColor, boxWidth: 9, boxHeight: 9, usePointStyle: true, pointStyle: "circle", font: { family: "Fira Sans", size: 11 } } },
      tooltip: { backgroundColor: dark ? "#020617" : "#172033", padding: 11, cornerRadius: 9 },
    },
    scales: {
      x: { ticks: { color: textColor, font: { family: "Fira Sans", size: 10 } }, grid: { color: gridColor } },
      y: { beginAtZero: true, ticks: { color: textColor, font: { family: "Fira Code", size: 9 }, callback: (value) => compact.format(value) }, grid: { color: gridColor } },
    },
  };
}

function renderFeed(feed) {
  const published = feed.feed_published_at ? new Date(feed.feed_published_at.replace(" ", "T")).toLocaleDateString("id-ID", { dateStyle: "medium" }) : "—";
  $("#feed-label").textContent = `Feed ${feed.feed_version} · terbit ${published} · ${feed.version_count} versi dimuat`;
}

function renderOverview(data, serviceType) {
  $("#kpi-routes").textContent = number.format(data.routes);
  $("#kpi-stations").textContent = number.format(data.stations);
  $("#kpi-departures").textContent = compact.format(data.departures_weekday);
  $("#kpi-free").textContent = number.format(data.free_routes);
  $("#kpi-night").textContent = number.format(data.routes_after_22);
  const scope = serviceType ? `Layanan ${serviceType}` : "Seluruh layanan";
  $("#overview-summary").textContent = `${scope}: ${number.format(data.routes)} rute, rata-rata lintasan ${data.avg_route_length_km ?? 0} km.`;
}

function renderServiceTypes(rows) {
  setChart("service", "service-chart", {
    type: "bar",
    data: {
      labels: rows.map((row) => row.service_type),
      datasets: [
        { label: "Hari kerja", data: rows.map((row) => row.departures_weekday), backgroundColor: dayColors["Hari kerja"], borderRadius: 6 },
        { label: "Sabtu", data: rows.map((row) => row.departures_saturday), backgroundColor: dayColors.Sabtu, borderRadius: 6 },
        { label: "Minggu", data: rows.map((row) => row.departures_sunday), backgroundColor: dayColors.Minggu, borderRadius: 6 },
      ],
    },
    options: chartOptions(),
  });
  $("#service-table-body").innerHTML = rows.map((row) => {
    const fare = row.min_fare_idr === row.max_fare_idr ? rupiah(row.min_fare_idr) : `${rupiah(row.min_fare_idr)}–${number.format(row.max_fare_idr)}`;
    const missing = row.routes_without_fare ? `<br><small>${row.routes_without_fare} rute tanpa tarif</small>` : "";
    return `<tr><td>${escapeHtml(row.service_type)}</td><td class="num">${number.format(row.route_count)}</td><td class="num">${number.format(row.station_count)}</td><td class="num">${fare}${missing}</td><td class="num">${number.format(row.free_routes)}</td></tr>`;
  }).join("");
}

function renderHourly(rows) {
  const hours = [...Array(24).keys()];
  const datasets = Object.keys(dayColors).map((dayType) => ({
    label: dayType,
    data: hours.map((hour) => rows.find((row) => row.day_type === dayType && row.hour === hour)?.departures || 0),
    borderColor: dayColors[dayType],
    backgroundColor: `${dayColors[dayType]}22`,
    borderWidth: 2,
    pointRadius: 2,
    tension: 0.25,
  }));
  setChart("hourly", "hourly-chart", { type: "line", data: { labels: hours.map(hourLabel), datasets }, options: chartOptions() });

  const weekday = datasets[0].data;
  const peak = weekday.indexOf(Math.max(...weekday));
  const quiet = weekday.reduce((best, value, hour) => (value > 0 && value < weekday[best] ? hour : best), peak);
  $("#hourly-summary").textContent = weekday.some((value) => value > 0)
    ? `Hari kerja: paling banyak pukul ${hourLabel(peak)} (${number.format(weekday[peak])} keberangkatan), paling sedikit pukul ${hourLabel(quiet)} (${number.format(weekday[quiet])}).`
    : "Tidak ada keberangkatan hari kerja untuk filter ini.";
}

function renderRoutes(rows) {
  $("#route-count-badge").textContent = `${number.format(rows.length)} rute`;
  if (!rows.length) {
    $("#route-table-body").innerHTML = `<tr><td colspan="11">Tidak ada rute yang cocok.</td></tr>`;
    return;
  }
  $("#route-table-body").innerHTML = rows.map((row) => `
    <tr>
      <td><span class="color-dot" style="background:${escapeHtml(row.route_color)}"></span><strong>${escapeHtml(row.route_short_name)}</strong></td>
      <td class="wrap">${escapeHtml(row.route_long_name)}</td>
      <td>${escapeHtml(row.service_type)}</td>
      <td class="num">${rupiah(row.fare_idr)}</td>
      <td class="num">${number.format(row.station_count ?? 0)}</td>
      <td class="num">${row.route_length_km ?? "—"}</td>
      <td class="num">${row.avg_travel_time_min ?? "—"}</td>
      <td class="num">${row.avg_speed_kmh ?? "—"}</td>
      <td>${row.first_departure ? `${row.first_departure}–${row.last_departure}` : "—"}</td>
      <td class="num">${number.format(row.departures_weekday ?? 0)}</td>
      <td class="num">${row.peak_hour_weekday === null ? "—" : `${hourLabel(row.peak_hour_weekday)} (${row.peak_departures_per_hour})`}</td>
    </tr>`).join("");
}

// Darker and warmer colours for stops served by more routes.
const hubColor = (routes) => (routes >= 8 ? "#b91c1c" : routes >= 4 ? "#d97706" : "#60a5fa");

function renderStations(rows, hubs) {
  if (!state.map) {
    state.map = L.map("station-map", { preferCanvas: true }).setView([-6.2, 106.83], 11);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18,
      attribution: "&copy; OpenStreetMap contributors",
    }).addTo(state.map);
  }
  if (state.mapLayer) state.mapLayer.remove();
  const ordered = [...rows].sort((a, b) => a.route_count - b.route_count);
  state.mapLayer = L.layerGroup(ordered.map((row) => L.circleMarker([row.lat, row.lon], {
    radius: 1.5 + Math.sqrt(row.route_count) * 1.5,
    color: hubColor(row.route_count),
    weight: 1,
    fillOpacity: 0.6,
  }).bindPopup(`<strong>${escapeHtml(row.station_name)}</strong><br>${row.route_count} rute · ${number.format(row.buses_per_weekday)} bus/hari kerja<br><small>${escapeHtml(row.route_list)}</small>`))).addTo(state.map);

  $("#hub-table-body").innerHTML = hubs.map((row, index) => `
    <tr><td>${index + 1}</td><td class="wrap">${escapeHtml(row.station_name)}<br><small>${escapeHtml(row.service_types)}</small></td><td class="num">${row.route_count}</td><td class="num">${number.format(row.buses_per_weekday)}</td></tr>`).join("");
}

function renderChanges(rows) {
  if (!rows.length) {
    $("#changes-content").innerHTML = `<p class="empty-state">Belum ada perubahan untuk dibandingkan. Tabel ini terisi setelah pipeline memuat versi feed kedua yang berbeda.</p>`;
    return;
  }
  $("#changes-content").innerHTML = `
    <p class="section-summary">Versi ${escapeHtml(rows[0].old_version)} → ${escapeHtml(rows[0].new_version)} · ${number.format(rows.length)} perubahan</p>
    <div class="table-scroll tall"><table>
      <thead><tr><th>Objek</th><th>Id</th><th>Nama</th><th>Perubahan</th><th>Detail</th></tr></thead>
      <tbody>${rows.map((row) => `<tr><td>${escapeHtml(row.object_type)}</td><td>${escapeHtml(row.object_id)}</td><td>${escapeHtml(row.object_name)}</td><td>${escapeHtml(row.change_type)}</td><td>${escapeHtml(row.detail)}</td></tr>`).join("")}</tbody>
    </table></div>`;
}

async function loadRoutes() {
  const rows = await api("/api/routes", {
    service_type: $("#service-select").value,
    search: $("#route-search").value.trim(),
    sort: $("#route-sort").value,
  });
  renderRoutes(rows);
}

async function loadDashboard() {
  setLoading(true);
  // Chart.js measures axis labels once; wait for the web fonts so labels are not clipped.
  if (document.fonts) await document.fonts.ready;
  $("#error-banner").hidden = true;
  const serviceType = $("#service-select").value;
  const params = { service_type: serviceType };
  try {
    const [feed, overview, serviceTypes, hourly, stations, hubs, changes] = await Promise.all([
      api("/api/feed"),
      api("/api/overview", params),
      api("/api/service-types"),
      api("/api/hourly", params),
      api("/api/stations", params),
      api("/api/stations", { ...params, top: 10 }),
      api("/api/changes"),
    ]);
    renderFeed(feed);
    renderOverview(overview, serviceType);
    renderServiceTypes(serviceTypes);
    renderHourly(hourly);
    renderStations(stations, hubs);
    renderChanges(changes);
    await loadRoutes();
    if (!state.loaded) {
      $("#service-select").insertAdjacentHTML("beforeend", serviceTypes.map((row) => `<option value="${escapeHtml(row.service_type)}">${escapeHtml(row.service_type)}</option>`).join(""));
      state.loaded = true;
    }
  } catch (error) {
    $("#error-message").textContent = error.message;
    $("#error-banner").hidden = false;
  } finally {
    setLoading(false);
  }
}

let searchTimer;
$("#route-search").addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => loadRoutes().catch((error) => { $("#error-message").textContent = error.message; $("#error-banner").hidden = false; }), 250);
});
$("#route-sort").addEventListener("change", () => loadRoutes());
$("#filter-form").addEventListener("submit", (event) => { event.preventDefault(); loadDashboard(); });
$("#refresh-button").addEventListener("click", loadDashboard);
$("#retry-button").addEventListener("click", loadDashboard);
$("#theme-toggle").addEventListener("click", () => {
  const dark = document.documentElement.dataset.theme !== "dark";
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  $("#theme-toggle").setAttribute("aria-pressed", String(dark));
  $("#theme-toggle").setAttribute("aria-label", dark ? "Aktifkan mode terang" : "Aktifkan mode gelap");
  localStorage.setItem("dashboard-theme", dark ? "dark" : "light");
  if (state.loaded) loadDashboard();
});
document.documentElement.dataset.theme = localStorage.getItem("dashboard-theme") || "light";

const links = [...document.querySelectorAll(".nav-link")];
document.querySelectorAll(".section-block[id]").forEach((section) => new IntersectionObserver((entries) => {
  entries.filter((entry) => entry.isIntersecting).forEach((entry) => links.forEach((link) => link.classList.toggle("active", link.getAttribute("href") === `#${entry.target.id}`)));
}, { rootMargin: "-30% 0px -60%" }).observe(section));

window.addEventListener("DOMContentLoaded", loadDashboard);
