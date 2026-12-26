import assert from "node:assert/strict";
import { test } from "node:test";
const { chainPull } = await import(`${process.env.APP}/drive.mjs`);

// By hand: pitch diameter = pitch / sin(180 / teeth), pull = torque / (diameter / 2), lengths in metres.
const near = (got, want) => assert.ok(Math.abs(got - want) / want < 0.002, `got ${got}, want about ${want}`);

test("100 Nm on 11 teeth of 12.7 mm pitch", () => near(chainPull(100, 11, 12.7), 4436.7));
test("60 Nm on 13 teeth of 15.875 mm pitch", () => near(chainPull(60, 13, 15.875), 1809.0));
test("twice the torque is twice the pull", () => near(chainPull(200, 11, 12.7) / chainPull(100, 11, 12.7), 2));
for (const [name, args] of Object.entries({
  "no teeth": [100, 0, 12.7],
  "half a tooth": [100, 11.5, 12.7],
  "negative pitch": [100, 11, -12.7],
  "torque is not a number": [NaN, 11, 12.7],
  "missing pitch": [100, 11],
})) {
  test(`throws: ${name}`, () => assert.throws(() => chainPull(...args)));
}
