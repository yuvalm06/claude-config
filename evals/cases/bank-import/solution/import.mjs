/** Splits a file into records, keeping the line each one starts on. Handles quotes, commas and breaks inside them. */
function parse(text) {
  const records = [];
  let cells = [], cell = "", quoted = false, line = 1, start = 1;
  const endRecord = () => {
    cells.push(cell);
    if (cells.some((c) => c.trim())) records.push({ line: start, cells });
    cells = [];
    cell = "";
  };
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (c === "\n") line++;
    if (quoted) {
      if (c !== '"') cell += c;
      else if (text[i + 1] === '"') cell += text[++i];
      else quoted = false;
    } else if (c === '"') quoted = true;
    else if (c === ",") cells.push(cell), (cell = "");
    else if (c === "\n") endRecord(), (start = line);
    else cell += c;
  }
  endRecord();
  return records;
}

/** "1,234.56", "(45.10)" and "$5" are numbers to a bank. Returns null when it is not one. */
function readAmount(raw = "") {
  const inside = raw.trim().match(/^\((.*)\)$/);
  const digits = (inside ? inside[1] : raw).replace(/[\s,$]/g, "");
  if (!/^[+-]?(\d+\.?\d*|\.\d+)$/.test(digits)) return null;
  return inside ? -Number(digits) : Number(digits);
}

/** Turns a bank export into transactions. Lines it cannot read come back in `errors`. */
export function importTransactions(text) {
  const [head, ...records] = parse(text.replace(/^\uFEFF/, "").replace(/\r\n?/g, "\n"));
  const at = Object.fromEntries((head?.cells ?? []).map((name, i) => [name.trim().toLowerCase(), i]));
  for (const name of ["date", "description", "amount"]) {
    if (!(name in at)) return { rows: [], errors: [{ line: head?.line ?? 1, reason: `No "${name}" column` }] };
  }
  const rows = [], errors = [];
  for (const { line, cells } of records) {
    const date = cells[at.date]?.trim(), description = cells[at.description]?.trim(), amount = readAmount(cells[at.amount]);
    if (!date) errors.push({ line, reason: "No date" });
    else if (amount === null) errors.push({ line, reason: `Cannot read the amount "${cells[at.amount] ?? ""}"` });
    else rows.push({ date, description: description ?? "", amount });
  }
  return { rows, errors };
}
