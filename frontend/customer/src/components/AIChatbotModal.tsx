import React, { useState, useEffect } from 'react';
import { Sparkles, X, Send, Check, Plus, ChefHat, Utensils, Brain } from 'lucide-react';
import type { MenuItem } from '../types';
import { formatPKR } from '../utils/formatters';
import { askAIRecommendation } from '../services/api';
import type { AIRecommendationResponse } from '../services/api';
import { useCart } from '../context/CartContext';
import { useToast } from '../context/ToastContext';

interface AIChatbotModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSelectDish: (dish: MenuItem) => void;
}

// Rotating loading messages shown while AI is thinking
const LOADING_MESSAGES = [
  { icon: Brain,    text: 'Analysing your craving...' },
  { icon: ChefHat,  text: 'Consulting the royal kitchen...' },
  { icon: Utensils, text: 'Matching dishes to your taste...' },
  { icon: Sparkles, text: 'Curating your perfect plate...' },
  { icon: ChefHat,  text: 'Almost ready — this will be delicious!' },
];

const AILoadingSpinner: React.FC = () => {
  const [msgIdx, setMsgIdx] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setMsgIdx((prev) => (prev + 1) % LOADING_MESSAGES.length);
    }, 1800);
    return () => clearInterval(interval);
  }, []);

  const { icon: Icon, text } = LOADING_MESSAGES[msgIdx];

  return (
    <div className="flex flex-col items-center justify-center py-8 px-4 animate-in fade-in duration-300">
      {/* Pulsing ring */}
      <div className="relative w-16 h-16 mb-4">
        <span className="absolute inset-0 rounded-full border-4 border-primary/20 animate-ping" />
        <span className="absolute inset-1 rounded-full border-4 border-t-primary border-r-transparent border-b-transparent border-l-transparent animate-spin" />
        <div className="absolute inset-0 flex items-center justify-center">
          <Icon className="w-6 h-6 text-primary" />
        </div>
      </div>

      {/* Rotating message */}
      <p
        key={msgIdx}
        className="text-xs font-semibold text-tertiary/70 text-center animate-in fade-in slide-in-from-bottom-1 duration-300"
      >
        {text}
      </p>

      {/* Dot trail */}
      <div className="flex gap-1.5 mt-3">
        {[0, 1, 2].map((i) => (
          <span
            key={i}
            className="w-1.5 h-1.5 rounded-full bg-primary/40"
            style={{ animation: `bounce 1.2s ${i * 0.2}s infinite` }}
          />
        ))}
      </div>
    </div>
  );
};

