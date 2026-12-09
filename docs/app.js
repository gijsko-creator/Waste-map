// app.js - what the page DOES.
// 1. Load two data files: the sites (sites.geojson) and the chapter names (waste_list.json).
// 2. Draw a map of the Netherlands.
// 3. Make one checkbox per chapter; ticking it shows that chapter's sites on the map.
// 4. Clicking a site opens a popup with its details.

// One colour per chapter (20 chapters). An array is a numbered list: CHAPTER_COLOURS[0] is the first.
const CHAPTER_COLOURS = [
  "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#7f7f7f",
  "#bcbd22", "#17becf", "#393b79", "#ad494a", "#637939", "#8c6d31", "#843c39", "#7b4173",
  "#3182bd", "#e6550d", "#31a354", "#756bb1",
];

// Turn "10" into a colour: chapter 01 gets colour 0, chapter 02 colour 1, and so on.
function colourFor(chapter) {
  return CHAPTER_COLOURS[(parseInt(chapter, 10) - 1) % CHAPTER_COLOURS.length] || "#555";
}

// Labels for the tonnes columns produced by build_sites.py, e.g. "HW_R".
const TONNE_LABELS = {
  NONHW_R: "Non-hazardous, recovered",
  NONHW_D: "Non-hazardous, disposed of",
  HW_R: "Hazardous, recovered",
  HW_D: "Hazardous, disposed of",
};

// "async" means this function can wait for files to download ("await") without freezing the page.
async function main() {
  // --- 1. Load the data ------------------------------------------------------
  const [sites, wasteList] = await Promise.all([
    fetch("data/sites.geojson").then((response) => response.json()),
    fetch("data/waste_list.json").then((response) => response.json()),
  ]);
  if (sites.sample) document.getElementById("sample-banner").hidden = false;

  // --- 2. Draw the map ---------------------------------------------------------
  // [52.2, 5.3] is roughly the middle of the Netherlands; 7 is the zoom level.
  const map = L.map("map").setView([52.2, 5.3], 7);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 18,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  }).addTo(map);

  // --- 3. Group the sites by chapter -----------------------------------------
  // layers["10"] will hold all map markers of chapter 10, so we can show/hide them together.
  const layers = {};
  for (const code of Object.keys(wasteList.chapters)) layers[code] = L.layerGroup();

  for (const feature of sites.features) {
    const p = feature.properties;
    const [lon, lat] = feature.geometry.coordinates;   // GeoJSON stores longitude first
    const marker = L.circleMarker([lat, lon], {
      radius: 7, color: "white", weight: 1.5,
      fillColor: colourFor(p.waste_chapter), fillOpacity: 0.9,
    });
    marker.bindPopup(popupHtml(p, wasteList));
    if (layers[p.waste_chapter]) layers[p.waste_chapter].addLayer(marker);
  }

  // --- 4. Build the checkbox list -------------------------------------------
  const list = document.getElementById("chapter-list");
  // JavaScript lists number-like keys ("10".."20") before keys with a leading zero ("01".."09"),
  // so we sort the chapters ourselves to get 01, 02, ... 20.
  const chapterEntries = Object.entries(wasteList.chapters).sort(([a], [b]) => a.localeCompare(b));
  const checkboxes = [];
  for (const [code, name] of chapterEntries) {
    const count = layers[code].getLayers().length;     // how many sites this chapter has
    const item = document.createElement("li");
    if (count === 0) item.classList.add("empty");
    item.innerHTML = `
      <label>
        <input type="checkbox" value="${code}" ${count > 0 ? "checked" : ""}>
        <span class="swatch" style="background:${colourFor(code)}"></span>
        <span><strong>${code}</strong> ${escapeHtml(name)} <span class="count">(${count})</span></span>
      </label>`;
    const checkbox = item.querySelector("input");
    // When the box changes, add or remove that chapter's markers on the map.
    checkbox.addEventListener("change", () => toggle(code, checkbox.checked));
    checkboxes.push(checkbox);
    list.appendChild(item);
    if (checkbox.checked) layers[code].addTo(map);
  }

  function toggle(code, show) {
    if (show) layers[code].addTo(map);
    else map.removeLayer(layers[code]);
  }

  // The "All" and "None" buttons tick or untick every box.
  document.getElementById("select-all").addEventListener("click", () => setAll(true));
  document.getElementById("select-none").addEventListener("click", () => setAll(false));
  function setAll(show) {
    for (const cb of checkboxes) { cb.checked = show; toggle(cb.value, show); }
  }
}

// Build the HTML for a site's popup.
function popupHtml(p, wasteList) {
  const subs = (p.waste_sub_chapters || [])
    .map((code) => `${code} ${escapeHtml(wasteList.sub_chapters[code] || "")}`)
    .join("<br>");
  const rows = Object.entries(p.tonnes)
    .filter(([, tonnes]) => tonnes > 0)                       // skip empty categories
    .map(([key, tonnes]) => `<tr><td>${TONNE_LABELS[key] || key}</td><td>${tonnes.toLocaleString("en")} t</td></tr>`)
    .join("");
  return `
    <div class="popup">
      <h3>${escapeHtml(p.name)}</h3>
      <div>${escapeHtml(p.city || "")} &middot; ${escapeHtml(p.activity)}</div>
      <div><strong>Chapter ${p.waste_chapter}</strong> ${escapeHtml(p.waste_chapter_name)}</div>
      <div>${subs}</div>
      <table>${rows}</table>
      <div class="source">Waste sent off-site in ${p.year}. Source: ${escapeHtml(p.source)}</div>
    </div>`;
}

// Safety habit: text from a data file could contain "<" or "&", which the browser would read as HTML.
// escapeHtml turns those characters into harmless text.
function escapeHtml(text) {
  return String(text).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

main();
