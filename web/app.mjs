import { select } from "./model.mjs";
const $ = (id) => document.getElementById(id);
const node = (tag, text) => {
  const el = document.createElement(tag);
  el.textContent = text;
  return el;
};
async function main() {
  const [data, config] = await Promise.all(
    ["data/catalogue.json", "config.json"].map(async (path) => {
      const response = await fetch(path);
      if (!response.ok) throw Error("Source unavailable");
      return response.json();
    }),
  );
  const input = new URLSearchParams(location.search);
  $("q").value = input.get("q") || "";
  function draw() {
    const lat = $("latitude"),
      lon = $("longitude");
    const both = lat.value !== "" && lon.value !== "";
    if (
      !both &&
      ($("sort").value === "distance" || lat.value !== "" || lon.value !== "")
    ) {
      $("status").textContent =
        "Enter both latitude and longitude or choose a starting point.";
      return;
    }
    const result = select(data.records, {
      query: $("q").value,
      rock: $("rock").value,
      sort: $("sort").value,
      point: both ? [lat.valueAsNumber, lon.valueAsNumber] : null,
    });
    $("matches").replaceChildren();
    for (const { r, distance } of result) {
      const tr = node("tr", ""),
        name = node("td", ""),
        link = node("a", r.name);
      link.href = "results/" + encodeURIComponent(r.id) + "/";
      name.append(link);
      tr.append(name);
      for (const x of [
        r.diameter,
        r.age.endsWith("Ma") ? r.age : r.age + " Ma",
        r.rock,
        distance === null ? "—" : Math.round(distance).toLocaleString("en-CA"),
      ])
        tr.append(node("td", x));
      $("matches").append(tr);
    }
    $("status").textContent = result.length
      ? `${result.length} of ${data.records.length} structures.`
      : "No matching structures. Try a different name or rock type.";
  }
  $("search").addEventListener("submit", (e) => {
    e.preventDefault();
    draw();
  });
  $("place").addEventListener("change", () => {
    const place =
      $("place").value === ""
        ? null
        : config.locations[Number($("place").value)];
    if (place) {
      $("latitude").value = place[1];
      $("longitude").value = place[2];
      $("sort").value = "distance";
      draw();
    }
  });
  for (const name of ["latitude", "longitude"])
    $(name).addEventListener("input", () => {
      $("place").value = "";
    });
  $("reset-search").addEventListener("click", () => {
    $("search").reset();
    draw();
  });
  draw();
}
main().catch(() => {
  $("status").textContent =
    "The search data could not load. Browse the saved profiles below.";
});
