import type { Restaurant, Table, MenuItem } from '../types';

export const mockRestaurant: Restaurant = {
  id: 1,
  name: "The Royal Mughal Court",
  tagline: "SMARTDINE · Dine Digital",
  logoUrl: "/branding/logo.png",
  taxRate: 0.16, // 16% GST
  serviceChargeRate: 0.05, // 5% Service Charge
};

export const mockTable: Table = {
  id: 7,
  tableNumber: "07",
  seatingCapacity: 2,
  isActive: true,
  assignedServer: "Hamza R.",
  areaName: "Mughal Alcove #07",
};

export const mockMenuItems: MenuItem[] = [
  {
    id: 1,
    name: "Chicken Karahi",
    description: "Authentic wok-cooked tender chicken in ginger and tomato gravy.",
    category: "Desi",
    price: 1200,
    available: true,
    imageUrl: "/menu_items/chicken-karahi.jpg",
    avgRating: 4.7,
    reviewCount: 120,
    positiveShare: 88,
    cuisineName: "Desi",
    isTopPick: true,
    badgeLabel: "HOUSE SPECIAL",
    prepTime: "20-25 mins",
    serves: "Serves 2",
    spiceLevel: "Medium Spice",
    dietaryTags: ["100% Halal Certified", "Gluten-friendly Option"],
    heritageRecipeNote: "Our signature heritage karahi prepared in pure butter with fresh vine tomatoes, aromatic freshly ground spices, roasted cumin, and hand-crushed black peppercorns. Served sizzling.",
    ratingBreakdown: {
      stars5: 78,
      stars4: 14,
      stars3: 5,
      stars2: 2,
      stars1: 1,
    },
    featuredReviews: [
      {
        id: "r1",
        author: "Zainab M.",
        roleDescription: "Verified Table 07",
        rating: 5,
        text: "Hands down the most flavorful karahi in Lahore. Tender chicken and perfect spice balance with hot garlic naan!",
        avatarInitials: "ZM"
      },
      {
        id: "r2",
        author: "Bilal K.",
        roleDescription: "Verified Diner",
        rating: 4,
        text: "Rich tomato gravy and fresh ginger kick. Generous portion for two.",
        avatarInitials: "BK"
      }
    ]
  },
  {
    id: 2,
    name: "Beef Burger",
    description: "Char-grilled prime beef patty with aged cheddar, caramelized onion, and artisanal brioche.",
    category: "Continental",
    price: 950,
    available: true,
    imageUrl: "/menu_items/beef-burger.jpg",
    avgRating: 4.5,
    reviewCount: 95,
    positiveShare: 84,
    cuisineName: "Continental",
    isChefChoice: true,
    badgeLabel: "CHEF CHOICE",
    prepTime: "15-20 mins",
    serves: "Serves 1",
    spiceLevel: "Mild",
    dietaryTags: ["100% Halal Certified"]
  },
  {
    id: 3,
    name: "Garlic Naan",
    description: "Clay-oven tandoori flatbread brushed with roasted garlic butter.",
    category: "Desi",
    price: 120,
    available: true,
    imageUrl: "/menu_items/garlic-naan.jpg",
    avgRating: 4.8,
    reviewCount: 210,
    positiveShare: 94,
    cuisineName: "Desi",
    badgeLabel: "TANDOOR FRESH",
    prepTime: "5-8 mins",
    serves: "1 Piece",
    dietaryTags: ["Vegetarian"]
  },
  {
    id: 4,
    name: "Mint Margarita",
    description: "Refreshing iced blend of fresh mountain mint, lime, and crushed ice.",
    category: "Beverages",
    price: 350,
    available: true,
    imageUrl: "/menu_items/mint-margarita.jpg",
    avgRating: 4.9,
    reviewCount: 88,
    positiveShare: 96,
    cuisineName: "Beverages",
    badgeLabel: "ARTISAN BEVERAGE",
    prepTime: "5 mins",
    serves: "1 Chilled Glass",
    dietaryTags: ["Vegetarian", "Vegan"]
  },
  {
    id: 5,
    name: "Alfredo Pasta",
    description: "Tagliatelle in creamy parmesan sauce with grilled herb chicken fillet.",
    category: "Continental",
    price: 1150,
    available: true,
    imageUrl: "/menu_items/alfredo-pasta.jpg",
    avgRating: 4.4,
    reviewCount: 18,
    positiveShare: 78,
    cuisineName: "Continental",
    badgeLabel: "CONTINENTAL CLASSIC",
    prepTime: "18-22 mins",
    serves: "Serves 1-2",
    dietaryTags: ["100% Halal Certified"]
  },
  {
    id: 6,
    name: "BBQ Platter",
    description: "Assortment of seekh kebabs, malai boti, and reshmi tikka with spiced mint chutney.",
    category: "BBQ",
    price: 2400,
    available: true,
    imageUrl: "/menu_items/bbq-platter.jpg",
    avgRating: 4.1,
    reviewCount: 75,
    positiveShare: 65,
    cuisineName: "BBQ",
    badgeLabel: "ROYAL CHARCOAL",
    prepTime: "25-30 mins",
    serves: "Serves 3-4",
    spiceLevel: "Medium Spice",
    dietaryTags: ["100% Halal Certified"]
  },
  {
    id: 7,
    name: "Mutton Shinwari Karahi",
    description: "Simmered slow in animal fat with black pepper and green chilies.",
    category: "Desi",
    price: 2100,
    available: false, // Sold Out
    imageUrl: "/menu_items/mutton-shinwari.jpg",
    avgRating: 4.8,
    reviewCount: 140,
    positiveShare: 92,
    cuisineName: "Desi",
    badgeLabel: "SOLD OUT",
    prepTime: "35 mins",
    serves: "Serves 2-3"
  }
];

export const mockCategories = ["All", "Desi", "BBQ", "Continental", "Beverages"];
