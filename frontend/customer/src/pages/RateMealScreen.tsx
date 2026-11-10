import React, { useState, useEffect } from 'react';
import { Star, Send } from 'lucide-react';
import { Header } from '../components/Header';
import { useToast } from '../context/ToastContext';
import { submitReview, getOrder } from '../services/api';

interface RateMealScreenProps {
  orderId: number;
  onReviewSubmitted: (feedbackData: any) => void;
  onSkip: () => void;
}

interface DishFeedback {
  itemId: number;
  name: string;
  badge: string;
  imageUrl: string;
  rating: number;
  selectedTags: string[];
  comment: string;
  availableTags: string[];
}

function getAvailableTagsForDish(name: string): string[] {
  const n = name.toLowerCase();
  if (n.includes('margarita') || n.includes('juice') || n.includes('soda') || n.includes('water') || n.includes('coffee') || n.includes('drink')) {
    return ['Refreshing', 'Chilled', 'Balanced Sweetness', 'Great Taste'];
  }
  if (n.includes('brownie') || n.includes('kheer') || n.includes('jamun') || n.includes('ice cream')) {
    return ['Rich & Sweet', 'Freshly Prepared', 'Perfect Texture', 'Delicious'];
  }
  if (n.includes('naan') || n.includes('roti') || n.includes('bread')) {
    return ['Crispy', 'Buttery', 'Freshly Baked', 'Warm & Soft'];
  }
  if (n.includes('burger') || n.includes('fries') || n.includes('nugget') || n.includes('sandwich')) {
    return ['Crispy', 'Juicy', 'Well Seasoned', 'Great Value'];
  }
  return ['Flavourful', 'Perfect Spice', 'Tender Meat', 'Freshly Prepared'];
}

