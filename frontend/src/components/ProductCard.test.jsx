import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import ProductCard from "./ProductCard.jsx";

const product = {
  id: 7,
  name: "Fresh Tomatoes",
  category: "Vegetables",
  price: 40,
  unit: "kg",
  description: "Vine ripened.",
  image_url: "https://example.com/tomatoes.jpg",
  farmer_id: 1,
  farmer: {
    id: 1,
    farm_name: "Green Valley Farm",
    location: "Kundapura",
    phone: "123",
    bio: "",
  },
};

describe("ProductCard", () => {
  it("shows the product, farm, price, and detail links", () => {
    render(
      <MemoryRouter>
        <ProductCard product={product} />
      </MemoryRouter>,
    );

    expect(screen.getByRole("heading", { name: "Fresh Tomatoes" })).toBeVisible();
    expect(screen.getByText("Vegetables")).toBeVisible();
    expect(
      screen.getByText("Green Valley Farm · Kundapura"),
    ).toBeVisible();
    expect(screen.getByText(/₹40/)).toBeVisible();
    expect(screen.getByText("/ kg")).toBeVisible();
    expect(screen.getByAltText("Fresh Tomatoes")).toHaveAttribute(
      "src",
      product.image_url,
    );

    const links = screen.getAllByRole("link", { name: /fresh tomatoes/i });
    for (const link of links) {
      expect(link).toHaveAttribute("href", "/products/7");
    }
    expect(screen.getByRole("link", { name: "View" })).toHaveAttribute(
      "href",
      "/products/7",
    );
  });
});
