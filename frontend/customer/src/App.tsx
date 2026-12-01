import React, { useEffect, useState } from 'react';
import { TableProvider, useTable } from './context/TableContext';
import { CartProvider, useCart } from './context/CartContext';
import { ToastProvider, useToast } from './context/ToastContext';
import { WelcomeScreen } from './pages/WelcomeScreen';
import { InactiveQRScreen } from './pages/InactiveQRScreen';
import { MenuHomeScreen } from './pages/MenuHomeScreen';
import { DishDetailModal } from './pages/DishDetailModal';
import { EmptyCartScreen } from './pages/EmptyCartScreen';
import { CartScreen } from './pages/CartScreen';
import { CheckoutScreen } from './pages/CheckoutScreen';
import { LiveOrderTrackingScreen } from './pages/LiveOrderTrackingScreen';
import { PaymentScreen } from './pages/PaymentScreen';
import { RateMealScreen } from './pages/RateMealScreen';
import { ThankYouScreen } from './pages/ThankYouScreen';
import { TopDishesScreen } from './pages/TopDishesScreen';
import { AdminPortal } from './admin/AdminPortal';
import { BottomNav } from './components/BottomNav';
import type { NavTab } from './components/BottomNav';
import type { MenuItem } from './types';
import { getMenu, sendAssistanceAlert } from './services/api';

type AppView =
  | 'welcome'
  | 'inactive_qr'
  | 'menu'
  | 'dish_detail'
  | 'cart'
  | 'checkout'
  | 'payment'
  | 'order_tracking'
  | 'rate_meal'
  | 'thank_you'
  | 'rankings';

