import React, { useEffect, useState } from 'react';
import { ArrowLeft, AlertTriangle, Bell, CheckCircle2, Clock, Flame, RefreshCw, Utensils } from 'lucide-react';
import { getKitchenOrders, updateKitchenOrderStatus, getKitchenAssistanceAlerts, dismissAssistanceAlert } from '../services/api';
import { useToast } from '../context/ToastContext';
import { formatPKR } from '../utils/formatters';

interface KitchenDashboardProps {
  onBackToHub: () => void;
}

type FilterTab = 'pending_confirmation' | 'in_preparation' | 'ready' | 'served' | 'all';

export const KitchenDashboard: React.FC<KitchenDashboardProps> = ({ onBackToHub }) => {
  const [orders, setOrders] = useState<any[]>([]);
  const [assistanceAlerts, setAssistanceAlerts] = useState<any[]>([]);
  const [activeTab, setActiveTab] = useState<FilterTab>('pending_confirmation');
  const [loading, setLoading] = useState(true);
  const [updatingId, setUpdatingId] = useState<number | null>(null);
  const toast = useToast();

  const fetchOrders = async () => {
    const [ordersRes, alertsRes] = await Promise.all([
      getKitchenOrders(),
      getKitchenAssistanceAlerts(),
    ]);
    setOrders(ordersRes.orders || []);
    setAssistanceAlerts(alertsRes.alerts || []);
    setLoading(false);
  };

  useEffect(() => {
    fetchOrders();
    const timer = setInterval(fetchOrders, 5000);
    return () => clearInterval(timer);
  }, []);

  const handleStatusChange = async (orderId: number, status: 'in_preparation' | 'ready' | 'served') => {
    setUpdatingId(orderId);
    const res = await updateKitchenOrderStatus(orderId, status);
    setUpdatingId(null);
    if (res.success) {
      toast.success(`Order #${orderId} updated.`);
      fetchOrders();
    } else {
      toast.error(res.error || 'Failed to update order');
    }
  };

  const delayedOrders = orders.filter((o) => o.isDelayed);
  const pendingCount = orders.filter((o) => o.status === 'pending_confirmation').length;
  const prepCount = orders.filter((o) => o.status === 'in_preparation').length;
  const readyCount = orders.filter((o) => o.status === 'ready').length;

  const filteredOrders =
    activeTab === 'all' ? orders : orders.filter((o) => o.status === activeTab);

  return (
    <div className="min-h-screen bg-[#FFFDF6] px-4 py-6">
      <div className="max-w-5xl mx-auto space-y-5">
        {/* Header */}
        <header className="bg-primary text-white rounded-2xl px-5 py-3.5 flex flex-wrap items-center justify-between gap-3 shadow-soft">
          <div className="flex items-center gap-3">
            <button
              onClick={onBackToHub}
              className="w-9 h-9 rounded-full bg-white/10 hover:bg-white/20 flex items-center justify-center"
              aria-label="Back to Portal"
            >
              <ArrowLeft className="w-4 h-4 text-white" />
            </button>
            <div>
              <h1 className="text-base font-black font-heading">Kitchen Management System</h1>
              <p className="text-[10px] font-bold tracking-wider uppercase text-secondary">
                LIVE ORDER QUEUE · AUTO-REFRESH 5S
              </p>
            </div>
          </div>

          <button
            onClick={fetchOrders}
            className="px-3.5 py-1.5 rounded-full bg-white/10 hover:bg-white/20 text-xs font-bold flex items-center gap-1.5"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Refresh</span>
          </button>
        </header>

        {/* Table Assistance / Waiter Call Alerts */}
        {assistanceAlerts.length > 0 && (
          <div className="space-y-2">
            {assistanceAlerts.map((alert) => (
              <div
                key={alert.id}
                className="p-3.5 rounded-2xl bg-amber-50 border border-amber-300 flex items-center justify-between gap-3 shadow-soft"
              >
                <div className="flex items-center gap-2.5 text-xs font-bold text-amber-950">
                  <Bell className="w-4 h-4 text-amber-600 flex-shrink-0 animate-bounce" />
                  <span>{alert.message}</span>
                </div>
                <button
                  onClick={async () => {
                    await dismissAssistanceAlert(alert.id);
                    fetchOrders();
                  }}
                  className="px-3 py-1 rounded-full bg-white border border-amber-300 text-[11px] font-bold text-amber-900 hover:bg-amber-100"
                >
                  Dismiss
                </button>
              </div>
            ))}
          </div>
        )}

        {/* SLA Delay Trigger Notification Banner */}
        {delayedOrders.length > 0 && (
          <div className="p-4 rounded-2xl bg-red-50 border border-red-300 flex items-start gap-3 shadow-soft">
            <AlertTriangle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
            <div className="text-xs text-red-900 space-y-1">
              <p className="font-black">
                ⚠️ {delayedOrders.length} Delayed Order{delayedOrders.length > 1 ? 's' : ''} — Not Delivered Yet!
              </p>
              <p className="text-red-700">
                {delayedOrders
                  .map(
                    (o) =>
                      `Order #${o.id} (Table ${o.tableNumber}) exceeded ${o.slaLimitMinutes}m limit (${o.elapsedMinutes}m elapsed)`
                  )
                  .join(' · ')}
              </p>
            </div>
          </div>
        )}

        {/* Filter Tabs */}
        <div className="flex flex-wrap gap-2">
          {[
            { id: 'pending_confirmation', label: `Pending Confirmation (${pendingCount})` },
            { id: 'in_preparation', label: `In Preparation (${prepCount})` },
            { id: 'ready', label: `Ready (${readyCount})` },
            { id: 'served', label: 'Served' },
            { id: 'all', label: `All (${orders.length})` },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as FilterTab)}
              className={`px-4 py-2 rounded-full text-xs font-bold transition-all ${
                activeTab === tab.id
                  ? 'bg-primary text-white shadow-sm'
                  : 'bg-white border border-surface-border text-tertiary hover:bg-surface-muted'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Orders Grid */}
        {loading ? (
          <div className="py-12 text-center text-xs text-tertiary/60">Loading kitchen queue...</div>
        ) : filteredOrders.length === 0 ? (
          <div className="py-12 bg-white rounded-2xl border border-surface-border text-center text-xs text-tertiary/60">
            No orders in this category.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {filteredOrders.map((order) => (
              <div
                key={order.id}
                className={`bg-white rounded-2xl border p-4 shadow-soft space-y-3 ${
                  order.isDelayed ? 'border-red-400 ring-2 ring-red-100' : 'border-surface-border'
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-black font-heading text-primary">
                        Order #{order.id}
                      </span>
                      <span className="px-2 py-0.5 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-900 text-[10px] font-bold">
                        Table {order.tableNumber}
                      </span>
                    </div>
                    <div className="flex items-center gap-2 text-[11px] text-tertiary/60 mt-1">
                      <Clock className="w-3 h-3" />
                      <span>
                        Prep: {order.estimatedMinutesRange} · {order.elapsedMinutes}m elapsed
                      </span>
                    </div>
                  </div>

                  <span
                    className={`px-2.5 py-1 rounded-full text-[10px] font-extrabold uppercase ${
                      order.status === 'pending_confirmation'
                        ? 'bg-amber-100 text-amber-900'
                        : order.status === 'in_preparation'
                        ? 'bg-blue-100 text-blue-900'
                        : order.status === 'ready'
                        ? 'bg-emerald-100 text-emerald-900'
                        : order.status === 'cancelled'
                        ? 'bg-red-100 text-red-800'
                        : 'bg-surface-muted text-tertiary'
                    }`}
                  >
                    {order.status.replace('_', ' ')}
                  </span>
                </div>

                {order.isDelayed && (
                  <div className="p-2 rounded-xl bg-red-50 border border-red-200 text-[11px] font-bold text-red-700 flex items-center gap-1.5">
                    <AlertTriangle className="w-3.5 h-3.5 flex-shrink-0" />
                    <span>
                      Order not delivered yet — exceeded {order.slaLimitMinutes}m SLA!
                    </span>
                  </div>
                )}

                {/* Items */}
                <div className="border-t border-b border-surface-border/60 py-2.5 space-y-1.5">
                  {(order.items || []).map((item: any, idx: number) => (
                    <div key={idx} className="flex justify-between text-xs">
                      <span className="font-semibold text-tertiary">
                        {item.quantity}× {item.name}
                      </span>
                      <span className="text-tertiary/70 font-bold">
                        {formatPKR(item.subtotal)}
                      </span>
                    </div>
                  ))}
                  {order.specialInstructions && (
                    <div className="mt-2 p-2 rounded-lg bg-amber-50/70 border border-amber-200 text-[11px] text-amber-950">
                      <strong>Note:</strong> {order.specialInstructions}
                    </div>
                  )}
                </div>

                {/* Action Buttons */}
                <div className="flex items-center justify-between gap-2 pt-1">
                  <span className="text-xs font-black text-primary">
                    {formatPKR(order.grandTotal)}
                  </span>

                  {order.status === 'pending_confirmation' && (
                    <button
                      disabled={updatingId === order.id}
                      onClick={() => handleStatusChange(order.id, 'in_preparation')}
                      className="px-4 py-2 rounded-full bg-primary hover:bg-primary-600 text-white text-xs font-bold flex items-center gap-1.5"
                    >
                      <Flame className="w-3.5 h-3.5 text-secondary" />
                      <span>Confirm &amp; Start Prep</span>
                    </button>
                  )}

                  {order.status === 'in_preparation' && (
                    <button
                      disabled={updatingId === order.id}
                      onClick={() => handleStatusChange(order.id, 'ready')}
                      className="px-4 py-2 rounded-full bg-secondary text-primary-950 text-xs font-bold flex items-center gap-1.5"
                    >
                      <Utensils className="w-3.5 h-3.5" />
                      <span>Mark Ready</span>
                    </button>
                  )}

                  {order.status === 'ready' && (
                    <button
                      disabled={updatingId === order.id}
                      onClick={() => handleStatusChange(order.id, 'served')}
                      className="px-4 py-2 rounded-full bg-emerald-700 hover:bg-emerald-800 text-white text-xs font-bold flex items-center gap-1.5"
                    >
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>Mark Served</span>
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
