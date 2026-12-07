"use client";

import { useEffect, useState } from "react";
import { apiGet, apiPost, apiPatch } from "../../../lib/api";
import { GlassCard } from "../../../components/GlassCard";

interface ServerRow {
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

interface CountryRow {
  id: string;
  name: string;
  code: string;
}

interface ProviderRow {
  id: string;
  name: string;
  description: string;
}

export default function AdminServersPage() {
  const [servers, setServers] = useState<ServerRow[]>([]);
  const [countries, setCountries] = useState<CountryRow[]>([]);
  const [providers, setProviders] = useState<ProviderRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [createOpen, setCreateOpen] = useState(false);
  const [form, setForm] = useState({ name: "", country_id: "", hosting_provider_id: "", hostname: "", public_ip: "", status: "ACTIVE", capacity: "5", health_status: "HEALTHY", maintenance: false });

  useEffect(() => {
    apiGet<ServerRow[]>("/admin/servers").then(setServers).catch(() => setServers([]));
    apiGet<CountryRow[]>("/admin/countries").then(setCountries).catch(() => setCountries([]));
    apiGet<ProviderRow[]>("/admin/providers").then(setProviders).catch(() => setProviders([]));
    setLoading(false);
  }, []);

  async function doCreate() {
    await apiPost("/admin/servers", {
      name: form.name,
      country_id: form.country_id,
      hosting_provider_id: form.hosting_provider_id,
      hostname: form.hostname,
      public_ip: form.public_ip || null,
      status: form.status,
      capacity: Number(form.capacity) || 0,
      current_allocation: 0,
      health_status: form.health_status,
      maintenance: form.maintenance,
    });
    setCreateOpen(false);
    setForm({ name: "", country_id: "", hosting_provider_id: "", hostname: "", public_ip: "", status: "ACTIVE", capacity: "5", health_status: "HEALTHY", maintenance: false });
  }

  async function doUpdate(server: ServerRow) {
    await apiPatch(`/admin/servers/${server.id}`, { status: server.status, capacity: server.capacity, current_allocation: server.current_allocation, health_status: server.health_status, maintenance: server.maintenance });
  }

  return (
    <div className="stack">
      <div className="topbar">
        <div>
          <h1>مدیریت سرورها</h1>
          <p>ایجاد و وضعیت‌دهی سرورهای تستی</p>
        </div>
        <button className="btn btn-primary" onClick={() => setCreateOpen(true)}>➕ افزودن سرور</button>
      </div>

      <GlassCard>
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>نام</th>
                <th>کشوری</th>
                <th>پلتفرم</th>
                <th>وضعیت</th>
                <th>ظرفیت</th>
                <th>تخصیص</th>
                <th>سلامت</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {servers.map((server) => (
                <tr key={server.id}>
                  <td>{server.name}</td>
                  <td>{server.country_id}</td>
                  <td>{server.hosting_provider_id}</td>
                  <td>{server.status}</td>
                  <td>{server.capacity}</td>
                  <td>{server.current_allocation}</td>
                  <td>{server.health_status}</td>
                  <td>
                    <button className="btn" onClick={() => doUpdate(server)}>به‌روزرسانی</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {servers.length === 0 && <div className="muted">سریلی یافت نشد.</div>}
        </div>
      </GlassCard>

      {createOpen && (
        <div className="modal-overlay" onClick={() => setCreateOpen(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3 className="page-title">افزودن سرور</h3>
            <div className="stack mt">
              <input className="input" placeholder="نام سرور" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
              <div className="row">
                <select className="input" value={form.country_id} onChange={(e) => setForm({ ...form, country_id: e.target.value })}>
                  {countries.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
                </select>
                <select className="input" value={form.hosting_provider_id} onChange={(e) => setForm({ ...form, hosting_provider_id: e.target.value })}>
                  {providers.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
                </select>
              </div>
              <input className="input" placeholder="Hostname" value={form.hostname} onChange={(e) => setForm({ ...form, hostname: e.target.value })} />
              <input className="input" placeholder="Public IP" value={form.public_ip} onChange={(e) => setForm({ ...form, public_ip: e.target.value })} />
              <div className="row">
                <input className="input" type="number" placeholder="ظرفیت" value={form.capacity} onChange={(e) => setForm({ ...form, capacity: e.target.value })} />
                <select className="input" value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })}>
                  <option value="ACTIVE">ACTIVE</option>
                  <option value="MAINTENANCE">MAINTENANCE</option>
                  <option value="DISABLED">DISABLED</option>
                  <option value="FULL">FULL</option>
                  <option value="UNHEALTHY">UNHEALTHY</option>
                </select>
              </div>
              <div className="row mt">
                <button className="btn btn-primary" onClick={doCreate}>ایجاد سرور</button>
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
