"use client";

import { useEffect, useState } from "react";
import { apiGet, apiPatch, apiPost } from "../../../lib/api";
import { GlassCard } from "../../../components/GlassCard";

interface Customer {
  id: string;
  name: string;
  phone: string | null;
  email: string | null;
  notes: string | null;
}

interface CustomerCreateRequest {
  name: string;
  phone: string | null;
  email: string | null;
  notes: string | null;
}

export default function ResellerCustomersPage() {
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [loading, setLoading] = useState(true);
  const [createOpen, setCreateOpen] = useState(false);
  const [editTarget, setEditTarget] = useState<Customer | null>(null);
  const [form, setForm] = useState<CustomerCreateRequest>({ name: "", phone: null, email: null, notes: null });

  useEffect(() => {
    apiGet<Customer[]>("/reseller/customers").then(setCustomers).catch(() => setCustomers([]));
    setLoading(false);
  }, []);

  async function doCreate() {
    await apiPost<Customer>("/reseller/customers", form);
    setCreateOpen(false);
    setForm({ name: "", phone: null, email: null, notes: null });
    apiGet<Customer[]>("/reseller/customers").then(setCustomers);
  }

  async function doUpdate() {
    if (!editTarget) return;
    await apiPatch<Customer>(`/reseller/customers/${editTarget.id}`, form);
    setEditTarget(null);
    apiGet<Customer[]>("/reseller/customers").then(setCustomers);
  }

  const fields = (target: Customer | null) => (
    <>
      <input className="input" placeholder="نام مشتری" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
      <input className="input" placeholder="تلفن" value={form.phone || ""} onChange={(e) => setForm({ ...form, phone: e.target.value || null })} />
      <input className="input" placeholder="ایمیل" value={form.email || ""} onChange={(e) => setForm({ ...form, email: e.target.value || null })} />
      <textarea className="input" placeholder="یادداشت‌ها" value={form.notes || ""} onChange={(e) => setForm({ ...form, notes: e.target.value || null })} />
      <div className="row mt">
        <button className="btn btn-primary" onClick={target ? doUpdate : doCreate}>{target ? "ذخیره تغییرات" : "ایجاد مشتری"}</button>
        <button
          className="btn btn-ghost"
          onClick={() => {
            setCreateOpen(false);
            setEditTarget(null);
            setForm({ name: "", phone: null, email: null, notes: null });
          }}
        >
          بستن
        </button>
      </div>
    </>
  );

  return (
    <div className="stack">
      <div className="topbar">
        <div>
          <h1>مدیریت مشتریان</h1>
          <p>ایجاد و ویرایش مشتریان فروشنده</p>
        </div>
        <button
          className="btn btn-primary"
          onClick={() => {
            setCreateOpen(true);
            setEditTarget(null);
            setForm({ name: "", phone: null, email: null, notes: null });
          }}
        >
          ➕ افزودن مشتری
        </button>
      </div>

      <GlassCard title="لیست مشتریان" subtitle="مشتریان ثبت‌شده برای این نماینده">
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>نام</th>
                <th>تلفن</th>
                <th>ایمیل</th>
                <th>یادداشت</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {customers.map((c) => (
                <tr key={c.id}>
                  <td>{c.name}</td>
                  <td>{c.phone || "-"}</td>
                  <td>{c.email || "-"}</td>
                  <td>{c.notes || "-"}</td>
                  <td>
                    <button
                      className="btn"
                      onClick={() => {
                        setEditTarget(c);
                        setForm({ name: c.name, phone: c.phone, email: c.email, notes: c.notes });
                      }}
                    >
                      ویرایش
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {customers.length === 0 && <div className="muted">هیچ مشتری ثبت نشده است.</div>}
        </div>
      </GlassCard>

      {createOpen && (
        <div className="modal-overlay" onClick={() => setCreateOpen(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3 className="page-title">افزودن مشتری</h3>
            <div className="stack mt">{fields(null)}</div>
          </div>
        </div>
      )}

      {editTarget && (
        <div className="modal-overlay" onClick={() => setEditTarget(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3 className="page-title">ویرایش مشتری</h3>
            <div className="stack mt">{fields(editTarget)}</div>
          </div>
        </div>
      )}

      {loading && <div className="muted">در حال بارگذاری...</div>}
    </div>
  );
}
