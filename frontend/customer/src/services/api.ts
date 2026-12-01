import type { Restaurant, Table, MenuItem, Order, ReviewSubmissionPayload } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8001/api';

export async function getRestaurantInfo(): Promise<Restaurant> {
  try {
    const res = await fetch(`${API_BASE_URL}/restaurant`);
    if (res.ok) return res.json();
  } catch (e) {
    console.warn('API getRestaurantInfo error:', e);
  }
  return {
    id: 1,
    name: "The Royal Mughal Court",
    tagline: "Authentic Flavors & Royal Heritage",
    platformName: "SmartDine",
    logoUrl: "/branding/logo.png",
    taxRate: 0.18,
    serviceChargeRate: 0.05
  };
}

export async function getTables(): Promise<Table[]> {
  try {
    const res = await fetch(`${API_BASE_URL}/tables`);
    if (res.ok) {
      const data = await res.json();
      return data.map((t: any) => ({
        id: t.table_id || t.id,
        tableNumber: t.table_number || t.tableNumber,
        seatingCapacity: t.seating_capacity || t.seatingCapacity || 4,
        isActive: t.is_active ?? t.isActive ?? true,
        assignedServer: t.assignedServer || "Hamza R.",
        areaName: t.areaName || `Mughal Alcove #${t.table_number || t.tableNumber}`
      }));
    }
  } catch (e) {
    console.warn('API getTables error:', e);
  }
  return [];
}

export async function getTableById(tableId: number): Promise<Table | null> {
  try {
    const res = await fetch(`${API_BASE_URL}/tables/${tableId}`);
    if (res.ok) return res.json();
  } catch (e) {
    console.warn(`API getTableById(${tableId}) error:`, e);
  }
  return null;
}

export async function getCuisines(): Promise<any[]> {
  try {
    const res = await fetch(`${API_BASE_URL}/cuisines`);
    if (res.ok) return res.json();
  } catch (e) {
    console.warn('API getCuisines fallback:', e);
  }
  return [];
}

export async function getMenu(
  tableId: number = 1,
  cuisineId?: number
): Promise<{ restaurant: Restaurant; table: Table; items: MenuItem[]; categories: string[] }> {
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
    console.error('Backend fetch /api/menu failed:', e);
  }

  // Graceful fallback with clean schema
  return {
    restaurant: {
      id: 1,
      name: "The Royal Mughal Court",
      tagline: "Authentic Flavors & Royal Heritage",
      platformName: "SmartDine",
      logoUrl: "/branding/logo.png",
      taxRate: 0.18,
      serviceChargeRate: 0.05
    },
    table: {
      id: tableId,
      tableNumber: `T${tableId}`,
      seatingCapacity: 4,
      isActive: true,
      assignedServer: "Hamza R.",
      areaName: `Mughal Alcove #T${tableId}`
    },
    items: [],
    categories: ["All"]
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
    if (res.ok) {
      const order = await res.json();
      try {
        sessionStorage.setItem('smartdine_active_order', JSON.stringify(order));
      } catch {}
      return order;
    }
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

  try {
    sessionStorage.setItem('smartdine_active_order', JSON.stringify(newOrder));
  } catch {}

  return newOrder;
}

export async function getOrder(id?: number | null): Promise<Order | null> {
  if (!id) return null;

  try {
    const res = await fetch(`${API_BASE_URL}/orders/${id}`);
    if (res.ok) {
      const order = await res.json();
      if (order && order.items && order.items.length > 0) {
        return order;
      }
    } else if (res.status === 404) {
      // Order doesn't exist on server (e.g. server restarted or invalid order)
      // Clear stale local storage so user isn't stuck on a phantom order
      try {
        sessionStorage.removeItem('smartdine_active_order');
      } catch {}
      return null;
    }
  } catch (e) {
    console.warn('getOrder API failed:', e);
  }

  return null;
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

export async function getDishRanking(timeRange: string = 'week'): Promise<MenuItem[]> {
  try {
    const res = await fetch(`${API_BASE_URL}/dishes/ranking?time_range=${timeRange}`);
    if (res.ok) return res.json();
  } catch (e) {
    console.warn('getDishRanking API failed:', e);
  }
  return [];
}

export interface AIRecommendationResponse {
  reply: string;
  dishes: MenuItem[];
}

export async function askAIRecommendation(payload: {
  query?: string;
  dietary?: string;
  spiceLevel?: string;
  cuisine?: string;
  maxBudget?: number;
  tableId?: number;
}): Promise<AIRecommendationResponse> {
  try {
    const res = await fetch(`${API_BASE_URL}/ai/recommend`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (res.ok) return res.json();
  } catch (e) {
    console.warn('askAIRecommendation API failed:', e);
  }
  return {
    reply: "I'm having a little trouble connecting to our chef. Please browse our royal dishes below!",
    dishes: [],
  };
}

export async function createPayPalOrder(orderId: number): Promise<any> {
  try {
    const res = await fetch(`${API_BASE_URL}/payments/paypal/create-order`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ orderId }),
    });
    if (res.ok) return res.json();
  } catch (e) {
    console.warn('createPayPalOrder API failed:', e);
  }
  return { success: false, error: 'Network error' };
}