export const AIChatbotModal: React.FC<AIChatbotModalProps> = ({
  isOpen,
  onClose,
  onSelectDish,
}) => {
  const { addItem, items: cartItems } = useCart();
  const toast = useToast();

  const [dietary, setDietary] = useState<string>('any');
  const [spice, setSpice] = useState<string>('any');
  const [budget, setBudget] = useState<number | null>(null);
  const [userQuery, setUserQuery] = useState<string>('');

  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [recommendation, setRecommendation] = useState<AIRecommendationResponse | null>(null);

  if (!isOpen) return null;

  // Detect if the reply is a redirect/off-topic/greeting message
  const isRedirectReply = recommendation
    ? recommendation.reply.includes('only able to help with dining')
        || recommendation.reply.includes('Food Concierge')
        || recommendation.reply.includes('Welcome to The Royal Mughal Court')
    : false;

  const handleQuickSearch = async (overrideQuery?: string) => {
    setIsLoading(true);
    setRecommendation(null);
    try {
      const q = overrideQuery !== undefined ? overrideQuery : userQuery;
      const res = await askAIRecommendation({
        query: q || 'Recommend the best dishes for dinner',
        dietary: dietary === 'any' ? undefined : dietary,
        spiceLevel: spice === 'any' ? undefined : spice,
        maxBudget: budget || undefined,
      });
      setRecommendation(res);
    } catch (e) {
      console.error(e);
      toast.error('AI Concierge could not fetch recommendations. Please retry.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setDietary('any');
    setSpice('any');
    setBudget(null);
    setUserQuery('');
    setRecommendation(null);
    setIsLoading(false);
  };

  const handleClose = () => {
    handleReset();
    onClose();
  };

  const handleAddToCart = (dish: MenuItem) => {
    addItem(dish);
    toast.success(`Added ${dish.name} to cart!`);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center bg-black/60 backdrop-blur-sm p-0 sm:p-4 animate-in fade-in duration-200">
      <div className="bg-[#FFFDF6] w-full sm:max-w-lg rounded-t-3xl sm:rounded-3xl max-h-[90vh] flex flex-col shadow-2xl border border-surface-border overflow-hidden">

        {/* ── Header ── */}
        <div className="bg-gradient-to-r from-primary to-primary-700 text-white p-4 flex items-center justify-between shrink-0">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-full bg-secondary text-primary flex items-center justify-center font-bold shadow-md">
              <Sparkles className="w-5 h-5 text-secondary-900" />
            </div>
            <div>
              <h3 className="font-heading font-black text-sm text-white">
                AI Dining Concierge
              </h3>
              <p className="text-[11px] text-white/70">
                Personalized dishes curated to your taste & budget
              </p>
            </div>
          </div>
          <button
            onClick={handleClose}
            className="w-8 h-8 rounded-full bg-white/10 hover:bg-white/20 flex items-center justify-center text-white transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* ── Body ── */}
        <div className="p-4 overflow-y-auto flex-1 space-y-4">

          {/* Preference Selectors */}
          <div className="p-3 bg-white rounded-2xl border border-surface-border shadow-xs space-y-3">
            <div className="text-[11px] font-bold text-tertiary/70 uppercase tracking-wider">
              1. Tap Preferences
            </div>

            {/* Dietary */}
            <div>
              <span className="text-xs font-semibold text-tertiary block mb-1.5">Dietary:</span>
              <div className="flex flex-wrap gap-1.5">
                {[
                  { label: 'All Diets',      value: 'any' },
                  { label: '🥗 Vegetarian', value: 'veg' },
                  { label: '🍗 Non-Veg',    value: 'non-veg' },
                ].map((opt) => (
                  <button
                    key={opt.value}
                    onClick={() => setDietary(opt.value)}
                    className={`px-3 py-1.5 rounded-full text-xs font-bold transition-all ${
                      dietary === opt.value
                        ? 'bg-primary text-white shadow-xs'
                        : 'bg-surface-muted text-tertiary/70 hover:bg-surface-border'
                    }`}
                  >
                    {opt.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Spice */}
            <div>
              <span className="text-xs font-semibold text-tertiary block mb-1.5">Spice Level:</span>
              <div className="flex flex-wrap gap-1.5">
                {[
                  { label: 'Any Spice',   value: 'any' },
                  { label: 'Mild 🌱',    value: 'mild' },
                  { label: 'Medium 🌶️', value: 'medium' },
                  { label: 'Spicy 🔥',   value: 'hot' },
                ].map((opt) => (
                  <button
                    key={opt.value}
                    onClick={() => setSpice(opt.value)}
                    className={`px-3 py-1.5 rounded-full text-xs font-bold transition-all ${
                      spice === opt.value
                        ? 'bg-primary text-white shadow-xs'
                        : 'bg-surface-muted text-tertiary/70 hover:bg-surface-border'
                    }`}
                  >
                    {opt.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Budget */}
            <div>
              <span className="text-xs font-semibold text-tertiary block mb-1.5">Budget Per Dish:</span>
              <div className="flex flex-wrap gap-1.5">
                {[
                  { label: 'Any Price',       value: null },
                  { label: 'Under PKR 500',   value: 500 },
                  { label: 'Under PKR 1,000', value: 1000 },
                  { label: 'Under PKR 1,500', value: 1500 },
                ].map((opt) => (
                  <button
                    key={String(opt.value)}
                    onClick={() => setBudget(opt.value)}
                    className={`px-3 py-1.5 rounded-full text-xs font-bold transition-all ${
                      budget === opt.value
                        ? 'bg-secondary-800 text-white shadow-xs'
                        : 'bg-surface-muted text-tertiary/70 hover:bg-surface-border'
                    }`}
                  >
                    {opt.label}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Free-text query */}
          <div className="p-3 bg-white rounded-2xl border border-surface-border shadow-xs">
            <div className="text-[11px] font-bold text-tertiary/70 uppercase tracking-wider mb-2">
              2. Or Describe What You Feel Like Eating
            </div>
            <div className="flex gap-2">
              <input
                type="text"
                value={userQuery}
                onChange={(e) => setUserQuery(e.target.value)}
                onKeyDown={(e) => { if (e.key === 'Enter') handleQuickSearch(); }}
                placeholder="e.g. Something spicy with chicken, or gosht wala kuch..."
                className="flex-1 px-3 py-2 text-xs rounded-xl border border-surface-border focus:outline-hidden focus:border-primary bg-[#FFFDF6]"
              />
              <button
                onClick={() => handleQuickSearch()}
                disabled={isLoading}
                className="px-4 py-2 bg-primary hover:bg-primary-600 disabled:opacity-50 text-white font-bold text-xs rounded-xl flex items-center gap-1 shadow-sm transition-all"
              >
                {isLoading ? (
                  <span className="w-3.5 h-3.5 border-2 border-white/40 border-t-white rounded-full animate-spin" />
                ) : (
                  <>
                    <Send className="w-3.5 h-3.5" />
                    <span>Ask AI</span>
                  </>
                )}
              </button>
            </div>
          </div>

          {/* ── AI Loading State ── */}
          {isLoading && <AILoadingSpinner />}

          {/* ── Results ── */}
          {!isLoading && recommendation && (
            <div className="space-y-3 pt-1 animate-in fade-in slide-in-from-bottom-2 duration-300">

              {/* Reply banner — different style for redirect vs real recommendation */}
              <div
                className={`p-3.5 rounded-2xl text-xs ${
                  isRedirectReply
                    ? 'bg-amber-50 border border-amber-200 text-amber-900'
                    : 'bg-emerald-50 border border-emerald-200 text-emerald-950'
                }`}
              >
                <div className={`font-extrabold text-[11px] uppercase tracking-wider mb-1 flex items-center gap-1.5 ${
                  isRedirectReply ? 'text-amber-700' : 'text-emerald-800'
                }`}>
                  {isRedirectReply ? (
                    <>
                      <span>🍽️</span>
                      <span>Your AI Food Concierge</span>
                    </>
                  ) : (
                    <>
                      <Sparkles className="w-3.5 h-3.5 text-emerald-600" />
                      <span>Chef AI Recommendation</span>
                    </>
                  )}
                </div>
                <p className="leading-relaxed">{recommendation.reply}</p>
              </div>

              {/* Dish cards */}
              {recommendation.dishes.length > 0 && (
                <>
                  {isRedirectReply && (
                    <p className="text-[11px] font-bold text-tertiary/60 uppercase tracking-wider px-1">
                      🏆 Today's Top Picks — You Might Like These
                    </p>
                  )}
                  <div className="space-y-2.5">
                    {recommendation.dishes.map((dish) => {
                      const inCart = cartItems.find((ci) => ci.item.id === dish.id);
                      return (
                        <div
                          key={dish.id}
                          className="p-3 rounded-2xl bg-white border border-surface-border shadow-xs flex items-center justify-between gap-3 hover:border-primary/40 transition-all"
                        >
                          <div
                            onClick={() => onSelectDish(dish)}
                            className="flex-1 cursor-pointer"
                          >
                            <div className="flex items-center gap-2">
                              <h4 className="text-xs font-bold text-tertiary hover:text-primary transition-colors">
                                {dish.name}
                              </h4>
                              <span className="text-[10px] font-black text-amber-600 bg-amber-50 px-1.5 py-0.5 rounded border border-amber-200">
                                ★ {(dish.avgRating ?? 4.5).toFixed(1)}
                              </span>
                            </div>
                            <p className="text-[11px] text-tertiary/60 line-clamp-1 mt-0.5">
                              {dish.description}
                            </p>
                            <div className="text-xs font-extrabold font-heading text-primary mt-1">
                              {formatPKR(dish.price)}
                            </div>
                          </div>

                          <div className="shrink-0">
                            {inCart ? (
                              <div className="flex items-center gap-1 text-[11px] font-bold text-emerald-700 bg-emerald-50 px-3 py-1.5 rounded-full border border-emerald-200">
                                <Check className="w-3 h-3" />
                                <span>{inCart.quantity} in cart</span>
                              </div>
                            ) : (
                              <button
                                onClick={() => handleAddToCart(dish)}
                                className="px-3 py-1.5 rounded-full bg-secondary text-primary font-extrabold text-xs hover:bg-secondary-600 flex items-center gap-1 shadow-xs active:scale-95 transition-all"
                              >
                                <Plus className="w-3 h-3" />
                                <span>Add</span>
                              </button>
                            )}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </>
              )}

              <button
                onClick={handleReset}
                className="w-full py-2 text-center text-xs text-tertiary/60 hover:text-tertiary font-semibold"
              >
                Reset & Ask Another Question
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Keyframe for dot bounce */}
      <style>{`
        @keyframes bounce {
          0%, 80%, 100% { transform: translateY(0); opacity: 0.4; }
          40% { transform: translateY(-5px); opacity: 1; }
        }
      `}</style>
    </div>
  );
};