const MainCustomerFlow: React.FC = () => {
  // If /admin path is accessed, render the Staff & Kitchen Management Portal
  if (typeof window !== 'undefined' && window.location.pathname.startsWith('/admin')) {
    return <AdminPortal />;
  }

  // If a table_id URL param is present, QR scan detected — skip welcome screen
  const hasTableInUrl = !!new URLSearchParams(window.location.search).get('table_id');
  const [currentView, setCurrentView] = useState<AppView>(hasTableInUrl ? 'menu' : 'welcome');
  const [activeNavTab, setActiveNavTab] = useState<NavTab>('menu');
  const [menuItems, setMenuItems] = useState<MenuItem[]>([]);
  const [categories, setCategories] = useState<string[]>([]);
  const [isMenuLoading, setIsMenuLoading] = useState<boolean>(true);
  const [selectedDish, setSelectedDish] = useState<MenuItem | null>(null);
  const [selectedCategory, setSelectedCategory] = useState<string>('All');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [topDishesTimeRange, setTopDishesTimeRange] = useState<'week' | 'month' | 'all'>('week');
  const [previousView, setPreviousView] = useState<AppView>('menu');
  const [confirmedOrderId, setConfirmedOrderId] = useState<number | null>(() => {
    try {
      const cached = sessionStorage.getItem('smartdine_active_order');
      if (cached) {
        const parsed = JSON.parse(cached);
        return parsed?.id ?? null;
      }
    } catch {}
    return null;
  });
  const [confirmedOrderTotal, setConfirmedOrderTotal] = useState<number>(0);
  const [confirmedOrderSubtotal, setConfirmedOrderSubtotal] = useState<number>(0);
  const [selectedPaymentMethod, setSelectedPaymentMethod] = useState<string | null>(null);
  const [feedbackSummary, setFeedbackSummary] = useState<any>(null);
  const [selectedCuisineId, setSelectedCuisineId] = useState<number | undefined>(undefined);

  const { isValidTable, setTable, table } = useTable();
  const { items: cartItems } = useCart();
  const toast = useToast();

  const navigateToView = (view: AppView) => {
    setCurrentView(view);
    if (view === 'menu') {
      setActiveNavTab('menu');
    } else if (view === 'rankings') {
      setActiveNavTab('rankings');
    } else if (view === 'order_tracking') {
      setActiveNavTab('orders');
    }
  };

  // Load menu whenever the resolved table or cuisine filter changes
  useEffect(() => {
    if (!table) return;
    setIsMenuLoading(true);
    getMenu(table.id, selectedCuisineId)
      .then((res) => {
        setMenuItems(res.items);
        setCategories(res.categories);
        if (res.items.length > 0 && !selectedDish) {
          setSelectedDish(res.items[0]);
        }
      })
      .finally(() => {
        setIsMenuLoading(false);
      });
  }, [table?.id, selectedCuisineId]);

  const handleSelectDish = (dish: MenuItem) => {
    setSelectedDish(dish);
    setPreviousView(currentView);
    setCurrentView('dish_detail');
  };

  const handleNavTabChange = (tab: NavTab) => {
    setActiveNavTab(tab);
    if (tab === 'menu') setCurrentView('menu');
    else if (tab === 'rankings') setCurrentView('rankings');
    else if (tab === 'orders') setCurrentView('order_tracking');
    else if (tab === 'profile') {
      sendAssistanceAlert(table?.id || 1, table?.tableNumber || 'T1');
      toast.info(`Table ${table?.tableNumber || '01'} Concierge: Server ${table?.assignedServer || 'Hamza R.'} has been summoned to your seat.`);
    }
  };

  if (!isValidTable) {
    return (
      <InactiveQRScreen
        onRetry={() => window.location.reload()}
        onRequestHelp={() =>
          toast.info('Staff notified to assist at your physical table stand.')
        }
        onEnterManualTable={() => {
          const num = prompt('Enter your table number (e.g. 1, 2, ... 8):');
          if (num) {
            const parsed = parseInt(num.trim());
            if (!isNaN(parsed) && parsed > 0) {
              setTable({
                id: parsed,
                tableNumber: `T${parsed}`,
                seatingCapacity: 4,
                isActive: true,
                assignedServer: 'Hamza R.',
                areaName: `Mughal Alcove #T${parsed}`
              });
              setCurrentView('welcome');
            }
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
              toast.info('Assistance requested. Waitstaff is coming to your table.')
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
            selectedCategory={selectedCategory}
            onSelectCategory={setSelectedCategory}
            searchQuery={searchQuery}
            onSearchChange={setSearchQuery}
            onSelectDish={handleSelectDish}
            onOpenCart={() => setCurrentView('cart')}
            isLoading={isMenuLoading}
          />
        );

      case 'dish_detail':
        if (!selectedDish) return null;
        return (
          <DishDetailModal
            dish={selectedDish}
            onClose={() => setCurrentView(previousView || 'menu')}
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
            onBack={() => navigateToView('cart')}
            onOrderConfirmed={(id, total, orderSubtotal) => {
              setConfirmedOrderId(id);
              setConfirmedOrderTotal(total);
              setConfirmedOrderSubtotal(orderSubtotal);
              setSelectedPaymentMethod(null);
              navigateToView('order_tracking');
            }}
          />
        );

      case 'payment':
        return (
          <PaymentScreen
            orderId={confirmedOrderId || 1042}
            grandTotal={confirmedOrderTotal}
            subtotal={confirmedOrderSubtotal}
            onPaymentComplete={(method) => {
              setSelectedPaymentMethod(method);
              navigateToView('rate_meal');
            }}
          />
        );

      case 'order_tracking':
        return (
          <LiveOrderTrackingScreen
            orderId={confirmedOrderId}
            paymentMethod={selectedPaymentMethod}
            onPayBill={() => navigateToView('payment')}
            onGoToReview={() => navigateToView('rate_meal')}
            onBackToMenu={() => navigateToView('menu')}
          />
        );

      case 'rate_meal':
        return (
          <RateMealScreen
            orderId={confirmedOrderId || 1042}
            onReviewSubmitted={(data) => {
              setFeedbackSummary(data);
              setConfirmedOrderId(null);
              try {
                sessionStorage.removeItem('smartdine_active_order');
              } catch {}
              navigateToView('thank_you');
            }}
            onSkip={() => {
              setConfirmedOrderId(null);
              try {
                sessionStorage.removeItem('smartdine_active_order');
              } catch {}
              navigateToView('thank_you');
            }}
          />
        );

      case 'thank_you':
        return (
          <ThankYouScreen
            feedbackData={feedbackSummary}
            onBackToMenu={() => navigateToView('menu')}
            onViewTopDishes={() => navigateToView('rankings')}
          />
        );

      case 'rankings':
        return (
          <TopDishesScreen
            items={menuItems}
            timeRange={topDishesTimeRange}
            onTimeRangeChange={setTopDishesTimeRange}
            onSelectDish={handleSelectDish}
            onOpenCart={() => navigateToView('cart')}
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
    <ToastProvider>
      <TableProvider>
        <CartProvider>
          <MainCustomerFlow />
        </CartProvider>
      </TableProvider>
    </ToastProvider>
  );
};

export default App;
