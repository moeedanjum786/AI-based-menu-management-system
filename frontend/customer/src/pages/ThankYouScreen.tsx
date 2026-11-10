import React from 'react';
import { Star, CheckCircle2, Download, Award } from 'lucide-react';
import { Header } from '../components/Header';
import { useToast } from '../context/ToastContext';
import { formatPKR } from '../utils/formatters';

interface ThankYouScreenProps {
  feedbackData?: any;
  onBackToMenu: () => void;
  onViewTopDishes: () => void;
}

export const ThankYouScreen: React.FC<ThankYouScreenProps> = ({
  feedbackData,
  onBackToMenu,
  onViewTopDishes,
}) => {
  const toast = useToast();
  const reviews = feedbackData?.dishes || [
    {
      name: 'Chicken Karahi',
      rating: 5.0,
      tags: 'Flavourful & Tender Meat',
      imageUrl: '/menu_items/chicken-karahi.jpg',
    },
    {
      name: 'Garlic Naan',
      rating: 5.0,
      tags: 'Freshly Baked & Buttery',
      imageUrl: '/menu_items/garlic-naan.jpg',
    },
    {
      name: 'Mint Margarita',
      rating: 4.0,
      tags: 'Refreshing & Chilled',
      imageUrl: '/menu_items/mint-margarita.jpg',
    },
  ];

  return (
    <div className="min-h-screen bg-[#FFFDF6] pb-12">
      <Header title="SmartDine" subtitle="Session Complete" />

      <main className="max-w-md mx-auto px-4 pt-4">
        {/* Confirmed Experience Icon */}
        <div className="flex flex-col items-center text-center">
          <div className="relative w-24 h-24 rounded-full bg-primary flex items-center justify-center text-3xl shadow-elevated">
            🛎️
            <div className="absolute -bottom-1 -right-1 w-8 h-8 rounded-full bg-secondary text-primary-950 flex items-center justify-center border-2 border-white shadow-md">
              <CheckCircle2 className="w-5 h-5" />
            </div>
          </div>

          <div className="mt-4 px-3 py-1 rounded-full bg-emerald-100 text-xs font-bold text-emerald-900 border border-emerald-300">
            ✓ EXPERIENCE CONFIRMED
          </div>

          <h1 className="text-2xl font-black font-heading text-primary mt-3">
            Thanks for your feedback!
          </h1>

          <p className="mt-1 text-xs text-tertiary/70 max-w-xs leading-relaxed">
            Your reviews have been verified and added to The Royal Mughal Court culinary rankings.
          </p>
        </div>

        {/* Gourmet Rewards Loyalty Card */}
        <div className="mt-6 p-4 rounded-card-sm bg-gradient-to-r from-secondary-400 via-secondary-500 to-secondary-600 text-primary-950 shadow-soft flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-white/30 backdrop-blur-sm flex items-center justify-center">
              <Award className="w-6 h-6 text-primary-950" />
            </div>
            <div>
              <span className="text-[10px] font-black uppercase tracking-wider block">
                GOURMET REWARDS
              </span>
              <span className="text-sm font-black font-heading">
                +150 Points Credited
              </span>
            </div>
          </div>

          <div className="px-3 py-1 rounded-full bg-primary-950 text-white text-xs font-bold shadow-xs">
            Tier Silver
          </div>
        </div>

        {/* Verified Feedback Summary Card */}
        <div className="mt-6 p-4 rounded-card-sm bg-white border border-surface-border shadow-soft">
          <div className="flex items-center justify-between mb-3 text-xs">
            <span className="font-bold text-tertiary flex items-center gap-1.5">
              <span>🧾</span>
              <span>Verified Feedback</span>
            </span>
            <span className="text-tertiary/60 font-semibold">
              Order #{feedbackData?.orderId || '1042'}
            </span>
          </div>

          <div className="space-y-3">
            {reviews.map((r: any, idx: number) => (
              <div
                key={idx}
                className="flex items-center justify-between pb-3 border-b border-surface-border/50 last:border-0 last:pb-0"
              >
                <div className="flex items-center gap-3">
                  <div className="w-11 h-11 rounded-lg overflow-hidden bg-surface-muted flex-shrink-0">
                    <img
                      src={r.imageUrl || '/menu_items/chicken-karahi.jpg'}
                      alt={r.name}
                      className="w-full h-full object-cover"
                      onError={(e) => {
                        (e.target as HTMLImageElement).src = '/branding/logo.png';
                      }}
                    />
                  </div>
                  <div>
                    <h4 className="text-xs font-bold text-tertiary">{r.name}</h4>
                    <div className="flex items-center gap-1 my-0.5">
                      {[...Array(5)].map((_, i) => (
                        <Star
                          key={i}
                          className={`w-2.5 h-2.5 ${
                            i < Math.floor(r.rating || 5)
                              ? 'fill-secondary text-secondary'
                              : 'text-surface-border'
                          }`}
                        />
                      ))}
                    </div>
                    <span className="text-[10px] text-tertiary/60 italic">
                      "{r.selectedTags?.join(', ') || r.tags || 'Delicious'}"
                    </span>
                  </div>
                </div>

                <div className="w-8 h-8 rounded-full bg-surface-muted flex items-center justify-center font-bold text-xs text-primary font-heading">
                  {(r.rating || 5).toFixed(1)}
                </div>
              </div>
            ))}
          </div>

          {/* Server Tip Note */}
          <div className="mt-4 p-2.5 rounded-lg bg-surface-muted flex items-center gap-2 text-xs text-tertiary">
            <span className="text-base">😊</span>
            <div>
              <span className="font-bold block">Session concluded with pride</span>
              <span className="text-[11px] text-tertiary/60">
                Server Hamza R. was tipped {formatPKR(feedbackData?.tipAmount || 200)} & graciously notified.
              </span>
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="mt-6 space-y-3">
          <button
            onClick={onBackToMenu}
            className="w-full py-4 rounded-full bg-primary hover:bg-primary-600 text-white font-bold text-sm flex items-center justify-center gap-2 shadow-elevated active:scale-[0.98] transition-all min-h-touch"
          >
            <span>Back to Menu</span>
          </button>

          <button
            onClick={onViewTopDishes}
            className="w-full py-3.5 rounded-full bg-secondary hover:bg-secondary-400 text-primary-950 font-black text-sm flex items-center justify-center gap-2 shadow-sm active:scale-[0.98] transition-all min-h-touch"
          >
            <Star className="w-4 h-4 fill-primary-950" />
            <span>See Top Rated Dishes</span>
          </button>

          <button
            onClick={() => toast.info('Downloading official digital e-receipt invoice...')}
            className="w-full flex items-center justify-center gap-1.5 text-xs font-bold text-tertiary/70 hover:text-primary py-2 underline"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Download Invoice / E-Receipt (Order #{feedbackData?.orderId || '1042'})</span>
          </button>
        </div>

        <p className="text-center text-[10px] text-tertiary/40 mt-6">
          SmartDine contactless hospitality · Thank you for dining with us
        </p>
      </main>
    </div>
  );
};
