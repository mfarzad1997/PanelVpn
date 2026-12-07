"use client";

import { useEffect, useState } from "react";
import { apiGet } from "../../../lib/api";
import { GlassCard } from "../../../components/GlassCard";
import { StatusBadge } from "../../../components/StatusBadge";

interface OrderRow {
  id: string;
  reseller_id: string;
  customer_id: string;
  plan_id: string;
  server_id: string;
  purchase_price: number;
  currency: string;
  quota: number | null;
  duration_days: number | null;
  status: string;
  provider_reference: string | null;
  idempotency_key: string;
  created_at: string;
}

export default function ResellerOrdersPage() {
  const [orders, setOrders] = useState<OrderRow[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiGet<OrderRow[]>("/reseller/orders").then(setOrders).catch(() => setOrders([]));
    setLoading(false);
  }, []);

  return (
    <div className="stack">
      <div className="topbar">
        <div>
          <h1>سفارشات من</h1>
          <p>لیست سفارش‌های ثبت‌شده برای این نماینده</p>
        </div>
      </div>

      <GlassCard title="سفارشات" subtitle="وضعیت خرید هر سفارش">
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>وضعیت</th>
                <th>مشتری</th>
                <th>پلن</th>
                <th>سرور</th>
                <th>مقدار داده</th>
                <th>مدت (روز)</th>
                <th>قیمت (تومان)</th>
                <th>تاریخ</th>
              </tr>
            </thead>
            <tbody>
              {orders.map((order) => (
                <tr key={order.id}>
                  <td>
                    <StatusBadge status={order.status} />
                  </td>
                  <td>{order.customer_id}</td>
                  <td>{order.plan_id}</td>
                  <td>{order.server_id}</td>
                  <td>{order.quota ?? "-"}</td>
                  <td>{order.duration_days ?? "-"}</td>
                  <td>{(order.purchase_price || 0).toLocaleString()}</td>
                  <td>{order.created_at}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {orders.length === 0 && <div className="muted">هیچ سفارشی ثبت نشده است.</div>}
        </div>
      </GlassCard>

      {loading && <div className="muted">در حال بارگذاری...</div>}
    </div>
  );
}
