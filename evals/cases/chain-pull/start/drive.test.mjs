import assert from "node:assert/strict";
import { test } from "node:test";
import { pitchRadius, ratio } from "./drive.mjs";

test("pitch radius of an 11 tooth sprocket", () => {
  assert.ok(Math.abs(pitchRadius(11, 12.7) - 45.08) < 0.01);
});

test("ratio", () => {
  assert.equal(ratio(11, 33), 3);
});
