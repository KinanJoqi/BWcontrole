const ui = Object.fromEntries([...document.querySelectorAll("[id]")].map(el => [el.id, el]));
const stations = new Map();
let queryNumber = 0;
let network = {tracks: [], walks: []};

async function get(path, data) {
  const response = await fetch(path + (data ? "?" + new URLSearchParams(data) : ""));
  if (!response.ok) throw new Error((await response.json()).error);
  return response.json();
}

function draw(legs) {
  const canvas = document.querySelector("canvas");
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const pts = [...stations.values()];
  if (!pts.length) return;
  const xs = pts.map(s => s.lon), ys = pts.map(s => s.lat);
  const minX = Math.min(...xs), maxX = Math.max(...xs);
  const minY = Math.min(...ys), maxY = Math.max(...ys);
  const xy = s => [45 + (s.lon - minX) / (maxX - minX || 1) * 650,
    445 - (s.lat - minY) / (maxY - minY || 1) * 390];
  function background(paths, dash, color) {
    ctx.beginPath(); ctx.strokeStyle = color; ctx.lineWidth = 2; ctx.setLineDash(dash);
    for (const [a,b] of paths) {
      ctx.moveTo(...xy(stations.get(a))); ctx.lineTo(...xy(stations.get(b)));
    }
    ctx.stroke();
  }
  background(network.walks, [3,5], "#a1aea0");
  background(network.tracks, [], "#a7bab1");
  for (const leg of legs) {
    ctx.beginPath();
    ctx.setLineDash(leg.kind === "walk" ? [8, 6] : []);
    ctx.strokeStyle = "#176158";
    ctx.lineWidth = 5;
    leg.stops.forEach((id, i) => {
      const [x, y] = xy(stations.get(id));
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();
  }
  ctx.setLineDash([]);
  ctx.font = "16px system-ui";
  for (const station of pts) {
    const [x, y] = xy(station);
    ctx.beginPath(); ctx.arc(x, y, 4, 0, 2 * Math.PI);
    ctx.fillStyle = "#1c3938"; ctx.fill();
    ctx.fillText(station.id, x + 7, y - 5);
  }
}

async function search() {
  const request = ++queryNumber;
  const origin = ui.origin.value, destination = ui.destination.value, time = ui.time.value;
  ui.status.textContent = "Suche läuft …";
  try {
    const [trip, nearby] = await Promise.all([
      get("/api/journey", {origin, destination, time}),
      get("/api/reachable", {origin, time, budget: ui.budget.value})
    ]);
    if (request !== queryNumber) return;
    ui.status.textContent = trip ? "Ankunft " + trip.arrival + " · " + trip.elapsed_min + " Minuten" : "Keine Verbindung im Beispieldatensatz.";
    ui.legs.replaceChildren();
    for (const leg of trip?.legs ?? []) {
      const li = document.createElement("li");
      li.textContent = [leg.start + "–" + leg.end, leg.line ?? "Fußweg",
        leg.stops.map(id => stations.get(id).name).join(" → ")].join(" · ");
      ui.legs.append(li);
    }
    ui.reachable.replaceChildren();
    for (const row of nearby) {
      const tr = ui.reachable.insertRow();
      for (const value of [row.name, row.arrival, row.elapsed_min + " min"]) tr.insertCell().textContent = value;
    }
    draw(trip?.legs ?? []);
  } catch (error) {
    if (request === queryNumber) {
      ui.status.textContent = error.message; ui.legs.replaceChildren(); ui.reachable.replaceChildren(); draw([]);
    }
  }
}

try {
  const [stationData, mapData] = await Promise.all([get("/api/stations"), get("/api/network")]);
  network = mapData;
  for (const s of stationData) {
    stations.set(s.id, s);
    for (const el of [ui.origin, ui.destination]) el.add(new Option(s.name + " (" + s.id + ")", s.id));
  }
  if (stations.has("HA")) ui.origin.value = "HA";
  if (stations.has("UN")) ui.destination.value = "UN";
  ui.search.addEventListener("submit", e => { e.preventDefault(); search(); });
  await search();
} catch (error) {
  ui.status.textContent = error.message;
}
