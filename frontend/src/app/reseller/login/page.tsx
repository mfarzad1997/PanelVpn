"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { login } from "../../../lib/api";

export default function ResellerLoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const data = await login(email, password);
      router.push("/reseller");
    } catch (err) {
      setError(err instanceof Error ? err.message : "خطا در ورود");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="center" style={{ minHeight: "100vh" }}>
      <div className="glass-card" style={{ width: "100%", maxWidth: 420 }}>
        <h3 className="page-title">ورود نماینده</h3>
        <p className="page-sub mb">پنل فروش نمایندگان PanelVpn</p>
        <form className="stack" onSubmit={handleSubmit}>
          <input className="input" type="email" placeholder="ایمیل" value={email} onChange={(e) => setEmail(e.target.value)} required />
          <input className="input" type="password" placeholder="رمز عبور" value={password} onChange={(e) => setPassword(e.target.value)} required />
          {error && <div className="badge badge-danger">{error}</div>}
          <button className="btn btn-primary" type="submit" disabled={loading}>
            {loading ? "در حال ورود..." : "ورود"}
          </button>
        </form>
      </div>
    </div>
  );
}
