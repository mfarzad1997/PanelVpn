const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

/**
 * Read the bearer token from localStorage (client-side only).
 */
export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem("panelvpn_token");
}

/**
 * Persist or remove the bearer token in localStorage.
 */
export function setToken(token: string | null) {
  if (typeof window === "undefined") return;
  if (token) window.localStorage.setItem("panelvpn_token", token);
  else window.localStorage.removeItem("panelvpn_token");
}

/**
 * Internal fetch wrapper: attaches Bearer token, parses JSON, throws on error.
 */
async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const token = getToken();
  const res = await fetch(`${API_BASE}/api/v1${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options?.headers || {}),
    },
  });
  const body = await res.json().catch(() => (null));
  if (!res.ok) {
    throw new Error(typeof body?.detail === "string" ? body.detail : `Request failed with status ${res.status}`);
  }
  return body as T;
}

/**
 * GET request with auth.
 */
export async function apiGet<T>(path: string): Promise<T> {
  return apiFetch<T>(path, { method: "GET" });
}

/**
 * POST request with auth and JSON body.
 */
export async function apiPost<T>(path: string, payload?: unknown): Promise<T> {
  return apiFetch<T>(path, { method: "POST", body: JSON.stringify(payload ?? {}) });
}

/**
 * PATCH request with auth and JSON body.
 */
export async function apiPatch<T>(path: string, payload?: unknown): Promise<T> {
  return apiFetch<T>(path, { method: "PATCH", body: JSON.stringify(payload ?? {}) });
}

/**
 * PUT request with auth and JSON body.
 */
export async function apiPut<T>(path: string, payload?: unknown): Promise<T> {
  return apiFetch<T>(path, { method: "PUT", body: JSON.stringify(payload ?? {}) });
}

/**
 * Login with email/password; stores the JWT in localStorage.
 */
export async function login(email: string, password: string): Promise<{ access_token: string; token_type: string; role: string }> {
  const res = await fetch(`${API_BASE}/api/v1/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  const body = await res.json().catch(() => null);
  if (!res.ok) throw new Error(typeof body?.detail === "string" ? body.detail : "Invalid credentials");
  const data = body as { access_token: string; token_type: string; role: string };
  setToken(data.access_token);
  return data;
}

/**
 * Logout: remove token from localStorage.
 */
export function logout() {
  setToken(null);
}
