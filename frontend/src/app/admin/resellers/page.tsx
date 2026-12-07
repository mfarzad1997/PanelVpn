"use client";

import { useEffect, useState } from "react";
import { apiGet, apiPost } from "../../../lib/api";
import { GlassCard } from "../../../components/GlassCard";
import { StatusBadge } from "../../../components/StatusBadge";

interface ResellerRow {
  reseller_id: string;
  user_id: string;
  company_name: string;
  email: string | null;
  balance: number;
  status: string | null;
}

interface PlanRow {
  id: string;
  name: string;
  data_quota_gb: number | null;
  duration_days: number | null;
  default_purchase_price: number;
  fallback_pricing_enabled: boolean;
  is_active: boolean;
}

export default function AdminResellersPage() {
  const [resellers, setResellers] = useState<ResellerRow[]>([]);
  const [plans, setPlans] = useState<PlanRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [creditTarget, setCreditTarget] = useState<ResellerRow | null>(null);
  const [debitTarget, setDebitTarget] = useState<ResellerRow | null>(null);
  const [creditAmount, setCreditAmount] = useState("100");
  const [debitAmount, setDebitAmount] = useState("50");
  const [createOpen, setCreateOpen] = useState(false);
  const [newReseller, setNewReseller] = useState({ email: "", password: "", company_name: "" });

  useEffect(() => {
    apiGet<ResellerRow[]>("/admin/resellers").then(setResellers).catch(() => setResellers([]));
    apiGet<PlanRow[]>("/admin/plans").then(setPlans).catch(() => setPlans([]));
    setLoading(false);
  }, []);

  async function doCredit() {
    if (!creditTarget) return;
    await apiPost(`/admin/resellers/${creditTarget.reseller_id}/wallet/credit`, { amount: Number(creditAmount), description: "Dashboard credit" });
    setCreditTarget(null);
  }

  async function doDebit() {
    if (!debitTarget) return;
    await apiPost(`/admin/resellers/${debitTarget.reseller_id}/wallet/debit`, { amount: Number(debitAmount), description: "Dashboard debit" });
    setDebitTarget(null);
  }

  async function doCreate() {
    await apiPost("/admin/resellers", newReseller);
    setCreateOpen(false);
    setNewReseller({ email: "", password: "", company_name: "" });
  }

  return (
    <div className="stack">
      <div className="topbar">
        <div>
          <h1>مدیریت نمایندگان</h1>
          <p>ایجاد نماینده، شارژ/کسر کیف پول و تنظیم قیمت</p>
        </div>
        <button className="btn btn-primary" onClick={() => setCreateOpen(true)}>➕ ایجاد نماینده</button>
      </div>

      <GlassCard title="لیست نمایندگان" subtitle="موجودیتامنه">
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>شرکت</th>
                <th>ایمیل</th>
                <th>موجودی (تومان)</th>
                <th>اقدامات</th>
              </tr>
            </thead>
            <tbody>
              {resellers.map((r) => (
                <tr key={r.reseller_id}>
                  <td>{r.company_name}</td>
                  <td>{r.email || r.user_id}</td>
                  <td>{(r.balance || 0).toLocaleString()}</td>
                  <td>
                    <div className="row">
                      <button className="btn" onClick={() => setCreditTarget(r)}>💳 شارژ</button>
                      <button className="btn btn-danger" onClick={() => setDebitTarget(r)}>💸 کسر</button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {resellers.length === 0 && <div className="muted">هیچ نماینده‌ای یافت نشد.</div>}
        </div>
      </GlassCard>

      {creditTarget && (
        <div className="modal-overlay" onClick={() => setCreditTarget(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3 className="page-title">شارژ کیف پول</h3>
            <div className="stack mt">
              <div className="muted">مقدار (تومان)</div>
              <input className="input" type="number" value={creditAmount} onChange={(e) => setCreditAmount(e.target.value)} />
              <div className="row mt">
                <button className="btn btn-primary" onClick={doCredit}>تایید شارژ</button>
                <button className="btn btn-ghost" onClick={() => setCreditTarget(null)}>بستن</button>
              </div>
            </div>
          </div>
        </div>
      )}

      {debitTarget && (
        <div className="modal-overlay" onClick={() => setDebitTarget(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3 className="page-title">کسر از کیف پول</h3>
            <div className="stack mt">
              <div className="muted">مقدار (تومان)</div>
              <input className="input" type="number" value={debitAmount} onChange={(e) => setDebitAmount(e.target.value)} />
              <div className="row mt">
                <button className="btn btn-danger" onClick={doDebit}>تایید کسر</button>
                <button className="btn btn-ghost" onClick={() => setDebitTarget(null)}>بستن</button>
              </div>
            </div>
          </div>
        </div>
      )}

      {createOpen && (
        <div className="modal-overlay" onClick={() => setCreateOpen(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3 className="page-title">ایجاد نماینده جدید</h3>
            <div className="stack mt">
              <input className="input" placeholder="ایمیل" value={newReseller.email} onChange={(e) => setNewReseller({ ...newReseller, email: e.target.value })} />
              <input className="input" placeholder="رمز عبور" type="password" value={newReseller.password} onChange={(e) => setNewReseller({ ...newReseller, password: e.target.value })} />
              <input className="input" placeholder="نام شرکت" value={newReseller.company_name} onChange={(e) => setNewReseller({ ...newReseller, company_name: e.target.value })} />
              <div className="row mt">
                <button className="btn btn-primary" onClick={doCreate}>ایجاد</button>
                <button className="btn btn-ghost" onClick={() => setCreateOpen(false)}>بستن</button>
              </div>
            </div>
          </div>
        </div>
      )}

      {loading && <div className="muted">در حال بارگذاری...</div>}
    </div>
  );
}
