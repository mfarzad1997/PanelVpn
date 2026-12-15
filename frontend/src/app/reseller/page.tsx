"use client";

import { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { apiGet } from "../../lib/api";
import { GlassCard } from "../../components/GlassCard";
import { StatCard } from "../../components/StatCard";

/**
 * Reseller dashboard: wallet balance + 7-day spending bar chart.
 */
interface OrderItem {
  id: string;
  status: string;
  purchase_price: number;
  created_at: string;
}

interface WalletResponse {
  balance: number;
}

export default function ResellerDashboardPage() {
  const [wallet, setWallet] = useState<WalletResponse | null>(null);
  const [orders, setOrders] = useState<OrderItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiGet<WalletResponse>("/reseller/wallet").then(setWallet).catch(() => setWallet(null));
    apiGet<OrderItem[]>("/reseller/orders").then(setOrders).catch(() => setOrders([]));
    setLoading(false);
  }, []);

  const completed = orders.filter((o) => o.status === "COMPLETED");
  const spent = completed.reduce((sum, o) => sum + (o.purchase_price || 0), 0);

  const chartData = Array.from({ length: 7 }).map((_, i) => {
    const d = new Date();
    d.setDate(d.getDate() - (6 - i));
    const key = d.toISOString().slice(0, 10);
    return {
      day: new Intl.DateTimeFormat("fa-IR", { day: "numeric" }).format(d),
      spent: completed.filter((o) => (o.created_at || "").startsWith(key)).reduce((sum, o) => sum + (o.purchase_price || 0), 0),
    };
  });

  return (
    <div className="stack">
      <div className="topbar">
        <div>
          <h1>داشبورد فروشنده</h1>
          <p>نمای کلی کیف پول و سفارشات شما</p>
        </div>
      </div>

      <div className="grid-stats">
        <StatCard label="موجودی کیف پول" value={(wallet?.balance || 0).toLocaleString()} icon="👛" />
        <StatCard label="سفارشات تکمیل‌شده" value={completed.length} icon="📦" />
        <StatCard label="مجموع هزینه‌ها" value={spent.toLocaleString()} icon="💰" />
      </div>

      <GlassCard title="نمودار هزینه‌ها ۷ روز اخیر">
        <div className="chart-box">
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.08)" />
              <XAxis dataKey="day" stroke="#9aa7bd" />
              <YAxis stroke="#9aa7bd" />
              <Tooltip />
              <Bar dataKey="spent" fill="#d9b66f" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </GlassCard>
    </div>
  );
}
