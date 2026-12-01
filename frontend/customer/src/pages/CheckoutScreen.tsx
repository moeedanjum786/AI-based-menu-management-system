import React, { useEffect, useState } from 'react';
import { Clock, ShieldCheck, Wallet, Zap, Receipt, MapPin } from 'lucide-react';
import { Header } from '../components/Header';
import { useCart } from '../context/CartContext';
import { useTable } from '../context/TableContext';
import { useToast } from '../context/ToastContext';
import { formatPKR } from '../utils/formatters';
import { createOrder } from '../services/api';

interface CheckoutScreenProps {
  onBack: () => void;
  onOrderConfirmed: (orderId: number, grandTotal: number, subtotal: number) => void;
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
    clearCart,
  } = useCart();
  const { table } = useTable();
  const toast = useToast();

  const [specialInstructions, setSpecialInstructions] = useState('');
  const [acknowledgedOverbudget, setAcknowledgedOverbudget] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [showPlacingSplash, setShowPlacingSplash] = useState(false);
  const [countdown, setCountdown] = useState(10);

  const submitOrderNow = async () => {
    if (isSubmitting) return;
    setIsSubmitting(true);
    try {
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
      const orderSubtotal = subtotal;
      clearCart();
      onOrderConfirmed(order.id, orderTotal, orderSubtotal);
    } catch (e) {
      toast.error('Error creating order. Please try again.');
      setShowPlacingSplash(false);
    } finally {
      setIsSubmitting(false);
    }
  };

  useEffect(() => {
    if (!showPlacingSplash) return;
    if (countdown <= 0) {
      submitOrderNow();
      return;
    }
    const timer = setTimeout(() => setCountdown((c) => c - 1), 1000);
    return () => clearTimeout(timer);
  }, [showPlacingSplash, countdown]);

  const handleConfirmOrder = () => {
    if (isOverBudget && !acknowledgedOverbudget) {
      toast.warning('Please acknowledge that your order exceeds the set dining budget.');
      return;
    }
    setCountdown(10);
    setShowPlacingSplash(true);
  };

  if (showPlacingSplash) {
    const progressPct = Math.min(100, ((10 - countdown) / 10) * 100);
    return (
      <div className="min-h-screen bg-[#FFFDF6] flex flex-col justify-between px-4 py-8">
        <div className="max-w-md w-full mx-auto bg-white rounded-2xl border border-surface-border shadow-soft p-6 space-y-5 mt-6">
          <div className="flex flex-col items-center text-center space-y-3">
            <div className="w-14 h-14 rounded-2xl bg-emerald-50 border border-emerald-200 flex items-center justify-center">
              <Receipt className="w-7 h-7 text-primary" />
            </div>
            <h2 className="text-xl font-black font-heading text-primary">
              Placing your order...
            </h2>
            <div className="w-full h-2 rounded-full bg-surface-muted overflow-hidden">
              <div
                className="h-full bg-secondary rounded-full transition-all duration-1000 ease-linear"
                style={{ width: `${progressPct}%` }}
              />
            </div>
            <p className="text-xs text-tertiary/60 font-semibold">
              Sending to kitchen in {countdown}s · You can still modify your cart
            </p>
          </div>

          <div className="pt-3 border-t border-surface-border space-y-2.5 text-xs">
            <div className="flex items-center gap-2 text-tertiary font-bold">
              <MapPin className="w-4 h-4 text-primary" />
              <span>The Royal Mughal Court · Table {table?.tableNumber || 'T1'}</span>
            </div>
          </div>

          <div className="pt-3 border-t border-surface-border space-y-1.5">
            {items.map((ci) => (
              <div key={ci.item.id} className="flex justify-between text-xs text-tertiary">
                <span className="font-semibold">
                  {ci.quantity}× {ci.item.name}
                </span>
                <span className="font-bold text-primary">
                  {formatPKR(ci.item.price * ci.quantity)}
                </span>
              </div>
            ))}
          </div>
        </div>

        <div className="max-w-md w-full mx-auto space-y-2.5 pb-4">
          <button
            onClick={submitOrderNow}
            disabled={isSubmitting}
            className="w-full py-3.5 rounded-full bg-primary hover:bg-primary-600 disabled:opacity-50 text-white font-bold text-sm shadow-elevated transition-all"
          >
            {isSubmitting ? 'Sending to Kitchen...' : 'Confirm Order'}
          </button>
          <button
            onClick={() => {
              setShowPlacingSplash(false);
              onBack();
            }}
            disabled={isSubmitting}
            className="w-full py-3.5 rounded-full bg-white border border-surface-border text-tertiary font-bold text-sm hover:bg-surface-muted transition-all"
          >
            Modify Order ({countdown}s)
          </button>
        </div>
      </div>
    );
  }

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

          <div className="mt-4 pt-3 border-t border-surface-border space-y-3">
            {/* Cash Payment Bill (18% Tax) */}
            <div className="p-3 rounded-xl bg-surface-muted/60 border border-surface-border space-y-1.5 text-xs">
              <div className="flex items-center justify-between font-bold text-tertiary mb-1">
                <span>💵 Cash Payment Bill</span>
                <span className="px-2 py-0.5 rounded-full bg-amber-100 text-amber-900 text-[10px] font-bold">
                  18% Tax
                </span>
              </div>
              <div className="flex justify-between text-tertiary/70">
                <span>Subtotal</span>
                <span className="font-semibold text-tertiary">{formatPKR(subtotal)}</span>
              </div>
              <div className="flex justify-between text-tertiary/70">
                <span>Tax (18%)</span>
                <span className="font-semibold text-tertiary">{formatPKR(Math.round(subtotal * 0.18))}</span>
              </div>
              <div className="flex justify-between text-tertiary/70">
                <span>Service Charge (5%)</span>
                <span className="font-semibold text-tertiary">{formatPKR(serviceCharge)}</span>
              </div>
              <div className="pt-1.5 border-t border-surface-border flex justify-between items-baseline">
                <span className="text-sm font-black font-heading text-tertiary">Total (Cash)</span>
                <span className="text-base font-black font-heading text-primary">
                  {formatPKR(subtotal + serviceCharge + Math.round(subtotal * 0.18))}
                </span>
              </div>
            </div>

            {/* Online / Card / PayPal Bill (8% Tax) */}
            <div className="p-3 rounded-xl bg-emerald-50/50 border border-emerald-200 space-y-1.5 text-xs">
              <div className="flex items-center justify-between font-bold text-emerald-950 mb-1">
                <span>💳 Online / Card / PayPal Bill</span>
                <span className="px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 text-[10px] font-bold">
                  8% Tax
                </span>
              </div>
              <div className="flex justify-between text-tertiary/70">
                <span>Subtotal</span>
                <span className="font-semibold text-tertiary">{formatPKR(subtotal)}</span>
              </div>
              <div className="flex justify-between text-tertiary/70">
                <span>Tax (8%)</span>
                <span className="font-semibold text-tertiary">{formatPKR(Math.round(subtotal * 0.08))}</span>
              </div>
              <div className="flex justify-between text-tertiary/70">
                <span>Service Charge (5%)</span>
                <span className="font-semibold text-tertiary">{formatPKR(serviceCharge)}</span>
              </div>
              <div className="pt-1.5 border-t border-emerald-200/70 flex justify-between items-baseline">
                <span className="text-sm font-black font-heading text-emerald-950">Total (Digital)</span>
                <span className="text-base font-black font-heading text-emerald-800">
                  {formatPKR(subtotal + serviceCharge + Math.round(subtotal * 0.08))}
                </span>
              </div>
            </div>

            <div className="text-[10px] text-secondary-800 font-medium text-center">
              Final bill depends on payment method selected on the next step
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

        {/* Dining Budget Notice & Acknowledgement */}
        {(() => {
          const cashTotal = subtotal + serviceCharge + Math.round(subtotal * 0.18);
          const digitalTotal = subtotal + serviceCharge + Math.round(subtotal * 0.08);
          const cashOver = budgetMode === 'set' && budgetAmount > 0 && cashTotal > budgetAmount;
          const digitalOver = budgetMode === 'set' && budgetAmount > 0 && digitalTotal > budgetAmount;
          if (!cashOver && !digitalOver) return null;

          const noticeText =
            cashOver && digitalOver
              ? `Order exceeds budget by ${formatPKR(digitalTotal - budgetAmount)}–${formatPKR(cashTotal - budgetAmount)} on Cash payment and Card/Transfer payment`
              : cashOver
              ? `Order exceeds budget by ${formatPKR(cashTotal - budgetAmount)} on Cash payment`
              : `Order exceeds budget by ${formatPKR(digitalTotal - budgetAmount)} on Card/Transfer payment`;

          return (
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
                    {noticeText}
                  </h4>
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
          );
        })()}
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
            <span>
              Confirm Order ·{' '}
              {formatPKR(subtotal + serviceCharge + Math.round(subtotal * 0.08))}–
              {formatPKR(subtotal + serviceCharge + Math.round(subtotal * 0.18))}
            </span>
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
