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

import { comparisonText, pairFromHash, pairMetrics } from "../web/model.mjs";
test("diameter sets the linear scale, area squares the ratio, tiny circles stay tiny", () => {
  assert.deepEqual(pairMetrics(100, 200), { scales: [.5, 1], width: 2, area: 4 });
  assert.equal(pairMetrics(45, .036).scales[1], .036 / 45);
  assert.equal(pairMetrics(25, 25).area, 1);
  assert.match(comparisonText({name:"A", km:10}, {name:"B", km:20}), /^B is twice/);
  for (const bad of [NaN, Infinity, 0, -1]) assert.throws(() => pairMetrics(2, bad));
});
test("pair links accept new IDs and fall back together on unknown values", () => {
  const ids = new Set(["a", "b", "new"]);
  const fallback = ["a", "b"];
  assert.deepEqual(pairFromHash("#a=new&b=b", ids, fallback), ["new", "b"]);
  assert.deepEqual(pairFromHash("#a=new&b=bad", ids, fallback), fallback);
});
