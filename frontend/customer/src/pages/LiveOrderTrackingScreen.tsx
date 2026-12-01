import React, { useEffect, useState } from 'react';
import { Clock, CheckCircle2, Flame, Bell, Sparkles, Utensils } from 'lucide-react';
import { Header } from '../components/Header';
import type { Order } from '../types';
import { getOrder } from '../services/api';
import { formatPKR } from '../utils/formatters';
import { useTable } from '../context/TableContext';

interface LiveOrderTrackingScreenProps {
  orderId?: number | null;
  paymentMethod?: string | null;
  onPayBill?: () => void;
  onGoToReview: () => void;
  onBackToMenu: () => void;
}

export const LiveOrderTrackingScreen: React.FC<LiveOrderTrackingScreenProps> = ({
  orderId,
  paymentMethod,
  onPayBill,
  onGoToReview,
  onBackToMenu,
}) => {
  const [order, setOrder] = useState<Order | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const { table, restaurant, triggerCallServer } = useTable();

  useEffect(() => {
    let activeId = orderId;
    if (!activeId) {
      try {
        const cached = sessionStorage.getItem('smartdine_active_order');
        if (cached) {
          const parsed = JSON.parse(cached);
          activeId = parsed?.id;
        }
      } catch {}
    }

    if (!activeId) {
      setOrder(null);
      setLoading(false);
      return;
    }

    setLoading(true);
    const fetchLatest = () => {
      getOrder(activeId!)
        .then((res) => {
          if (!res) {
            try {
              sessionStorage.removeItem('smartdine_active_order');
            } catch {}
            setOrder(null);
          } else {
            setOrder(res);
          }
        })
        .catch((err) => {
          console.error(err);
        })
        .finally(() => {
          setLoading(false);
        });
    };

    fetchLatest();
    const poll = setInterval(fetchLatest, 4000);
    return () => clearInterval(poll);
  }, [orderId]);

  if (loading) {
    return (
      <div className="min-h-screen bg-[#FFFDF6] flex items-center justify-center">
        <div className="text-sm font-bold text-primary animate-pulse flex items-center gap-2">
          <span>🍳</span>
          <span>Checking table kitchen orders...</span>
        </div>
      </div>
    );
  }

  // Realistic Empty State when no order is placed yet
  if (!order || !order.items || order.items.length === 0) {
    return (
      <div className="min-h-screen bg-[#FFFDF6] pb-32">
        <Header
          title={restaurant?.name || "The Royal Mughal Court"}
          subtitle={`Orders · Powered by ${restaurant?.platformName || 'SmartDine'}`}
          showBack
          onBack={onBackToMenu}
        />

        <main className="max-w-md mx-auto px-4 pt-10 text-center">
          <div className="w-20 h-20 mx-auto rounded-full bg-surface-muted border border-surface-border flex items-center justify-center text-3xl shadow-soft">
            🍽️
          </div>
          <h2 className="text-xl font-black font-heading text-primary mt-4">
            No Active Orders Placed Yet
          </h2>
          <p className="text-xs text-tertiary/70 mt-1.5 max-w-xs mx-auto leading-relaxed">
            Table {table?.tableNumber || '01'} currently has no active meals in the kitchen. Browse the royal menu and add items to your cart to place an order.
          </p>

          <div className="mt-6 flex flex-col gap-2.5 max-w-xs mx-auto">
            <button
              onClick={onBackToMenu}
              className="w-full py-3.5 rounded-full bg-primary hover:bg-primary-600 text-white font-bold text-xs shadow-elevated active:scale-95 transition-all flex items-center justify-center gap-1.5"
            >
              <Utensils className="w-4 h-4 text-secondary" />
              <span>Explore Royal Menu</span>
            </button>
            <button
              onClick={triggerCallServer}
              className="w-full py-3 rounded-full bg-white border border-surface-border text-tertiary font-bold text-xs hover:border-primary/40 active:scale-95 transition-all flex items-center justify-center gap-1.5"
            >
              <Bell className="w-3.5 h-3.5 text-secondary" />
              <span>Call Waitstaff to Table</span>
            </button>
          </div>
        </main>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#FFFDF6] pb-32">
      <Header
        title={restaurant?.name || "The Royal Mughal Court"}
        subtitle={`Live Kitchen Tracking · Powered by ${restaurant?.platformName || 'SmartDine'}`}
        showBack
        onBack={onBackToMenu}
      />

      <main className="max-w-md mx-auto px-4 pt-3">
        {/* Status Header Banner */}
        <div className="p-4 rounded-card-sm bg-white border border-surface-border shadow-soft flex items-center justify-between">
          <div>
            <div className="flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-900 text-[10px] font-extrabold tracking-wider uppercase inline-flex mb-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-600 animate-ping" />
              <span>{order.statusText}</span>
            </div>
            <div className="text-3xl font-black font-heading text-primary">
              {(() => {
                const o: any = order;
                if (o.status === 'served') return 'Delivered';
                if (o.status === 'ready') return 'Ready now';
                if (o.status === 'in_preparation' && typeof o.slaLimitMinutes === 'number' && typeof o.elapsedMinutes === 'number') {
                  const rem = Math.max(1, o.slaLimitMinutes - o.elapsedMinutes);
                  return `${rem} min${rem === 1 ? '' : 's'} left`;
                }
                return order.estimatedMinutesRange;
              })()}
            </div>
            <div className="text-[11px] text-tertiary/50 flex items-center gap-1 mt-0.5">
              <Clock className="w-3 h-3" />
              <span>{order.placedAgoText}</span>
            </div>
          </div>

          <div className="text-right flex flex-col items-end">
            <span className="text-xs font-bold text-secondary-800">
              Order {order.orderNumber}
            </span>
            <div className="mt-2 flex items-center gap-2 p-1.5 pr-2.5 rounded-full bg-surface-muted border border-surface-border">
              <div className="w-7 h-7 rounded-full bg-primary text-white text-[11px] font-bold flex items-center justify-center">
                HR
              </div>
              <div className="text-left">
                <span className="text-[9px] text-tertiary/50 block leading-tight">Server</span>
                <span className="text-xs font-bold text-tertiary leading-tight">
                  {order.serverName}
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Live Preparation Flow Timeline (Synced with Kitchen Status) */}
        {(() => {
          const st = (order as any).status || 'pending_confirmation';
          const stepIndex =
            st === 'served' ? 4 : st === 'ready' ? 3 : st === 'in_preparation' ? 2 : 1;

          return (
            <div className="mt-5 p-4 rounded-card-sm bg-white border border-surface-border shadow-soft">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-sm font-extrabold font-heading text-tertiary">
                  Live Preparation Flow
                </h2>
                <span className="px-2.5 py-0.5 rounded-full bg-secondary-100 text-secondary-900 text-[11px] font-bold">
                  Step {stepIndex} of 4
                </span>
              </div>

              <div className="relative pl-6 space-y-6 before:absolute before:left-2.5 before:top-3 before:bottom-3 before:w-0.5 before:bg-surface-border">
                {/* Step 1: Order Received */}
                <div className="relative">
                  <div className={`absolute -left-6 top-0.5 w-5 h-5 rounded-full flex items-center justify-center ${stepIndex > 1 ? 'bg-primary text-white' : 'bg-secondary text-primary-950 animate-pulse'}`}>
                    <CheckCircle2 className="w-3.5 h-3.5" />
                  </div>
                  <div className="flex justify-between items-baseline">
                    <h4 className="text-xs font-bold text-tertiary">Order Received</h4>
                    <span className="text-[10px] font-bold text-secondary-800">
                      {stepIndex === 1 ? 'Awaiting Kitchen' : 'Confirmed'}
                    </span>
                  </div>
                  <p className="text-[11px] text-tertiary/60 mt-0.5">
                    {stepIndex === 1
                      ? 'Sent to Kitchen Display Station for confirmation'
                      : 'Confirmed by Kitchen Display Station'}
                  </p>
                </div>

                {/* Step 2: In Preparation */}
                <div className={`relative ${stepIndex < 2 ? 'opacity-60' : ''}`}>
                  <div className={`absolute -left-6 top-0.5 w-5 h-5 rounded-full flex items-center justify-center ${
                    stepIndex > 2
                      ? 'bg-primary text-white'
                      : stepIndex === 2
                      ? 'bg-secondary text-primary-950 animate-pulse'
                      : 'bg-surface-muted border border-surface-border text-tertiary/50'
                  }`}>
                    <Flame className="w-3 h-3" />
                  </div>
                  <div className="flex justify-between items-baseline">
                    <h4 className={`text-xs ${stepIndex === 2 ? 'font-black text-secondary-900' : 'font-bold text-tertiary'}`}>
                      In Preparation
                    </h4>
                    <span className="text-[10px] font-bold text-secondary-800">
                      {stepIndex > 2 ? 'Done' : stepIndex === 2 ? 'Active' : 'Pending'}
                    </span>
                  </div>
                  {stepIndex >= 2 && (
                    <div className="mt-2 p-2.5 rounded-xl bg-secondary-50/70 border border-secondary-200 text-xs text-secondary-950 leading-relaxed">
                      {order.chefNote}
                    </div>
                  )}
                </div>

                {/* Step 3: Ready for Service */}
                <div className={`relative ${stepIndex < 3 ? 'opacity-60' : ''}`}>
                  <div className={`absolute -left-6 top-0.5 w-5 h-5 rounded-full flex items-center justify-center ${
                    stepIndex > 3
                      ? 'bg-primary text-white'
                      : stepIndex === 3
                      ? 'bg-secondary text-primary-950 animate-pulse'
                      : 'bg-surface-muted border border-surface-border text-tertiary/50'
                  }`}>
                    🍽️
                  </div>
                  <div className="flex justify-between items-baseline">
                    <h4 className={`text-xs ${stepIndex === 3 ? 'font-black text-secondary-900' : 'font-bold text-tertiary'}`}>
                      Ready for Service
                    </h4>
                    <span className="text-[10px] font-bold text-secondary-800">
                      {stepIndex > 3 ? 'Done' : stepIndex === 3 ? 'Active' : 'Pending'}
                    </span>
                  </div>
                  <p className="text-[11px] text-tertiary/60 mt-0.5">
                    Plating inspection &amp; table delivery
                  </p>
                </div>

                {/* Step 4: Served & Completed */}
                <div className={`relative ${stepIndex < 4 ? 'opacity-60' : ''}`}>
                  <div className={`absolute -left-6 top-0.5 w-5 h-5 rounded-full flex items-center justify-center ${
                    stepIndex === 4
                      ? 'bg-primary text-white'
                      : 'bg-surface-muted border border-surface-border text-tertiary/50'
                  }`}>
                    ✨
                  </div>
                  <div className="flex justify-between items-baseline">
                    <h4 className={`text-xs ${stepIndex === 4 ? 'font-black text-emerald-800' : 'font-bold text-tertiary'}`}>
                      Served &amp; Completed
                    </h4>
                    <span className="text-[10px] text-tertiary/50">
                      {stepIndex === 4 ? 'Completed' : 'Final'}
                    </span>
                  </div>
                  <p className="text-[11px] text-tertiary/60 mt-0.5">
                    Table service confirmation &amp; digital bill
                  </p>
                </div>
              </div>
            </div>
          );
        })()}

        {/* Order Summary Recap */}
        <div className="mt-5 p-4 rounded-card-sm bg-white border border-surface-border shadow-soft">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-xs font-bold text-tertiary">Order Summary</h2>
            <span className="text-xs text-tertiary/60">
              {order.items.length} Distinct Item{order.items.length === 1 ? '' : 's'}
            </span>
          </div>

          <div className="space-y-3">
            {order.items.length > 0 ? (
              order.items.map((item) => (
                <div key={item.orderItemId} className="flex items-center justify-between text-xs">
                  <div>
                    <div className="font-bold text-tertiary">{item.name}</div>
                    <div className="text-[10px] text-tertiary/60">
                      Qty: {item.quantity} · {item.portionNotes || 'Standard portion'}
                    </div>
                  </div>
                  <div className="font-bold font-heading text-primary">
                    {formatPKR(item.subtotal)}
                  </div>
                </div>
              ))
            ) : (
              <div className="text-xs text-tertiary/60 py-2">No items found in order.</div>
            )}
          </div>

          {(() => {
            const displayService = order.serviceCharge > 0 ? order.serviceCharge : Math.round(order.subtotal * 0.05);

            // If no payment method selected yet, show both bills
            if (!paymentMethod) {
              const cashTax = Math.round(order.subtotal * 0.18);
              const digitalTax = Math.round(order.subtotal * 0.08);
              const cashTotal = order.subtotal + cashTax + displayService;
              const digitalTotal = order.subtotal + digitalTax + displayService;

              return (
                <>
                  <div className="mt-4 pt-3 border-t border-surface-border space-y-2.5">
                    {/* Cash Payment Bill (18% Tax) */}
                    <div className="p-2.5 rounded-xl bg-surface-muted/60 border border-surface-border space-y-1 text-xs">
                      <div className="flex items-center justify-between font-bold text-tertiary">
                        <span>💵 Cash Payment Bill</span>
                        <span className="px-2 py-0.5 rounded-full bg-amber-100 text-amber-900 text-[10px] font-bold">
                          18% Tax
                        </span>
                      </div>
                      <div className="flex justify-between text-tertiary/70">
                        <span>Subtotal</span>
                        <span className="font-semibold text-tertiary">{formatPKR(order.subtotal)}</span>
                      </div>
                      <div className="flex justify-between text-tertiary/70">
                        <span>Tax (18%)</span>
                        <span className="font-semibold text-tertiary">{formatPKR(cashTax)}</span>
                      </div>
                      <div className="flex justify-between text-tertiary/70">
                        <span>Service Charge (5%)</span>
                        <span className="font-semibold text-tertiary">{formatPKR(displayService)}</span>
                      </div>
                      <div className="pt-1 border-t border-surface-border flex justify-between items-baseline">
                        <span className="font-black text-tertiary">Total (Cash)</span>
                        <span className="text-sm font-black font-heading text-primary">{formatPKR(cashTotal)}</span>
                      </div>
                    </div>

                    {/* Card / Transfer Payment Bill (8% Tax) */}
                    <div className="p-2.5 rounded-xl bg-emerald-50/50 border border-emerald-200 space-y-1 text-xs">
                      <div className="flex items-center justify-between font-bold text-emerald-950">
                        <span>💳 Card / Transfer Bill</span>
                        <span className="px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 text-[10px] font-bold">
                          8% Tax
                        </span>
                      </div>
                      <div className="flex justify-between text-tertiary/70">
                        <span>Subtotal</span>
                        <span className="font-semibold text-tertiary">{formatPKR(order.subtotal)}</span>
                      </div>
                      <div className="flex justify-between text-tertiary/70">
                        <span>Tax (8%)</span>
                        <span className="font-semibold text-tertiary">{formatPKR(digitalTax)}</span>
                      </div>
                      <div className="flex justify-between text-tertiary/70">
                        <span>Service Charge (5%)</span>
                        <span className="font-semibold text-tertiary">{formatPKR(displayService)}</span>
                      </div>
                      <div className="pt-1 border-t border-emerald-200/70 flex justify-between items-baseline">
                        <span className="font-black text-emerald-950">Total (Card/Transfer)</span>
                        <span className="text-sm font-black font-heading text-emerald-800">{formatPKR(digitalTotal)}</span>
                      </div>
                    </div>
                  </div>

                  {order.specialInstructions && (
                    <div className="mt-3 p-2.5 rounded-lg bg-surface-muted text-[11px] text-tertiary/70 border border-surface-border">
                      <span className="font-bold block text-tertiary">SPECIAL KITCHEN NOTE</span>
                      <span>"{order.specialInstructions}"</span>
                    </div>
                  )}
                </>
              );
            }

            // Payment completed: show only the bill for the selected payment method
            const isDigital = paymentMethod !== 'cash';
            const taxPct = isDigital ? 0.08 : 0.18;
            const displayTax = Math.round(order.subtotal * taxPct);
            const displayGrandTotal = order.subtotal + displayTax + displayService;
            const methodLabel = `Payment: ${paymentMethod.charAt(0).toUpperCase() + paymentMethod.slice(1)}`;

            return (
              <>
                <div className="mt-4 pt-3 border-t border-surface-border space-y-1.5 text-xs text-tertiary/70">
                  <div className="flex justify-between">
                    <span>Subtotal</span>
                    <span className="font-semibold text-tertiary">{formatPKR(order.subtotal)}</span>
                  </div>
                  {displayTax > 0 && (
                    <div className="flex justify-between">
                      <span>Tax ({isDigital ? '8%' : '18%'})</span>
                      <span className="font-semibold text-tertiary">{formatPKR(displayTax)}</span>
                    </div>
                  )}
                  {displayService > 0 && (
                    <div className="flex justify-between">
                      <span>Service Charge (5%)</span>
                      <span className="font-semibold text-tertiary">{formatPKR(displayService)}</span>
                    </div>
                  )}
                </div>

                {order.specialInstructions && (
                  <div className="mt-3 p-2.5 rounded-lg bg-surface-muted text-[11px] text-tertiary/70 border border-surface-border">
                    <span className="font-bold block text-tertiary">SPECIAL KITCHEN NOTE</span>
                    <span>"{order.specialInstructions}"</span>
                  </div>
                )}

                <div className="mt-3 pt-3 border-t border-surface-border flex justify-between items-baseline">
                  <div>
                    <span className="text-xs font-bold text-tertiary block">Total Payable</span>
                    <span className="text-[10px] text-tertiary/50">{methodLabel}</span>
                  </div>
                  <span className="text-base font-black font-heading text-primary">
                    {formatPKR(displayGrandTotal)}
                  </span>
                </div>
              </>
            );
          })()}
        </div>

        {/* Actions: Pay the Bill (when served & unpaid) & Simulate Meal Completed */}
        <div className="mt-4 flex flex-col items-center gap-2.5 text-center">
          {!paymentMethod && onPayBill && (order as any).status === 'served' && (
            <button
              onClick={onPayBill}
              className="px-6 py-3 rounded-full bg-secondary text-primary-950 font-bold text-sm shadow-elevated hover:opacity-95 active:scale-95 transition-all"
            >
              💳 Pay the Bill →
            </button>
          )}

          <button
            onClick={() => {
              try {
                sessionStorage.removeItem('smartdine_active_order');
              } catch {}
              onGoToReview();
            }}
            className="text-xs font-bold text-secondary-800 hover:text-secondary-900 underline flex items-center justify-center gap-1 mx-auto"
          >
            <Sparkles className="w-3.5 h-3.5 text-secondary" />
            <span>Simulate Meal Completed → Go to Rating</span>
          </button>
        </div>
      </main>

      {/* Sticky Bottom Server Call & Notice */}
      <footer className="fixed bottom-0 inset-x-0 z-40 bg-white border-t border-surface-border p-3 shadow-elevated">
        <div className="max-w-md mx-auto space-y-2">
          <button
            onClick={triggerCallServer}
            className="w-full py-4 rounded-full bg-primary hover:bg-primary-600 text-white font-bold text-sm flex items-center justify-center gap-2 shadow-elevated active:scale-[0.98] transition-all min-h-touch"
          >
            <Bell className="w-4 h-4 text-secondary" />
            <span>Call Server to Table {table?.tableNumber || '07'}</span>
          </button>

          <p className="text-center text-[11px] text-tertiary/60">
            Need to amend your order?{' '}
            <button
              onClick={triggerCallServer}
              className="font-bold text-secondary-800 underline"
            >
              Speak to Waitstaff
            </button>
            <br />
            (Cancellation is unavailable once kitchen simmering begins)
          </p>
        </div>
      </footer>
    </div>
  );
};
