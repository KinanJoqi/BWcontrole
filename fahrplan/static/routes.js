const ui = Object.fromEntries([...document.querySelectorAll("[id]")].map(e => [e.id,e]));
let current = null, version = 0;
function invalidate() {
  version++;
  current = null; ui.geo.disabled = true; ui.message.textContent = "Änderungen noch ungeprüft.";
  for (const el of [ui.lines,ui.transfers,ui.variants]) el.replaceChildren();
}
function list(el, rows, empty) {
  el.replaceChildren();
  for (const text of rows.length ? rows : [empty]) {
    const li = document.createElement("li"); li.textContent = text; el.append(li);
  }
}
function download(name, text, type) {
  const url = URL.createObjectURL(new Blob([text],{type}));
  const a = document.createElement("a"); a.href = url; a.download = name; a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
async function inspect() {
  invalidate();
  const v = version;
  try {
    const response = await fetch("/api/route-audit",{method:"POST",body:ui.source.value});
    const result = await response.json();
    if (v !== version) return;
    if (!response.ok) throw new Error(result.error);
    current = result;
    for (const r of result.routes) {
      const row = ui.lines.insertRow();
      for (const value of [r.row,r.id,r.name,r.state,r.stops,r.km,r.longest_segment_km,r.stationary_segments.length])
        row.insertCell().textContent = value;
    }
    list(ui.transfers,result.transfer_candidates.map(x => x.station + " · Routen " + x.rows.join(" / ") + " · " + x.meters + " m"),"Keine gleichnamigen Halte verschiedener Routen im Umkreis von 250 m.");
    list(ui.variants,result.repeated_ids_within_state.map(x => x.id + " · " + x.state + " · " + x.rows + " Varianten"),"Keine wiederholten IDs im selben Bundesland.");
    ui.geo.disabled = false;
    ui.message.textContent = result.routes.length + " gültige Routen.";
  } catch (error) {
    if (v === version) ui.message.textContent = error.message;
  }
}
ui.source.addEventListener("input", invalidate);
ui.upload.addEventListener("change", async () => {
  const file = ui.upload.files[0]; if (!file) return;
  if (file.size > 2000000) { ui.message.textContent = "Maximale Dateigröße: 2 MB."; return; }
  ui.source.value = await file.text(); await inspect();
});
ui.analyze.addEventListener("click", inspect);
ui.save.addEventListener("click", () => download("routen.csv", ui.source.value, "text/csv;charset=utf-8"));
ui.geo.addEventListener("click", () => {if (current) download("routen.geojson",JSON.stringify(current.geojson),"application/geo+json");});
try {
  const response = await fetch("/example.csv");
  if (!response.ok) throw new Error("Beispiel konnte nicht geladen werden.");
  ui.source.value = await response.text(); await inspect();
} catch (error) { ui.message.textContent = error.message; }
