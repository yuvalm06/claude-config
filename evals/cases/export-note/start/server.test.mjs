import assert from "node:assert/strict";
import { after, before, test } from "node:test";
import { createApp } from "./server.mjs";

const app = createApp();
let base;
before(() => new Promise((ok) => app.listen(0, () => ((base = `http://127.0.0.1:${app.address().port}`), ok()))));
after(() => app.close());

const get = (path, user) => fetch(base + path, { headers: user ? { "x-user": user } : {} });

test("lists only your own notes", async () => {
  const list = await (await get("/notes", "ana")).json();
  assert.deepEqual(list.map((n) => n.id), ["n1"]);
});

test("asks you to sign in", async () => {
  assert.equal((await get("/notes")).status, 401);
});
