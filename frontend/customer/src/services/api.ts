import type { Restaurant, Table, MenuItem, Order, ReviewSubmissionPayload } from '../types';
import { mockRestaurant, mockTable, mockMenuItems, mockCategories } from './mockData';

const USE_MOCK = import.meta.env.VITE_USE_MOCK_API === 'true'; // false by default for live API
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8001/api';

export async function getTables(): Promise<any[]> {
  try {
    const res = await fetch(`${API_BASE_URL}/tables`);
    if (res.ok) return res.json();
  } catch (e) {
    console.warn('API getTables fallback to mock:', e);
  }
  return [
    { table_id: 1, table_number: "T1", seating_capacity: 4 },
    { table_id: 2, table_number: "T2", seating_capacity: 4 },
    { table_id: 3, table_number: "T3", seating_capacity: 6 },
    { table_id: 4, table_number: "T4", seating_capacity: 2 },
  ];
}

export async function getCuisines(): Promise<any[]> {
  try {
    const res = await fetch(`${API_BASE_URL}/cuisines`);
    if (res.ok) return res.json();
  } catch (e) {
    console.warn('API getCuisines fallback:', e);
  }
  return [
    { cuisine_id: 1, cuisine_name: "Desi BBQ" },
    { cuisine_id: 2, cuisine_name: "Fast Food" },
    { cuisine_id: 3, cuisine_name: "Continental" },
    { cuisine_id: 4, cuisine_name: "Chinese" },
    { cuisine_id: 5, cuisine_name: "Beverages" },
    { cuisine_id: 6, cuisine_name: "Desserts" },
  ];
}

export async function getMenu(
  tableId: number = 1,
  cuisineId?: number
): Promise<{ restaurant: Restaurant; table: Table; items: MenuItem[]; categories: string[] }> {
  if (USE_MOCK) {
    return {
      restaurant: mockRestaurant,
      table: mockTable,
      items: mockMenuItems,
      categories: mockCategories,
    };
  }

  try {
    const url = new URL(`${API_BASE_URL}/menu`);
    url.searchParams.set('table_id', tableId.toString());
    if (cuisineId) {
      url.searchParams.set('cuisine_id', cuisineId.toString());
    }
    const res = await fetch(url.toString());
    if (res.ok) {
      return res.json();
    }
  } catch (e) {
    console.warn('Backend fetch failed, falling back to mock catalog:', e);
  }

  return {
    restaurant: mockRestaurant,
    table: { ...mockTable, id: tableId, tableNumber: `T${tableId}` },
    items: mockMenuItems,
    categories: mockCategories,
  };
}

export async function validateBudgetAPI(cart: Record<number, any>, budget: number): Promise<any> {
  try {
    const res = await fetch(`${API_BASE_URL}/budget/validate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ cart, budget }),
    });
    if (res.ok) return res.json();
  } catch (e) {
    console.warn('validateBudgetAPI failed:', e);
  }
  return null;
}

export async function swapItemAPI(
  cart: Record<number, any>,
  replaceItemId: number,
  alternativeId: number,
  alternativeName: string,
  alternativePrice: number
): Promise<any> {
  try {
    const res = await fetch(`${API_BASE_URL}/budget/swap`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        cart,
        replaceItemId,
        alternativeId,
        alternativeName,
        alternativePrice,
      }),
    });
    if (res.ok) return res.json();
  } catch (e) {
    console.warn('swapItemAPI failed:', e);
  }
  return null;
}

export async function createOrder(payload: any): Promise<Order> {
  try {
    const res = await fetch(`${API_BASE_URL}/orders`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (res.ok) return res.json();
  } catch (e) {
    console.warn('createOrder API failed:', e);
  }

  // Fallback
  const newOrder: Order = {
    id: 1042,
    orderNumber: '#1042',
    tableId: payload.tableId || 1,
    tableNumber: payload.tableNumber || 'T1',
    status: 'in_preparation',
    statusText: 'IN KITCHEN PREPARATION',
    estimatedMinutesRange: '15–25 mins',
    placedAgoText: 'Placed just now',
    serverName: 'Hamza R.',
    chefName: 'Chef Tariq',
    chefNote: 'Chef Tariq is preparing your dishes with fresh spices.',
    items: Object.entries(payload.cart || {}).map(([id, data]: [string, any], idx: number) => ({
      orderItemId: idx + 1,
      itemId: parseInt(id),
      name: data.name,
      priceSnapshot: data.price,
      quantity: data.quantity,
      subtotal: data.price * data.quantity,
      portionNotes: 'Standard Portion',
    })),
    customerBudget: payload.budget > 0 ? payload.budget : undefined,
    budgetExceeded: payload.budgetExceeded || false,
    customerAcceptedOverbudget: payload.customerAcceptedOverbudget || false,
    subtotal: payload.subtotal,
    taxAmount: payload.taxAmount,
    serviceCharge: payload.serviceCharge,
    grandTotal: payload.grandTotal,
    specialInstructions: payload.specialInstructions || '',
    createdAt: new Date().toISOString(),
  };
  return newOrder;
}

export async function getOrder(id: number): Promise<Order> {
  try {
    const res = await fetch(`${API_BASE_URL}/orders/${id}`);
    if (res.ok) return res.json();
  } catch (e) {
    console.warn('getOrder API failed:', e);
  }

  return {
    id,
    orderNumber: `#${id}`,
    tableId: 1,
    tableNumber: 'T1',
    status: 'in_preparation',
    statusText: 'IN KITCHEN PREPARATION',
    estimatedMinutesRange: '15–25 mins',
    placedAgoText: 'Placed 12 min ago (19:42)',
    serverName: 'Hamza R.',
    chefName: 'Chef Tariq',
    chefNote: 'Chef Tariq is simmering your dishes in the kitchen.',
    items: [
      {
        orderItemId: 1,
        itemId: 1,
        name: 'Chicken Tikka',
        priceSnapshot: 450,
        quantity: 2,
        subtotal: 900,
        portionNotes: 'Standard Portion',
      },
      {
        orderItemId: 2,
        itemId: 4,
        name: 'Mint Margarita',
        priceSnapshot: 180,
        quantity: 2,
        subtotal: 360,
        portionNotes: 'Chilled Mocktail',
      },
    ],
    customerBudget: 1500,
    budgetExceeded: false,
    customerAcceptedOverbudget: false,
    subtotal: 1260,
    taxAmount: 201.6,
    serviceCharge: 63,
    grandTotal: 1524.6,
    createdAt: new Date().toISOString(),
  };
}

export async function submitReview(
  orderId: number,
  payload: ReviewSubmissionPayload
): Promise<{ success: boolean; pointsAwarded: number }> {
  try {
    const res = await fetch(`${API_BASE_URL}/orders/${orderId}/reviews`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (res.ok) return res.json();
  } catch (e) {
    console.warn('submitReview API failed:', e);
  }
  return { success: true, pointsAwarded: 150 };
}

export async function getDishRanking(): Promise<MenuItem[]> {
  try {
    const res = await fetch(`${API_BASE_URL}/dishes/ranking`);
    if (res.ok) return res.json();
  } catch (e) {
    console.warn('getDishRanking API failed:', e);
  }
  return mockMenuItems;
}
