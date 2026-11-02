import React, { useState } from 'react';
import { Star, Clock, Users, ThumbsUp, Plus, Minus, Flame, ShieldCheck, Wheat } from 'lucide-react';
import { Header } from '../components/Header';
import type { MenuItem } from '../types';
import { formatPKR } from '../utils/formatters';
import { useCart } from '../context/CartContext';

interface DishDetailModalProps {
  dish: MenuItem;
  onClose: () => void;
  onGoToCart: () => void;
}

export const DishDetailModal: React.FC<DishDetailModalProps> = ({
  dish,
  onClose,
  onGoToCart,
}) => {
  const [quantity, setQuantity] = useState<number>(1);
  const { addItem } = useCart();

  const handleAddToCart = () => {
    addItem(dish, quantity);
    onGoToCart();
  };

  const breakdown = dish.ratingBreakdown || {
    stars5: 78,
    stars4: 14,
    stars3: 5,
    stars2: 2,
    stars1: 1,
  };

  return (
    <div className="min-h-screen bg-[#FFFDF6] pb-28">
      <Header title="Dish Details" showBack onBack={onClose} />

      <main className="max-w-md mx-auto">
        {/* Hero Media Banner */}
        <div className="relative aspect-[16/11] bg-surface-muted overflow-hidden">
          <img
            src={dish.imageUrl}
            alt={dish.name}
            className="w-full h-full object-cover"
            onError={(e) => {
              (e.target as HTMLImageElement).src = '/branding/logo.png';
            }}
          />
          <div className="absolute top-3 left-3 flex gap-2">
            <span className="px-3 py-1 rounded-full bg-white/90 backdrop-blur-sm text-[11px] font-bold text-tertiary shadow-sm flex items-center gap-1">
              🍴 {dish.category} Speciality
            </span>
            <span className="px-3 py-1 rounded-full bg-secondary text-[11px] font-extrabold text-primary-950 shadow-sm flex items-center gap-1">
              ⭐ Chef Signature
            </span>
          </div>

          <div className="absolute bottom-3 right-3 px-2.5 py-1 rounded-full bg-black/70 backdrop-blur-sm text-[11px] font-medium text-white flex items-center gap-1">
            📷 Authentic Cast Wok
          </div>
        </div>

        {/* Content Card */}
        <div className="relative -mt-6 rounded-t-card-lg bg-white border-t border-[#F2EDE4] px-5 pt-6 pb-4 shadow-soft">
          {/* Title & Price Header */}
          <div className="flex items-start justify-between">
            <div>
              <h1 className="text-2xl font-black font-heading text-primary">
                {dish.name}
              </h1>
              <p className="text-xs text-tertiary/60 mt-0.5">
                Heritage Cast Iron Culinary Special
              </p>
            </div>
            <div className="text-right">
              <div className="text-xl font-black font-heading text-primary">
                {formatPKR(dish.price)}
              </div>
              <span className="text-[10px] text-tertiary/50 uppercase tracking-wider block">
                Tax inclusive
              </span>
            </div>
          </div>

          {/* Quick Stats Pill */}
          <div className="mt-4 p-2.5 rounded-full bg-surface-muted flex items-center justify-between text-xs font-semibold text-tertiary px-4">
            <div className="flex items-center gap-1 text-primary">
              <Star className="w-4 h-4 fill-secondary text-secondary" />
              <span className="font-bold">{dish.avgRating.toFixed(1)}</span>
              <span className="text-tertiary/60 font-normal">({dish.reviewCount})</span>
            </div>
            <span>•</span>
            <div className="flex items-center gap-1 text-tertiary/80">
              <Clock className="w-3.5 h-3.5" />
              <span>{dish.prepTime || '20–25 mins'}</span>
            </div>
            <span>•</span>
            <div className="flex items-center gap-1 text-tertiary/80">
              <Users className="w-3.5 h-3.5" />
              <span>{dish.serves || 'Serves 2'}</span>
            </div>
          </div>

          {/* Heritage Recipe Story */}
          <div className="mt-5">
            <h2 className="text-sm font-bold font-heading text-tertiary">
              The Heritage Recipe
            </h2>
            <p className="text-xs text-tertiary/70 mt-1.5 leading-relaxed">
              {dish.heritageRecipeNote || dish.description}
            </p>
          </div>

          {/* Dietary Badges */}
          <div className="mt-4 flex flex-wrap gap-2">
            <span className="px-3 py-1.5 rounded-full bg-secondary-50 border border-secondary-200 text-xs font-semibold text-secondary-900 flex items-center gap-1.5">
              <Flame className="w-3.5 h-3.5 text-secondary" />
              <span>{dish.spiceLevel || 'Medium Spice'}</span>
            </span>

            <span className="px-3 py-1.5 rounded-full bg-emerald-50 border border-emerald-200 text-xs font-semibold text-emerald-900 flex items-center gap-1.5">
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-700" />
              <span>100% Halal Certified</span>
            </span>

            <span className="px-3 py-1.5 rounded-full bg-amber-50 border border-amber-200 text-xs font-semibold text-amber-900 flex items-center gap-1.5">
              <Wheat className="w-3.5 h-3.5 text-amber-700" />
              <span>Gluten-friendly Option</span>
            </span>
          </div>

          {/* Guest Sentiment Section */}
          <div className="mt-8 pt-6 border-t border-surface-border">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-base font-bold font-heading text-tertiary">
                  Guest Sentiment
                </h2>
                <p className="text-xs text-tertiary/60">
                  Real feedback from dining tables
                </p>
              </div>
              <div className="flex items-center gap-1 px-2.5 py-1 rounded-full bg-emerald-50 text-xs font-bold text-emerald-800">
                <ThumbsUp className="w-3.5 h-3.5 text-emerald-600" />
                <span>{dish.positiveShare}% Positive</span>
              </div>
            </div>

            {/* Rating Breakdown Chart */}
            <div className="mt-4 flex items-center gap-6">
              <div className="text-center">
                <div className="text-4xl font-black font-heading text-primary">
                  {dish.avgRating.toFixed(1)}
                </div>
                <div className="flex justify-center gap-0.5 my-1">
                  {[...Array(5)].map((_, i) => (
                    <Star key={i} className="w-3 h-3 fill-secondary text-secondary" />
                  ))}
                </div>
                <div className="text-[11px] text-tertiary/50">
                  {dish.reviewCount} reviews
                </div>
              </div>

              {/* Progress Bars */}
              <div className="flex-1 space-y-1">
                {[
                  { star: 5, pct: breakdown.stars5 },
                  { star: 4, pct: breakdown.stars4 },
                  { star: 3, pct: breakdown.stars3 },
                  { star: 2, pct: breakdown.stars2 },
                  { star: 1, pct: breakdown.stars1 },
                ].map(({ star, pct }) => (
                  <div key={star} className="flex items-center gap-2 text-[11px] text-tertiary/60">
                    <span className="w-2">{star}</span>
                    <div className="flex-1 h-2 rounded-full bg-surface-muted overflow-hidden">
                      <div
                        className="h-full bg-secondary rounded-full"
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                    <span className="w-6 text-right font-semibold">{pct}%</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Verified Diner Review Quotes */}
            <div className="mt-6 space-y-3">
              {(dish.featuredReviews || []).map((rev) => (
                <div
                  key={rev.id}
                  className="p-3.5 rounded-card-sm bg-surface-muted/60 border border-surface-border"
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <div className="w-7 h-7 rounded-full bg-primary text-white text-[11px] font-bold flex items-center justify-center">
                        {rev.avatarInitials}
                      </div>
                      <div>
                        <div className="text-xs font-bold text-tertiary">{rev.author}</div>
                        <div className="text-[10px] text-tertiary/50">{rev.roleDescription}</div>
                      </div>
                    </div>
                    <div className="flex gap-0.5">
                      {[...Array(rev.rating)].map((_, i) => (
                        <Star key={i} className="w-3 h-3 fill-secondary text-secondary" />
                      ))}
                    </div>
                  </div>
                  <p className="text-xs text-tertiary/80 mt-2 italic leading-relaxed">
                    "{rev.text}"
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </main>

      {/* Sticky Bottom Add to Cart Bar */}
      <footer className="fixed bottom-0 inset-x-0 z-40 bg-white border-t border-surface-border p-3 shadow-elevated">
        <div className="max-w-md mx-auto flex items-center gap-3">
          {/* Quantity Stepper */}
          <div className="flex items-center gap-3 px-3 py-2 rounded-full bg-surface-muted border border-surface-border">
            <button
              onClick={() => setQuantity(Math.max(1, quantity - 1))}
              aria-label="Decrease quantity"
              className="w-7 h-7 rounded-full bg-white shadow-sm flex items-center justify-center text-tertiary active:scale-90"
            >
              <Minus className="w-3.5 h-3.5" />
            </button>
            <span className="text-sm font-bold text-tertiary w-4 text-center">
              {quantity}
            </span>
            <button
              onClick={() => setQuantity(quantity + 1)}
              aria-label="Increase quantity"
              className="w-7 h-7 rounded-full bg-white shadow-sm flex items-center justify-center text-tertiary active:scale-90"
            >
              <Plus className="w-3.5 h-3.5" />
            </button>
          </div>

          {/* Add to Cart CTA */}
          <button
            onClick={handleAddToCart}
            className="flex-1 py-3.5 rounded-full bg-primary hover:bg-primary-600 text-white font-bold text-sm flex items-center justify-between px-6 shadow-elevated active:scale-[0.98] transition-all min-h-touch"
          >
            <span>Add to Cart</span>
            <span className="font-heading">{formatPKR(dish.price * quantity)}</span>
          </button>
        </div>
      </footer>
    </div>
  );
};
