import React from 'react';
import { ArrowLeft, User, Bell } from 'lucide-react';
import { useTable } from '../context/TableContext';

interface HeaderProps {
  title?: string;
  subtitle?: string;
  showBack?: boolean;
  onBack?: () => void;
  showTableBadge?: boolean;
  rightAction?: 'profile' | 'bell' | 'none';
}

export const Header: React.FC<HeaderProps> = ({
  title,
  subtitle,
  showBack = false,
  onBack,
  showTableBadge = true,
  rightAction = 'profile',
}) => {
  const { table, restaurant, triggerCallServer, callServerStatus } = useTable();

  // Highlight the Restaurant Name prominently as primary, and SmartDine clearly as platform
  const displayRestaurantName = title || restaurant?.name || "The Royal Mughal Court";
  const displayPlatformTag = subtitle || `Powered by ${restaurant?.platformName || 'SmartDine'} · Dine Digital`;

  return (
    <header className="sticky top-0 z-40 bg-[#FFFDF6]/95 backdrop-blur-md px-4 py-3 border-b border-[#F2EDE4]/80">
      <div className="max-w-md mx-auto flex items-center justify-between">
        <div className="flex items-center gap-3">
          {showBack && (
            <button
              onClick={onBack}
              aria-label="Go back"
              className="w-10 h-10 rounded-full bg-white border border-[#F2EDE4] flex items-center justify-center text-[#102820] shadow-sm active:scale-95 transition-transform"
            >
              <ArrowLeft className="w-5 h-5" />
            </button>
          )}

          <div>
            <h1 className="text-lg font-extrabold font-heading text-primary leading-tight tracking-tight">
              {displayRestaurantName}
            </h1>
            <div className="text-[10px] font-bold tracking-wider text-secondary uppercase flex items-center gap-1.5 mt-0.5">
              <span className="w-1.5 h-1.5 rounded-full bg-secondary inline-block"></span>
              <span>{displayPlatformTag}</span>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {showTableBadge && table && (
            <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-50 border border-emerald-200/60 text-xs font-semibold text-emerald-900 shadow-sm">
              <span className="w-2 h-2 rounded-full bg-secondary animate-pulse" />
              <span>Table {table.tableNumber}</span>
            </div>
          )}

          {rightAction === 'profile' && (
            <button
              onClick={triggerCallServer}
              title="Call Server"
              aria-label="Assistance"
              className="w-10 h-10 rounded-full bg-primary text-white flex items-center justify-center shadow-sm active:scale-95 transition-transform"
            >
              <User className="w-5 h-5" />
            </button>
          )}

          {rightAction === 'bell' && (
            <button
              onClick={triggerCallServer}
              title="Notifications"
              aria-label="Notifications"
              className="w-10 h-10 rounded-full bg-secondary text-primary-950 flex items-center justify-center shadow-sm active:scale-95 transition-transform"
            >
              <Bell className="w-5 h-5" />
            </button>
          )}
        </div>
      </div>

      {callServerStatus && (
        <div className="mt-2 text-center text-xs font-semibold text-primary bg-primary-50 py-1 rounded-full animate-bounce">
          {callServerStatus}
        </div>
      )}
    </header>
  );
};
