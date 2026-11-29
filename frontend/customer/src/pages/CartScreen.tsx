import React, { useState } from 'react';
import { Trash2, Plus, Minus, ArrowRight, ShieldCheck, AlertCircle, Info, RefreshCw, Sparkles, CheckCircle2, CreditCard, Lightbulb, TrendingDown } from 'lucide-react';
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

  // ─── Dual-bill totals (computed from raw subtotal) ──────────────────────
  const cashTax      = Math.round(subtotal * 0.18);
  const digitalTax   = Math.round(subtotal * 0.08);
  const cashTotal    = subtotal + cashTax + serviceCharge;
  const digitalTotal = subtotal + digitalTax + serviceCharge;

  // ─── Budget scenario classification ─────────────────────────────────────
  // A: Both within budget  → no warning
  // B: Cash over, digital within → advisory (suggest digital)
  // C: Both over           → show alternatives dialog
  type BudgetScenario = 'A' | 'B' | 'C' | 'none';
  const getBudgetScenario = (): BudgetScenario => {
    if (budgetMode !== 'set' || budgetAmount <= 0) return 'none';
    const cashOver    = cashTotal    > budgetAmount;
    const digitalOver = digitalTotal > budgetAmount;
    if (!cashOver && !digitalOver) return 'A';
    if (cashOver && !digitalOver)  return 'B';
    return 'C'; // both over
  };
  const budgetScenario = getBudgetScenario();

  // ─── Build the dictionary format that FastAPI / budget_manager.py expects ─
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

    // Compute scenario with the newly set sliderVal directly (state hasn't updated yet)
    const cOver = (subtotal + Math.round(subtotal * 0.18) + serviceCharge) > sliderVal;
    const dOver = (subtotal + Math.round(subtotal * 0.08) + serviceCharge) > sliderVal;

    if (!cOver && !dOver) {
      // Scenario A — both within budget
      toast.success(`✓ Budget of ${formatPKR(sliderVal)} confirmed! You're comfortably within budget on all payment methods.`);
      setShowOverBudgetDialog(false);
    } else if (cOver && !dOver) {
      // Scenario B — cash exceeds budget, digital is within budget
      toast.warning(`Exceeds the budget limit if using Cash payment method. Continue anyway if satisfied or see alternatives`);
      setShowOverBudgetDialog(true);
      fetchAlternatives(sliderVal);
    } else {
      // Scenario C — both methods exceed budget
      toast.warning(`Exceeds the budget limit if using Cash payment or Card/Transfer payment method. Continue anyway if satisfied or see alternatives`);
      setShowOverBudgetDialog(true);
      fetchAlternatives(sliderVal);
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
    // Scenario C: both methods over budget → remind but don't block; show dialog first
    if (budgetScenario === 'C' && !showOverBudgetDialog) {
      setShowOverBudgetDialog(true);
      fetchAlternatives(budgetAmount);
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
          {/* Dual Bill Preview: Cash (18% Tax) vs Online/Card/PayPal (8% Tax) */}
          <div className="space-y-3">
            {/* Cash Payment Bill (18% Tax) */}
            <div className="p-3 rounded-xl bg-surface-muted/60 border border-surface-border space-y-1.5 text-xs">
              <div className="flex items-center justify-between font-bold text-tertiary mb-1">
                <span>💵 Cash Payment Bill</span>
                <span className="px-2 py-0.5 rounded-full bg-amber-100 text-amber-900 text-[10px] font-bold">
                  18% Tax
                </span>
              </div>
              <div className="flex justify-between text-tertiary/80">
                <span>Subtotal</span>
                <span className="font-semibold text-tertiary font-heading">{formatPKR(subtotal)}</span>
              </div>
              <div className="flex justify-between text-tertiary/80">
                <span>Tax (18%)</span>
                <span className="font-semibold text-tertiary font-heading">
                  {formatPKR(Math.round(subtotal * 0.18))}
                </span>
              </div>
              <div className="flex justify-between text-tertiary/80">
                <span>Service (5%)</span>
                <span className="font-semibold text-tertiary font-heading">{formatPKR(serviceCharge)}</span>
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
              <div className="flex justify-between text-tertiary/80">
                <span>Subtotal</span>
                <span className="font-semibold text-tertiary font-heading">{formatPKR(subtotal)}</span>
              </div>
              <div className="flex justify-between text-tertiary/80">
                <span>Tax (8%)</span>
                <span className="font-semibold text-tertiary font-heading">
                  {formatPKR(Math.round(subtotal * 0.08))}
                </span>
              </div>
              <div className="flex justify-between text-tertiary/80">
                <span>Service (5%)</span>
                <span className="font-semibold text-tertiary font-heading">{formatPKR(serviceCharge)}</span>
              </div>
              <div className="pt-1.5 border-t border-emerald-200/70 flex justify-between items-baseline">
                <span className="text-sm font-black font-heading text-emerald-950">Total (Digital)</span>
                <span className="text-base font-black font-heading text-emerald-800">
                  {formatPKR(subtotal + serviceCharge + Math.round(subtotal * 0.08))}
                </span>
              </div>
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
                All taxes &amp; service charge included
              </div>

              {/* Dual Budget Usage Bars */}
              <div className="pt-2 space-y-2">
                {/* Cash usage bar */}
                <div>
                  <div className="flex justify-between items-center text-[10px] font-bold text-tertiary mb-1">
                    <span className="flex items-center gap-1">💵 Cash payment usage</span>
                    <span className={cashTotal > sliderVal ? 'text-red-600' : 'text-emerald-700'}>
                      {Math.min(100, Math.round((cashTotal / sliderVal) * 100))}%
                      {cashTotal > sliderVal && ` · over by ${formatPKR(cashTotal - sliderVal)}`}
                    </span>
                  </div>
                  <div className="w-full h-2 rounded-full bg-surface-muted overflow-hidden">
                    <div
                      className={`h-full rounded-full transition-all duration-300 ${cashTotal > sliderVal ? 'bg-red-500' : 'bg-emerald-500'}`}
                      style={{ width: `${Math.min(100, Math.round((cashTotal / sliderVal) * 100))}%` }}
                    />
                  </div>
                </div>
                {/* Card/Transfer usage bar */}
                <div>
                  <div className="flex justify-between items-center text-[10px] font-bold text-tertiary mb-1">
                    <span className="flex items-center gap-1">💳 Card/Transfer usage</span>
                    <span className={digitalTotal > sliderVal ? 'text-red-600' : 'text-emerald-700'}>
                      {Math.min(100, Math.round((digitalTotal / sliderVal) * 100))}%
                      {digitalTotal > sliderVal && ` · over by ${formatPKR(digitalTotal - sliderVal)}`}
                    </span>
                  </div>
                  <div className="w-full h-2 rounded-full bg-surface-muted overflow-hidden">
                    <div
                      className={`h-full rounded-full transition-all duration-300 ${digitalTotal > sliderVal ? 'bg-red-500' : 'bg-emerald-500'}`}
                      style={{ width: `${Math.min(100, Math.round((digitalTotal / sliderVal) * 100))}%` }}
                    />
                  </div>
                </div>
              </div>

              {/* ── Scenario-aware advisory message ─────────────────────── */}
              {/* Scenario A: both within budget */}
              {budgetMode === 'set' && !cashTotal && !digitalTotal ? null :
                budgetMode === 'set' && sliderVal > 0 && cashTotal <= sliderVal && digitalTotal <= sliderVal ? (
                  <div className="p-2.5 rounded-xl bg-emerald-50 border border-emerald-200 text-xs font-bold text-emerald-800 flex items-center gap-1.5">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 flex-shrink-0" />
                    <span>✓ Within budget on all payment methods — {formatPKR(sliderVal - cashTotal)} remaining (cash)</span>
                  </div>
                ) :

                /* Scenario B: only cash exceeds budget */
                budgetMode === 'set' && sliderVal > 0 && cashTotal > sliderVal && digitalTotal <= sliderVal ? (
                  <div className="p-3 rounded-xl bg-blue-50 border border-blue-200 space-y-2">
                    <div className="flex items-start gap-2">
                      <Lightbulb className="w-4 h-4 text-blue-600 flex-shrink-0 mt-0.5" />
                      <div>
                        <p className="text-xs font-bold text-blue-900">
                          Cash payment bill exceeds the limit
                        </p>
                        <p className="text-[11px] text-blue-700 mt-0.5">
                          Card/Transfer payment bill remains in the limit
                        </p>
                      </div>
                    </div>
                    <div className="grid grid-cols-2 gap-2 text-[10px] font-bold text-center">
                      <div className="bg-red-50 border border-red-200 rounded-lg p-2">
                        <span className="text-red-700 block">💵 Cash payment</span>
                        <span className="text-red-900 font-black">{formatPKR(cashTotal)}</span>
                        <span className="text-red-600 block">Over by {formatPKR(cashTotal - sliderVal)}</span>
                      </div>
                      <div className="bg-emerald-50 border border-emerald-300 rounded-lg p-2">
                        <span className="text-emerald-700 block">💳 Card/Transfer payment</span>
                        <span className="text-emerald-900 font-black">{formatPKR(digitalTotal)}</span>
                        <span className="text-emerald-600 block">{formatPKR(sliderVal - digitalTotal)} to spare</span>
                      </div>
                    </div>
                  </div>
                ) :

                /* Scenario C: both over budget — show nothing here, the dialog below handles it */
                budgetMode === 'set' && sliderVal > 0 && cashTotal > sliderVal && digitalTotal > sliderVal ? (
                  <div className="p-2.5 rounded-xl bg-red-50 border border-red-200 text-xs font-bold text-red-700 flex items-start gap-1.5">
                    <AlertCircle className="w-4 h-4 text-red-600 flex-shrink-0 mt-0.5" />
                    <span>⚠️ Your order exceeds your budget on all payment methods. Consider swapping items or adjusting your selection.</span>
                  </div>
                ) : null
              }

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

        {/* Over-Budget Action Dialog — shown whenever any payment method exceeds budget (Scenario B or C) */}
        {showOverBudgetDialog && (budgetScenario === 'B' || budgetScenario === 'C') && (
          <div className="mt-5 p-4 rounded-card-sm bg-red-50/70 border border-red-200 space-y-3 animate-fade-in">
            <div className="flex items-start gap-2 text-xs font-bold text-red-800">
              <AlertCircle className="w-4 h-4 text-red-600 flex-shrink-0 mt-0.5" />
              <span>
                {budgetScenario === 'B'
                  ? 'Exceeds the budget limit if using Cash payment method. Continue anyway if satisfied or see alternatives'
                  : 'Exceeds the budget limit if using Cash payment or Card/Transfer payment method. Continue anyway if satisfied or see alternatives'}
              </span>
            </div>

            {/* 2-tile summary: your budget & best saving */}
            <div className="grid grid-cols-2 gap-2">
              <div className="bg-emerald-50/90 border border-emerald-200 rounded-xl p-2.5 text-center">
                <span className="text-[10px] text-emerald-800 font-bold uppercase tracking-wider block">
                  🎯 YOUR BUDGET
                </span>
                <span className="text-xs font-black text-emerald-950 font-heading block mt-0.5">
                  {formatPKR(budgetAmount)}
                </span>
              </div>

              <div className="bg-red-50/90 border border-red-200 rounded-xl p-2.5 text-center">
                <span className="text-[10px] text-red-800 font-bold uppercase tracking-wider block">
                  ⚠️ BEST SAVING
                </span>
                <span className="text-xs font-black text-red-950 font-heading block mt-0.5">
                  {digitalTotal <= cashTotal
                    ? `Card/Transfer saves ${formatPKR(cashTotal - digitalTotal)}`
                    : `Cash payment saves ${formatPKR(digitalTotal - cashTotal)}`}
                </span>
              </div>
            </div>

            <div className="pt-2">
              <span className="text-xs font-bold text-tertiary block mb-2">
                What would you like to do?
              </span>

              <div className="grid grid-cols-2 gap-2">
                {/* Option 1: Continue anyway (always allowed) */}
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

                {/* Option 2: See smart alternatives */}
                <button
                  onClick={() => {
                    setShowAlternatives(!showAlternatives);
                    if (!showAlternatives) fetchAlternatives(budgetAmount);
                  }}
                  className="p-3 rounded-xl bg-primary text-white text-center hover:bg-primary-600 shadow-sm"
                >
                  <span className="text-xs font-bold block flex items-center justify-center gap-1">
                    <Sparkles className="w-3.5 h-3.5 text-secondary" />
                    <span>See Alternatives</span>
                  </span>
                  <span className="text-[11px] text-secondary font-bold block mt-1">
                    {showAlternatives ? 'Hide Suggestions' : '🔍 Swap Items'}
                  </span>
                </button>
              </div>

              {/* Option 3: Dismiss and adjust manually */}
              <button
                onClick={() => setShowOverBudgetDialog(false)}
                className="w-full mt-2 py-2 rounded-xl bg-surface-muted border border-surface-border text-xs font-semibold text-tertiary/70 hover:text-tertiary text-center"
              >
                Dismiss — I'll adjust my cart manually
              </button>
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
          <span>Budget guide compares your order against both payment method totals (Cash 18% GST · Digital 8% GST) with 5% service charge. Final bill is confirmed at payment selection.</span>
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
              <span>
                Place Order ·{' '}
                {digitalTotal === cashTotal
                  ? formatPKR(cashTotal)
                  : `${formatPKR(digitalTotal)}–${formatPKR(cashTotal)}`}
              </span>
              <ArrowRight className="w-4 h-4 text-secondary" />
            </button>
          </div>
        </div>
      </footer>
    </div>
  );
};
