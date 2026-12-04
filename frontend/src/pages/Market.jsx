import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { api } from "../api.js";
import ProductCard from "../components/ProductCard.jsx";
import EmptyState from "../components/EmptyState.jsx";

export default function Market() {
  const [searchParams] = useSearchParams();
  const [term, setTerm] = useState(searchParams.get("q") || "");
  const [category, setCategory] = useState("");
  const [categories, setCategories] = useState([]);
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api.categories().then(setCategories).catch(() => setCategories([]));
  }, []);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);

    const timer = setTimeout(() => {
      api
        .listProducts({ search: term.trim(), category })
        .then((data) => {
          if (!cancelled) {
            setProducts(data);
            setError("");
          }
        })
        .catch((err) => {
          if (!cancelled) setError(err.message);
        })
        .finally(() => {
          if (!cancelled) setLoading(false);
        });
    }, 250);

    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [term, category]);

  function clearFilters() {
    setTerm("");
    setCategory("");
  }

  const hasFilters = term.trim() || category;

  return (
    <div className="container page-section">
      <div className="section-heading section-heading-left">
        <span className="eyebrow">Local market</span>
        <h1>Fresh produce near you</h1>
        <p>Search by product, category, or farm to compare today's prices.</p>
      </div>

      <div className="filter-bar">
        <input
          type="search"
          value={term}
          onChange={(event) => setTerm(event.target.value)}
          placeholder="Search tomatoes, rice, mangoes…"
          aria-label="Search products"
        />
        <select
          value={category}
          onChange={(event) => setCategory(event.target.value)}
          aria-label="Filter by category"
        >
          <option value="">All categories</option>
          {categories.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
        {hasFilters && (
          <button className="btn btn-ghost" onClick={clearFilters}>
            Clear
          </button>
        )}
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      <div className="results-meta">
        <span>
          {loading ? "Loading produce…" : `${products.length} product${products.length === 1 ? "" : "s"}`}
        </span>
      </div>

      {!loading && products.length === 0 && !error ? (
        <EmptyState
          title="No matching produce"
          message="Try a different search term or clear the category filter."
          action={
            hasFilters ? (
              <button className="btn btn-ghost" onClick={clearFilters}>
                Clear filters
              </button>
            ) : null
          }
        />
      ) : (
        <div className="product-grid">
          {products.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      )}
    </div>
  );
}
