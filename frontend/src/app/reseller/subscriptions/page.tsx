"use client";

import { useEffect, useState } from "react";
import { apiGet } from "../../../lib/api";
import { GlassCard } from "../../../components/GlassCard";
import { StatusBadge } from "../../../components/StatusBadge";

interface Subscription {
  id: string;
  order_id: string;
  status: string;
  provider_reference: string | null;
  starts_at: string;
  expires_at: string;
}

export default function ResellerSubscriptionsPage() {
  const [subscriptions, setSubscriptions] = useState<Subscription[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiGet<Subscription[]>("/reseller/subscriptions").then(setSubscriptions).catch(() => setSubscriptions([]));
    setLoading(false);
  }, []);

  return (
    <div className="stack">
      <div className="topbar">
        <div>
          <h1>اشتراک‌ها</h1>
          <p>لیست اشتراک‌های خریداری‌شده برای مشتریان شما</p>
        </div>
      </div>

      <GlassCard title="اشتراک‌ها" subtitle="وضعیت و بازه زمانی اشتراک‌ها">
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>وضعیت</th>
                <th>شناسه سفارش</th>
                <th>شروع</th>
                <th>پایان</th>
                <th>ارجاع تامین‌کننده</th>
              </tr>
            </thead>
            <tbody>
              {subscriptions.map((s) => (
                <tr key={s.id}>
                  <td>
                    <StatusBadge status={s.status} />
                  </td>
                  <td>{s.order_id}</td>
                  <td>{s.starts_at}</td>
                  <td>{s.expires_at}</td>
                  <td>{s.provider_reference || "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {subscriptions.length === 0 && <div className="muted">هیچ اشتراکی یافت نشد.</div>}
        </div>
      </GlassCard>

      {loading && <div className="muted">در حال بارگذاری...</div>}
    </div>
  );
}
