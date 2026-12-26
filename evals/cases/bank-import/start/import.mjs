/** Turns a bank export into transactions. */
export function importTransactions(text) {
  const [, ...lines] = text.split("\n");
  return lines.map((line) => {
    const [date, description, amount] = line.split(",");
    return { date, description, amount: Number(amount) };
  });
}
