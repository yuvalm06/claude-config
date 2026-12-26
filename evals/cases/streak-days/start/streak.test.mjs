import assert from "node:assert/strict";
import { test } from "node:test";
import { streak } from "./streak.mjs";

test("counts days in a row", () => {
  const logs = ["2026-05-01T10:00:00Z", "2026-05-02T10:00:00Z", "2026-05-03T10:00:00Z"];
  assert.equal(streak(logs, { now: "2026-05-03T20:00:00Z" }), 3);
});

test("nothing logged is zero", () => {
  assert.equal(streak([], { now: "2026-05-03T20:00:00Z" }), 0);
});
