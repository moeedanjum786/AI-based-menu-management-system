import React, { useState } from 'react';
import { Trash2, Plus, Minus, ArrowRight, ShieldCheck, AlertCircle, Info, RefreshCw, Sparkles, CheckCircle2 } from 'lucide-react';
import { Header } from '../components/Header';
import { useCart } from '../context/CartContext';
import { useToast } from '../context/ToastContext';
import { formatPKR } from '../utils/formatters';
import { validateBudgetAPI, swapItemAPI } from '../services/api';

interface CartScreenProps {
  onBack: () => void;
  onProceedToCheckout: () => void;
}

export const CartScreen: React.FC<CartScreenProps> = ({
  onBack,
  onProceedToCheckout,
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
    removeItem,
    updateQuantity,
    replaceItem,
    clearCart,
    setBudgetMode,
    setBudgetAmount,
  } = useCart();
  const toast = useToast();

  // Slider state (PKR 200 to 5000 in steps of 50, matching Streamlit)
  const [sliderVal, setSliderVal] = useState<number>(() => (budgetAmount > 0 ? budgetAmount : 1000));
  const [budgetConfirmed, setBudgetConfirmed] = useState<boolean>(() => budgetMode === 'set' && budgetAmount > 0);
  const [justConfirmed, setJustConfirmed] = useState<boolean>(false);
  const [showOverBudgetDialog, setShowOverBudgetDialog] = useState<boolean>(false);
  const [showAlternatives, setShowAlternatives] = useState<boolean>(false);
  const [alternativesList, setAlternativesList] = useState<any[]>([]);
  const [loadingAlternatives, setLoadingAlternatives] = useState<boolean>(false);

  // Build the dictionary format that FastAPI / budget_manager.py expects: {item_id: {name, price, quantity}}
  const getCartDict = () => {
    const dict: Record<number, { name: string; price: number; quantity: number }> = {};
    items.forEach((ci) => {
      dict[ci.item.id] = {
        name: ci.item.name,
        price: ci.item.price,
        quantity: ci.quantity,
      };
    });
    return dict;
  };

  const handleConfirmBudget = async () => {
    setBudgetAmount(sliderVal);
    setBudgetMode('set');
    setBudgetConfirmed(true);
    setJustConfirmed(true);
    setTimeout(() => setJustConfirmed(false), 3000);

    if (grandTotal > sliderVal) {
      toast.warning(`Budget set to ${formatPKR(sliderVal)}. Your order exceeds it by ${formatPKR(grandTotal - sliderVal)}.`);
      // Over budget: fetch alternatives suggestions from API
      setShowOverBudgetDialog(true);
      fetchAlternatives(sliderVal);
    } else {
      toast.success(`✓ Budget of ${formatPKR(sliderVal)} confirmed! You have ${formatPKR(sliderVal - grandTotal)} remaining.`);
      setShowOverBudgetDialog(false);
    }
  };

  const fetchAlternatives = async (budget: number) => {
    setLoadingAlternatives(true);
    try {
      const res = await validateBudgetAPI(getCartDict(), budget);
      if (res && res.alternatives) {
        setAlternativesList(res.alternatives);
      } else {
        setAlternativesList([]);
      }
    } catch {
      setAlternativesList([]);
    } finally {
      setLoadingAlternatives(false);
    }
  };

  const handleApplySwap = async (alt: any) => {
    try {
      await swapItemAPI(
        getCartDict(),
        alt.replace_item_id,
        alt.alternative_id,
        alt.alternative_name,
        alt.alternative_price
      );
    } catch (e) {
      console.warn('Swap API notice:', e);
    }

    // Local swap in cart state
    replaceItem(alt.replace_item_id, {
      id: alt.alternative_id,
      name: alt.alternative_name,
      description: alt.alternative_desc || 'Budget-friendly Chef Alternative',
      category: alt.category || alt.alternative_cuisine || 'Mains',
      price: alt.alternative_price,
      available: true,
      imageUrl: `/menu_items/${alt.alternative_name.toLowerCase().replace(/\s+/g, '-')}.jpg`,
      avgRating: alt.alternative_rating || 4.5,
      reviewCount: alt.review_count || 45,
      positiveShare: alt.positive_share || 90,
    });

    setShowAlternatives(false);
    setShowOverBudgetDialog(false);
    toast.success(`Swapped with ${alt.alternative_name}!`);
  };

  const handleProceedClick = () => {
    if (budgetMode === 'set' && !budgetConfirmed && items.length > 0) {
      toast.warning('Please click "Confirm Budget" before placing your order.');
      return;
    }
    if (isOverBudget && !showOverBudgetDialog) {
      setShowOverBudgetDialog(true);
      return;
    }
    onProceedToCheckout();
  };

  return (
    <div className="min-h-screen bg-[#FFFDF6] pb-36">
      <Header title="Your Cart" subtitle={`SmartDine · (${items.length})`} showBack onBack={onBack} />

      <main className="max-w-md mx-auto px-4 pt-3">
        {/* Subheader */}
        <div className="flex items-center justify-between mb-3 text-xs">
          <div className="font-bold text-tertiary flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-secondary" />
            <span>Your Selections ({items.length})</span>
          </div>
          <button
            onClick={clearCart}
            className="text-[11px] font-bold text-red-600 hover:text-red-800 flex items-center gap-1"
          >
            <Trash2 className="w-3.5 h-3.5" />
            <span>Clear Cart</span>
          </button>
        </div>

        {/* Itemized Cart List (Streamlit Screen 5, 6, 7 match) */}
        <div className="space-y-3">
          {items.map((cartItem) => {
            const lineTotal = cartItem.item.price * cartItem.quantity;
            return (
              <div
                key={cartItem.item.id}
                className="p-3.5 rounded-card-sm bg-white border border-surface-border shadow-soft flex items-center gap-3.5"
              >
                <div className="w-14 h-14 rounded-xl overflow-hidden bg-surface-muted flex-shrink-0">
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
                  <div className="flex items-start justify-between">
                    <div>
                      <h3 className="text-sm font-bold font-heading text-tertiary truncate">
                        {cartItem.item.name}
                      </h3>
                      <div className="text-[11px] text-tertiary/60 mt-0.5">
                        {formatPKR(cartItem.item.price)} × {cartItem.quantity} = {formatPKR(lineTotal)}
                      </div>
                    </div>

                    <button
                      onClick={() => removeItem(cartItem.item.id)}
                      aria-label="Remove item"
                      className="text-tertiary/40 hover:text-red-500 p-1 rounded-full active:scale-90"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>

                  <div className="flex items-center justify-between mt-2 pt-1 border-t border-surface-border/50">
                    {/* Stepper (+ / - / delete) */}
                    <div className="flex items-center gap-2 px-2 py-0.5 rounded-full bg-surface-muted border border-surface-border">
                      <button
                        onClick={() => updateQuantity(cartItem.item.id, cartItem.quantity - 1)}
                        className="w-5 h-5 rounded-full bg-white shadow-xs flex items-center justify-center text-tertiary active:scale-90 font-bold"
                      >
                        <Minus className="w-3 h-3" />
                      </button>
                      <span className="text-xs font-bold text-tertiary w-3 text-center">
                        {cartItem.quantity}
                      </span>
                      <button
                        onClick={() => updateQuantity(cartItem.item.id, cartItem.quantity + 1)}
                        className="w-5 h-5 rounded-full bg-white shadow-xs flex items-center justify-center text-tertiary active:scale-90 font-bold"
                      >
                        <Plus className="w-3 h-3" />
                      </button>
                    </div>

                    <div className="text-right">
                      <span className="text-xs font-black font-heading text-primary">
                        {formatPKR(lineTotal)}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Bill Breakdown (Subtotal, Tax 18%, Service 5%, Total) */}
        <div className="mt-5 p-4 rounded-card-sm bg-white border border-surface-border shadow-soft">
          <div className="space-y-2 text-xs">
            <div className="flex justify-between text-tertiary/80">
              <span>Subtotal</span>
              <span className="font-semibold text-tertiary font-heading">
                {formatPKR(subtotal)}
              </span>
            </div>

            <div className="flex justify-between text-tertiary/80">
              <span>Tax (18%)</span>
              <span className="font-semibold text-tertiary font-heading">
                {formatPKR(taxAmount)}
              </span>
            </div>

            <div className="flex justify-between text-tertiary/80">
              <span>Service (5%)</span>
              <span className="font-semibold text-tertiary font-heading">
                {formatPKR(serviceCharge)}
              </span>
            </div>

            <div className="pt-2 border-t border-surface-border flex justify-between items-baseline">
              <span className="text-base font-black font-heading text-tertiary">
                Total
              </span>
              <span className="text-xl font-black font-heading text-primary">
                {formatPKR(grandTotal)}
              </span>
            </div>
          </div>
        </div>

        {/* Budget Preference Card (Streamlit Screen 5, 6, 7 Match) */}
        <div className="mt-5 p-4 rounded-card-sm bg-white border border-surface-border shadow-soft">
          <div className="flex items-center gap-2 mb-3">
            <span className="text-base">📅</span>
            <h3 className="text-sm font-bold font-heading text-tertiary">
              Budget Preference
            </h3>
          </div>

          {/* Radio Buttons: Set a budget vs No budget limit */}
          <div className="flex items-center gap-6 text-xs font-semibold text-tertiary">
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="radio"
                name="budgetChoice"
                checked={budgetMode === 'set'}
                onChange={() => {
                  setBudgetMode('set');
                  if (budgetAmount <= 0) setBudgetAmount(sliderVal);
                }}
                className="w-4 h-4 accent-primary"
              />
              <span>Set a budget</span>
            </label>

            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="radio"
                name="budgetChoice"
                checked={budgetMode === 'none'}
                onChange={() => {
                  setBudgetMode('none');
                  setBudgetConfirmed(true);
                  setShowOverBudgetDialog(false);
                }}
                className="w-4 h-4 accent-primary"
              />
              <span>No budget limit</span>
            </label>
          </div>

          {/* Slider if "Set a budget" selected */}
          {budgetMode === 'set' && (
            <div className="mt-4 pt-3 border-t border-surface-border space-y-3">
              <div className="flex justify-between items-center text-xs">
                <span className="text-tertiary/70 font-semibold">
                  Your budget (PKR)
                </span>
                <span className="text-sm font-extrabold text-primary font-heading">
                  Rs. {sliderVal}
                </span>
              </div>

              {/* Range slider (200 to 5000 in steps of 50) */}
              <input
                type="range"
                min="200"
                max="5000"
                step="50"
                value={sliderVal}
                onChange={(e) => {
                  setSliderVal(parseInt(e.target.value));
                  setBudgetConfirmed(false);
                }}
                className="w-full h-2 bg-surface-muted rounded-lg appearance-none cursor-pointer accent-secondary"
              />

              <div className="text-[10px] text-tertiary/50">
                Tax 18% + service 5% included
              </div>

              {/* Budget Usage Bar */}
              <div className="pt-2">
                <div className="flex justify-between items-center text-xs font-bold text-tertiary mb-1">
                  <span>Budget Usage</span>
                  <span>{Math.min(100, Math.round((grandTotal / sliderVal) * 100))}%</span>
                </div>
                <div className="w-full h-2.5 rounded-full bg-surface-muted overflow-hidden">
                  <div
                    className={`h-full rounded-full transition-all duration-300 ${
                      grandTotal > sliderVal ? 'bg-primary' : 'bg-emerald-600'
                    }`}
                    style={{
                      width: `${Math.min(100, Math.round((grandTotal / sliderVal) * 100))}%`,
                    }}
                  />
                </div>
              </div>

              {/* Status Message (Over by Rs. X or Rs. X remaining) */}
              {grandTotal > sliderVal ? (
                <div className="p-2.5 rounded-xl bg-red-50 border border-red-200 text-xs font-bold text-red-700 flex items-center gap-1.5">
                  <AlertCircle className="w-4 h-4 text-red-600 flex-shrink-0" />
                  <span>⚠️ Over by {formatPKR(grandTotal - sliderVal)}</span>
                </div>
              ) : (
                <div className="p-2.5 rounded-xl bg-emerald-50 border border-emerald-200 text-xs font-bold text-emerald-800 flex items-center gap-1.5">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600 flex-shrink-0" />
                  <span>✓ {formatPKR(sliderVal - grandTotal)} remaining</span>
                </div>
              )}

              {/* Confirm Budget Button with visual feedback */}
              <button
                onClick={handleConfirmBudget}
                className={`w-full py-2.5 rounded-full border text-xs font-bold flex items-center justify-center gap-1.5 shadow-xs active:scale-98 transition-all ${
                  budgetConfirmed
                    ? 'border-emerald-300 bg-emerald-50/80 text-emerald-900 hover:bg-emerald-100'
                    : 'border-surface-border bg-white hover:bg-surface-muted text-tertiary'
                }`}
              >
                <ShieldCheck
                  className={`w-4 h-4 transition-transform duration-300 ${
                    budgetConfirmed ? 'text-emerald-600 scale-110' : 'text-emerald-500'
                  }`}
                />
                <span>
                  {justConfirmed
                    ? '✓ Budget Confirmed!'
                    : budgetConfirmed
                    ? `✓ Confirmed (PKR ${sliderVal.toLocaleString()}) · Click to Update`
                    : 'Confirm Budget'}
                </span>
              </button>
            </div>
          )}
        </div>

        {/* Streamlit Over-Budget Action Dialog (Screens 8, 9) */}
        {showOverBudgetDialog && (
          <div className="mt-5 p-4 rounded-card-sm bg-red-50/70 border border-red-200 space-y-3 animate-fade-in">
            <div className="flex items-center gap-1.5 text-xs font-bold text-red-700">
              <AlertCircle className="w-4 h-4" />
              <span>You're {formatPKR(grandTotal - sliderVal)} over your {formatPKR(sliderVal)} budget</span>
            </div>

            {/* 3 Metric Tiles (Screens 8, 9) */}
            <div className="grid grid-cols-3 gap-2">
              <div className="bg-emerald-50/90 border border-emerald-200 rounded-xl p-2.5 text-center">
                <span className="text-[10px] text-emerald-800 font-bold uppercase tracking-wider block">
                  🎯 YOUR BUDGET
                </span>
                <span className="text-xs font-black text-emerald-950 font-heading block mt-0.5">
                  {formatPKR(sliderVal)}
                </span>
              </div>

              <div className="bg-amber-50/90 border border-amber-200 rounded-xl p-2.5 text-center">
                <span className="text-[10px] text-amber-800 font-bold uppercase tracking-wider block">
                  💳 ORDER TOTAL
                </span>
                <span className="text-xs font-black text-amber-950 font-heading block mt-0.5">
                  {formatPKR(grandTotal)}
                </span>
              </div>

              <div className="bg-red-50/90 border border-red-200 rounded-xl p-2.5 text-center">
                <span className="text-[10px] text-red-800 font-bold uppercase tracking-wider block">
                  ⚠️ OVER BY
                </span>
                <span className="text-xs font-black text-red-950 font-heading block mt-0.5">
                  {formatPKR(grandTotal - sliderVal)}
                </span>
              </div>
            </div>

            <div className="pt-2">
              <span className="text-xs font-bold text-tertiary block mb-2">
                What would you like to do?
              </span>

              <div className="grid grid-cols-2 gap-2">
                <button
                  onClick={() => {
                    setShowOverBudgetDialog(false);
                    onProceedToCheckout();
                  }}
                  className="p-3 rounded-xl bg-white border border-surface-border text-center hover:border-primary/50 shadow-xs"
                >
                  <span className="text-xs font-bold text-tertiary block">Continue Anyway</span>
                  <span className="text-[11px] text-amber-700 font-semibold block mt-1">
                    ⚠️ Go Over Budget
                  </span>
                </button>

                <button
                  onClick={() => {
                    setShowAlternatives(!showAlternatives);
                    if (!showAlternatives) fetchAlternatives(sliderVal);
                  }}
                  className="p-3 rounded-xl bg-primary text-white text-center hover:bg-primary-600 shadow-sm"
                >
                  <span className="text-xs font-bold block flex items-center justify-center gap-1">
                    <Sparkles className="w-3.5 h-3.5 text-secondary" />
                    <span>See Alternatives</span>
                  </span>
                  <span className="text-[11px] text-secondary font-bold block mt-1">
                    {showAlternatives ? 'Hide Suggestions' : '🔍 See Alternatives'}
                  </span>
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Smart Alternatives Panel (Streamlit Screen 9 Match) */}
        {showAlternatives && (
          <div className="mt-5 p-4 rounded-card-sm bg-white border border-surface-border shadow-soft space-y-3">
            <div className="flex items-center gap-1.5 text-primary">
              <Sparkles className="w-4 h-4 text-secondary" />
              <h3 className="text-sm font-black font-heading text-primary">
                Smart Alternatives
              </h3>
            </div>
            <p className="text-xs text-tertiary/60">
              Swap expensive items for similar, budget-friendly options:
            </p>

            {loadingAlternatives ? (
              <div className="py-6 text-center text-xs text-tertiary/60 flex items-center justify-center gap-2">
                <RefreshCw className="w-4 h-4 animate-spin text-primary" />
                <span>Finding budget swaps...</span>
              </div>
            ) : alternativesList.length > 0 ? (
              <div className="space-y-3">
                {alternativesList.map((alt, idx) => (
                  <div
                    key={idx}
                    className="p-3 rounded-xl bg-surface-muted/40 border border-surface-border space-y-2"
                  >
                    <div className="text-[11px] text-tertiary/70 flex items-center gap-1">
                      <span>Replace</span>
                      <span className="font-bold text-tertiary">{alt.replace_name}</span>
                      <span className="px-1.5 py-0.2 bg-red-100 text-red-800 rounded font-semibold text-[10px]">
                        Rs. {alt.replace_price}
                      </span>
                    </div>

                    <div className="flex items-start justify-between">
                      <div>
                        <h4 className="text-sm font-bold font-heading text-primary">
                          {alt.alternative_name}
                        </h4>
                        <div className="flex items-center gap-2 text-xs font-bold text-tertiary mt-0.5">
                          <span className="text-secondary-800">Rs. {alt.alternative_price}</span>
                          <span className="text-tertiary/60">★ {alt.alternative_rating ? Number(alt.alternative_rating).toFixed(1) : '4.5'}</span>
                          <span className="text-[11px] text-tertiary/50">{alt.category || alt.alternative_cuisine}</span>
                        </div>
                      </div>

                      <div className="px-2 py-0.5 rounded bg-emerald-100 text-emerald-900 text-[10px] font-extrabold">
                        Save {formatPKR(alt.potential_saving ?? alt.total_savings)} | Fits budget
                      </div>
                    </div>

                    <button
                      onClick={() => handleApplySwap(alt)}
                      className="w-full py-2 rounded-full bg-primary hover:bg-primary-600 text-white text-xs font-bold flex items-center justify-center gap-1.5 shadow-sm active:scale-95 transition-all"
                    >
                      <RefreshCw className="w-3.5 h-3.5" />
                      <span>Apply This Swap</span>
                    </button>
                  </div>
                ))}
              </div>
            ) : (
              <div className="py-4 text-center text-xs text-tertiary/60">
                No automatic alternatives found. You can adjust item quantities directly above.
              </div>
            )}
          </div>
        )}

        <div className="mt-4 p-2.5 rounded-lg bg-surface-muted flex items-start gap-2 text-[11px] text-tertiary/70">
          <Info className="w-4 h-4 text-tertiary/40 flex-shrink-0 mt-0.5" />
          <span>Budget guard dynamically monitors inclusive total with 18% GST and 5% service charge.</span>
        </div>
      </main>

      {/* Sticky Bottom Review Order CTA */}
      <footer className="fixed bottom-0 inset-x-0 z-40 bg-white border-t border-surface-border p-3 shadow-elevated">
        <div className="max-w-md mx-auto space-y-2">
          {budgetMode === 'set' && !budgetConfirmed && (
            <div className="p-2 rounded-lg bg-amber-50 border border-amber-200 text-[11px] font-semibold text-amber-900 text-center">
              Please click "Confirm Budget" before placing your order.
            </div>
          )}

          <div className="flex gap-2">
            <button
              onClick={clearCart}
              className="py-3 px-4 rounded-full border border-surface-border bg-white text-xs font-bold text-tertiary hover:bg-surface-muted active:scale-95"
            >
              Clear Cart
            </button>
            <button
              onClick={handleProceedClick}
              className="flex-1 py-3.5 rounded-full bg-primary hover:bg-primary-600 text-white font-bold text-sm flex items-center justify-center gap-2 shadow-elevated active:scale-[0.98] transition-all min-h-touch"
            >
              <span>Place Order · {formatPKR(grandTotal)}</span>
              <ArrowRight className="w-4 h-4 text-secondary" />
            </button>
          </div>
        </div>
      </footer>
    </div>
  );
};
