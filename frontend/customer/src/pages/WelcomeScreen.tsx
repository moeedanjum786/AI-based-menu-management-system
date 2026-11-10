import React, { useState, useEffect } from 'react';
import { ShieldCheck, UtensilsCrossed } from 'lucide-react';
import { useTable } from '../context/TableContext';
import { getTables, getCuisines } from '../services/api';

interface WelcomeScreenProps {
  onProceed: () => void;
  onInvalidCode: () => void;
  selectedCuisineId?: number;
  onSelectCuisine?: (id: number | undefined) => void;
}

export const WelcomeScreen: React.FC<WelcomeScreenProps> = ({
  onProceed,
  onInvalidCode,
  selectedCuisineId,
  onSelectCuisine,
}) => {
  const { table, setTable, restaurant, triggerCallServer } = useTable();
  const [availableTables, setAvailableTables] = useState<any[]>([]);
  const [cuisines, setCuisines] = useState<any[]>([]);
  const [showTableModal, setShowTableModal] = useState(false);

  useEffect(() => {
    getTables().then(setAvailableTables);
    getCuisines().then(setCuisines);
  }, []);

  return (
    <div className="min-h-screen bg-[#FFFDF6] pb-10">
      <div className="max-w-md mx-auto px-5 pt-4">
        {/* Hero Banner with Restaurant Identity & Platform attribution */}
        <div className="relative rounded-card-lg bg-primary border border-surface-border shadow-soft p-5 text-white overflow-hidden flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-14 h-14 rounded-xl bg-white p-2 shadow-sm flex items-center justify-center flex-shrink-0">
              <img
                src={restaurant?.logoUrl || "/branding/logo.png"}
                alt="Restaurant Logo"
                className="max-h-full max-w-full object-contain"
                onError={(e) => {
                  (e.target as HTMLImageElement).src = '/branding/qr-cloche.png';
                }}
              />
            </div>
            <div>
              <h2 className="text-base font-extrabold font-heading text-white leading-tight">
                {restaurant?.name || "The Royal Mughal Court"}
              </h2>
              <div className="flex items-center gap-1.5 mt-0.5">
                <span className="w-1.5 h-1.5 rounded-full bg-secondary"></span>
                <p className="text-[10px] font-bold text-secondary uppercase tracking-wider">
                  Powered by {restaurant?.platformName || "SmartDine"}
                </p>
              </div>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <div className="px-2.5 py-1 rounded-full bg-primary-800 text-xs font-bold text-white border border-primary-700 flex items-center gap-1">
              <span>👤</span>
              <span>{table?.seatingCapacity || 4}</span>
            </div>
            <button
              onClick={() => setShowTableModal(true)}
              className="px-3 py-1 rounded-full bg-secondary text-primary-950 text-xs font-extrabold shadow-sm hover:bg-secondary-400 active:scale-95 transition-all"
            >
              {table?.tableNumber?.startsWith('T') ? table.tableNumber : `T${table?.tableNumber || '1'}`}
            </button>
          </div>
        </div>

        {/* Headings */}
        <div className="mt-6 text-center">
          <h2 className="text-2xl font-black font-heading text-primary tracking-tight">
            What would you like today?
          </h2>
          <p className="mt-1 text-xs text-tertiary/70 leading-relaxed max-w-xs mx-auto">
            Enter your preferences and we'll create the perfect menu for you
          </p>
        </div>

        {/* Cuisine Preference Selector Card (Streamlit Screen 1 Match) */}
        <div className="mt-5 p-4 rounded-card-sm bg-white border border-surface-border shadow-soft">
          <div className="flex items-center gap-2 mb-2 text-sm font-bold text-tertiary font-heading">
            <UtensilsCrossed className="w-4 h-4 text-primary" />
            <span>Cuisine Preference</span>
          </div>

          <select
            value={selectedCuisineId ?? ''}
            onChange={(e) => {
              const val = e.target.value ? parseInt(e.target.value) : undefined;
              onSelectCuisine?.(val);
            }}
            className="w-full px-3.5 py-2.5 rounded-xl bg-surface-muted border border-surface-border text-sm font-semibold text-tertiary focus:outline-none focus:border-primary shadow-xs"
          >
            <option value="">All Cuisines</option>
            {cuisines.map((c) => (
              <option key={c.cuisine_id} value={c.cuisine_id}>
                {c.cuisine_name}
              </option>
            ))}
          </select>

          <p className="text-[11px] text-tertiary/50 mt-2">
            Choose a category or explore everything we offer
          </p>
        </div>

        {/* Primary CTA: Browse Menu */}
        <div className="mt-5">
          <button
            onClick={onProceed}
            className="w-full py-3.5 rounded-full bg-primary hover:bg-primary-600 text-white font-bold text-sm flex items-center justify-center gap-2 shadow-elevated active:scale-[0.98] transition-all min-h-touch"
          >
            <span>→ Browse Menu</span>
          </button>
          <p className="text-center text-[11px] text-tertiary/50 mt-2 flex items-center justify-center gap-1">
            <ShieldCheck className="w-3.5 h-3.5 text-secondary" />
            All prices listed in PKR · Real-time budget monitoring included
          </p>
        </div>

        {/* Need assistance bar */}
        <div className="mt-4 p-3 rounded-card-sm bg-surface-muted border border-surface-border flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-lg">🛎️</span>
            <div>
              <div className="text-xs font-bold text-tertiary">Need assistance?</div>
              <div className="text-[10px] text-tertiary/60">Tap to summon staff to your table</div>
            </div>
          </div>
          <button
            onClick={triggerCallServer}
            className="px-3.5 py-1.5 rounded-full bg-white border border-surface-border text-xs font-bold text-primary shadow-sm active:scale-95 transition-all"
          >
            Call Server
          </button>
        </div>

        <div className="text-center mt-5">
          <button
            onClick={onInvalidCode}
            className="text-xs text-tertiary/50 hover:text-secondary underline"
          >
            Test Inactive QR Code State
          </button>
        </div>
      </div>

      {/* Table Selector Modal (when tapping table pill or active tables) */}
      {showTableModal && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4 animate-fade-in">
          <div className="bg-white rounded-card-lg max-w-sm w-full p-5 shadow-elevated">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-base font-bold font-heading text-tertiary">
                Select Your Table
              </h3>
              <button
                onClick={() => setShowTableModal(false)}
                className="w-8 h-8 rounded-full bg-surface-muted flex items-center justify-center text-tertiary font-bold"
              >
                ✕
              </button>
            </div>

            <p className="text-xs text-tertiary/60 mb-3">
              Choose an active dining table or scan the physical QR stand:
            </p>

            <div className="grid grid-cols-2 gap-2 max-h-64 overflow-y-auto pr-1">
              {availableTables.map((t) => (
                <button
                  key={t.id}
                  onClick={() => {
                    setTable({
                      id: t.id,
                      tableNumber: t.tableNumber,
                      seatingCapacity: t.seatingCapacity,
                      isActive: t.isActive ?? true,
                      assignedServer: t.assignedServer || 'Hamza R.',
                      areaName: t.areaName || `Mughal Alcove #${t.tableNumber}`,
                    });
                    setShowTableModal(false);
                  }}
                  className={`p-3 rounded-xl border text-left transition-all ${
                    table?.id === t.id
                      ? 'border-primary bg-primary-50/50 shadow-xs'
                      : 'border-surface-border hover:border-primary/40 bg-surface-muted/30'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-extrabold text-sm text-primary">
                      {t.tableNumber}
                    </span>
                    <span className="text-[10px] text-tertiary/60 font-semibold">
                      👤 {t.seatingCapacity}
                    </span>
                  </div>
                  <div className="text-[11px] text-tertiary/50 mt-1">
                    {t.areaName || "Indoor Hall"}
                  </div>
                </button>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
