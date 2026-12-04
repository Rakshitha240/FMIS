import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api.js";
import { useAuth } from "../context/AuthContext.jsx";

const EMPTY = {
  name: "",
  category: "Vegetables",
  price: "",
  unit: "kg",
  quantity_available: "",
  description: "",
  image_url: "",
};

export default function Dashboard() {
  const { user } = useAuth();
  const [products, setProducts] = useState([]);
  const [form, setForm] = useState(EMPTY);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  async function loadProducts() {
    setLoading(true);
    try {
      const data = await api.myProducts();
      setProducts(data);
      setError("");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadProducts();
  }, []);

  function handleChange(event) {
    setForm((current) => ({
      ...current,
      [event.target.name]: event.target.value,
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setNotice("");
    setSaving(true);
    try {
      await api.createProduct({
        name: form.name,
        category: form.category,
        price: Number(form.price),
        unit: form.unit,
        quantity_available: Number(form.quantity_available),
        description: form.description,
        image_url: form.image_url,
      });
      setForm(EMPTY);
      setNotice("Product added to your farm.");
      await loadProducts();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete(product) {
    if (!window.confirm(`Remove ${product.name} from your farm?`)) return;
    try {
      await api.deleteProduct(product.id);
      setProducts((current) => current.filter((item) => item.id !== product.id));
      setNotice(`${product.name} removed.`);
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="container page-section">
      <div className="dashboard-head">
        <div>
          <span className="eyebrow">Farmer dashboard</span>
          <h1>{user.farmer?.farm_name || "Your farm"}</h1>
          <p className="muted">
            📍 {user.farmer?.location} · {products.length} active listing
            {products.length === 1 ? "" : "s"}
          </p>
        </div>
        <Link to={`/farmers/${user.farmer?.id}`} className="btn btn-ghost">
          View public page
        </Link>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {notice && <div className="alert alert-success">{notice}</div>}

      <div className="dashboard-grid">
        <section className="panel">
          <h2>Your listings</h2>

          {loading ? (
            <p className="muted">Loading your produce…</p>
          ) : products.length ? (
            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Product</th>
                    <th>Category</th>
                    <th>Price</th>
                    <th>Stock</th>
                    <th aria-label="Actions" />
                  </tr>
                </thead>
                <tbody>
                  {products.map((product) => (
                    <tr key={product.id}>
                      <td>
                        <strong>{product.name}</strong>
                      </td>
                      <td>{product.category}</td>
                      <td>
                        ₹{Number(product.price).toLocaleString("en-IN")} / {product.unit}
                      </td>
                      <td>
                        {product.quantity_available} {product.unit}
                      </td>
                      <td className="row-actions">
                        <Link
                          to={`/products/${product.id}`}
                          className="btn btn-ghost btn-small"
                        >
                          View
                        </Link>
                        <button
                          className="btn btn-danger btn-small"
                          onClick={() => handleDelete(product)}
                        >
                          Remove
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="empty-state">
              <h3>No listings yet</h3>
              <p>Add your first product using the form to start selling.</p>
            </div>
          )}
        </section>

        <section className="panel">
          <h2>Add a product</h2>
          <form className="form" onSubmit={handleSubmit}>
            <label className="field">
              <span>Product name</span>
              <input
                name="name"
                value={form.name}
                onChange={handleChange}
                required
              />
            </label>

            <div className="form-row">
              <label className="field">
                <span>Category</span>
                <select name="category" value={form.category} onChange={handleChange}>
                  <option>Vegetables</option>
                  <option>Fruits</option>
                  <option>Grains</option>
                  <option>Pulses</option>
                  <option>Dairy</option>
                  <option>Other</option>
                </select>
              </label>

              <label className="field">
                <span>Unit</span>
                <input name="unit" value={form.unit} onChange={handleChange} required />
              </label>
            </div>

            <div className="form-row">
              <label className="field">
                <span>Price (₹)</span>
                <input
                  type="number"
                  name="price"
                  value={form.price}
                  onChange={handleChange}
                  min="0"
                  step="0.01"
                  required
                />
              </label>

              <label className="field">
                <span>Quantity available</span>
                <input
                  type="number"
                  name="quantity_available"
                  value={form.quantity_available}
                  onChange={handleChange}
                  min="0"
                  step="0.01"
                  required
                />
              </label>
            </div>

            <label className="field">
              <span>Description</span>
              <textarea
                name="description"
                value={form.description}
                onChange={handleChange}
                rows={2}
              />
            </label>

            <label className="field">
              <span>Image URL (optional)</span>
              <input
                type="url"
                name="image_url"
                value={form.image_url}
                onChange={handleChange}
                placeholder="https://…"
              />
            </label>

            <button className="btn btn-primary btn-block" disabled={saving}>
              {saving ? "Adding…" : "Add product"}
            </button>
          </form>
        </section>
      </div>
    </div>
  );
}
