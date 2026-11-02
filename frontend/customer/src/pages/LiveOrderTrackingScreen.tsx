import React, { useEffect, useState } from 'react';
import { Clock, CheckCircle2, Flame, Bell, Sparkles } from 'lucide-react';
import { Header } from '../components/Header';
import type { Order } from '../types';
import { getOrder } from '../services/api';
import { formatPKR } from '../utils/formatters';
import { useTable } from '../context/TableContext';

interface LiveOrderTrackingScreenProps {
  orderId: number;
  onGoToReview: () => void;
  onBackToMenu: () => void;
}

export const LiveOrderTrackingScreen: React.FC<LiveOrderTrackingScreenProps> = ({
  orderId,
  onGoToReview,
  onBackToMenu,
}) => {
  const [order, setOrder] = useState<Order | null>(null);
  const { table, triggerCallServer } = useTable();

  useEffect(() => {
    getOrder(orderId).then(setOrder).catch(console.error);
  }, [orderId]);

  if (!order) {
    return (
      <div className="min-h-screen bg-[#FFFDF6] flex items-center justify-center">
        <div className="text-sm font-bold text-primary animate-pulse">
          Loading live kitchen progress...
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#FFFDF6] pb-32">
      <Header title="SmartDine" subtitle="Live Order Tracking" showBack onBack={onBackToMenu} />

      <main className="max-w-md mx-auto px-4 pt-3">
        {/* Status Header Banner */}
        <div className="p-4 rounded-card-sm bg-white border border-surface-border shadow-soft flex items-center justify-between">
          <div>
            <div className="flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-900 text-[10px] font-extrabold tracking-wider uppercase inline-flex mb-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-600 animate-ping" />
              <span>{order.statusText}</span>
            </div>
            <div className="text-3xl font-black font-heading text-primary">
              {order.estimatedMinutesRange}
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

        {/* Live Preparation Flow Timeline (Figma 4-step vertical timeline) */}
        <div className="mt-5 p-4 rounded-card-sm bg-white border border-surface-border shadow-soft">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-extrabold font-heading text-tertiary">
              Live Preparation Flow
            </h2>
            <span className="px-2.5 py-0.5 rounded-full bg-secondary-100 text-secondary-900 text-[11px] font-bold">
              Step 2 of 4
            </span>
          </div>

          <div className="relative pl-6 space-y-6 before:absolute before:left-2.5 before:top-3 before:bottom-3 before:w-0.5 before:bg-surface-border">
            {/* Step 1: Order Received (Done) */}
            <div className="relative">
              <div className="absolute -left-6 top-0.5 w-5 h-5 rounded-full bg-primary text-white flex items-center justify-center">
                <CheckCircle2 className="w-3.5 h-3.5" />
              </div>
              <div className="flex justify-between items-baseline">
                <h4 className="text-xs font-bold text-tertiary">Order Received</h4>
                <span className="text-[10px] text-tertiary/50">19:42</span>
              </div>
              <p className="text-[11px] text-tertiary/60 mt-0.5">
                Accepted by Kitchen Display Station
              </p>
            </div>

            {/* Step 2: In Preparation (Active) */}
            <div className="relative">
              <div className="absolute -left-6 top-0.5 w-5 h-5 rounded-full bg-secondary text-primary-950 flex items-center justify-center animate-pulse">
                <Flame className="w-3 h-3 fill-primary-950" />
              </div>
              <div className="flex justify-between items-baseline">
                <div className="flex items-center gap-1.5">
                  <h4 className="text-xs font-black text-secondary-900">In Preparation</h4>
                  <span className="w-1.5 h-1.5 rounded-full bg-secondary" />
                </div>
                <span className="text-[10px] font-bold text-secondary-800">Active</span>
              </div>
              <div className="mt-2 p-2.5 rounded-xl bg-secondary-50/70 border border-secondary-200 text-xs text-secondary-950 leading-relaxed">
                {order.chefNote}
              </div>
            </div>

            {/* Step 3: Ready for Service (Pending) */}
            <div className="relative opacity-60">
              <div className="absolute -left-6 top-0.5 w-5 h-5 rounded-full bg-surface-muted border border-surface-border text-tertiary/50 flex items-center justify-center">
                🍽️
              </div>
              <div className="flex justify-between items-baseline">
                <h4 className="text-xs font-bold text-tertiary">Ready for Service</h4>
                <span className="text-[10px] text-tertiary/50">Pending</span>
              </div>
              <p className="text-[11px] text-tertiary/60 mt-0.5">
                Plating inspection & table delivery
              </p>
            </div>

            {/* Step 4: Served & Completed (Final) */}
            <div className="relative opacity-60">
              <div className="absolute -left-6 top-0.5 w-5 h-5 rounded-full bg-surface-muted border border-surface-border text-tertiary/50 flex items-center justify-center">
                ✨
              </div>
              <div className="flex justify-between items-baseline">
                <h4 className="text-xs font-bold text-tertiary">Served & Completed</h4>
                <span className="text-[10px] text-tertiary/50">Final</span>
              </div>
              <p className="text-[11px] text-tertiary/60 mt-0.5">
                Table service confirmation & digital bill
              </p>
            </div>
          </div>
        </div>

        {/* Order Summary Recap */}
        <div className="mt-5 p-4 rounded-card-sm bg-white border border-surface-border shadow-soft">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-xs font-bold text-tertiary">Order Summary</h2>
            <span className="text-xs text-tertiary/60">3 Distinct Items</span>
          </div>

          <div className="space-y-3">
            {order.items.map((item) => (
              <div key={item.orderItemId} className="flex items-center justify-between text-xs">
                <div>
                  <div className="font-bold text-tertiary">{item.name}</div>
                  <div className="text-[10px] text-tertiary/60">
                    Qty: {item.quantity} · {item.portionNotes}
                  </div>
                </div>
                <div className="font-bold font-heading text-primary">
                  {formatPKR(item.subtotal)}
                </div>
              </div>
            ))}
          </div>

          {order.specialInstructions && (
            <div className="mt-4 p-2.5 rounded-lg bg-surface-muted text-[11px] text-tertiary/70 border border-surface-border">
              <span className="font-bold block text-tertiary">SPECIAL KITCHEN NOTE</span>
              <span>"{order.specialInstructions}"</span>
            </div>
          )}

          <div className="mt-4 pt-3 border-t border-surface-border flex justify-between items-baseline">
            <div>
              <span className="text-xs font-bold text-tertiary block">Total Payable</span>
              <span className="text-[10px] text-tertiary/50">Pay at Table / Cash & Card</span>
            </div>
            <span className="text-base font-black font-heading text-primary">
              {formatPKR(order.grandTotal)}
            </span>
          </div>
        </div>

        {/* Demo trigger: Simulate meal complete to rate */}
        <div className="mt-4 text-center">
          <button
            onClick={onGoToReview}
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
