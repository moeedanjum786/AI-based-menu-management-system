import React from 'react';
import { ShoppingBag, ArrowRight } from 'lucide-react';
import { useCart } from '../context/CartContext';
import { formatPKR } from '../utils/formatters';

interface FloatingCartBarProps {
  onOpenCart: () => void;
}

export const FloatingCartBar: React.FC<FloatingCartBarProps> = ({ onOpenCart }) => {
  const { totalItemCount, subtotal, grandTotal } = useCart();

  if (totalItemCount === 0) return null;

  return (
    <aside
      aria-label="Cart summary"
      className="fixed bottom-[4.5rem] inset-x-0 z-40 flex justify-center px-4 pointer-events-none"
    >
      <div className="max-w-md w-full bg-[#102820] text-white rounded-full p-2 pl-4 flex items-center justify-between shadow-2xl border border-primary-700/60 pointer-events-auto backdrop-blur-md">
        <div className="flex items-center gap-3">
          <div className="relative flex items-center justify-center">
            <ShoppingBag className="w-5 h-5 text-secondary" />
            <span className="absolute -top-1.5 -right-2 bg-secondary text-primary-950 text-[10px] font-black w-4 h-4 rounded-full flex items-center justify-center shadow-xs">
              {totalItemCount}
            </span>
          </div>
          <div>
            <div className="text-xs font-bold leading-tight text-white">
              {totalItemCount} {totalItemCount === 1 ? 'item' : 'items'} added
            </div>
            <div className="text-[11px] text-secondary font-semibold">
              {formatPKR(grandTotal || subtotal)}
            </div>
          </div>
        </div>

        <button
          onClick={onOpenCart}
          className="px-5 py-2.5 rounded-full bg-secondary hover:bg-secondary-400 text-primary-950 font-extrabold text-xs flex items-center gap-1.5 shadow-sm active:scale-95 transition-all cursor-pointer"
        >
          <span>View Cart</span>
          <ArrowRight className="w-3.5 h-3.5 stroke-[2.5]" />
        </button>
      </div>
    </aside>
  );
};
