import React from 'react';
import { ArrowRight, Plus } from 'lucide-react';
import { Header } from '../components/Header';
import type { MenuItem } from '../types';
import { formatPKR } from '../utils/formatters';
import { useCart } from '../context/CartContext';

interface EmptyCartScreenProps {
  onBrowseMenu: () => void;
  guestFavorites: MenuItem[];
}

export const EmptyCartScreen: React.FC<EmptyCartScreenProps> = ({
  onBrowseMenu,
  guestFavorites,
}) => {
  const { addItem } = useCart();

  return (
    <div className="min-h-screen bg-[#FFFDF6] pb-10">
      <Header title="Your Cart" showBack onBack={onBrowseMenu} />

      <main className="max-w-md mx-auto px-5 pt-8">
        {/* Cloche Illustration */}
        <div className="flex flex-col items-center text-center">
          <div className="w-40 h-40 rounded-full bg-surface-muted border border-surface-border flex items-center justify-center p-6 shadow-soft">
            <img
              src="/branding/qr-cloche.png"
              alt="Empty Cart Cloche"
              className="max-h-full max-w-full object-contain opacity-80"
              onError={(e) => {
                (e.target as HTMLImageElement).src = '/branding/logo.png';
              }}
            />
          </div>

          <div className="mt-4 px-3 py-1 rounded-full bg-secondary-100 text-xs font-bold text-secondary-900">
            🧺 TABLE 07 BASKET
          </div>

          <h1 className="text-2xl font-black font-heading text-primary mt-3">
            Your cart is empty
          </h1>

          <p className="mt-2 text-xs text-tertiary/70 max-w-xs leading-relaxed">
            You haven't added any delicacies to your table yet. Discover our signature Karahis, clay-oven tandoor naans, and artisanal refreshments.
          </p>

          <button
            onClick={onBrowseMenu}
            className="mt-6 w-full py-3.5 rounded-full bg-primary hover:bg-primary-600 text-white font-bold text-sm flex items-center justify-center gap-2 shadow-elevated active:scale-[0.98] transition-all min-h-touch"
          >
            <span>Browse Culinary Menu</span>
            <ArrowRight className="w-4 h-4 text-secondary" />
          </button>
        </div>

        {/* Guest Favorites Quick Add */}
        <div className="mt-10">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-1.5 text-xs font-bold text-tertiary">
              <span className="w-1.5 h-3 bg-secondary rounded-full" />
              <span>Guest Favorites</span>
            </div>
            <span className="text-[11px] font-bold text-secondary-700 tracking-wider uppercase">
              QUICK ADD
            </span>
          </div>

          <div className="space-y-2.5">
            {guestFavorites.slice(0, 2).map((item) => (
              <div
                key={item.id}
                className="p-3 rounded-card-sm bg-white border border-surface-border flex items-center justify-between shadow-soft"
              >
                <div className="flex items-center gap-3">
                  <div className="w-14 h-14 rounded-xl overflow-hidden bg-surface-muted flex-shrink-0">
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
                    <div className="text-[10px] font-semibold text-secondary-800">
                      Popular • {item.category}
                    </div>
                    <div className="text-xs font-bold text-tertiary">{item.name}</div>
                    <div className="text-xs font-bold text-primary font-heading mt-0.5">
                      {formatPKR(item.price)}
                    </div>
                  </div>
                </div>

                <button
                  onClick={() => addItem(item)}
                  aria-label={`Add ${item.name}`}
                  className="w-9 h-9 rounded-full bg-surface-muted hover:bg-primary hover:text-white border border-surface-border flex items-center justify-center text-tertiary active:scale-90 transition-all"
                >
                  <Plus className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        </div>
      </main>
    </div>
  );
};
