import React, { useState } from 'react';
import { AdminLogin } from './AdminLogin';
import { AdminHub } from './AdminHub';
import { KitchenDashboard } from './KitchenDashboard';
import { AnalyticsPlaceholder } from './AnalyticsPlaceholder';

type AdminView = 'hub' | 'kitchen' | 'analytics';

export const AdminPortal: React.FC = () => {
  const [adminUser, setAdminUser] = useState<string | null>(() => {
    try {
      return sessionStorage.getItem('smartdine_admin_user');
    } catch {
      return null;
    }
  });
  const [view, setView] = useState<AdminView>('hub');

  if (!adminUser) {
    return <AdminLogin onLoginSuccess={(u) => setAdminUser(u)} />;
  }

  const handleSignOut = () => {
    try {
      sessionStorage.removeItem('smartdine_admin_user');
    } catch {}
    setAdminUser(null);
    setView('hub');
  };

  if (view === 'kitchen') {
    return <KitchenDashboard onBackToHub={() => setView('hub')} />;
  }

  if (view === 'analytics') {
    return <AnalyticsPlaceholder onBackToHub={() => setView('hub')} />;
  }

  return (
    <AdminHub
      onOpenKitchen={() => setView('kitchen')}
      onOpenAnalytics={() => setView('analytics')}
      onSignOut={handleSignOut}
    />
  );
};
