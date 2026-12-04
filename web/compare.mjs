import { comparisonText, pairFromHash, pairMetrics } from "./model.mjs";

const $ = id => document.getElementById(id);
const { prefix, target } = $("compare").dataset;
const first = $("first"), second = $("second");
const rows = new Map(Array.from(first.options, o => [o.value, {
  id: o.value, name: o.dataset.name, number: o.dataset.number,
  km: Number(o.dataset.km), width: o.dataset.width,
}]));
const starting = [first, second].map(s => s.querySelector("[selected]").value);
const presets = document.querySelectorAll("[data-a][data-b]");
const actions = document.querySelectorAll("[data-against]");

function draw(updateUrl = true) {
  const a = first.value, b = second.value;
  const pair = [rows.get(a), rows.get(b)];
  const { scales, width } = pairMetrics(pair[0].km, pair[1].km);
  pair.forEach((r, i) => {
    const side = i ? "b" : "a";
    $("shape-" + side).setAttribute("transform", "scale(" + scales[i] + ")");
    $("marker-" + side).setAttribute("visibility", scales[i] < .04 ? "visible" : "hidden");
    $("width-" + side).textContent = r.width;
    $("name-" + side).textContent = r.name;
    $("row-" + side).textContent = "Table 1, row " + r.number;
    $("profile-" + side).href = prefix + "results/" + encodeURIComponent(r.id) + "/";
  });
  $("ratio").textContent = comparisonText(...pair);
  $("tiny").hidden = width <= 25;
  const km = Number($("unit").value);
  $("lengths").textContent = pair.map(r => r.name + " measures " +
    (r.km / km).toLocaleString("en-CA", { maximumSignificantDigits: 4 }) + " × that distance across.").join(" ");
  const params = new URLSearchParams({ a, b });
  if ($("unit").selectedIndex) params.set("km", km);
  const hash = "#" + params;
  $("permalink").href = target + hash;
  if (updateUrl) history.replaceState(null, "", hash);
  for (const p of presets)
    p.setAttribute("aria-pressed", String(a === p.dataset.a && b === p.dataset.b));
  if ($("against")) {
    $("against").hidden = false;
    $("against").textContent = "Choose Compare to put any structure beside " + pair[0].name +
      ". Change the first structure above to use a different reference.";
    for (const button of actions) {
      const id = button.dataset.against;
      button.hidden = false;
      button.disabled = id === a;
      button.textContent = id === a ? "Reference" : "Compare";
      button.setAttribute("aria-label", id === a ? pair[0].name + " is the reference" :
        "Compare " + rows.get(id).name + " with " + pair[0].name);
    }
  }
}

function restore() {
  if (location.hash && !location.hash.includes("=")) return;
  [first.value, second.value] = pairFromHash(location.hash, rows, starting);
  const unit = $("unit");
  unit.value = new URLSearchParams(location.hash.slice(1)).get("km") || "";
  if (unit.selectedIndex < 0) unit.selectedIndex = 0;
  draw(false);
}

const show = () => {
  const plate = document.querySelector(".plate");
  plate.focus();
  plate.scrollIntoView({ block: "start" });
};
$("show").onclick = show;
if ($("jump-rank")) $("jump-rank").onclick = e => {
  e.preventDefault();
  $("ranking").focus();
  $("ranking").scrollIntoView();
};
$("jump").onclick = e => {
  e.preventDefault();
  $("picker").scrollIntoView();
  presets[0].focus({ preventScroll: true });
};
for (const p of presets) p.onclick = () => {
  first.value = p.dataset.a;
  second.value = p.dataset.b;
  draw();
  show();
};
for (const button of actions) button.onclick = () => {
  second.value = button.dataset.against;
  draw();
  show();
};
first.onchange = second.onchange = $("unit").onchange = () => draw();
window.addEventListener("hashchange", restore);
draw(false);
restore();
$("jump").hidden = $("picker").hidden = $("familiar").hidden = false;
