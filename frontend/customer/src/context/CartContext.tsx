import React, { createContext, useContext, useReducer, useEffect } from 'react';
import type { CartItem, MenuItem } from '../types';
import { calculateBilling } from '../utils/formatters';

type BudgetMode = 'none' | 'set';

interface CartState {
  items: CartItem[];
  budgetMode: BudgetMode;
  budgetAmount: number;
}

type CartAction =
  | { type: 'ADD_ITEM'; payload: { item: MenuItem; quantity?: number; portionSelection?: string } }
  | { type: 'REMOVE_ITEM'; payload: { itemId: number } }
  | { type: 'REPLACE_ITEM'; payload: { oldItemId: number; newItem: MenuItem } }
  | { type: 'UPDATE_QUANTITY'; payload: { itemId: number; quantity: number } }
  | { type: 'CLEAR_CART' }
  | { type: 'SET_BUDGET_MODE'; payload: BudgetMode }
  | { type: 'SET_BUDGET_AMOUNT'; payload: number };

interface CartContextType {
  items: CartItem[];
  budgetMode: BudgetMode;
  budgetAmount: number;
  subtotal: number;
  serviceCharge: number;
  taxAmount: number;
  grandTotal: number;
  totalItemCount: number;
  isOverBudget: boolean;
  overBudgetDiff: number;
  remainingBudget: number;
  budgetPercentUtilized: number;
  addItem: (item: MenuItem, quantity?: number, portionSelection?: string) => void;
  removeItem: (itemId: number) => void;
  replaceItem: (oldItemId: number, newItem: MenuItem) => void;
  updateQuantity: (itemId: number, quantity: number) => void;
  clearCart: () => void;
  setBudgetMode: (mode: BudgetMode) => void;
  setBudgetAmount: (amount: number) => void;
}

const CART_STORAGE_KEY = 'smartdine_cart_state';

const initialCartState: CartState = {
  items: [],
  budgetMode: 'none',
  budgetAmount: 0,
};

function loadStoredState(): CartState {
  try {
    const raw = sessionStorage.getItem(CART_STORAGE_KEY);
    if (raw) return JSON.parse(raw);
  } catch {
    // fallback
  }
  return initialCartState;
}

function cartReducer(state: CartState, action: CartAction): CartState {
  switch (action.type) {
    case 'ADD_ITEM': {
      const existingIdx = state.items.findIndex((ci) => ci.item.id === action.payload.item.id);
      const qtyToAdd = action.payload.quantity || 1;
      if (existingIdx > -1) {
        const updated = [...state.items];
        updated[existingIdx] = {
          ...updated[existingIdx],
          quantity: updated[existingIdx].quantity + qtyToAdd,
        };
        return { ...state, items: updated };
      }
      return {
        ...state,
        items: [
          ...state.items,
          {
            item: action.payload.item,
            quantity: qtyToAdd,
            portionSelection: action.payload.portionSelection,
          },
        ],
      };
    }
    case 'REMOVE_ITEM':
      return {
        ...state,
        items: state.items.filter((ci) => ci.item.id !== action.payload.itemId),
      };
    case 'REPLACE_ITEM': {
      const { oldItemId, newItem } = action.payload;
      const targetOldId = Number(oldItemId);
      const targetNewId = Number(newItem.id);

      const oldItemEntry = state.items.find((ci) => Number(ci.item.id) === targetOldId);
      if (!oldItemEntry) return state;

      const qty = oldItemEntry.quantity;
      const existingSameItemIndex = state.items.findIndex(
        (ci) => Number(ci.item.id) === targetNewId && Number(ci.item.id) !== targetOldId
      );

      if (existingSameItemIndex > -1) {
        // The alternative dish is already in the cart: combine quantities and remove old item
        return {
          ...state,
          items: state.items
            .filter((ci) => Number(ci.item.id) !== targetOldId)
            .map((ci, idx) =>
              idx === existingSameItemIndex
                ? { ...ci, quantity: ci.quantity + qty }
                : ci
            ),
        };
      }

      // Replace old dish with new swapped dish
      return {
        ...state,
        items: state.items.map((ci) =>
          Number(ci.item.id) === targetOldId
            ? { ...ci, item: newItem }
            : ci
        ),
      };
    }
    case 'UPDATE_QUANTITY': {
      if (action.payload.quantity <= 0) {
        return {
          ...state,
          items: state.items.filter((ci) => ci.item.id !== action.payload.itemId),
        };
      }
      return {
        ...state,
        items: state.items.map((ci) =>
          ci.item.id === action.payload.itemId
            ? { ...ci, quantity: action.payload.quantity }
            : ci
        ),
      };
    }
    case 'CLEAR_CART':
      return { ...state, items: [], budgetMode: 'none', budgetAmount: 0 };
    case 'SET_BUDGET_MODE':
      return { ...state, budgetMode: action.payload };
    case 'SET_BUDGET_AMOUNT':
      return { ...state, budgetAmount: action.payload };
    default:
      return state;
  }
}

const CartContext = createContext<CartContextType | undefined>(undefined);

export const CartProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [state, dispatch] = useReducer(cartReducer, null, loadStoredState);

  useEffect(() => {
    sessionStorage.setItem(CART_STORAGE_KEY, JSON.stringify(state));
  }, [state]);

  const { subtotal, serviceCharge, taxAmount, grandTotal } = calculateBilling(state.items);

  const totalItemCount = state.items.reduce((acc, curr) => acc + curr.quantity, 0);

  // In Streamlit SmartDine, the budget comparison compares the estimated grand total with the budget cap
  const isBudgetSet = state.budgetMode === 'set' && state.budgetAmount > 0;
  const isOverBudget = isBudgetSet && grandTotal > state.budgetAmount;
  const overBudgetDiff = isOverBudget ? grandTotal - state.budgetAmount : 0;
  const remainingBudget = isBudgetSet && !isOverBudget ? state.budgetAmount - grandTotal : 0;
  const budgetPercentUtilized = isBudgetSet ? Math.round((grandTotal / state.budgetAmount) * 100) : 0;

  return (
    <CartContext.Provider
      value={{
        items: state.items,
        budgetMode: state.budgetMode,
        budgetAmount: state.budgetAmount,
        subtotal,
        serviceCharge,
        taxAmount,
        grandTotal,
        totalItemCount,
        isOverBudget,
        overBudgetDiff,
        remainingBudget,
        budgetPercentUtilized,
        addItem: (item, quantity, portionSelection) =>
          dispatch({ type: 'ADD_ITEM', payload: { item, quantity, portionSelection } }),
        removeItem: (itemId) => dispatch({ type: 'REMOVE_ITEM', payload: { itemId } }),
        replaceItem: (oldItemId, newItem) =>
          dispatch({ type: 'REPLACE_ITEM', payload: { oldItemId, newItem } }),
        updateQuantity: (itemId, quantity) =>
          dispatch({ type: 'UPDATE_QUANTITY', payload: { itemId, quantity } }),
        clearCart: () => dispatch({ type: 'CLEAR_CART' }),
        setBudgetMode: (mode) => dispatch({ type: 'SET_BUDGET_MODE', payload: mode }),
        setBudgetAmount: (amount) => dispatch({ type: 'SET_BUDGET_AMOUNT', payload: amount }),
      }}
    >
      {children}
    </CartContext.Provider>
  );
};

export const useCart = () => {
  const context = useContext(CartContext);
  if (!context) throw new Error('useCart must be used within CartProvider');
  return context;
};
