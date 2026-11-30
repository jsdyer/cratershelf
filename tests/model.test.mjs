import test from "node:test";
import assert from "node:assert/strict";
import { kilometres, select } from "../web/model.mjs";
const sample = [
  {
    name: "Québec example",
    reference: "Source A",
    rock: "mixed",
    diameter: 5,
    latitude: 50,
    longitude: -70,
  },
  {
    name: "Sample",
    reference: "Source B",
    rock: "mixed",
    diameter: 25,
    latitude: 51,
    longitude: -70,
  },
];
test("unlisted custom coordinates, accent folding and one-degree distance", () => {
  assert.equal(
    select(sample, { query: "quebec a" })[0].r.name,
    "Québec example",
  );
  assert.equal(select(sample, { query: "absent" }).length, 0);
  assert.equal(select(sample, { sort: "size" })[0].r.name, "Sample");
  assert.equal(
    select(sample, { sort: "distance", point: [50, -70] })[0].distance,
    0,
  );
  assert.ok(Math.abs(kilometres(50, -70, sample[1]) - 111.195) < 0.002);
});
