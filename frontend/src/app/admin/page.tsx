"use client";

import { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { apiGet } from "../../lib/api";
import { GlassCard } from "../../components/GlassCard";
import { StatCard } from "../../components/StatCard";

/**
 * Admin dashboard: stats cards + 7-day orders bar chart.
 */
interface OrderItem {
  id: string;
  status: string;
  purchase_price: number;
  created_at: string;
}

interface ResellerItem {
  reseller_id: string;
  balance: number;
}

export default function AdminDashboardPage() {
  const [orders, setOrders] = useState<OrderItem[]>([]);
  const [resellers, setResellers] = useState<ResellerItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiGet<OrderItem[]>("/admin/orders").then(setOrders).catch(() => setOrders([]));
    apiGet<ResellerItem[]>("/admin/resellers").then(setResellers).catch(() => setResellers([]));
    setLoading(false);
  }, []);

  const completed = orders.filter((o) => o.status === "COMPLETED");
  const revenue = completed.reduce((sum, o) => sum + (o.purchase_price || 0), 0);

  const chartData = Array.from({ length: 7 }).map((_, i) => {
    const d = new Date();
    d.setDate(d.getDate() - (6 - i));
    const key = d.toISOString().slice(0, 10);
    return {
      day: new Intl.DateTimeFormat("fa-IR", { day: "numeric" }).format(d),
      orders: orders.filter((o) => (o.created_at || "").startsWith(key)).length,
      revenue: completed.filter((o) => (o.created_at || "").startsWith(key)).reduce((sum, o) => sum + (o.purchase_price || 0), 0),
    };
  });

  return (
    <div className="stack">
      <div className="topbar">
        <div>
          <h1>داشبورد مدیر کل</h1>
          <p>نمای کلی عملکرد پلتفرم در محیط لوکال</p>
        </div>
      </div>

      <div className="grid-stats">
        <StatCard label="کل سفارشات" value={orders.length} icon="📦" />
        <StatCard label="درآمد (تکمیل‌شده)" value={revenue.toLocaleString()} icon="💰" />
        <StatCard label="تعداد نمایندگان" value={resellers.length} icon="👥" />
      </div>

      <GlassCard title="نمودار سفارشات ۷ روز اخیر" subtitle="تعداد سفارش و درآمد روزانه">
        {loading ? <div className="muted">در حال بارگذاری...</div> : (
          <div className="chart-box">
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.08)" />
                <XAxis dataKey="day" stroke="#9aa7bd" />
                <YAxis stroke="#9aa7bd" />
                <Tooltip />
                <Bar dataKey="orders" fill="#d9b66f" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </GlassCard>

      <GlassCard title="سفارشات اخیر">
        <div className="muted small">برای جزئیات کامل به صفحه سفارشات مراجعه کنید.</div>
      </GlassCard>
    </div>
  );
}
