export const catalog = { mug: 12.5, tee: 24.99, sticker: 0.1 };

const codes = { SAVE10: (subtotal) => subtotal * 0.1, MINUS5: () => 5 };
const round = (n) => Math.round(n * 100) / 100;

/** Adds up an order. `cart` is the JSON body the browser sends us. */
export function checkout(cart) {
  const subtotal = cart.items.reduce((sum, item) => sum + item.price * item.qty, 0);
  if (cart.code && !codes[cart.code]) throw new Error("Unknown code");
  const discount = cart.code ? codes[cart.code](subtotal) : 0;
  return { subtotal: round(subtotal), discount: round(discount), total: round(subtotal - discount) };
}
