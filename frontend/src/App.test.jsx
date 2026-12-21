import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import App from "./App.jsx";
import { AuthProvider } from "./context/AuthContext.jsx";
import { api } from "./api.js";

vi.mock("./api.js", () => ({
  api: {
    health: vi.fn(),
    listProducts: vi.fn(),
    categories: vi.fn(),
    getProduct: vi.fn(),
    listFarmers: vi.fn(),
    getFarmer: vi.fn(),
    myFarm: vi.fn(),
    myProducts: vi.fn(),
    login: vi.fn(),
    register: vi.fn(),
    logout: vi.fn(),
    me: vi.fn(),
    createProduct: vi.fn(),
    updateProduct: vi.fn(),
    deleteProduct: vi.fn(),
  },
}));

function renderApp(path = "/") {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <AuthProvider>
        <App />
      </AuthProvider>
    </MemoryRouter>,
  );
}

const farmer = {
  id: 1,
  name: "Ramesh Gowda",
  email: "ramesh@example.com",
  role: "farmer",
  farmer: { id: 1, farm_name: "Green Valley Farm", location: "Kundapura" },
};

const product = {
  id: 7,
  name: "Fresh Tomatoes",
  category: "Vegetables",
  price: 40,
  unit: "kg",
  image_url: "",
  farmer_id: 1,
  farmer: { id: 1, farm_name: "Green Valley Farm", location: "Kundapura" },
};

beforeEach(() => {
  api.me.mockRejectedValue(new Error("Not authenticated"));
  api.listProducts.mockResolvedValue([]);
  api.categories.mockResolvedValue([]);
  api.listFarmers.mockResolvedValue([]);
});

describe("App", () => {
  it("renders the home page and product grid", async () => {
    api.listProducts.mockResolvedValue([product]);

    renderApp("/");

    expect(
      screen.getByRole("heading", {
        name: /Connecting local farmers with their community/i,
      }),
    ).toBeVisible();
    expect(
      await screen.findByRole("heading", { name: "Fresh Tomatoes" }),
    ).toBeVisible();
    expect(api.listProducts).toHaveBeenCalledWith({ limit: 6 });
  });

  it("shows login and registration links for anonymous visitors", async () => {
    renderApp("/");

    const navbar = within(screen.getByRole("banner"));
    expect(await navbar.findByRole("link", { name: "Log in" })).toHaveAttribute(
      "href",
      "/login",
    );
    expect(
      navbar.getByRole("link", { name: /Join as farmer/i }),
    ).toHaveAttribute("href", "/register");
  });

  it("logs in and navigates consumers to the market", async () => {
    api.login.mockResolvedValue({
      user: {
        id: 2,
        name: "Asha Shetty",
        email: "asha@example.com",
        role: "consumer",
      },
    });
    const user = userEvent.setup();

    renderApp("/login");

    await user.type(screen.getByLabelText("Email"), "asha@example.com");
    await user.type(screen.getByLabelText("Password"), "consumer123");
    await user.click(screen.getByRole("button", { name: "Log in" }));

    expect(api.login).toHaveBeenCalledWith("asha@example.com", "consumer123");
    expect(
      await screen.findByRole("heading", { name: /Fresh produce near you/i }),
    ).toBeVisible();
  });

  it("shows farmer navigation and logs out", async () => {
    api.me.mockResolvedValue(farmer);
    api.logout.mockResolvedValue({ status: "ok" });
    const user = userEvent.setup();

    renderApp("/");

    expect(
      await screen.findByRole("link", { name: "Dashboard" }),
    ).toHaveAttribute("href", "/dashboard");
    expect(screen.getByText("Ramesh")).toBeVisible();

    await user.click(screen.getByRole("button", { name: "Log out" }));

    expect(api.logout).toHaveBeenCalledTimes(1);
    expect(
      await within(screen.getByRole("banner")).findByRole("link", {
        name: "Log in",
      }),
    ).toBeVisible();
  });

  it("redirects anonymous users away from the farmer dashboard", async () => {
    renderApp("/dashboard");

    expect(
      await screen.findByRole("heading", { name: /Log in to FMIS/i }),
    ).toBeVisible();
  });

  it("blocks consumers from the farmer dashboard", async () => {
    api.me.mockResolvedValue({
      id: 2,
      name: "Asha Shetty",
      email: "asha@example.com",
      role: "consumer",
    });

    renderApp("/dashboard");

    expect(
      await screen.findByText(/only available to farmer accounts/i),
    ).toBeVisible();
  });
});
