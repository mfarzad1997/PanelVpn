"use client";

import { useEffect, useState } from "react";
import { apiGet } from "../../../lib/api";
import { GlassCard } from "../../../components/GlassCard";
import { StatusBadge } from "../../../components/StatusBadge";

interface OrderRow {
  id: string;
  reseller_id: string;
  reseller_company: string | null;
  customer_id: string;
  customer_name: string | null;
  plan_id: string;
  plan_name: string | null;
  server_id: string;
  server_name: string | null;
  purchase_price: number;
  currency: string;
  quota: number | null;
  duration_days: number | null;
  status: string;
  provider_reference: string | null;
  idempotency_key: string;
  created_at: string;
}

export default function AdminOrdersPage() {
  const [orders, setOrders] = useState<OrderRow[]>([]);

  useEffect(() => {
    apiGet<OrderRow[]>("/admin/orders").then(setOrders).catch(() => setOrders([]));
  }, []);

  return (
    <div className="stack">
      <div className="topbar">
        <div>
          <h1>مدیریت سفارشات</h1>
          <p>لیست کامل سفارش‌های ثبت‌شده در پلتفرم</p>
        </div>
      </div>
      <GlassCard>
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>وضعیت</th>
                <th>خریدار</th>
                <th>مشتری</th>
                <th>پلن</th>
                <th>سرور</th>
                <th>قیمت</th>
                <th>تاریخ</th>
              </tr>
            </thead>
            <tbody>
              {orders.map((order) => (
                <tr key={order.id}>
                  <td><StatusBadge status={order.status} /></td>
                  <td>{order.reseller_company || order.reseller_id}</td>
                  <td>{order.customer_name || order.customer_id}</td>
                  <td>{order.plan_name || order.plan_id}</td>
                  <td>{order.server_name || order.server_id}</td>
                  <td>{order.purchase_price.toLocaleString()}</td>
                  <td>{order.created_at}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {orders.length === 0 && <div className="muted">هیچ سفارشی ثبت نشده است.</div>}
        </div>
      </GlassCard>
    </div>
  );
}
