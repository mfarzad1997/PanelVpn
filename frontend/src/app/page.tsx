"use client";

import { useEffect } from "react";
import { getRole, getToken } from "../lib/api";

export default function Home() {
  useEffect(() => {
    const role = getRole();
    const target = getToken() && role === "SUPER_ADMIN" ? "/admin" : getToken() && role === "RESELLER" ? "/reseller" : "/admin/login";
    window.location.replace(target);
  }, []);

  return <main className="center" style={{ minHeight: "100vh" }}>در حال انتقال به صفحه ورود...</main>;
}
