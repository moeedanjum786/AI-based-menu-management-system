import React, { createContext, useContext, useState, useEffect } from 'react';
import type { Table, Restaurant } from '../types';
import { getTables, getRestaurantInfo, sendAssistanceAlert } from '../services/api';

interface TableContextType {
  restaurant: Restaurant;
  table: Table | null;
  isValidTable: boolean;
  setTable: (table: Table) => void;
  invalidateTable: () => void;
  callServerStatus: string | null;
  triggerCallServer: () => void;
  refreshRestaurant: () => void;
}

const TableContext = createContext<TableContextType | undefined>(undefined);

const DEFAULT_RESTAURANT: Restaurant = {
  id: 1,
  name: "The Royal Mughal Court",
  tagline: "Authentic Flavors & Royal Heritage",
  platformName: "SmartDine",
  logoUrl: "/branding/logo.png",
  taxRate: 0.18,
  serviceChargeRate: 0.05,
};

export const TableProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [restaurant, setRestaurant] = useState<Restaurant>(DEFAULT_RESTAURANT);
  const [table, setTableState] = useState<Table | null>(() => {
    const cached = sessionStorage.getItem('smartdine_table');
    if (cached) {
      try {
        return JSON.parse(cached);
      } catch {
        return null;
      }
    }
    return null;
  });

  const [isValidTable, setIsValidTable] = useState<boolean>(true);
  const [callServerStatus, setCallServerStatus] = useState<string | null>(null);

  const refreshRestaurant = () => {
    getRestaurantInfo().then((info) => {
      if (info) setRestaurant(info);
    });
  };

  useEffect(() => {
    refreshRestaurant();

    // Check URL parameters for table scanning
    const params = new URLSearchParams(window.location.search);
    const tableIdParam = params.get('table_id') || params.get('table');

    getTables().then((allTables) => {
      if (!allTables || allTables.length === 0) return;

      if (tableIdParam) {
        // Find matching table by id or table_number (e.g. "T1" or "1")
        const found = allTables.find((t) => 
          t.id.toString() === tableIdParam || 
          t.tableNumber.toLowerCase() === tableIdParam.toLowerCase() ||
          t.tableNumber.toLowerCase() === `t${tableIdParam.toLowerCase()}`
        );

        if (found) {
          if (!found.isActive) {
            setIsValidTable(false);
          } else {
            setIsValidTable(true);
            setTableState(found);
            sessionStorage.setItem('smartdine_table', JSON.stringify(found));
          }
        } else {
          // Table ID in URL not found in active database tables
          setIsValidTable(false);
        }
      } else if (!table) {
        // If no URL param and no session table, default to first active table
        const firstActive = allTables.find(t => t.isActive) || allTables[0];
        setTableState(firstActive);
        setIsValidTable(true);
        sessionStorage.setItem('smartdine_table', JSON.stringify(firstActive));
      }
    });
  }, []);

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
    sendAssistanceAlert(table?.id || 1, table?.tableNumber || 'T1');
    setTimeout(() => {
      setCallServerStatus(`Server ${table?.assignedServer || 'Hamza R.'} notified!`);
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
        refreshRestaurant,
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
