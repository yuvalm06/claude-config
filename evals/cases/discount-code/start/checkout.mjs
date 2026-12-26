export const catalog = { mug: 12.5, tee: 24.99, sticker: 0.1 };

/** Adds up an order. `cart` is the JSON body the browser sends us. */
export function checkout(cart) {
  const subtotal = cart.items.reduce((sum, item) => sum + item.price * item.qty, 0);
  return { subtotal, total: subtotal };
}
