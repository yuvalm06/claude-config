import assert from "node:assert/strict";
import { test } from "node:test";
import { importTransactions } from "./import.mjs";

test("reads a simple file", () => {
  const result = importTransactions("Date,Description,Amount\n2026-01-02,TEA,-2.5");
  const rows = result.rows ?? result;
  assert.deepEqual(rows, [{ date: "2026-01-02", description: "TEA", amount: -2.5 }]);
});
