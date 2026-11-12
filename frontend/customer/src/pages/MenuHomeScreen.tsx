import React, { useState } from 'react';
import { Search, Sparkles } from 'lucide-react';
import { Header } from '../components/Header';
import { DishCard } from '../components/DishCard';
import { FloatingCartBar } from '../components/FloatingCartBar';
import { AIChatbotModal } from '../components/AIChatbotModal';
import type { MenuItem } from '../types';
import { useCart } from '../context/CartContext';
import { useTable } from '../context/TableContext';
import { formatPKR } from '../utils/formatters';

interface MenuHomeScreenProps {
  items: MenuItem[];
  categories: string[];
  selectedCuisineId?: number;
  onSelectCuisine?: (id: number | undefined) => void;
  selectedCategory?: string;
  onSelectCategory?: (category: string) => void;
  searchQuery?: string;
  onSearchChange?: (query: string) => void;
  onSelectDish: (dish: MenuItem) => void;
  onOpenCart: () => void;
  isLoading?: boolean;
}

export const MenuHomeScreen: React.FC<MenuHomeScreenProps> = ({
  items,
  categories,
  selectedCategory: propCategory,
  onSelectCategory,
  searchQuery: propSearchQuery,
  onSearchChange,
  onSelectDish,
  onOpenCart,
  isLoading = false,
}) => {
  const [internalCategory, setInternalCategory] = useState<string>('All');
  const [internalSearch, setInternalSearch] = useState<string>('');
  const [isAIChatOpen, setIsAIChatOpen] = useState<boolean>(false);

  const selectedCategory = propCategory !== undefined ? propCategory : internalCategory;
  const setSelectedCategory = (cat: string) => {
    if (onSelectCategory) {
      onSelectCategory(cat);
    } else {
      setInternalCategory(cat);
    }
  };

  const searchQuery = propSearchQuery !== undefined ? propSearchQuery : internalSearch;
  const setSearchQuery = (q: string) => {
    if (onSearchChange) {
      onSearchChange(q);
    } else {
      setInternalSearch(q);
    }
  };

  const { items: cartItems, subtotal, grandTotal, totalItemCount, budgetMode, budgetAmount, addItem } = useCart();
  const { restaurant } = useTable();

  // Filter items by category tab and search query, maintaining alphabetical dish order
  const filteredItems = items
    .filter((item) => {
      const matchesCat = selectedCategory === 'All' || item.category === selectedCategory;
      const matchesSearch =
        item.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        item.description.toLowerCase().includes(searchQuery.toLowerCase());
      return matchesCat && matchesSearch;
    })
    .sort((a, b) => a.name.localeCompare(b.name));

  // Categories displayed in alphabetical order (preserving 'All' as the first tab)
  const sortedCategories = [
    'All',
    ...categories.filter((c) => c !== 'All').sort((a, b) => a.localeCompare(b)),
  ];

  // Group items by category in alphabetical order for the "All" view
  const categoriesPresent = selectedCategory === 'All'
    ? Array.from(new Set(items.map((i) => i.category))).sort((a, b) => a.localeCompare(b))
    : [selectedCategory];

  return (
    <div className="min-h-screen bg-[#FFFDF6] pb-32">
      <Header
        title={restaurant?.name || "The Royal Mughal Court"}
        subtitle={`Menu & Dining · Powered by ${restaurant?.platformName || 'SmartDine'}`}
      />

      <main className="max-w-md mx-auto px-4 pt-3">
        {/* Streamlit Stat Strip (Screens 2, 4): 4 metric cards */}
        <div className="grid grid-cols-4 gap-2 mb-4">
          {/* Card 1: Items in Cart */}
          <div className="bg-white rounded-xl p-2.5 border border-surface-border shadow-soft text-center flex flex-col justify-between">
            <span className="text-[10px] text-tertiary/60 font-bold uppercase tracking-wider block">
              Cart
            </span>
            <div className="text-xl font-black font-heading text-primary my-0.5">
              {totalItemCount}
            </div>
            <span className="text-[9px] text-tertiary/50">
              {totalItemCount === 1 ? '1 item' : `${totalItemCount} items`}
            </span>
          </div>

          {/* Card 2: Current Total */}
          <div className="bg-white rounded-xl p-2.5 border border-surface-border shadow-soft text-center flex flex-col justify-between">
            <span className="text-[10px] text-tertiary/60 font-bold uppercase tracking-wider block">
              Total
            </span>
            <div className="text-sm font-black font-heading text-primary my-1 truncate">
              {formatPKR(grandTotal || subtotal)}
            </div>
            <span className="text-[9px] text-tertiary/50">Incl. tax</span>
          </div>

          {/* Card 3: Budget */}
          <div className="bg-white rounded-xl p-2.5 border border-surface-border shadow-soft text-center flex flex-col justify-between">
            <span className="text-[10px] text-tertiary/60 font-bold uppercase tracking-wider block">
              Budget
            </span>
            <div className="text-xs font-black font-heading text-secondary-800 my-1 truncate">
              {budgetMode === 'set' && budgetAmount > 0 ? formatPKR(budgetAmount) : 'No Limit'}
            </div>
            <span className="text-[9px] text-tertiary/50">Target</span>
          </div>

          {/* Card 4: Category / Cuisine */}
          <div className="bg-white rounded-xl p-2.5 border border-surface-border shadow-soft text-center flex flex-col justify-between">
            <span className="text-[10px] text-tertiary/60 font-bold uppercase tracking-wider block">
              Category
            </span>
            <div className="text-xs font-extrabold font-heading text-tertiary my-1 truncate">
              {selectedCategory}
            </div>
            <span className="text-[9px] text-tertiary/50">Active tab</span>
          </div>
        </div>

        {/* Search Bar & AI Concierge Button */}
        <div className="flex items-center gap-2">
          <div className="relative flex-1 flex items-center">
            <Search className="w-4 h-4 text-tertiary/40 absolute left-3.5 pointer-events-none" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search dishes, drinks, ingredients..."
              className="w-full pl-10 pr-4 py-2.5 rounded-full bg-white border border-surface-border text-sm text-tertiary placeholder:text-tertiary/40 focus:outline-none focus:border-primary shadow-sm"
            />
          </div>
          <button
            onClick={() => setIsAIChatOpen(true)}
            className="px-3.5 py-2.5 rounded-full bg-gradient-to-r from-primary to-primary-700 text-white font-bold text-xs flex items-center gap-1.5 shadow-md hover:opacity-95 active:scale-95 transition-all shrink-0"
            title="Ask AI Concierge"
          >
            <Sparkles className="w-3.5 h-3.5 text-secondary animate-pulse" />
            <span className="hidden sm:inline">Ask AI</span>
          </button>
        </div>

        {/* Categories Horizontal Tabs (Streamlit screens 2-4) */}
        <div className="flex gap-2 mt-4 overflow-x-auto no-scrollbar py-1">
          {sortedCategories.map((cat) => {
            const isActive = selectedCategory === cat;
            return (
              <button
                key={cat}
                onClick={() => setSelectedCategory(cat)}
                className={`px-4 py-2 rounded-full text-xs font-bold transition-all whitespace-nowrap min-h-touch flex items-center gap-1.5 ${
                  isActive
                    ? 'bg-primary text-white shadow-sm'
                    : 'bg-white border border-surface-border text-tertiary/70 hover:text-primary'
                }`}
              >
                {isActive && <span className="w-1.5 h-1.5 rounded-full bg-secondary" />}
                <span>{cat}</span>
              </button>
            );
          })}
        </div>

        {/* Menu Items - Grouped by Category (Streamlit Layout) */}
        <div className="mt-6 space-y-8">
          {isLoading && items.length === 0 ? (
            <div className="text-center py-16 bg-white rounded-2xl border border-surface-border shadow-soft p-6">
              <div className="relative w-14 h-14 mx-auto mb-4">
                <span className="absolute inset-0 rounded-full border-4 border-primary/20 animate-ping" />
                <span className="absolute inset-1 rounded-full border-4 border-t-primary border-r-transparent border-b-transparent border-l-transparent animate-spin" />
                <div className="absolute inset-0 flex items-center justify-center text-xl">
                  👨‍🍳
                </div>
              </div>
              <h3 className="text-sm font-black font-heading text-primary">
                Waking Up Royal Kitchen...
              </h3>
              <p className="text-xs text-tertiary/70 mt-1.5 max-w-xs mx-auto leading-relaxed">
                Connecting to cloud server and loading authentic dishes. Please hold on for a moment!
              </p>
            </div>
          ) : (
            categoriesPresent.map((catName) => {
              const itemsInCat = filteredItems.filter((i) => i.category === catName);
              if (itemsInCat.length === 0) return null;

              return (
                <section key={catName}>
                  <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center gap-2">
                      <span className="text-primary text-lg">🍴</span>
                      <h2 className="text-base font-extrabold font-heading text-tertiary">
                        {catName}
                      </h2>
                    </div>
                    <span className="text-xs font-semibold text-tertiary/50">
                      {itemsInCat.length} {itemsInCat.length === 1 ? 'item' : 'items'}
                    </span>
                  </div>

                  <div className="space-y-3">
                    {itemsInCat.map((dish) => {
                      const inCart = cartItems.find((ci) => ci.item.id === dish.id);
                      return (
                        <DishCard
                          key={dish.id}
                          item={dish}
                          onSelect={onSelectDish}
                          onAddToCart={() => addItem(dish)}
                          currentQuantity={inCart?.quantity || 0}
                        />
                      );
                    })}
                  </div>
                </section>
              );
            })
          )}

          {!isLoading && filteredItems.length === 0 && (
            <div className="text-center py-12 bg-white rounded-card-sm border border-surface-border">
              <span className="text-3xl block mb-2">🍽️</span>
              <h3 className="text-sm font-bold text-tertiary">No dishes found</h3>
              <p className="text-xs text-tertiary/50 mt-1">
                Try searching for another dish or switch category tabs
              </p>
            </div>
          )}
        </div>
      </main>

      {/* Floating Cart Dock Bar */}
      <FloatingCartBar onOpenCart={onOpenCart} />

      {/* AI Food Recommendation Modal */}
      <AIChatbotModal
        isOpen={isAIChatOpen}
        onClose={() => setIsAIChatOpen(false)}
        onSelectDish={(dish) => {
          setIsAIChatOpen(false);
          onSelectDish(dish);
        }}
      />
    </div>
  );
};
