"use client";

import { useEffect, useState } from "react";
import { apiGet } from "../../../lib/api";
import { GlassCard } from "../../../components/GlassCard";

interface WalletResponse {
  balance: number;
}

interface Transaction {
  id: string;
  type: string;
  amount: number;
  balance_after: number;
  actor_id: string;
  reference: string;
  description: string;
  created_at: string;
}

const typeLabels: Record<string, string> = {
  CREDIT: "شارژ",
  DEBIT: "کسر",
  REFUND: "برگشت",
};

export default function ResellerWalletPage() {
  const [wallet, setWallet] = useState<WalletResponse | null>(null);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiGet<WalletResponse>("/reseller/wallet")
      .then(setWallet)
      .catch(() => setWallet(null));
    apiGet<Transaction[]>("/reseller/wallet/transactions")
      .then(setTransactions)
      .catch(() => setTransactions([]));
    setLoading(false);
  }, []);

  const totalInflow = transactions
    .filter((t) => t.type === "CREDIT" || t.type === "REFUND")
    .reduce((sum, t) => sum + Math.abs(t.amount || 0), 0);
  const totalOutflow = transactions
    .filter((t) => t.type === "DEBIT")
    .reduce((sum, t) => sum + Math.abs(t.amount || 0), 0);

  const formatAmount = (value: number) => (value || 0).toLocaleString();

  return (
    <div className="stack">
      <div className="topbar">
        <div>
          <h1>کیف پول</h1>
          <p>موجودی و تاریخچه تراکنش‌های مالی</p>
        </div>
      </div>

      <div className="grid-stats">
        <div className="glass-card stat-card">
          <div className="row">
            <div className="stat-icon">👛</div>
            <div className="stat-label">موجودی فعلی (تومان)</div>
          </div>
          <div className="stat-value">{(wallet?.balance || 0).toLocaleString()}</div>
        </div>
        <div className="glass-card stat-card">
          <div className="row">
            <div className="stat-icon">📈</div>
            <div className="stat-label">کل ورودی (تومان)</div>
          </div>
          <div className="stat-value">{formatAmount(totalInflow)}</div>
        </div>
        <div className="glass-card stat-card">
          <div className="row">
            <div className="stat-icon">📉</div>
            <div className="stat-label">کل خروجی (تومان)</div>
          </div>
          <div className="stat-value">{formatAmount(totalOutflow)}</div>
        </div>
      </div>

      <GlassCard title="موجودی کیف پول" subtitle="برای خرید اشتراک">
        <div className="value" style={{ fontSize: 38, fontWeight: 800 }}>
          {(wallet?.balance || 0).toLocaleString()} <span className="muted small">تومان</span>
        </div>
      </GlassCard>

      <GlassCard title="تاریخچه تراکنش‌ها" subtitle="شارژ، کسر و برگشت">
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>نوع</th>
                <th>مقدار (تومان)</th>
                <th>موجودی بعد از تراکنش</th>
                <th>توضیحات</th>
                <th>تاریخ</th>
              </tr>
            </thead>
            <tbody>
              {transactions.map((t) => (
                <tr key={t.id}>
                  <td>
                    <span className={`badge ${t.type === "CREDIT" ? "badge-success" : t.type === "DEBIT" ? "badge-danger" : "badge-warning"}`}>
                      {typeLabels[t.type] || t.type}
                    </span>
                  </td>
                  <td>{(t.amount || 0).toLocaleString()}</td>
                  <td>{(t.balance_after || 0).toLocaleString()}</td>
                  <td>{t.description || "-"}</td>
                  <td>{t.created_at}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {transactions.length === 0 && <div className="muted">هیچ تراکنشی ثبت نشده است.</div>}
        </div>
      </GlassCard>

      {loading && <div className="muted">در حال بارگذاری...</div>}
    </div>
  );
}
