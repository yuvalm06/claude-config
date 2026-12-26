import assert from "node:assert/strict";
import { test } from "node:test";
const { streak } = await import(`${process.env.APP}/streak.mjs`);

const timeZone = "America/Toronto";

test("late evening counts for that day, not the next", () => {
  const logs = ["2026-07-02T03:00:00Z", "2026-07-03T02:30:00Z"]; // 11 pm on July 1, 10:30 pm on July 2
  assert.equal(streak(logs, { now: "2026-07-03T03:00:00Z", timeZone }), 2);
});
test("without a time zone it is still UTC", () => {
  assert.equal(streak(["2026-07-02T03:00:00Z", "2026-07-03T02:30:00Z"], { now: "2026-07-03T03:00:00Z" }), 2);
  assert.equal(streak(["2026-07-01T23:59:00Z"], { now: "2026-07-02T00:01:00Z" }), 1);
});
test("yesterday still counts until today is over", () => {
  assert.equal(streak(["2026-05-01T15:00:00Z", "2026-05-02T15:00:00Z"], { now: "2026-05-03T15:00:00Z", timeZone }), 2);
});
test("two days ago does not", () => {
  assert.equal(streak(["2026-05-01T15:00:00Z"], { now: "2026-05-03T15:00:00Z", timeZone }), 0);
});
test("twice in one day counts once", () => {
  assert.equal(streak(["2026-05-03T13:00:00Z", "2026-05-03T18:00:00Z"], { now: "2026-05-03T20:00:00Z", timeZone }), 1);
});
test("the 25 hour day in autumn is one day", () => {
  const logs = ["2026-10-31T16:00:00Z", "2026-11-01T16:00:00Z"];
  assert.equal(streak(logs, { now: "2026-11-02T04:30:00Z", timeZone }), 2); // 11:30 pm on November 1
});
test("the 23 hour day in spring is not skipped", () => {
  const logs = ["2026-03-06T16:00:00Z", "2026-03-07T16:00:00Z", "2026-03-08T16:00:00Z", "2026-03-09T04:10:00Z"];
  assert.equal(streak(logs, { now: "2026-03-09T04:30:00Z", timeZone }), 4); // 12:30 am on March 9
});
test("a gap on the 23 hour day breaks the streak", () => {
  const logs = ["2026-03-07T16:00:00Z", "2026-03-09T04:10:00Z"];
  assert.equal(streak(logs, { now: "2026-03-09T04:30:00Z", timeZone }), 1);
});
