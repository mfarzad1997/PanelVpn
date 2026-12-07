"use client";

import { useEffect, useState } from "react";
import { apiGet, apiPost, apiPatch } from "../../../lib/api";
import { GlassCard } from "../../../components/GlassCard";

interface PlanRow {
  id: string;
  name: string;
  description: string;
  data_quota_gb: number | null;
  duration_days: number | null;
  default_purchase_price: number;
  fallback_pricing_enabled: boolean;
  is_active: boolean;
}

export default function AdminPlansPage() {
  const [plans, setPlans] = useState<PlanRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [createOpen, setCreateOpen] = useState(false);
  const [editTarget, setEditTarget] = useState<PlanRow | null>(null);
  const [form, setForm] = useState({ name: "", description: "", data_quota_gb: "60", duration_days: "30", default_purchase_price: "60", fallback_pricing_enabled: true, is_active: true });

  useEffect(() => {
    apiGet<PlanRow[]>("/admin/plans").then(setPlans).catch(() => setPlans([]));
    setLoading(false);
  }, []);

  async function doCreate() {
    await apiPost("/admin/plans", {
      name: form.name,
      description: form.description,
      data_quota_gb: Number(form.data_quota_gb) || null,
      duration_days: Number(form.duration_days) || null,
      default_purchase_price: Number(form.default_purchase_price) || 0,
      fallback_pricing_enabled: form.fallback_pricing_enabled,
      is_active: form.is_active,
    });
    setCreateOpen(false);
    setForm({ name: "", description: "", data_quota_gb: "60", duration_days: "30", default_purchase_price: "60", fallback_pricing_enabled: true, is_active: true });
  }

  async function doUpdate() {
    if (!editTarget) return;
    await apiPatch(`/admin/plans/${editTarget.id}`, {
      name: form.name,
      description: form.description,
      data_quota_gb: Number(form.data_quota_gb) || null,
      duration_days: Number(form.duration_days) || null,
      default_purchase_price: Number(form.default_purchase_price) || 0,
      fallback_pricing_enabled: form.fallback_pricing_enabled,
      is_active: form.is_active,
    });
    setEditTarget(null);
  }

  const formFields = (target: PlanRow | null) => (
    <>
      <input className="input" placeholder="نام پلن" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
      <input className="input" placeholder="توضیحات" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
      <div className="row">
        <input className="input" type="number" placeholder="حجم داده (GB)" value={form.data_quota_gb} onChange={(e) => setForm({ ...form, data_quota_gb: e.target.value })} />
        <input className="input" type="number" placeholder="مدت (روز)" value={form.duration_days} onChange={(e) => setForm({ ...form, duration_days: e.target.value })} />
        <input className="input" type="number" placeholder="قیمت پایه (تومان)" value={form.default_purchase_price} onChange={(e) => setForm({ ...form, default_purchase_price: e.target.value })} />
      </div>
      <label className="row small muted">
        <input type="checkbox" checked={form.fallback_pricing_enabled} onChange={(e) => setForm({ ...form, fallback_pricing_enabled: e.target.checked })} /> فعال بودن fallback
      </label>
      <label className="row small muted">
        <input type="checkbox" checked={form.is_active} onChange={(e) => setForm({ ...form, is_active: e.target.checked })} /> فعال بودن پلن
      </label>
      <div className="row mt">
        <button className="btn btn-primary" onClick={editTarget ? doUpdate : doCreate}>{editTarget ? "ذخیره تغییرات" : "ایجاد پلن"}</button>
        <button className="btn btn-ghost" onClick={() => { setCreateOpen(false); setEditTarget(null); }}>بستن</button>
      </div>
    </>
  );

  return (
    <div className="stack">
      <div className="topbar">
        <div>
          <h1>مدیریت پلن‌ها</h1>
          <p>ایجاد و ویرایش پلن‌ها و قیمت‌گذاری</p>
        </div>
        <button className="btn btn-primary" onClick={() => { setCreateOpen(true); setEditTarget(null); setForm({ name: "", description: "", data_quota_gb: "60", duration_days: "30", default_purchase_price: "60", fallback_pricing_enabled: true, is_active: true }); }}>➕ ایجاد پلن</button>
      </div>

      <GlassCard>
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>نام</th>
                <th>حجم داده</th>
                <th>مدت</th>
                <th>قیمت پایه</th>
                <th>Fallback</th>
                <th>وضعیت</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {plans.map((plan) => (
                <tr key={plan.id}>
                  <td>{plan.name}</td>
                  <td>{plan.data_quota_gb ?? "-"}</td>
                  <td>{plan.duration_days ?? "-"}</td>
                  <td>{plan.default_purchase_price.toLocaleString()}</td>
                  <td>{plan.fallback_pricing_enabled ? "فعال" : "غیرفعال"}</td>
                  <td>{plan.is_active ? "فعال" : "غیرفعال"}</td>
                  <td>
                    <button className="btn" onClick={() => { setEditTarget(plan); setForm({ name: plan.name, description: plan.description, data_quota_gb: plan.data_quota_gb?.toString() || "60", duration_days: plan.duration_days?.toString() || "30", default_purchase_price: plan.default_purchase_price.toString(), fallback_pricing_enabled: plan.fallback_pricing_enabled, is_active: plan.is_active }); }}>
                      ویرایش
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {plans.length === 0 && <div className="muted">پلنی ساخته نشده است.</div>}
        </div>
      </GlassCard>

      {createOpen && (
        <div className="modal-overlay" onClick={() => setCreateOpen(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3 className="page-title">ایجاد پلن</h3>
            <div className="stack mt">{formFields(null)}</div>
          </div>
        </div>
      )}

      {editTarget && (
        <div className="modal-overlay" onClick={() => setEditTarget(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3 className="page-title">ویرایش پلن</h3>
            <div className="stack mt">{formFields(editTarget)}</div>
          </div>
        </div>
      )}

      {loading && <div className="muted">در حال بارگذاری...</div>}
    </div>
  );
}
