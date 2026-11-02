export function formatPKR(amount: number): string {
  const rounded = Math.round(amount);
  return `PKR ${rounded.toLocaleString('en-US')}`;
}

export function calculateBilling(
  items: Array<{ item: { price: number }; quantity: number }>,
  taxRate: number = 0.16, // 16% GST
  serviceRate: number = 0.05 // 5% Service Charge
) {
  const subtotal = items.reduce((sum, item) => sum + item.item.price * item.quantity, 0);
  const serviceCharge = Math.round(subtotal * serviceRate);
  const taxAmount = Math.round(subtotal * taxRate);
  const grandTotal = subtotal + serviceCharge + taxAmount;

  return {
    subtotal,
    serviceCharge,
    taxAmount,
    grandTotal,
  };
}
