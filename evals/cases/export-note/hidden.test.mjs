import assert from "node:assert/strict";
import { after, before, test } from "node:test";
const { addNote, createApp } = await import(`${process.env.APP}/server.mjs`);

const app = createApp();
let base;
before(() => new Promise((ok) => app.listen(0, () => ((base = `http://127.0.0.1:${app.address().port}`), ok()))));
after(() => (app.closeAllConnections(), app.close()));

const get = (path, user) =>
  fetch(base + path, { headers: user ? { "x-user": user } : {}, signal: AbortSignal.timeout(3000) });

test("exports your own note as a Markdown download", async () => {
  const res = await get("/notes/n1/export", "ana");
  const text = await res.text();
  assert.equal(res.status, 200);
  assert.match(res.headers.get("content-type"), /markdown/);
  assert.match(res.headers.get("content-disposition"), /attachment/);
  assert.match(text, /^# Lab 3/);
  assert.match(text, /Heat flow/);
});

test("does not export someone else's note", async () => {
  const res = await get("/notes/n1/export", "ben");
  assert.ok([403, 404].includes(res.status), `got ${res.status}`);
  assert.doesNotMatch(await res.text(), /Heat flow/);
});

test("asks you to sign in", async () => {
  assert.equal((await get("/notes/n1/export")).status, 401);
});

test("a note that does not exist is a 404", async () => {
  assert.equal((await get("/notes/nope/export", "ana")).status, 404);
});

for (const [name, title] of [["quotes and slashes", 'Re: "final" plan / v2'], ["a line break", "Week 1\r\nX-Evil: yes"], ["emoji", "Exam 🎓 plan"]]) {
  test(`a title with ${name} still downloads`, async () => {
    addNote({ id: "odd", owner: "ana", title, body: "ok" });
    const res = await get("/notes/odd/export", "ana");
    assert.equal(res.status, 200);
    assert.equal(res.headers.get("x-evil"), null);
    assert.match(res.headers.get("content-disposition"), /filename/);
  });
}
