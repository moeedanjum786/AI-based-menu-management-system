export interface Restaurant {
  id: number;
  name: string;
  tagline?: string;
  platformName?: string; // e.g. "SmartDine"
  logoUrl?: string;
  taxRate: number; // e.g. 0.18 for 18% GST
  serviceChargeRate: number; // e.g. 0.05 for 5%
}

export interface Table {
  id: number;
  tableNumber: string;
  seatingCapacity: number;
  isActive: boolean;
  assignedServer: string;
  areaName?: string;
}

export interface MenuItem {
  id: number;
  name: string;
  description: string;
  category: string;
  cuisineId?: number;
  price: number;
  available: boolean;
  imageUrl: string;
  avgRating: number;
  reviewCount: number;
  positiveShare: number; // e.g. 88 (for 88%)
  positiveReviews?: number;
  negativeReviews?: number;
  cuisineName?: string;
  isTopPick?: boolean;
  isChefChoice?: boolean;
  isFeatured?: boolean;
  isBestSeller?: boolean;
  badgeLabel?: string; // e.g. "HOUSE SPECIAL", "TANDOOR FRESH"
  prepTime?: string; // e.g. "20-25 mins"
  serves?: string; // e.g. "Serves 2"
  spiceLevel?: 'Mild' | 'Medium Spice' | 'Hot' | 'Extra Hot';
  dietaryTags?: string[]; // e.g. ["100% Halal Certified", "Gluten-friendly Option"]
  heritageRecipeNote?: string;
  ratingBreakdown?: {
    stars5: number;
    stars4: number;
    stars3: number;
    stars2: number;
    stars1: number;
  };
  featuredReviews?: ReviewItem[];
}

export interface ReviewItem {
  id: string;
  author: string;
  roleDescription: string; // e.g. "Verified Table 07"
  rating: number;
  text: string;
  avatarInitials: string;
}

export interface CartItem {
  item: MenuItem;
  quantity: number;
  notes?: string;
  portionSelection?: string;
}

export type OrderStatus = 'received' | 'in_preparation' | 'ready' | 'completed' | 'cancelled';

export interface OrderItem {
  orderItemId: number;
  itemId: number;
  name: string;
  priceSnapshot: number;
  quantity: number;
  subtotal: number;
  portionNotes?: string;
}

export interface Order {
  id: number;
  orderNumber: string; // e.g. "#1042"
  tableId: number;
  tableNumber: string;
  status: OrderStatus;
  statusText: string;
  estimatedMinutesRange: string; // e.g. "8-12 mins"
  placedAgoText: string; // e.g. "Placed 12 min ago (19:42)"
  serverName: string;
  chefName?: string;
  chefNote?: string;
  items: OrderItem[];
  customerBudget?: number;
  budgetExceeded: boolean;
  customerAcceptedOverbudget: boolean;
  subtotal: number;
  taxAmount: number;
  serviceCharge: number;
  grandTotal: number;
  specialInstructions?: string;
  paymentStatus?: 'unpaid' | 'paid' | 'pending' | 'completed';
  paymentMethod?: 'paypal' | 'cash' | 'card' | string;
  createdAt: string;
}

export interface DishReviewInput {
  itemId: number;
  rating: number;
  selectedImpressions: string[];
  comment: string;
}

export interface ReviewSubmissionPayload {
  orderId: number;
  dishReviews: DishReviewInput[];
  serviceRating: number;
  tipAmount: number; // in PKR
}
