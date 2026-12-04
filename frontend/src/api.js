const BASE = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");
const TOKEN_KEY = "fmis_token";

export const getToken = () => localStorage.getItem(TOKEN_KEY);

export const setToken = (token) => {
  if (token) localStorage.setItem(TOKEN_KEY, token);
  else localStorage.removeItem(TOKEN_KEY);
};

async function request(path, { method = "GET", body, form = false, auth = true } = {}) {
  const headers = {};
  if (body !== undefined) {
    headers["Content-Type"] = form
      ? "application/x-www-form-urlencoded"
      : "application/json";
  }

  const token = getToken();
  if (auth && token) headers.Authorization = `Bearer ${token}`;

  const response = await fetch(`${BASE}${path}`, {
    method,
    headers,
    body:
      body === undefined ? undefined : form ? body : JSON.stringify(body),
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
    if (response.status === 401) setToken(null);
    throw new Error(message);
  }

  if (response.status === 204) return null;
  return response.json();
}

export const api = {
  health: () => request("/api/health", { auth: false }),

  listProducts(params = {}) {
    const query = new URLSearchParams();
    for (const [key, value] of Object.entries(params)) {
      if (value !== undefined && value !== null && value !== "") {
        query.set(key, value);
      }
    }
    const qs = query.toString();
    return request(`/api/products${qs ? `?${qs}` : ""}`, { auth: false });
  },

  categories: () => request("/api/products/categories", { auth: false }),

  getProduct: (id) => request(`/api/products/${id}`, { auth: false }),

  listFarmers: () => request("/api/farmers", { auth: false }),

  getFarmer: (id) => request(`/api/farmers/${id}`, { auth: false }),

  myFarm: () => request("/api/farmers/me"),

  myProducts: () => request("/api/farmers/me/products"),

  login(email, password) {
    const form = new URLSearchParams({ username: email, password });
    return request("/api/auth/login", {
      method: "POST",
      body: form,
      form: true,
      auth: false,
    });
  },

  register(payload) {
    return request("/api/auth/register", {
      method: "POST",
      body: payload,
      auth: false,
    });
  },

  me: () => request("/api/auth/me"),

  createProduct: (payload) =>
    request("/api/products", { method: "POST", body: payload }),

  updateProduct: (id, payload) =>
    request(`/api/products/${id}`, { method: "PATCH", body: payload }),

  deleteProduct: (id) =>
    request(`/api/products/${id}`, { method: "DELETE" }),
};