export async function capturePayPalOrder(orderId: number, paypalOrderId: string): Promise<any> {
  try {
    const res = await fetch(`${API_BASE_URL}/payments/paypal/capture-order`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ orderId, paypalOrderId }),
    });
    if (res.ok) return res.json();
  } catch (e) {
    console.warn('capturePayPalOrder API failed:', e);
  }
  return { success: false, error: 'Network error' };
}

export async function settlePayment(payload: {
  orderId: number;
  paymentMethod: string;
  amount: number;
  transactionReference?: string;
  payerEmail?: string;
}): Promise<any> {
  try {
    const res = await fetch(`${API_BASE_URL}/payments/settle`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (res.ok) return res.json();
  } catch (e) {
    console.warn('settlePayment API failed:', e);
  }
  return { success: false, error: 'Network error' };
}

// ----------------------------------------------------------------
// MODULE 4: STAFF AUTH, KITCHEN MANAGEMENT & CANCELLATION
// ----------------------------------------------------------------
export async function adminLogin(username: string, password: string): Promise<{ success: boolean; token?: string; username?: string; error?: string }> {
  try {
    const res = await fetch(`${API_BASE_URL}/admin/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    });
    if (res.ok) return res.json();
    const err = await res.json().catch(() => ({}));
    return { success: false, error: err.detail || 'Invalid credentials' };
  } catch {
    return { success: false, error: 'Network error' };
  }
}

export async function cancelOrder(orderId: number): Promise<{ success: boolean; order?: any; error?: string }> {
  try {
    const res = await fetch(`${API_BASE_URL}/orders/${orderId}/cancel`, { method: 'POST' });
    if (res.ok) return res.json();
    const err = await res.json().catch(() => ({}));
    return { success: false, error: err.detail || 'Unable to cancel order' };
  } catch {
    return { success: false, error: 'Network error' };
  }
}

export async function getKitchenOrders(): Promise<{ orders: any[] }> {
  try {
    const res = await fetch(`${API_BASE_URL}/kitchen/orders`);
    if (res.ok) return res.json();
  } catch (e) {
    console.warn('getKitchenOrders API failed:', e);
  }
  return { orders: [] };
}

export async function updateKitchenOrderStatus(
  orderId: number,
  status: 'in_preparation' | 'ready' | 'served'
): Promise<{ success: boolean; order?: any; error?: string }> {
  try {
    const res = await fetch(`${API_BASE_URL}/kitchen/orders/${orderId}/status`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status }),
    });
    if (res.ok) return res.json();
    const err = await res.json().catch(() => ({}));
    return { success: false, error: err.detail || 'Failed to update status' };
  } catch {
    return { success: false, error: 'Network error' };
  }
}

export async function sendAssistanceAlert(tableId: number, tableNumber: string): Promise<void> {
  try {
    await fetch(`${API_BASE_URL}/assistance`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tableId, tableNumber }),
    });
  } catch {}
}

export async function getKitchenAssistanceAlerts(): Promise<{ alerts: any[] }> {
  try {
    const res = await fetch(`${API_BASE_URL}/kitchen/assistance`);
    if (res.ok) return res.json();
  } catch {}
  return { alerts: [] };
}

export async function dismissAssistanceAlert(alertId: number): Promise<void> {
  try {
    await fetch(`${API_BASE_URL}/kitchen/assistance/${alertId}/dismiss`, { method: 'POST' });
  } catch {}
}
