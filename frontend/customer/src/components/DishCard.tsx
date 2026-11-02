import React from 'react';
import { Star, ThumbsUp, Plus } from 'lucide-react';
import type { MenuItem } from '../types';
import { formatPKR } from '../utils/formatters';

interface DishCardProps {
  item: MenuItem;
  onSelect: (item: MenuItem) => void;
  onAddToCart?: (item: MenuItem) => void;
  currentQuantity?: number;
}

export const DishCard: React.FC<DishCardProps> = ({
  item,
  onSelect,
  onAddToCart,
  currentQuantity = 0,
}) => {
  return (
    <div
      onClick={() => onSelect(item)}
      className="bg-white rounded-card-sm p-3.5 border border-surface-border shadow-soft flex gap-3.5 items-center cursor-pointer hover:border-primary-200 transition-all active:scale-[0.99]"
    >
      <div className="flex-1 min-w-0">
        {item.badgeLabel && (
          <div className="flex items-center gap-1.5 mb-1">
            <span
              className={`w-1.5 h-1.5 rounded-full ${
                item.available ? 'bg-secondary' : 'bg-gray-400'
              }`}
            />
            <span className="text-[10px] font-bold tracking-wider text-secondary-700 uppercase">
              {item.badgeLabel}
            </span>
          </div>
        )}

        <h3 className="text-base font-bold font-heading text-tertiary truncate">
          {item.name}
        </h3>

        <p className="text-xs text-tertiary/70 line-clamp-2 mt-0.5 leading-relaxed">
          {item.description}
        </p>

        <div className="flex items-center gap-2 mt-2">
          <div className="flex items-center gap-1 text-xs font-bold text-tertiary">
            <Star className="w-3.5 h-3.5 fill-secondary text-secondary" />
            <span>{item.avgRating.toFixed(1)}</span>
            <span className="text-tertiary/50 font-normal">({item.reviewCount})</span>
          </div>

          <div className="flex items-center gap-1 px-2 py-0.5 rounded-full bg-emerald-50 text-[11px] font-semibold text-emerald-800">
            <ThumbsUp className="w-3 h-3 text-emerald-600" />
            <span>{item.positiveShare}% positive</span>
          </div>
        </div>

        <div className="mt-2.5 text-base font-bold font-heading text-primary">
          {formatPKR(item.price)}
        </div>
      </div>

      <div className="relative flex-shrink-0 w-24 h-24 rounded-xl overflow-hidden bg-surface-muted">
        <img
          src={item.imageUrl}
          alt={item.name}
          className={`w-full h-full object-cover transition-transform duration-300 hover:scale-105 ${
            !item.available ? 'grayscale opacity-60' : ''
          }`}
          onError={(e) => {
            // fallback placeholder if image not found
            (e.target as HTMLImageElement).src = '/branding/logo.png';
          }}
        />

        {item.available ? (
          <button
            onClick={(e) => {
              e.stopPropagation();
              onAddToCart?.(item);
            }}
            aria-label={`Add ${item.name} to cart`}
            className="absolute bottom-1.5 right-1.5 w-8 h-8 rounded-full bg-primary text-white flex items-center justify-center shadow-md active:scale-90 transition-transform"
          >
            {currentQuantity > 0 ? (
              <span className="text-xs font-bold">{currentQuantity}</span>
            ) : (
              <Plus className="w-4 h-4 stroke-[2.5]" />
            )}
          </button>
        ) : (
          <div className="absolute inset-0 bg-black/40 backdrop-blur-[1px] flex items-center justify-center">
            <span className="text-[10px] font-bold text-white uppercase tracking-wider px-1.5 py-0.5 bg-black/70 rounded-md">
              Sold Out
            </span>
          </div>
        )}
      </div>
    </div>
  );
};
