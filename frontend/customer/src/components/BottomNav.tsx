import React from 'react';
import { UtensilsCrossed, Star, Receipt, User } from 'lucide-react';

export type NavTab = 'menu' | 'rankings' | 'orders' | 'profile';

interface BottomNavProps {
  activeTab: NavTab;
  onTabChange: (tab: NavTab) => void;
}

export const BottomNav: React.FC<BottomNavProps> = ({ activeTab, onTabChange }) => {
  return (
    <nav className="fixed bottom-3 inset-x-0 z-30 flex justify-center px-4 pointer-events-none">
      <div className="bg-white/95 backdrop-blur-md border border-[#F2EDE4] shadow-bottom-nav rounded-full px-2.5 py-1.5 flex items-center gap-1 pointer-events-auto max-w-sm w-full justify-between">
        <button
          onClick={() => onTabChange('menu')}
          className={`flex items-center gap-1.5 px-3 py-2 rounded-full text-xs font-bold transition-all min-h-touch ${
            activeTab === 'menu'
              ? 'bg-primary text-white shadow-sm'
              : 'text-[#102820]/70 hover:text-primary'
          }`}
        >
          <UtensilsCrossed className="w-4 h-4" />
          <span>Menu</span>
        </button>

        <button
          onClick={() => onTabChange('rankings')}
          className={`flex items-center gap-1.5 px-3 py-2 rounded-full text-xs font-bold transition-all min-h-touch ${
            activeTab === 'rankings'
              ? 'bg-primary text-white shadow-sm'
              : 'text-[#102820]/70 hover:text-primary'
          }`}
        >
          <Star className="w-4 h-4" />
          <span>Top Dishes</span>
        </button>

        <button
          onClick={() => onTabChange('orders')}
          className={`flex items-center gap-1.5 px-3 py-2 rounded-full text-xs font-bold transition-all min-h-touch ${
            activeTab === 'orders'
              ? 'bg-primary text-white shadow-sm'
              : 'text-[#102820]/70 hover:text-primary'
          }`}
        >
          <Receipt className="w-4 h-4" />
          <span>Orders</span>
        </button>

        <button
          onClick={() => onTabChange('profile')}
          className={`flex items-center gap-1.5 px-3 py-2 rounded-full text-xs font-bold transition-all min-h-touch ${
            activeTab === 'profile'
              ? 'bg-primary text-white shadow-sm'
              : 'text-[#102820]/70 hover:text-primary'
          }`}
        >
          <User className="w-4 h-4" />
          <span>Assistance</span>
        </button>
      </div>
    </nav>
  );
};
