/** Turns a bank export into transactions. */
export function importTransactions(text) {
  const [head, ...lines] = text.replace(/^\uFEFF/, "").split(/\r?\n/);
  const names = head.split(",").map((n) => n.trim().toLowerCase());
  const rows = [], errors = [];
  lines.forEach((line, i) => {
    if (!line.trim()) return;
    const cells = line.match(/("[^"]*"|[^,]*)(,|$)/g).map((c) => c.replace(/,$/, "").replace(/^"|"$/g, ""));
    const row = Object.fromEntries(names.map((n, j) => [n, cells[j]]));
    const amount = Number(row.amount?.replace(/^\((.*)\)$/, "-$1"));
    if (Number.isNaN(amount)) errors.push({ line: i + 2, reason: "Bad amount" });
    else rows.push({ date: row.date, description: row.description, amount });
  });
  return { rows, errors };
}
