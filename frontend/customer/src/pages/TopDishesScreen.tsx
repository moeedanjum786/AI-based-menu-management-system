import React, { useState, useEffect } from 'react';
import { Star, Plus, Award } from 'lucide-react';
import { Header } from '../components/Header';
import { FloatingCartBar } from '../components/FloatingCartBar';
import type { MenuItem } from '../types';
import { formatPKR } from '../utils/formatters';
import { useCart } from '../context/CartContext';
import { useTable } from '../context/TableContext';
import { getDishRanking } from '../services/api';

interface TopDishesScreenProps {
  items: MenuItem[];
  timeRange?: 'week' | 'month' | 'all';
  onTimeRangeChange?: (range: 'week' | 'month' | 'all') => void;
  onSelectDish: (dish: MenuItem) => void;
  onOpenCart?: () => void;
}

export const TopDishesScreen: React.FC<TopDishesScreenProps> = ({
  items,
  timeRange: propTimeRange,
  onTimeRangeChange,
  onSelectDish,
  onOpenCart,
}) => {
  const [internalTimeRange, setInternalTimeRange] = useState<'week' | 'month' | 'all'>('week');
  const timeRange = propTimeRange !== undefined ? propTimeRange : internalTimeRange;
  const setTimeRange = (r: 'week' | 'month' | 'all') => {
    if (onTimeRangeChange) {
      onTimeRangeChange(r);
    } else {
      setInternalTimeRange(r);
    }
  };

  const [rankedDishes, setRankedDishes] = useState<MenuItem[]>(items);
  const [loading, setLoading] = useState<boolean>(false);
  const { addItem } = useCart();
  const { restaurant } = useTable();

  useEffect(() => {
    let isMounted = true;
    setLoading(true);
    getDishRanking(timeRange)
      .then((data) => {
        if (isMounted) {
          if (data && data.length > 0) {
            setRankedDishes(data);
          } else if (items && items.length > 0) {
            setRankedDishes([...items].sort((a, b) => b.avgRating - a.avgRating));
          }
        }
      })
      .finally(() => {
        if (isMounted) setLoading(false);
      });

    return () => {
      isMounted = false;
    };
  }, [timeRange, items]);

  const top1 = rankedDishes[0];
  const top2 = rankedDishes[1];
  const top3 = rankedDishes[2];

  return (
    <div className="min-h-screen bg-[#FFFDF6] pb-36">
      <Header
        title={restaurant?.name || "The Royal Mughal Court"}
        subtitle={`Top Dishes & Rankings · Powered by ${restaurant?.platformName || 'SmartDine'}`}
      />

      <main className="max-w-md mx-auto px-4 pt-3">
        {/* Title Header */}
        <div>
          <div className="flex items-center gap-1.5 text-xs font-bold text-secondary-800">
            <span className="w-2 h-2 rounded-full bg-secondary" />
            <span>GUEST FAVORITES & REVIEWS</span>
          </div>
          <h1 className="text-xl font-extrabold font-heading text-primary mt-1">
            Top Dishes & Culinary Rankings
          </h1>
          <p className="text-xs text-tertiary/60 mt-0.5">
            Ranked by verified dine-in reviews and guest satisfaction at {restaurant?.name || 'The Royal Mughal Court'}.
          </p>
        </div>

        {/* Time Filter Pill Tabs */}
        <div className="grid grid-cols-3 gap-1 p-1 rounded-full bg-surface-muted border border-surface-border mt-4">
          {(['week', 'month', 'all'] as const).map((range) => (
            <button
              key={range}
              onClick={() => setTimeRange(range)}
              className={`py-2 rounded-full text-xs font-bold transition-all ${
                timeRange === range
                  ? 'bg-primary text-white shadow-sm'
                  : 'text-tertiary/60 hover:text-primary'
              }`}
            >
              {range === 'week' ? 'This Week' : range === 'month' ? 'This Month' : 'All Time'}
            </button>
          ))}
        </div>

        {loading && (
          <div className="flex justify-center items-center py-10 text-sm text-tertiary/60 font-semibold">
            <span className="animate-pulse">Loading live rankings…</span>
          </div>
        )}

        {/* Hall of Fame Podium + Leaderboard (hidden while loading) */}
        {!loading && (<>
        <div className="mt-5 p-4 rounded-card-sm bg-white border border-surface-border shadow-soft">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-1.5 font-bold text-xs text-tertiary">
              <Award className="w-4 h-4 text-secondary" />
              <span>Hall of Fame</span>
            </div>
            <span className="px-2.5 py-0.5 rounded-full bg-surface-muted text-[10px] font-bold text-tertiary/60">
              Live Table Tally
            </span>
          </div>

          <div className="flex items-end justify-center gap-2 pt-4 pb-2">
            {/* Rank #2 (Left) */}
            {top2 && (
              <div
                onClick={() => onSelectDish(top2)}
                className="flex-1 flex flex-col items-center text-center cursor-pointer active:scale-95 transition-transform"
              >
                <div className="relative w-16 h-16 rounded-full overflow-hidden border-2 border-surface-border shadow-sm">
                  <img
                    src={top2.imageUrl}
                    alt={top2.name}
                    className="w-full h-full object-cover"
                    onError={(e) => {
                      (e.target as HTMLImageElement).src = '/branding/logo.png';
                    }}
                  />
                  <div className="absolute bottom-0 right-0 w-5 h-5 rounded-full bg-gray-200 text-tertiary text-[10px] font-black flex items-center justify-center border border-white">
                    2
                  </div>
                </div>
                <h4 className="text-xs font-bold text-tertiary mt-2 truncate w-full">
                  {top2.name}
                </h4>
                <span className="text-[10px] text-tertiary/50">
                  {formatPKR(top2.price)}
                </span>
                <div className="mt-1.5 w-full p-1.5 rounded-lg bg-surface-muted text-[10px]">
                  <div className="flex items-center justify-center gap-0.5 font-bold text-tertiary">
                    <Star className="w-2.5 h-2.5 fill-secondary text-secondary" />
                    <span>{top2.avgRating.toFixed(1)}</span>
                  </div>
                  <span className="text-emerald-700 font-bold block mt-0.5">
                    {top2.positiveShare}% Pos.
                  </span>
                </div>
              </div>
            )}

            {/* Rank #1 (Center - Elevated) */}
            {top1 && (
              <div
                onClick={() => onSelectDish(top1)}
                className="flex-1 -mt-4 flex flex-col items-center text-center cursor-pointer active:scale-95 transition-transform"
              >
                <div className="text-xs mb-1">👑</div>
                <div className="relative w-20 h-20 rounded-full overflow-hidden border-4 border-secondary shadow-elevated">
                  <img
                    src={top1.imageUrl}
                    alt={top1.name}
                    className="w-full h-full object-cover"
                    onError={(e) => {
                      (e.target as HTMLImageElement).src = '/branding/logo.png';
                    }}
                  />
                  <div className="absolute bottom-0 right-0 w-6 h-6 rounded-full bg-secondary text-primary-950 text-xs font-black flex items-center justify-center border-2 border-white shadow-sm">
                    1
                  </div>
                </div>
                <h3 className="text-xs font-black font-heading text-primary mt-2 truncate w-full">
                  {top1.name}
                </h3>
                <span className="text-[11px] font-bold text-primary">
                  {formatPKR(top1.price)}
                </span>
                <div className="mt-1.5 w-full p-2 rounded-xl bg-primary text-white text-[10px] shadow-sm">
                  <div className="flex items-center justify-center gap-0.5 font-bold">
                    <Star className="w-3 h-3 fill-secondary text-secondary" />
                    <span>{top1.avgRating.toFixed(1)}</span>
                  </div>
                  <div className="text-white/70 text-[9px]">
                    {top1.reviewCount} reviews
                  </div>
                  <span className="mt-1 inline-block px-2 py-0.2 rounded-full bg-secondary text-primary-950 font-black text-[9px]">
                    {top1.positiveShare}% Pos.
                  </span>
                </div>
              </div>
            )}

            {/* Rank #3 (Right) */}
            {top3 && (
              <div
                onClick={() => onSelectDish(top3)}
                className="flex-1 flex flex-col items-center text-center cursor-pointer active:scale-95 transition-transform"
              >
                <div className="relative w-16 h-16 rounded-full overflow-hidden border-2 border-surface-border shadow-sm">
                  <img
                    src={top3.imageUrl}
                    alt={top3.name}
                    className="w-full h-full object-cover"
                    onError={(e) => {
                      (e.target as HTMLImageElement).src = '/branding/logo.png';
                    }}
                  />
                  <div className="absolute bottom-0 right-0 w-5 h-5 rounded-full bg-amber-200 text-amber-900 text-[10px] font-black flex items-center justify-center border border-white">
                    3
                  </div>
                </div>
                <h4 className="text-xs font-bold text-tertiary mt-2 truncate w-full">
                  {top3.name}
                </h4>
                <span className="text-[10px] text-tertiary/50">
                  {formatPKR(top3.price)}
                </span>
                <div className="mt-1.5 w-full p-1.5 rounded-lg bg-surface-muted text-[10px]">
                  <div className="flex items-center justify-center gap-0.5 font-bold text-tertiary">
                    <Star className="w-2.5 h-2.5 fill-secondary text-secondary" />
                    <span>{top3.avgRating.toFixed(1)}</span>
                  </div>
                  <span className="text-emerald-700 font-bold block mt-0.5">
                    {top3.positiveShare}% Pos.
                  </span>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Full Leaderboard */}
        <div className="mt-6">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-bold font-heading text-tertiary">
              Full Leaderboard
            </h2>
            <span className="text-xs text-tertiary/50">{rankedDishes.length} Qualifying Dishes</span>
          </div>

          <div className="space-y-2.5">
            {rankedDishes.map((item, idx) => (
              <div
                key={item.id}
                onClick={() => onSelectDish(item)}
                className="p-3 rounded-card-sm bg-white border border-surface-border shadow-soft flex items-center justify-between cursor-pointer hover:border-primary-200 transition-all active:scale-[0.99]"
              >
                <div className="flex items-center gap-3">
                  <div className="w-7 h-7 rounded-full bg-surface-muted font-black text-xs text-tertiary flex items-center justify-center flex-shrink-0">
                    {idx + 1}
                  </div>

                  <div className="w-12 h-12 rounded-xl overflow-hidden bg-surface-muted flex-shrink-0">
                    <img
                      src={item.imageUrl}
                      alt={item.name}
                      className="w-full h-full object-cover"
                      onError={(e) => {
                        (e.target as HTMLImageElement).src = '/branding/logo.png';
                      }}
                    />
                  </div>

                  <div>
                    <div className="flex items-center gap-2">
                      <h4 className="text-xs font-bold text-tertiary">{item.name}</h4>
                      <span className="px-1.5 py-0.2 rounded bg-surface-muted text-[9px] font-bold text-tertiary/60 uppercase">
                        {item.category}
                      </span>
                    </div>

                    <div className="flex items-center gap-2 mt-0.5">
                      <div className="flex items-center gap-1 text-[11px] font-bold text-tertiary">
                        <Star className="w-3 h-3 fill-secondary text-secondary" />
                        <span>{item.avgRating.toFixed(1)}</span>
                        <span className="text-tertiary/40 font-normal">({item.reviewCount})</span>
                      </div>
                      <span className="px-1.5 py-0.2 bg-emerald-50 text-emerald-800 text-[10px] font-bold rounded">
                        {item.positiveShare}% positive
                      </span>
                    </div>

                    <div className="text-xs font-bold font-heading text-primary mt-1">
                      {formatPKR(item.price)}
                    </div>
                  </div>
                </div>

                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    addItem(item);
                  }}
                  aria-label={`Add ${item.name} to cart`}
                  className="w-8 h-8 rounded-full bg-primary text-white flex items-center justify-center shadow-sm active:scale-90"
                >
                  <Plus className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        </div>

        {/* Dynamic Ranking Methodology Note */}
        <div className="mt-6 p-4 rounded-card-sm bg-surface-muted border border-surface-border text-xs text-tertiary/70 flex items-start gap-3">
          <span className="text-lg">⚖️</span>
          <div>
            <h4 className="font-bold text-tertiary">Fair & Dynamic Ranking System</h4>
            <p className="text-[11px] mt-0.5 leading-relaxed">
              Dishes need a minimum number of reviews to rank fairly. Rankings update dynamically after every verified guest checkout.
            </p>
          </div>
        </div>
        </>) }  {/* end !loading fragment */}
      </main>

      {/* Floating Cart Dock Bar */}
      {onOpenCart && <FloatingCartBar onOpenCart={onOpenCart} />}
    </div>
  );
};
