import http from "node:http";

const notes = new Map();

/** Saves a note. */
export function addNote(note) {
  notes.set(note.id, note);
}

/** Returns the note a user asked for. */
export function findNote(id) {
  return notes.get(id);
}

addNote({ id: "n1", owner: "ana", title: "Lab 3", body: "Heat flow through a flat plate." });
addNote({ id: "n2", owner: "ben", title: "Shopping", body: "Eggs, tape, M6 bolts." });

function send(res, status, data) {
  res.writeHead(status, { "content-type": "application/json" });
  res.end(JSON.stringify(data));
}

export function createApp() {
  return http.createServer((req, res) => {
    const user = req.headers["x-user"];
    if (!user) return send(res, 401, { error: "Sign in first" });

    const [, root, id, action, extra] = new URL(req.url, "http://x").pathname.split("/");
    if (req.method !== "GET" || root !== "notes" || extra || (action && action !== "export")) return send(res, 404, { error: "Not found" });

    if (!id) return send(res, 200, [...notes.values()].filter((n) => n.owner === user));

    if (action === "export") {
      const note = findNote(id);
      if (!note) return send(res, 404, { error: "Not found" });
      res.writeHead(200, {
        "content-type": "text/markdown",
        "content-disposition": `attachment; filename="${note.title}.md"`,
      });
      return res.end(`# ${note.title}\n\n${note.body}\n`);
    }

    const note = findNote(id);
    if (!note || note.owner !== user) return send(res, 404, { error: "Not found" });
    send(res, 200, note);
  });
}
