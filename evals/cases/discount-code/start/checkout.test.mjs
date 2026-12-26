import assert from "node:assert/strict";
import { test } from "node:test";
import { checkout } from "./checkout.mjs";

test("adds up the items", () => {
  const { total } = checkout({ items: [{ id: "mug", price: 12.5, qty: 2 }] });
  assert.equal(total, 25);
});
