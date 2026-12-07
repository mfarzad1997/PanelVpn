"use client";

import { useEffect, useState } from "react";
import { apiGet, apiPost } from "../../../lib/api";
import { GlassCard } from "../../../components/GlassCard";

interface Customer {
  id: string;
  name: string;
  phone: string | null;
  email: string | null;
  notes: string | null;
}

interface AvailablePlan {
  plan_id: string;
  name: string;
  data_quota_gb: number | null;
  duration_days: number | null;
  price: number | null;
  source: string | null;
  enabled: boolean;
}

interface Server {
  id: string;
  name: string;
  country_id: string;
  hosting_provider_id: string;
  hostname: string;
  public_ip: string | null;
  status: string;
  capacity: number;
  current_allocation: number;
  health_status: string;
  maintenance: boolean;
}

interface OrderResponse {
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

export default function ResellerCreateOrderPage() {
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [plans, setPlans] = useState<AvailablePlan[]>([]);
  const [servers, setServers] = useState<Server[]>([]);
  const [customerId, setCustomerId] = useState("");
  const [planId, setPlanId] = useState("");
  const [serverId, setServerId] = useState("");
  const [idempotencyKey, setIdempotencyKey] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    apiGet<Customer[]>("/reseller/customers").then(setCustomers).catch(() => setCustomers([]));
    apiGet<AvailablePlan[]>("/plans").then(setPlans).catch(() => setPlans([]));
    apiGet<Server[]>("/reseller/servers").then(setServers).catch(() => setServers([]));
  }, []);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    setSubmitting(true);
    try {
      const order = await apiPost<OrderResponse>("/reseller/orders", {
        customer_id: customerId,
        plan_id: planId,
        server_id: serverId,
        idempotency_key: idempotencyKey || `order-${Date.now()}`,
      });
      setSuccess(`سفارش با شناسه ${order.id} با موفقیت ثبت شد. وضعیت: ${order.status}`);
      setCustomerId("");
      setPlanId("");
      setServerId("");
      setIdempotencyKey("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "خطا در ثبت سفارش");
    } finally {
      setSubmitting(false);
    }
  }

  const enabledPlans = plans.filter((p) => p.enabled && p.price !== null);

  return (
    <div className="stack">
      <div className="topbar">
        <div>
          <h1>ایجاد سفارش خریدار</h1>
          <p>ثبت سفارش اشتراک با استفاده از کیف پول نماینده</p>
        </div>
      </div>

      <GlassCard title="فرم سفارش">
        <form className="stack" onSubmit={handleSubmit}>
          <div>
            <div className="small muted mb">مشتری</div>
            <select className="input" value={customerId} onChange={(e) => setCustomerId(e.target.value)} required>
              <option value="">انتخاب مشتری...</option>
              {customers.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                  {c.phone ? ` - ${c.phone}` : ""}
                </option>
              ))}
            </select>
          </div>

          <div>
            <div className="small muted mb">پلن</div>
            <select className="input" value={planId} onChange={(e) => setPlanId(e.target.value)} required>
              <option value="">انتخاب پلن...</option>
              {enabledPlans.map((p) => (
                <option key={p.plan_id} value={p.plan_id}>
                  {p.name} — {p.data_quota_gb ?? "-"}GB — {p.duration_days ?? "-"} روز — {(p.price || 0).toLocaleString()} تومان
                </option>
              ))}
            </select>
          </div>

          <div>
            <div className="small muted mb">سرور</div>
            <select className="input" value={serverId} onChange={(e) => setServerId(e.target.value)} required>
              <option value="">انتخاب سرور...</option>
              {servers.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.name} — {s.public_ip || s.hostname} — {s.health_status}
                </option>
              ))}
            </select>
          </div>

          <div>
            <div className="small muted mb">کلید یکتا (Idempotency Key)</div>
            <input className="input" value={idempotencyKey} onChange={(e) => setIdempotencyKey(e.target.value)} placeholder="order-..." />
          </div>

          {error && <div className="badge badge-danger">⚠️ {error}</div>}
          {success && <div className="badge badge-success">✅ {success}</div>}

          <div className="row">
            <button className="btn btn-primary" type="submit" disabled={submitting || !customerId || !planId || !serverId}>
              {submitting ? "در حال ثبت..." : "ثبت سفارش"}
            </button>
          </div>
        </form>
      </GlassCard>
    </div>
  );
}