export const RateMealScreen: React.FC<RateMealScreenProps> = ({
  orderId,
  onReviewSubmitted,
  onSkip,
}) => {
  const toast = useToast();
  const [dishFeedbacks, setDishFeedbacks] = useState<DishFeedback[]>([]);
  const [, setLoading] = useState<boolean>(true);

  useEffect(() => {
    let isMounted = true;
    getOrder(orderId)
      .then((order) => {
        if (!isMounted) return;
        if (order && order.items && order.items.length > 0) {
          const feedbacks: DishFeedback[] = order.items.map((item) => {
            const slug = item.name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
            return {
              itemId: item.itemId,
              name: item.name,
              badge: 'Ordered Dish',
              imageUrl: `/menu_items/${slug}.jpg`,
              rating: 5,
              selectedTags: [],
              comment: '',
              availableTags: getAvailableTagsForDish(item.name),
            };
          });
          setDishFeedbacks(feedbacks);
        } else {
          setDishFeedbacks([]);
        }
      })
      .catch((err) => {
        console.error('Error fetching order dishes for review:', err);
      })
      .finally(() => {
        if (isMounted) setLoading(false);
      });

    return () => {
      isMounted = false;
    };
  }, [orderId]);

  const [serviceRating, setServiceRating] = useState<number>(5);
  const [selectedTip, setSelectedTip] = useState<number | 'custom'>(200); // PKR 200 default
  const [customTip, setCustomTip] = useState<string>('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleRatingChange = (idx: number, rating: number) => {
    const updated = [...dishFeedbacks];
    updated[idx].rating = rating;
    setDishFeedbacks(updated);
  };

  const handleTagToggle = (idx: number, tag: string) => {
    const updated = [...dishFeedbacks];
    const tags = updated[idx].selectedTags;
    if (tags.includes(tag)) {
      updated[idx].selectedTags = tags.filter((t) => t !== tag);
    } else {
      updated[idx].selectedTags = [...tags, tag];
    }
    setDishFeedbacks(updated);
  };

  const handleCommentChange = (idx: number, comment: string) => {
    const updated = [...dishFeedbacks];
    updated[idx].comment = comment;
    setDishFeedbacks(updated);
  };

  const handleSubmit = async () => {
    setIsSubmitting(true);
    const tipValue = selectedTip === 'custom' ? parseFloat(customTip) || 0 : selectedTip;
    try {
      await submitReview(orderId, {
        orderId,
        dishReviews: dishFeedbacks.map((df) => ({
          itemId: df.itemId,
          rating: df.rating,
          selectedImpressions: df.selectedTags,
          comment: df.comment,
        })),
        serviceRating,
        tipAmount: tipValue,
      });

      onReviewSubmitted({
        orderId,
        dishes: dishFeedbacks,
        tipAmount: tipValue,
      });
    } catch (e) {
      toast.error('Error submitting reviews. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#FFFDF6] pb-32">
      <Header title="SmartDine" subtitle="Experience Review" showBack onBack={onSkip} />

      <main className="max-w-md mx-auto px-4 pt-3">
        {/* Title Header */}
        <div className="text-left">
          <div className="flex items-center gap-1.5 text-xs font-bold text-secondary-800">
            <span className="w-2 h-2 rounded-full bg-secondary" />
            <span>TABLE 07 EXPERIENCE</span>
          </div>
          <h1 className="text-2xl font-black font-heading text-primary mt-1">
            Rate Your Dining Experience
          </h1>
          <p className="text-xs text-tertiary/70 mt-1 leading-relaxed">
            Your feedback directly rewards our kitchen artisans and helps fellow diners curate their visit!
          </p>
        </div>

        {/* Order Badge */}
        <div className="mt-4 p-3 rounded-card-sm bg-white border border-surface-border flex items-center justify-between text-xs">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-full bg-primary text-white flex items-center justify-center font-bold">
              🧾
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <span className="font-bold text-tertiary">Order #{orderId}</span>
                <span className="px-1.5 py-0.2 bg-emerald-100 text-emerald-800 text-[10px] font-bold rounded">
                  Completed
                </span>
              </div>
              <div className="text-[11px] text-tertiary/60">Served with care by Hamza R.</div>
            </div>
          </div>
          <span className="text-[11px] text-tertiary/50">14:32</span>
        </div>

        {/* Dish Reviews List */}
        <div className="mt-6 space-y-4">
          <div className="flex items-center justify-between text-xs font-bold text-tertiary">
            <span>Dishes from your Table</span>
            <span className="text-tertiary/50 font-normal">{dishFeedbacks.length} items to review</span>
          </div>

          {dishFeedbacks.map((df, idx) => (
            <div
              key={df.itemId}
              className="p-4 rounded-card-sm bg-white border border-surface-border shadow-soft"
            >
              <div className="flex items-center gap-3">
                <div className="w-14 h-14 rounded-xl overflow-hidden bg-surface-muted flex-shrink-0">
                  <img
                    src={df.imageUrl}
                    alt={df.name}
                    className="w-full h-full object-cover"
                    onError={(e) => {
                      (e.target as HTMLImageElement).src = '/branding/logo.png';
                    }}
                  />
                </div>
                <div>
                  <span className="text-[10px] font-bold text-secondary-800 uppercase block">
                    {df.badge}
                  </span>
                  <h3 className="text-sm font-bold font-heading text-tertiary">{df.name}</h3>
                  <div className="text-[11px] text-tertiary/50">Ordered dish from your meal</div>
                </div>
              </div>

              {/* Star Rating */}
              <div className="mt-3.5 flex items-center justify-between pt-2 border-t border-surface-border/50">
                <span className="text-xs font-bold text-tertiary">Your Rating</span>
                <div className="flex gap-1.5">
                  {[1, 2, 3, 4, 5].map((star) => (
                    <button
                      key={star}
                      onClick={() => handleRatingChange(idx, star)}
                      className="p-1 active:scale-125 transition-transform"
                    >
                      <Star
                        className={`w-5 h-5 ${
                          star <= df.rating
                            ? 'fill-secondary text-secondary'
                            : 'text-surface-border'
                        }`}
                      />
                    </button>
                  ))}
                </div>
              </div>

              {/* Quick Impressions Chips */}
              <div className="mt-3">
                <span className="text-[10px] font-bold text-tertiary/50 uppercase tracking-wider block mb-1.5">
                  QUICK IMPRESSIONS
                </span>
                <div className="flex flex-wrap gap-1.5">
                  {df.availableTags.map((tag) => {
                    const isSelected = df.selectedTags.includes(tag);
                    return (
                      <button
                        key={tag}
                        onClick={() => handleTagToggle(idx, tag)}
                        className={`px-3 py-1 rounded-full text-xs font-semibold transition-all ${
                          isSelected
                            ? 'bg-tertiary text-white shadow-xs'
                            : 'bg-surface-muted text-tertiary/70 hover:bg-surface-border'
                        }`}
                      >
                        {tag}
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Text Feedback */}
              <div className="mt-3">
                <span className="text-[10px] font-bold text-tertiary/50 uppercase tracking-wider block mb-1">
                  TELL US WHAT YOU THOUGHT
                </span>
                <textarea
                  value={df.comment}
                  onChange={(e) => handleCommentChange(idx, e.target.value)}
                  placeholder="Share your thoughts on the texture & flavor..."
                  rows={2}
                  className="w-full p-2.5 rounded-xl bg-surface-muted border border-surface-border text-xs text-tertiary focus:outline-none focus:border-primary"
                />
              </div>
            </div>
          ))}
        </div>

        {/* Table & Service Care (Ambiance) */}
        <div className="mt-6 p-4 rounded-card-sm bg-tertiary text-white shadow-soft">
          <div className="flex items-center gap-3 mb-3">
            <div className="w-10 h-10 rounded-full bg-secondary text-primary-950 flex items-center justify-center text-lg font-bold">
              😊
            </div>
            <div>
              <h3 className="text-sm font-bold font-heading">Table & Service Care</h3>
              <p className="text-[11px] text-white/70">
                Table 07 Ambiance & Server Hamza R.
              </p>
            </div>
          </div>

          <div className="flex justify-center gap-3 py-2">
            {[1, 2, 3, 4, 5].map((star) => (
              <button
                key={star}
                onClick={() => setServiceRating(star)}
                className="p-1 active:scale-125 transition-transform"
              >
                <Star
                  className={`w-6 h-6 ${
                    star <= serviceRating
                      ? 'fill-secondary text-secondary'
                      : 'text-white/30'
                  }`}
                />
              </button>
            ))}
          </div>

          <div className="flex justify-between text-[11px] text-white/60 text-center pt-2 border-t border-white/10">
            <span>Promptness</span>
            <span>•</span>
            <span>Attentive Care</span>
            <span>•</span>
            <span>Atmosphere</span>
          </div>
        </div>

        {/* Reward Server with Tip (PKR Currency adjusted) */}
        <div className="mt-4 p-4 rounded-card-sm bg-white border border-surface-border shadow-soft">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="text-xl">🤝</span>
              <div>
                <h4 className="text-xs font-bold text-tertiary">
                  Reward Hamza with a Tip?
                </h4>
                <p className="text-[11px] text-tertiary/60">
                  100% goes directly to your server
                </p>
              </div>
            </div>

            <div className="flex items-center gap-1.5">
              {[100, 200, 500].map((amount) => (
                <button
                  key={amount}
                  onClick={() => setSelectedTip(amount)}
                  className={`px-3 py-1.5 rounded-full text-xs font-bold transition-all ${
                    selectedTip === amount
                      ? 'bg-primary text-white shadow-sm'
                      : 'bg-surface-muted text-tertiary hover:bg-surface-border'
                  }`}
                >
                  PKR {amount}
                </button>
              ))}
              <button
                onClick={() => setSelectedTip('custom')}
                className={`px-3 py-1.5 rounded-full text-xs font-bold transition-all ${
                  selectedTip === 'custom'
                    ? 'bg-primary text-white shadow-sm'
                    : 'bg-surface-muted text-tertiary'
                }`}
              >
                Custom
              </button>
            </div>
          </div>

          {selectedTip === 'custom' && (
            <div className="mt-3 flex items-center gap-2">
              <span className="text-xs font-bold text-tertiary">PKR</span>
              <input
                type="number"
                value={customTip}
                onChange={(e) => setCustomTip(e.target.value)}
                placeholder="Enter tip amount"
                className="w-full px-3 py-1.5 rounded-lg border border-surface-border text-xs focus:outline-none focus:border-primary"
              />
            </div>
          )}
        </div>
      </main>

      {/* Sticky Bottom Submit & Skip CTAs */}
      <footer className="fixed bottom-0 inset-x-0 z-40 bg-white border-t border-surface-border p-3 shadow-elevated">
        <div className="max-w-md mx-auto space-y-2">
          <button
            onClick={handleSubmit}
            disabled={isSubmitting}
            className="w-full py-4 rounded-full bg-primary hover:bg-primary-600 disabled:opacity-50 text-white font-bold text-sm flex items-center justify-center gap-2 shadow-elevated active:scale-[0.98] transition-all min-h-touch"
          >
            <span>Submit Reviews</span>
            <Send className="w-4 h-4 text-secondary" />
          </button>

          <button
            onClick={onSkip}
            className="w-full py-2.5 rounded-full bg-surface-muted text-tertiary text-xs font-bold hover:bg-surface-border transition-colors"
          >
            Skip for now
          </button>
        </div>
      </footer>
    </div>
  );
};
