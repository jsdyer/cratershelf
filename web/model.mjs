export function fold(text) {
  return String(text)
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .toLocaleLowerCase("en-CA");
}
export function kilometres(lat, lon, r) {
  const rad = (v) => (v * Math.PI) / 180;
  const a =
    Math.sin(rad(r.latitude - lat) / 2) ** 2 +
    Math.cos(rad(lat)) *
      Math.cos(rad(r.latitude)) *
      Math.sin(rad(r.longitude - lon) / 2) ** 2;
  return 12742 * Math.asin(Math.sqrt(Math.min(1, a)));
}
export function select(
  records,
  { query = "", rock = "", sort = "size", point = null } = {},
) {
  const words = fold(query).split(/\s+/).filter(Boolean);
  const rows = records.filter(
    (r) =>
      (!rock || r.rock === rock) &&
      words.every((word) =>
        fold([r.name, r.reference, r.rock, r.isotope].join(" ")).includes(word),
      ),
  );
  return rows
    .map((r) => ({ r, distance: point ? kilometres(...point, r) : null }))
    .sort(
      (a, b) =>
        (sort === "size"
          ? b.r.diameter - a.r.diameter
          : sort === "distance" && point
            ? a.distance - b.distance
            : 0) || a.r.name.localeCompare(b.r.name, "en-CA"),
    );
}

export function pairMetrics(a, b) {
  if (![a, b].every(n => Number.isFinite(n) && n > 0))
    throw new RangeError("Expected positive finite diameters");
  const maximum = Math.max(a, b);
  const width = maximum / Math.min(a, b);
  return { scales: [a / maximum, b / maximum], width, area: width ** 2 };
}

export function pairFromHash(hash, ids, fallback) {
  const params = new URLSearchParams(hash.replace(/^#/, ""));
  const pair = [params.get("a"), params.get("b")];
  return pair.every(id => ids.has(id)) ? pair : fallback;
}

export function comparisonText(a, b) {
  const { width, area } = pairMetrics(a.km, b.km);
  if (width === 1) return "Both have the same listed diameter and circular area.";
  const [big, small] = a.km > b.km ? [a, b] : [b, a];
  if (width === 2) return big.name + " is twice as wide as " + small.name + ". Its circle covers four times the area.";
  const n = v => v.toLocaleString("en-CA", { maximumSignificantDigits: 4 });
  return big.name + " is about " + n(width) + " times as wide as " + small.name +
    ". Its circle covers about " + n(area) + " times the area.";
}
