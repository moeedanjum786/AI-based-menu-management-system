import React from 'react';
import { ArrowLeft, BarChart3 } from 'lucide-react';

interface AnalyticsPlaceholderProps {
  onBackToHub: () => void;
}

export const AnalyticsPlaceholder: React.FC<AnalyticsPlaceholderProps> = ({ onBackToHub }) => {
  return (
    <div className="min-h-screen bg-[#FFFDF6] px-4 py-6">
      <div className="max-w-3xl mx-auto">
        <header className="bg-primary text-white rounded-2xl px-5 py-3.5 flex items-center gap-3 shadow-soft">
          <button
            onClick={onBackToHub}
            className="w-9 h-9 rounded-full bg-white/10 hover:bg-white/20 flex items-center justify-center"
            aria-label="Back to Portal"
          >
            <ArrowLeft className="w-4 h-4 text-white" />
          </button>
          <div>
            <h1 className="text-base font-black font-heading">Analytics Dashboard</h1>
            <p className="text-[10px] font-bold tracking-wider uppercase text-secondary">
              MODULE 7 · COMING SOON
            </p>
          </div>
        </header>

        <div className="mt-8 bg-white rounded-2xl border border-surface-border shadow-soft p-10 text-center space-y-3">
          <div className="w-14 h-14 rounded-2xl bg-amber-50 border border-amber-100 flex items-center justify-center mx-auto">
            <BarChart3 className="w-7 h-7 text-primary" />
          </div>
          <h2 className="text-lg font-black font-heading text-primary">
            Owner Analytics Dashboard
          </h2>
          <p className="text-xs text-tertiary/70 max-w-md mx-auto">
            Sales trends, dish ratings, and customer sentiment summaries will be implemented here in Module 7.
          </p>
        </div>
      </div>
    </div>
  );
};
