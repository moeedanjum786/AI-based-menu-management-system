import React, { useState } from 'react';
import { Clock, ShieldCheck, Wallet, Zap } from 'lucide-react';
import { Header } from '../components/Header';
import { useCart } from '../context/CartContext';
import { useTable } from '../context/TableContext';
import { useToast } from '../context/ToastContext';
import { formatPKR } from '../utils/formatters';
import { createOrder } from '../services/api';

interface CheckoutScreenProps {
  onBack: () => void;
  onOrderConfirmed: (orderId: number, grandTotal: number) => void;
}

export const CheckoutScreen: React.FC<CheckoutScreenProps> = ({
  onBack,
  onOrderConfirmed,
}) => {
  const {
    items,
    budgetMode,
    budgetAmount,
    subtotal,
    serviceCharge,
    taxAmount,
    grandTotal,
    isOverBudget,
    overBudgetDiff,
    clearCart,
  } = useCart();
  const { table } = useTable();
  const toast = useToast();

  const [specialInstructions, setSpecialInstructions] = useState('');
  const [acknowledgedOverbudget, setAcknowledgedOverbudget] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleConfirmOrder = async () => {
    if (isOverBudget && !acknowledgedOverbudget) {
      toast.warning('Please acknowledge that your order exceeds the set dining budget.');
      return;
    }

    setIsSubmitting(true);
    try {
      // Build cart dictionary as expected by backend /api/orders: { [itemId]: { name, price, quantity } }
      const cartDict: Record<number, { name: string; price: number; quantity: number }> = {};
      items.forEach((ci) => {
        cartDict[ci.item.id] = {
          name: ci.item.name,
          price: ci.item.price,
          quantity: ci.quantity,
        };
      });

      const order = await createOrder({
        tableId: table?.id || 1,
        tableNumber: table?.tableNumber || '01',
        cart: cartDict,
        budget: budgetAmount,
        budgetMode,
        budgetAmount,
        subtotal,
        serviceCharge,
        taxAmount,
        grandTotal,
        isOverBudget,
        budgetExceeded: isOverBudget,
        customerAcceptedOverbudget: acknowledgedOverbudget,
        specialInstructions,
      });
      toast.success('Order placed successfully! Transmitting to kitchen...');
      const orderTotal = grandTotal;
      clearCart();
      onOrderConfirmed(order.id, orderTotal);
    } catch (e) {
      toast.error('Error creating order. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#FFFDF6] pb-32">
      <Header title="SmartDine" subtitle="Review & Confirm" showBack onBack={onBack} />

      <main className="max-w-md mx-auto px-4 pt-3">
        {/* Step Indicator Banner */}
        <div className="flex items-center justify-between text-xs font-bold text-tertiary mb-3">
          <div className="flex items-center gap-1.5 text-secondary-800">
            <span className="w-2 h-2 rounded-full bg-secondary" />
            <span>STEP 2 OF 2 · FINAL REVIEW</span>
          </div>
          <div className="flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-surface-muted text-tertiary/70 text-[11px]">
            <Clock className="w-3 h-3" />
            <span>Est. 20–25 mins</span>
          </div>
        </div>

        {/* Dine-in Sanctuary Info Card */}
        <div className="p-4 rounded-card-sm bg-white border border-surface-border shadow-soft">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-[10px] font-extrabold uppercase tracking-wider text-secondary-800 flex items-center gap-1">
                🍴 DINE-IN SANCTUARY
              </span>
              <h2 className="text-base font-black font-heading text-primary mt-0.5">
                Table {table?.tableNumber || '07'} · The Royal Mughal Court
              </h2>
            </div>
            <div className="w-9 h-9 rounded-full bg-surface-muted flex items-center justify-center text-primary">
              🛎️
            </div>
          </div>

          <div className="mt-3 p-2.5 rounded-lg bg-surface-muted flex items-center gap-3 text-xs text-tertiary">
            <span className="font-semibold">Server: {table?.assignedServer || 'Hamza R.'}</span>
            <span>•</span>
            <span className="text-tertiary/70">Party: {table?.seatingCapacity || 2} Guests</span>
          </div>
        </div>

        {/* Selected Items */}
        <div className="mt-5 p-4 rounded-card-sm bg-white border border-surface-border shadow-soft">
          <div className="flex items-center justify-between mb-3 text-xs">
            <div className="font-bold font-heading text-tertiary flex items-center gap-1.5">
              <span>🧾</span>
              <span>Selected Items</span>
            </div>
            <span className="text-tertiary/60">{items.length} items</span>
          </div>

          <div className="space-y-3">
            {items.map((cartItem) => (
              <div
                key={cartItem.item.id}
                className="flex items-center gap-3 pb-3 border-b border-surface-border/50 last:border-0 last:pb-0"
              >
                <div className="w-12 h-12 rounded-lg overflow-hidden bg-surface-muted flex-shrink-0">
                  <img
                    src={cartItem.item.imageUrl}
                    alt={cartItem.item.name}
                    className="w-full h-full object-cover"
                    onError={(e) => {
                      (e.target as HTMLImageElement).src = '/branding/logo.png';
                    }}
                  />
                </div>

                <div className="flex-1 min-w-0">
                  <div className="flex justify-between items-start">
                    <h4 className="text-xs font-bold text-tertiary truncate">
                      {cartItem.item.name}
                    </h4>
                    <span className="text-xs font-bold font-heading text-primary">
                      {formatPKR(cartItem.item.price * cartItem.quantity)}
                    </span>
                  </div>
                  <div className="flex items-center gap-1.5 text-[11px] text-tertiary/60 mt-0.5">
                    <span className="px-1.5 py-0.2 rounded bg-surface-muted font-bold text-tertiary">
                      × {cartItem.quantity}
                    </span>
                    <span className="truncate">{cartItem.portionSelection || 'Standard portion'}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>

          <div className="mt-4 pt-3 border-t border-surface-border space-y-1.5 text-xs">
            <div className="flex justify-between text-tertiary/70">
              <span>Subtotal</span>
              <span className="font-semibold text-tertiary">{formatPKR(subtotal)}</span>
            </div>
            <div className="flex justify-between text-tertiary/70">
              <span>Tax (18%)</span>
              <span className="font-semibold text-tertiary">{formatPKR(taxAmount)}</span>
            </div>
            <div className="flex justify-between text-tertiary/70">
              <span>Service Charge (5%)</span>
              <span className="font-semibold text-tertiary">{formatPKR(serviceCharge)}</span>
            </div>
            <div className="flex justify-between text-tertiary/70 font-medium text-[11px] text-emerald-800">
              <span>Service & GST included ✓</span>
              <span className="font-bold">{formatPKR(taxAmount + serviceCharge)}</span>
            </div>
            <div className="pt-2 border-t border-surface-border flex justify-between items-baseline">
              <div>
                <span className="text-sm font-black font-heading text-tertiary block">
                  Total Payable
                </span>
                <span className="text-[10px] text-secondary-800 font-medium">
                  Pay at table after dining
                </span>
              </div>
              <span className="text-xl font-black font-heading text-primary">
                {formatPKR(grandTotal)}
              </span>
            </div>
          </div>
        </div>

        {/* Special Kitchen Instructions */}
        <div className="mt-5 p-4 rounded-card-sm bg-white border border-surface-border shadow-soft">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center gap-1.5 text-xs font-bold text-tertiary">
              <span>🍲</span>
              <span>Special Kitchen Instructions (Optional)</span>
            </div>
            <span className="text-[10px] font-bold text-tertiary/50 uppercase">Chef's Note</span>
          </div>

          <textarea
            value={specialInstructions}
            onChange={(e) => setSpecialInstructions(e.target.value)}
            rows={2}
            className="w-full p-2.5 rounded-xl bg-surface-muted border border-surface-border text-xs text-tertiary focus:outline-none focus:border-primary"
            placeholder="e.g. Less spicy please, extra coriander garnish on Karahi."
          />

          <div className="mt-2.5 flex items-center gap-1.5 text-[11px] text-tertiary/70">
            <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
            <span>100% Halal Certified kitchen · Freshly prepared to order</span>
          </div>
        </div>

        {/* Dining Budget Notice & Acknowledgement (Figma match) */}
        {isOverBudget && (
          <div className="mt-5 p-4 rounded-card-sm bg-secondary-50/90 border border-secondary-200">
            <div className="flex items-start gap-3">
              <div className="w-8 h-8 rounded-full bg-secondary text-primary-950 flex items-center justify-center flex-shrink-0 mt-0.5">
                <Wallet className="w-4 h-4" />
              </div>
              <div>
                <span className="text-[10px] font-extrabold uppercase tracking-wider text-secondary-900 block">
                  DINING BUDGET NOTICE
                </span>
                <h4 className="text-xs font-black text-secondary-950 mt-0.5">
                  Order exceeds dining budget by PKR {overBudgetDiff.toLocaleString()}
                </h4>
                <p className="text-[11px] text-secondary-800 mt-0.5">
                  Target Budget: {formatPKR(budgetAmount)} | Current Total: {formatPKR(subtotal)}
                </p>
              </div>
            </div>

            <div className="mt-3 p-3 rounded-xl bg-white border border-secondary-200 flex items-start gap-2.5">
              <input
                type="checkbox"
                id="budgetAck"
                checked={acknowledgedOverbudget}
                onChange={(e) => setAcknowledgedOverbudget(e.target.checked)}
                className="mt-0.5 w-4 h-4 accent-primary rounded cursor-pointer"
              />
              <label htmlFor="budgetAck" className="text-xs text-tertiary cursor-pointer leading-tight">
                <span className="font-bold block">
                  I understand this order exceeds my {formatPKR(budgetAmount)} budget
                </span>
                <span className="text-[11px] text-tertiary/60">
                  Acknowledged for party billing and expense tracking
                </span>
              </label>
            </div>
          </div>
        )}
      </main>

      {/* Sticky Bottom Confirm Order Button */}
      <footer className="fixed bottom-0 inset-x-0 z-40 bg-white border-t border-surface-border p-3 shadow-elevated">
        <div className="max-w-md mx-auto space-y-2">
          <button
            onClick={handleConfirmOrder}
            disabled={isSubmitting}
            className="w-full py-4 rounded-full bg-primary hover:bg-primary-600 disabled:opacity-50 text-white font-bold text-sm flex items-center justify-center gap-2 shadow-elevated active:scale-[0.98] transition-all min-h-touch"
          >
            <Zap className="w-4 h-4 text-secondary fill-secondary" />
            <span>Confirm Order · {formatPKR(grandTotal)}</span>
          </button>

          <button
            onClick={onBack}
            className="w-full text-center text-xs font-semibold text-tertiary/70 hover:text-primary py-1"
          >
            ← Back to Cart
          </button>
        </div>
      </footer>
    </div>
  );
};
