import type { ReactNode } from "react";
import Link from "next/link";

/**
 * Reseller shell layout: fixed sidebar (rtl) + main content area.
 */
export default function ResellerLayout({ children }: { children: ReactNode }) {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          Panel<span>Vpn</span>
        </div>
        <nav>
          <Link href="/reseller">📊 داشبورد</Link>
          <Link href="/reseller/wallet">👛 کیف پول</Link>
          <Link href="/reseller/customers">👥 مشتریان</Link>
          <Link href="/reseller/subscriptions">🔑 اشتراک‌ها</Link>
          <Link href="/reseller/orders">📦 سفارشات</Link>
          <Link href="/reseller/create-order">🛒 خریدار</Link>
        </nav>
      </aside>
      <main className="content">{children}</main>
    </div>
  );
}
