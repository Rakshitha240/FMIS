import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { api } from "./api.js";

function jsonResponse(data, status = 200) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: vi.fn().mockResolvedValue(data),
  };
}

function lastRequest() {
  const [url, options] = fetch.mock.calls.at(-1);
  return { url, options };
}

beforeEach(() => {
  vi.stubGlobal("fetch", vi.fn());
  document.cookie = "fmis_csrf=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/";
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("api client", () => {
  it("builds product query strings and sends credentials", async () => {
    fetch.mockResolvedValueOnce(jsonResponse([]));

    await api.listProducts({ search: "tomato", category: "", limit: 6 });

    const { url, options } = lastRequest();
    expect(url).toBe("/api/products?search=tomato&limit=6");
    expect(options.method).toBe("GET");
    expect(options.credentials).toBe("include");
    expect(options.headers).toEqual({});
    expect(options.body).toBeUndefined();
  });

  it("posts login credentials as form data", async () => {
    fetch.mockResolvedValueOnce(jsonResponse({ user: { id: 1 } }));

    await api.login("asha@example.com", "secret123");

    const { url, options } = lastRequest();
    expect(url).toBe("/api/auth/login");
    expect(options.method).toBe("POST");
    expect(options.headers["Content-Type"]).toBe(
      "application/x-www-form-urlencoded",
    );
    expect(options.body).toBeInstanceOf(URLSearchParams);
    expect(options.body.get("username")).toBe("asha@example.com");
    expect(options.body.get("password")).toBe("secret123");
    expect(options.credentials).toBe("include");
  });

  it("adds the CSRF header to state-changing requests", async () => {
    document.cookie = "fmis_csrf=csrf-token-value; path=/";
    fetch.mockResolvedValueOnce(jsonResponse({ id: 7 }, 201));

    await api.createProduct({ name: "Tomatoes", price: 40 });

    const { url, options } = lastRequest();
    expect(url).toBe("/api/products");
    expect(options.method).toBe("POST");
    expect(options.headers["X-CSRF-Token"]).toBe("csrf-token-value");
    expect(options.headers["Content-Type"]).toBe("application/json");
    expect(JSON.parse(options.body)).toEqual({ name: "Tomatoes", price: 40 });
  });

  it("does not add the CSRF header to safe requests", async () => {
    document.cookie = "fmis_csrf=csrf-token-value; path=/";
    fetch.mockResolvedValueOnce(jsonResponse([]));

    await api.listProducts();

    const { options } = lastRequest();
    expect(options.headers).not.toHaveProperty("X-CSRF-Token");
  });

  it("surfaces a string error detail from the API", async () => {
    fetch.mockResolvedValueOnce(jsonResponse({ detail: "Product not found" }, 404));

    await expect(api.getProduct(99)).rejects.toThrow("Product not found");
  });

  it("surfaces the first validation error message", async () => {
    fetch.mockResolvedValueOnce(
      jsonResponse({ detail: [{ msg: "Password is too short" }] }, 422),
    );

    await expect(api.login("asha@example.com", "x")).rejects.toThrow(
      "Password is too short",
    );
  });

  it("falls back to a generic message for non-JSON errors", async () => {
    fetch.mockResolvedValueOnce({
      ok: false,
      status: 500,
      json: vi.fn().mockRejectedValue(new Error("not json")),
    });

    await expect(api.listFarmers()).rejects.toThrow("Request failed (500)");
  });

  it("returns null for empty 204 responses", async () => {
    fetch.mockResolvedValueOnce({
      ok: true,
      status: 204,
      json: vi.fn().mockRejectedValue(new Error("no body")),
    });

    await expect(api.deleteProduct(3)).resolves.toBeNull();
  });
});
