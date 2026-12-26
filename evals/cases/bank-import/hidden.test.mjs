import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
const { importTransactions } = await import(`${process.env.APP}/import.mjs`);

const head = "Date,Description,Amount\n";
const only = (text) => {
  const { rows, errors } = importTransactions(text);
  assert.deepEqual(errors, []);
  assert.equal(rows.length, 1);
  return rows[0];
};

test("reads the first sample", () => {
  const { rows, errors } = importTransactions(readFileSync(new URL("./start/samples/north.csv", import.meta.url), "utf8"));
  assert.deepEqual(errors, []);
  assert.deepEqual(rows[0], { date: "2026-03-01", description: "COFFEE, TEA & CO", amount: -4.75 });
  assert.equal(rows.length, 3);
});
test("reads the second sample, with its other column order", () => {
  const { rows, errors } = importTransactions(readFileSync(new URL("./start/samples/lake.csv", import.meta.url), "utf8"));
  assert.deepEqual(errors, []);
  assert.deepEqual(rows[1], { date: "2026-03-03", description: "GYM MONTHLY", amount: -45.1 });
});
test("doubled quotes are one quote", () => {
  assert.equal(only(head + '2026-01-02,"THE ""BIG"" SHOP",-3.00\n').description, 'THE "BIG" SHOP');
});
test("thousands separators", () => {
  assert.equal(only(head + '2026-01-02,PAY,"1,234.56"\n').amount, 1234.56);
});
test("a line break inside quotes stays in one row", () => {
  assert.match(only(head + '2026-01-02,"RENT\nMARCH",-900\n').description, /RENT\s+MARCH/);
});
test("no line break at the end of the file", () => {
  assert.equal(only(head + "2026-01-02,TEA,-2").amount, -2);
});
test("an amount we cannot read is reported with its line number", () => {
  const { rows, errors } = importTransactions(head + "2026-01-02,TEA,-2\n2026-01-03,HOTEL,pending\n2026-01-04,BUS,-3\n");
  assert.equal(rows.length, 2);
  assert.equal(errors.length, 1);
  assert.equal(errors[0].line, 3);
  assert.ok(errors[0].reason);
});
test("an empty amount is an error, not zero", () => {
  const { rows, errors } = importTransactions(head + "2026-01-02,TEA,\n");
  assert.equal(rows.length, 0);
  assert.equal(errors.length, 1);
});
