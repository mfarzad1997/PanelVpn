import type { ReactNode } from "react";
import Link from "next/link";

/**
 * Admin shell layout: fixed sidebar (rtl) + main content area.
 */
export default function AdminLayout({ children }: { children: ReactNode }) {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          Panel<span>Vpn</span>
        </div>
        <nav>
          <Link href="/admin">📊 داشبورد</Link>
          <Link href="/admin/orders">📦 سفارشات</Link>
          <Link href="/admin/resellers">👥 نمایندگان</Link>
          <Link href="/admin/plans">💎 پلن‌ها</Link>
          <Link href="/admin/servers">🖥 سرورها</Link>
        </nav>
      </aside>
      <main className="content">{children}</main>
    </div>
  );
}
