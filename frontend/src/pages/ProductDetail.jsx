import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api.js";

const FALLBACK_IMAGE =
  "https://images.unsplash.com/photo-1488459716781-31db52582fe9?auto=format&fit=crop&w=900&q=80";

export default function ProductDetail() {
  const { id } = useParams();
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    api
      .getProduct(id)
      .then((data) => {
        if (active) setProduct(data);
      })
      .catch((err) => {
        if (active) setError(err.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [id]);

  if (loading) return <div className="page-loading">Loading product…</div>;
  if (error) {
    return (
      <div className="container page-section">
        <div className="alert alert-error">{error}</div>
        <Link to="/market" className="btn btn-ghost">
          Back to market
        </Link>
      </div>
    );
  }
  if (!product) return null;

  return (
    <div className="container page-section">
      <nav className="breadcrumbs">
        <Link to="/market">Market</Link> <span>/</span> <span>{product.name}</span>
      </nav>

      <div className="detail-grid">
        <div className="detail-media">
          <img
            src={product.image_url || FALLBACK_IMAGE}
            alt={product.name}
            onError={(event) => {
              event.currentTarget.src = FALLBACK_IMAGE;
            }}
          />
        </div>

        <div className="detail-content">
          <span className="category">{product.category}</span>
          <h1>{product.name}</h1>
          <p className="detail-price">
            ₹{Number(product.price).toLocaleString("en-IN")}
            <small> / {product.unit}</small>
          </p>
          <p className="lead">{product.description}</p>

          <dl className="detail-facts">
            <div>
              <dt>Available</dt>
              <dd>
                {product.quantity_available} {product.unit}
              </dd>
            </div>
            <div>
              <dt>Farm</dt>
              <dd>{product.farmer.farm_name}</dd>
            </div>
            <div>
              <dt>Location</dt>
              <dd>{product.farmer.location}</dd>
            </div>
          </dl>

          <div className="detail-actions">
            <a className="btn btn-primary" href={`tel:${product.farmer.phone.replace(/\s/g, "")}`}>
              Call farmer
            </a>
            <Link className="btn btn-ghost" to={`/farmers/${product.farmer.id}`}>
              View farm
            </Link>
          </div>

          <p className="muted small">
            Contact the farmer directly to confirm availability and arrange
            pickup.
          </p>
        </div>
      </div>
    </div>
  );
}
