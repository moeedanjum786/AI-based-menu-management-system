import React from 'react';
import { ChefHat, BarChart3, Lock } from 'lucide-react';

interface AdminHubProps {
  onOpenKitchen: () => void;
  onOpenAnalytics: () => void;
  onSignOut: () => void;
}

export const AdminHub: React.FC<AdminHubProps> = ({
  onOpenKitchen,
  onOpenAnalytics,
  onSignOut,
}) => {
  return (
    <div className="min-h-screen bg-[#FFFDF6] px-4 py-6">
      <div className="max-w-4xl mx-auto">
        {/* Top Banner */}
        <header className="bg-primary text-white rounded-2xl px-5 py-3.5 flex flex-wrap items-center justify-between gap-3 shadow-soft">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-white flex items-center justify-center overflow-hidden">
              <img src="/branding/logo.png" alt="SmartDine" className="w-8 h-8 object-contain" />
            </div>
            <div>
              <h1 className="text-base font-black font-heading leading-tight">
                The Royal Mughal Court
              </h1>
              <p className="text-[10px] font-extrabold tracking-wider uppercase text-secondary">
                POWERED BY SMARTDINE
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            <span className="px-3 py-1.5 rounded-full bg-white/10 text-secondary text-xs font-bold flex items-center gap-1.5">
              <Lock className="w-3.5 h-3.5" />
              <span>Restricted Access</span>
            </span>
            <button
              onClick={onSignOut}
              className="px-4 py-1.5 rounded-full border border-white/40 text-white text-xs font-bold hover:bg-white/10 transition-colors"
            >
              Sign out
            </button>
          </div>
        </header>

        {/* Title */}
        <div className="text-center mt-10 mb-8">
          <h2 className="text-2xl sm:text-3xl font-black font-heading text-primary">
            Management Portal
          </h2>
          <p className="text-sm text-tertiary/70 mt-1">
            For owners and authorized restaurant managers.
          </p>
        </div>

        {/* 2-Card Hub */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-white rounded-2xl border border-surface-border shadow-soft p-6 flex flex-col justify-between">
            <div>
              <div className="w-12 h-12 rounded-xl bg-emerald-50 border border-emerald-100 flex items-center justify-center mb-4">
                <ChefHat className="w-6 h-6 text-primary" />
              </div>
              <h3 className="text-lg font-black font-heading text-primary">
                Kitchen Management System
              </h3>
              <p className="text-xs text-tertiary/70 mt-1.5 leading-relaxed">
                Manage incoming orders, confirm preparation, track SLA times, and flag delayed tickets.
              </p>
            </div>

            <button
              onClick={onOpenKitchen}
              className="mt-6 w-full py-3 rounded-full bg-primary hover:bg-primary-600 text-white text-sm font-bold transition-all active:scale-[0.99]"
            >
              Open Kitchen
            </button>
          </div>

          <div className="bg-white rounded-2xl border border-surface-border shadow-soft p-6 flex flex-col justify-between">
            <div>
              <div className="w-12 h-12 rounded-xl bg-amber-50 border border-amber-100 flex items-center justify-center mb-4">
                <BarChart3 className="w-6 h-6 text-primary" />
              </div>
              <h3 className="text-lg font-black font-heading text-primary">
                Analytics Dashboard
              </h3>
              <p className="text-xs text-tertiary/70 mt-1.5 leading-relaxed">
                Review sales, dish ratings, and customer feedback.
              </p>
            </div>

            <button
              onClick={onOpenAnalytics}
              className="mt-6 w-full py-3 rounded-full bg-primary hover:bg-primary-600 text-white text-sm font-bold transition-all active:scale-[0.99]"
            >
              Open Analytics
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
