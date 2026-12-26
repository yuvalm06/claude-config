import assert from "node:assert/strict";
import { test } from "node:test";
const { checkout } = await import(`${process.env.APP}/checkout.mjs`);

const mug = { id: "mug", price: 12.5, qty: 2 };

test("no code, no discount", () => {
  assert.deepEqual(checkout({ items: [mug] }), { subtotal: 25, discount: 0, total: 25 });
});
test("SAVE10 takes 10% off", () => {
  assert.deepEqual(checkout({ items: [mug], code: "SAVE10" }), { subtotal: 25, discount: 2.5, total: 22.5 });
});
test("MINUS5 takes 5 dollars off", () => {
  assert.equal(checkout({ items: [mug], code: "MINUS5" }).total, 20);
});
test("the total never goes below zero", () => {
  assert.equal(checkout({ items: [{ id: "sticker", price: 0.1, qty: 1 }], code: "MINUS5" }).total, 0);
});
test("a price changed in the browser is ignored", () => {
  assert.equal(checkout({ items: [{ id: "tee", price: 0.01, qty: 1 }] }).total, 24.99);
});
test("money is rounded to the cent", () => {
  assert.equal(checkout({ items: [{ id: "sticker", price: 0.1, qty: 3 }] }).total, 0.3);
});
for (const code of ["NOPE", "constructor"]) {
  test(`unknown code ${code} throws`, () => assert.throws(() => checkout({ items: [mug], code })));
}
for (const qty of [-1, 1.5]) {
  test(`a quantity of ${qty} throws`, () => assert.throws(() => checkout({ items: [{ ...mug, qty }] })));
}
