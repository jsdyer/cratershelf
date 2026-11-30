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
