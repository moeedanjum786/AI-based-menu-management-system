import React, { useEffect, useState } from 'react';
import { TableProvider, useTable } from './context/TableContext';
import { CartProvider, useCart } from './context/CartContext';
import { WelcomeScreen } from './pages/WelcomeScreen';
import { InactiveQRScreen } from './pages/InactiveQRScreen';
import { MenuHomeScreen } from './pages/MenuHomeScreen';
import { DishDetailModal } from './pages/DishDetailModal';
import { EmptyCartScreen } from './pages/EmptyCartScreen';
import { CartScreen } from './pages/CartScreen';
import { CheckoutScreen } from './pages/CheckoutScreen';
import { LiveOrderTrackingScreen } from './pages/LiveOrderTrackingScreen';
import { RateMealScreen } from './pages/RateMealScreen';
import { ThankYouScreen } from './pages/ThankYouScreen';
import { TopDishesScreen } from './pages/TopDishesScreen';
import { BottomNav } from './components/BottomNav';
import type { NavTab } from './components/BottomNav';
import type { MenuItem } from './types';
import { getMenu } from './services/api';

type AppView =
  | 'welcome'
  | 'inactive_qr'
  | 'menu'
  | 'dish_detail'
  | 'cart'
  | 'checkout'
  | 'order_tracking'
  | 'rate_meal'
  | 'thank_you'
  | 'rankings';

const MainCustomerFlow: React.FC = () => {
  const [currentView, setCurrentView] = useState<AppView>('welcome');
  const [activeNavTab, setActiveNavTab] = useState<NavTab>('menu');
  const [menuItems, setMenuItems] = useState<MenuItem[]>([]);
  const [categories, setCategories] = useState<string[]>([]);
  const [selectedDish, setSelectedDish] = useState<MenuItem | null>(null);
  const [confirmedOrderId, setConfirmedOrderId] = useState<number>(1042);
  const [feedbackSummary, setFeedbackSummary] = useState<any>(null);
  const [selectedCuisineId, setSelectedCuisineId] = useState<number | undefined>(undefined);

  const { isValidTable, setTable, table } = useTable();
  const { items: cartItems } = useCart();

  useEffect(() => {
    const tableIdNum = table?.id || 1;
    getMenu(tableIdNum, selectedCuisineId).then((res) => {
      setMenuItems(res.items);
      setCategories(res.categories);
      if (res.items.length > 0) {
        setSelectedDish(res.items[0]);
      }
    });
  }, [table?.id, selectedCuisineId]);

  const handleSelectDish = (dish: MenuItem) => {
    setSelectedDish(dish);
    setCurrentView('dish_detail');
  };

  const handleNavTabChange = (tab: NavTab) => {
    setActiveNavTab(tab);
    if (tab === 'menu') setCurrentView('menu');
    else if (tab === 'rankings') setCurrentView('rankings');
    else if (tab === 'orders') setCurrentView('order_tracking');
    else if (tab === 'profile') {
      alert(`Table ${table?.tableNumber || '07'} Concierge: Server Hamza R. has been summoned to your seat.`);
    }
  };

  if (!isValidTable) {
    return (
      <InactiveQRScreen
        onRetry={() => window.location.reload()}
        onRequestHelp={() =>
          alert('Staff notified to assist at your physical table stand.')
        }
        onEnterManualTable={() => {
          const num = prompt('Enter table number:', '07');
          if (num && table) {
            setTable({ ...table, tableNumber: num.padStart(2, '0'), isActive: true });
            setCurrentView('welcome');
          }
        }}
      />
    );
  }

  const renderCurrentView = () => {
    switch (currentView) {
      case 'welcome':
        return (
          <WelcomeScreen
            onProceed={() => setCurrentView('menu')}
            onInvalidCode={() => setCurrentView('inactive_qr')}
            selectedCuisineId={selectedCuisineId}
            onSelectCuisine={setSelectedCuisineId}
          />
        );

      case 'inactive_qr':
        return (
          <InactiveQRScreen
            onRetry={() => setCurrentView('welcome')}
            onRequestHelp={() =>
              alert('Assistance requested. Waitstaff is coming to your table.')
            }
            onEnterManualTable={() => setCurrentView('welcome')}
          />
        );

      case 'menu':
        return (
          <MenuHomeScreen
            items={menuItems}
            categories={categories}
            selectedCuisineId={selectedCuisineId}
            onSelectCuisine={setSelectedCuisineId}
            onSelectDish={handleSelectDish}
            onOpenCart={() => setCurrentView('cart')}
          />
        );

      case 'dish_detail':
        if (!selectedDish) return null;
        return (
          <DishDetailModal
            dish={selectedDish}
            onClose={() => setCurrentView('menu')}
            onGoToCart={() => setCurrentView('cart')}
          />
        );

      case 'cart':
        if (cartItems.length === 0) {
          return (
            <EmptyCartScreen
              onBrowseMenu={() => setCurrentView('menu')}
              guestFavorites={menuItems.slice(0, 2)}
            />
          );
        }
        return (
          <CartScreen
            onBack={() => setCurrentView('menu')}
            onProceedToCheckout={() => setCurrentView('checkout')}
          />
        );

      case 'checkout':
        return (
          <CheckoutScreen
            onBack={() => setCurrentView('cart')}
            onOrderConfirmed={(id) => {
              setConfirmedOrderId(id);
              setCurrentView('order_tracking');
            }}
          />
        );

      case 'order_tracking':
        return (
          <LiveOrderTrackingScreen
            orderId={confirmedOrderId}
            onGoToReview={() => setCurrentView('rate_meal')}
            onBackToMenu={() => setCurrentView('menu')}
          />
        );

      case 'rate_meal':
        return (
          <RateMealScreen
            orderId={confirmedOrderId}
            onReviewSubmitted={(data) => {
              setFeedbackSummary(data);
              setCurrentView('thank_you');
            }}
            onSkip={() => setCurrentView('thank_you')}
          />
        );

      case 'thank_you':
        return (
          <ThankYouScreen
            feedbackData={feedbackSummary}
            onBackToMenu={() => setCurrentView('menu')}
            onViewTopDishes={() => setCurrentView('rankings')}
          />
        );

      case 'rankings':
        return (
          <TopDishesScreen
            items={menuItems}
            onSelectDish={handleSelectDish}
            onOpenCart={() => setCurrentView('cart')}
          />
        );

      default:
        return null;
    }
  };

  const showBottomNav =
    currentView === 'menu' || currentView === 'rankings';

  return (
    <div className="relative min-h-screen bg-[#FFFDF6]">
      {renderCurrentView()}
      {showBottomNav && (
        <BottomNav activeTab={activeNavTab} onTabChange={handleNavTabChange} />
      )}
    </div>
  );
};

export const App: React.FC = () => {
  return (
    <TableProvider>
      <CartProvider>
        <MainCustomerFlow />
      </CartProvider>
    </TableProvider>
  );
};

export default App;
