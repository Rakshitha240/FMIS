const BASE = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");
const CSRF_COOKIE = import.meta.env.VITE_CSRF_COOKIE || "fmis_csrf";
const CSRF_HEADER = import.meta.env.VITE_CSRF_HEADER || "X-CSRF-Token";
const SAFE_METHODS = new Set(["GET", "HEAD", "OPTIONS"]);

function getCsrfToken() {
  const cookie = document.cookie
    .split(";")
    .map((part) => part.trim())
    .find((part) => part.startsWith(`${CSRF_COOKIE}=`));
  return cookie ? decodeURIComponent(cookie.slice(CSRF_COOKIE.length + 1)) : null;
}

async function request(path, { method = "GET", body, form = false } = {}) {
  const headers = {};
  if (body !== undefined) {
    headers["Content-Type"] = form
      ? "application/x-www-form-urlencoded"
      : "application/json";
  }

  if (!SAFE_METHODS.has(method.toUpperCase())) {
    const csrfToken = getCsrfToken();
    if (csrfToken) headers[CSRF_HEADER] = csrfToken;
  }

  const response = await fetch(`${BASE}${path}`, {
    method,
    headers,
    body: body === undefined ? undefined : form ? body : JSON.stringify(body),
    credentials: "include",
  });

  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const data = await response.json();
      if (typeof data.detail === "string") message = data.detail;
      else if (Array.isArray(data.detail) && data.detail[0]?.msg) {
        message = data.detail[0].msg;
      }
    } catch {
      // Response was not JSON; keep the generic message.
    }
    throw new Error(message);
  }

  if (response.status === 204) return null;
  return response.json();
}

export const api = {
  health: () => request("/api/health"),

  listProducts(params = {}) {
    const query = new URLSearchParams();
    for (const [key, value] of Object.entries(params)) {
      if (value !== undefined && value !== null && value !== "") {
        query.set(key, value);
      }
    }
    const qs = query.toString();
    return request(`/api/products${qs ? `?${qs}` : ""}`);
  },

  categories: () => request("/api/products/categories"),

  getProduct: (id) => request(`/api/products/${id}`),

  listFarmers: () => request("/api/farmers"),

  getFarmer: (id) => request(`/api/farmers/${id}`),

  myFarm: () => request("/api/farmers/me"),

  myProducts: () => request("/api/farmers/me/products"),

  login(email, password) {
    const form = new URLSearchParams({ username: email, password });
    return request("/api/auth/login", {
      method: "POST",
      body: form,
      form: true,
    });
  },

  register(payload) {
    return request("/api/auth/register", {
      method: "POST",
      body: payload,
    });
  },

  logout: () => request("/api/auth/logout", { method: "POST" }),

  me: () => request("/api/auth/me"),

  createProduct: (payload) =>
    request("/api/products", { method: "POST", body: payload }),

  updateProduct: (id, payload) =>
    request(`/api/products/${id}`, { method: "PATCH", body: payload }),

  deleteProduct: (id) =>
    request(`/api/products/${id}`, { method: "DELETE" }),
};
