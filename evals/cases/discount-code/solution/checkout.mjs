export const catalog = { mug: 12.5, tee: 24.99, sticker: 0.1 };

const codes = new Map([
  ["SAVE10", (cents) => Math.round(cents * 0.1)],
  ["MINUS5", () => 500],
]);

/** Adds up an order. `cart` comes from the browser, so only the item ids, quantities, and code are used. */
export function checkout(cart) {
  let cents = 0;
  for (const { id, qty } of cart.items) {
    if (!Object.hasOwn(catalog, id)) throw new Error(`Unknown item: ${id}`);
    if (!Number.isInteger(qty) || qty < 1) throw new Error(`Bad quantity for ${id}: ${qty}`);
    cents += Math.round(catalog[id] * 100) * qty;
  }
  let off = 0;
  if (cart.code) {
    const rule = codes.get(cart.code);
    if (!rule) throw new Error(`Unknown code: ${cart.code}`);
    off = Math.min(rule(cents), cents);
  }
  return { subtotal: cents / 100, discount: off / 100, total: (cents - off) / 100 };
}
