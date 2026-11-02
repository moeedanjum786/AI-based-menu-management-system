import React from 'react';
import { X, HelpCircle, QrCode, Bell, AlertTriangle } from 'lucide-react';

interface InactiveQRScreenProps {
  onRetry: () => void;
  onRequestHelp: () => void;
  onEnterManualTable: () => void;
}

export const InactiveQRScreen: React.FC<InactiveQRScreenProps> = ({
  onRetry,
  onRequestHelp,
  onEnterManualTable,
}) => {
  return (
    <div className="min-h-screen bg-[#FFFDF6] px-5 py-4 flex flex-col justify-between max-w-md mx-auto">
      {/* Top Bar */}
      <div className="flex items-center justify-between">
        <button
          onClick={onRetry}
          className="w-10 h-10 rounded-full bg-white border border-surface-border flex items-center justify-center text-tertiary shadow-sm"
        >
          <X className="w-5 h-5" />
        </button>

        <div className="text-center">
          <div className="text-[11px] font-bold text-secondary-700 uppercase tracking-wider">
            SMARTDINE CONCIERGE
          </div>
          <div className="text-xs font-semibold text-primary">The Royal Mughal Court</div>
        </div>

        <button
          onClick={onRequestHelp}
          className="w-10 h-10 rounded-full bg-white border border-surface-border flex items-center justify-center text-tertiary shadow-sm"
        >
          <HelpCircle className="w-5 h-5" />
        </button>
      </div>

      {/* Hero Illustration / Warning */}
      <div className="my-8 flex flex-col items-center text-center">
        <div className="w-48 h-48 rounded-full bg-secondary-50/70 border border-secondary-200/50 flex items-center justify-center relative p-6">
          <div className="w-28 h-28 bg-white rounded-2xl shadow-md border border-secondary-100 flex flex-col items-center justify-center p-3">
            <AlertTriangle className="w-10 h-10 text-secondary mb-1" />
            <div className="w-12 h-1.5 bg-gray-200 rounded-full mb-1"></div>
            <div className="w-8 h-1.5 bg-gray-200 rounded-full"></div>
          </div>
        </div>

        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-secondary-100 text-xs font-bold text-secondary-900 mt-6">
          <span className="w-2 h-2 rounded-full bg-secondary" />
          <span>QR Code Inactive</span>
        </div>

        <h2 className="text-2xl font-extrabold font-heading text-primary mt-4">
          This QR code isn't active
        </h2>

        <p className="mt-2 text-sm text-tertiary/70 max-w-xs leading-relaxed">
          Please ask a staff member for assistance or scan the table tag again. Each table has a unique, dedicated code.
        </p>

        {/* Troubleshooting Hints */}
        <div className="w-full mt-6 space-y-2 text-left">
          <div className="p-3.5 rounded-card-sm bg-white border border-surface-border flex items-start gap-3">
            <span className="text-lg">💡</span>
            <div>
              <div className="text-xs font-bold text-tertiary">Lighting & Reflections</div>
              <div className="text-[11px] text-tertiary/60">
                Check that table illumination is steady and glare is minimal.
              </div>
            </div>
          </div>

          <div className="p-3.5 rounded-card-sm bg-white border border-surface-border flex items-start gap-3">
            <span className="text-lg">🪑</span>
            <div>
              <div className="text-xs font-bold text-tertiary">Verify Physical Stand</div>
              <div className="text-[11px] text-tertiary/60">
                Ensure you are scanning the brass tag on your current table stand.
              </div>
            </div>
          </div>

          <div className="p-2.5 rounded-lg bg-surface-muted flex items-center justify-between text-xs font-mono text-tertiary/60">
            <span>Diagnostic Ref:</span>
            <span className="font-bold text-tertiary">#SD-702-EXP</span>
          </div>
        </div>
      </div>

      {/* Bottom Actions */}
      <div className="space-y-3 pb-6">
        <button
          onClick={onRetry}
          className="w-full py-4 rounded-full bg-primary text-white font-bold text-sm flex items-center justify-center gap-2 shadow-elevated active:scale-98 transition-all min-h-touch"
        >
          <QrCode className="w-4 h-4 text-secondary" />
          <span>Scan Table Again</span>
        </button>

        <button
          onClick={onRequestHelp}
          className="w-full py-4 rounded-full bg-surface-muted border border-surface-border text-tertiary font-bold text-sm flex items-center justify-center gap-2 active:scale-98 transition-all min-h-touch"
        >
          <Bell className="w-4 h-4 text-primary" />
          <span>Request Server Assistance</span>
        </button>

        <button
          onClick={onEnterManualTable}
          className="w-full text-center text-xs font-bold text-secondary-800 hover:text-secondary-900 pt-2"
        >
          Enter Table Number Manually →
        </button>
      </div>
    </div>
  );
};
