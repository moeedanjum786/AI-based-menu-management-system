import React, { createContext, useContext, useState, useEffect } from 'react';
import type { Table, Restaurant } from '../types';
import { mockRestaurant, mockTable } from '../services/mockData';

interface TableContextType {
  restaurant: Restaurant;
  table: Table | null;
  isValidTable: boolean;
  setTable: (table: Table) => void;
  invalidateTable: () => void;
  callServerStatus: string | null;
  triggerCallServer: () => void;
}

const TableContext = createContext<TableContextType | undefined>(undefined);

export const TableProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [restaurant] = useState<Restaurant>(mockRestaurant);
  const [table, setTableState] = useState<Table | null>(() => {
    const cached = sessionStorage.getItem('smartdine_table');
    if (cached) {
      try {
        return JSON.parse(cached);
      } catch {
        return null;
      }
    }
    // Check URL parameters
    const params = new URLSearchParams(window.location.search);
    const tableParam = params.get('table_id') || params.get('table');
    if (tableParam) {
      const initial: Table = {
        ...mockTable,
        tableNumber: tableParam.padStart(2, '0'),
      };
      sessionStorage.setItem('smartdine_table', JSON.stringify(initial));
      return initial;
    }
    return mockTable; // Default fallback to Table 07
  });

  const [isValidTable, setIsValidTable] = useState<boolean>(true);
  const [callServerStatus, setCallServerStatus] = useState<string | null>(null);

  useEffect(() => {
    if (table) {
      sessionStorage.setItem('smartdine_table', JSON.stringify(table));
    }
  }, [table]);

  const setTable = (newTable: Table) => {
    setTableState(newTable);
    setIsValidTable(newTable.isActive);
    sessionStorage.setItem('smartdine_table', JSON.stringify(newTable));
  };

  const invalidateTable = () => {
    setIsValidTable(false);
  };

  const triggerCallServer = () => {
    setCallServerStatus('Summoning Server...');
    setTimeout(() => {
      setCallServerStatus('Server Hamza R. notified!');
      setTimeout(() => setCallServerStatus(null), 3000);
    }, 800);
  };

  return (
    <TableContext.Provider
      value={{
        restaurant,
        table,
        isValidTable,
        setTable,
        invalidateTable,
        callServerStatus,
        triggerCallServer,
      }}
    >
      {children}
    </TableContext.Provider>
  );
};

export const useTable = () => {
  const context = useContext(TableContext);
  if (!context) throw new Error('useTable must be used within TableProvider');
  return context;
};
